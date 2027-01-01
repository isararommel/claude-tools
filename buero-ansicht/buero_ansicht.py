#!/usr/bin/env python3
"""Buero-Ansicht: live office view of all local Claude Code sessions.

Claude Code HTTP hooks POST every session event to this local service; the
browser page receives the office state via Server-Sent Events (no polling).
Standard library only. Binds to 127.0.0.1.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
from collections import deque
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DEFAULT_PORT = 4747
MAX_BODY = 8 * 1024 * 1024
ENDED_KEEP_SECONDS = 15 * 60
HEARTBEAT_SECONDS = 20
LOG_LENGTH = 40
CSRF_HEADER = "X-Buero-Ansicht"
PAGE = Path(__file__).with_name("ansicht.html")

WAITING_NOTIFICATIONS = {
    "permission_prompt",
    "elicitation_dialog",
    "elicitation_url_dialog",
    "agent_needs_input",
}
QS_ORDER = re.compile(r"beauftragen\.py\s+auftrag\s+([a-z0-9-]+)")
QS_ROOM = re.compile(r"(?:^|/)buero-([a-z0-9-]+)(?:/|$)")


def short(text: str, limit: int) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def room_of(cwd: str) -> tuple[str, str]:
    """Return (room key, room label) for a working directory."""
    match = QS_ROOM.search(cwd)
    if match:
        return f"qs-{match.group(1)}", f"QS-Büro {match.group(1)}"
    name = Path(cwd.rstrip("/")).name or cwd or "unbekannt"
    return f"projekt-{name}", name


def qs_order_of(event: dict) -> tuple[str, str] | None:
    """(tool_use_id, room key) when a Bash call submits an order with qs/beauftragen.py."""
    tool_input = event.get("tool_input")
    tool_use_id = event.get("tool_use_id")
    if event.get("tool_name") != "Bash" or not isinstance(tool_input, dict) or not isinstance(tool_use_id, str):
        return None
    match = QS_ORDER.search(str(tool_input.get("command") or ""))
    return (tool_use_id, f"qs-{match.group(1)}") if match else None


def activity_of(tool_name: str, tool_input: object) -> str:
    """Short, human-readable description of a tool call."""
    if not isinstance(tool_input, dict):
        return tool_name
    if tool_name == "Bash":
        detail = tool_input.get("description") or tool_input.get("command") or ""
    elif "file_path" in tool_input:
        detail = Path(str(tool_input["file_path"])).name
    elif tool_name in ("Agent", "Task"):
        detail = tool_input.get("subagent_type") or tool_input.get("description") or ""
    else:
        detail = (
            tool_input.get("pattern")
            or tool_input.get("query")
            or tool_input.get("url")
            or tool_input.get("description")
            or ""
        )
    return f"{tool_name}: {short(detail, 60)}" if detail else tool_name


class Office:
    """In-memory office state, updated by hook events."""

    def __init__(self) -> None:
        self.sessions: dict[str, dict] = {}
        self.log: deque[dict] = deque(maxlen=LOG_LENGTH)
        self.version = 0
        self.changed = threading.Condition()

    def apply(self, event: dict, now: float | None = None) -> None:
        now = time.time() if now is None else now
        session_id = event.get("session_id")
        name = event.get("hook_event_name")
        if not isinstance(session_id, str) or not isinstance(name, str):
            raise ValueError("session_id und hook_event_name fehlen")
        with self.changed:
            self._apply(session_id, name, event, now)
            self._prune(now)
            self.version += 1
            self.changed.notify_all()

    def _apply(self, session_id: str, name: str, event: dict, now: float) -> None:
        cwd = str(event.get("cwd") or "")
        desk = self.sessions.get(session_id)
        if desk is None:
            key, label = room_of(cwd)
            desk = {
                "id": session_id,
                "raum": key,
                "raum_name": label,
                "titel": "",
                "zustand": "bereit",
                "taetigkeit": "",
                "helfer": {},
                "seit": now,
            }
            self.sessions[session_id] = desk
            self._note(desk, now, "neu", "kommt ins Büro")
        desk["letzte"] = now
        previous = desk["zustand"]

        if name == "SessionStart":
            desk["zustand"] = "bereit"
            desk["taetigkeit"] = ""
            title = event.get("session_title")
            if isinstance(title, str) and title.strip():
                desk["titel"] = short(title, 70)
        elif name == "UserPromptSubmit":
            desk["zustand"] = "arbeitet"
            desk["taetigkeit"] = "denkt nach"
            prompt = event.get("prompt")
            # prompts that open with markup are relayed or system messages, not a title
            if not desk["titel"] and isinstance(prompt, str) and prompt.strip() and not prompt.lstrip().startswith("<"):
                desk["titel"] = short(prompt, 70)
        elif name == "PreToolUse":
            desk["zustand"] = "arbeitet"
            desk["taetigkeit"] = activity_of(str(event.get("tool_name", "")), event.get("tool_input"))
            order = qs_order_of(event)
            if order:
                # a project hands an order to a QS office (qs/beauftragen.py): shown like a hand-off to a helper
                desk["helfer"][order[0]] = order[1]
                self._note(desk, now, "uebergabe", f"beauftragt QS-Büro {order[1].removeprefix('qs-')}")
        elif name in ("PostToolUse", "PostToolUseFailure"):
            desk["zustand"] = "arbeitet"
            tool_use_id = event.get("tool_use_id")
            if isinstance(tool_use_id, str) and str(desk["helfer"].get(tool_use_id, "")).startswith("qs-"):
                role = desk["helfer"].pop(tool_use_id).removeprefix("qs-")
                done = "liefert das Gutachten" if name == "PostToolUse" else "bricht den Auftrag ab"
                self._note(desk, now, "rueckgabe", f"QS-Büro {role} {done}")
        elif name == "PermissionRequest":
            desk["zustand"] = "wartet"
            desk["taetigkeit"] = "Freigabe: " + activity_of(
                str(event.get("tool_name", "")), event.get("tool_input")
            )
        elif name == "Notification":
            kind = event.get("notification_type")
            message = event.get("message")
            if kind in WAITING_NOTIFICATIONS:
                desk["zustand"] = "wartet"
                if isinstance(message, str) and message:
                    desk["taetigkeit"] = short(message, 70)
            elif kind == "idle_prompt":
                desk["zustand"] = "bereit"
        elif name == "Stop":
            desk["zustand"] = "bereit"
            desk["taetigkeit"] = ""
        elif name == "StopFailure":
            desk["zustand"] = "fehler"
            desk["taetigkeit"] = "Abbruch: " + short(str(event.get("error") or "unbekannt"), 40)
        elif name == "SubagentStart":
            agent_id = event.get("agent_id")
            if isinstance(agent_id, str):
                art = str(event.get("agent_type") or "Helfer")
                desk["helfer"][agent_id] = art
                self._note(desk, now, "uebergabe", f"übergibt Arbeit an {art}")
        elif name == "SubagentStop":
            agent_id = event.get("agent_id")
            if isinstance(agent_id, str) and agent_id in desk["helfer"]:
                art = desk["helfer"].pop(agent_id)
                self._note(desk, now, "rueckgabe", f"{art} liefert zurück")
        elif name == "SessionEnd":
            desk["zustand"] = "beendet"
            desk["taetigkeit"] = ""
            desk["helfer"] = {}

        if desk["zustand"] != previous:
            desk["seit"] = now
            if desk["zustand"] == "wartet":
                self._note(desk, now, "wartet", f"braucht dein OK – {desk['taetigkeit'] or 'Rückfrage'}")
            elif desk["zustand"] == "fehler":
                self._note(desk, now, "fehler", f"konnte nicht fertig werden – {desk['taetigkeit']}")
            elif desk["zustand"] == "beendet":
                self._note(desk, now, "beendet", "hat Feierabend")
            elif desk["zustand"] == "bereit" and previous in ("arbeitet", "wartet"):
                self._note(desk, now, "fertig", "ist fertig")

    def _note(self, desk: dict, now: float, kind: str, text: str) -> None:
        self.log.appendleft({
            "zeit": now,
            "sitzung": desk["id"],
            "raum_name": desk["raum_name"],
            "titel": desk["titel"],
            "art": kind,
            "text": text,
        })

    def _prune(self, now: float) -> None:
        for session_id in [
            sid
            for sid, desk in self.sessions.items()
            if desk["zustand"] == "beendet" and now - desk["seit"] > ENDED_KEEP_SECONDS
        ]:
            del self.sessions[session_id]

    def snapshot(self) -> dict:
        with self.changed:
            return {
                "version": self.version,
                "jetzt": time.time(),
                "sitzungen": [
                    {
                        **desk,
                        "helfer": [{"id": hid, "art": art} for hid, art in desk["helfer"].items()],
                    }
                    for desk in self.sessions.values()
                ],
                "verlauf": list(self.log),
            }

    def wait_for_change(self, seen: int, timeout: float) -> bool:
        with self.changed:
            return self.changed.wait_for(lambda: self.version != seen, timeout)


def make_handler(office: Office, port: int) -> type[BaseHTTPRequestHandler]:
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            return  # prompts and tool calls stay out of any log

        def _reply(self, status: HTTPStatus, body: bytes = b"", ctype: str = "text/plain") -> None:
            self.send_response(status)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("X-Content-Type-Options", "nosniff")
            if status >= 400:
                # an unread request body must not be parsed as the next request
                self.send_header("Connection", "close")
                self.close_connection = True
            self.end_headers()
            self.wfile.write(body)

        def _host_ok(self) -> bool:
            # Guards against DNS rebinding: only literal local host names.
            return self.headers.get("Host", "") in allowed_hosts

        def do_GET(self) -> None:  # noqa: N802
            if not self._host_ok():
                self._reply(HTTPStatus.FORBIDDEN, b"Host nicht erlaubt")
            elif self.path == "/":
                page = PAGE.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(page)))
                self.send_header(
                    "Content-Security-Policy",
                    "default-src 'none'; script-src 'self' 'unsafe-inline'; "
                    "style-src 'unsafe-inline'; connect-src 'self'; img-src data:",
                )
                self.end_headers()
                self.wfile.write(page)
            elif self.path == "/strom":
                self._stream()
            else:
                self._reply(HTTPStatus.NOT_FOUND, b"nicht gefunden")

        def _stream(self) -> None:
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            seen = -1
            try:
                while True:
                    if office.version != seen:
                        state = office.snapshot()
                        seen = state["version"]
                        data = json.dumps(state, ensure_ascii=False)
                        self.wfile.write(f"data: {data}\n\n".encode())
                    else:
                        self.wfile.write(b": still\n\n")
                    self.wfile.flush()
                    office.wait_for_change(seen, HEARTBEAT_SECONDS)
            except (BrokenPipeError, ConnectionResetError):
                return  # browser tab closed

        def do_POST(self) -> None:  # noqa: N802
            # CSRF: a web page cannot send the custom header cross-origin without a
            # CORS preflight, which this server never grants; hooks send no Origin.
            if not self._host_ok() or self.path != "/ereignis":
                self._reply(HTTPStatus.FORBIDDEN, b"nicht erlaubt")
                return
            if self.headers.get(CSRF_HEADER) != "1" or self.headers.get("Origin"):
                self._reply(HTTPStatus.FORBIDDEN, b"Kopfzeile fehlt")
                return
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > MAX_BODY:
                self._reply(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, b"Groesse unzulaessig")
                return
            try:
                event = json.loads(self.rfile.read(length))
                if not isinstance(event, dict):
                    raise ValueError("kein JSON-Objekt")
                office.apply(event)
            except ValueError as error:
                self._reply(HTTPStatus.BAD_REQUEST, str(error).encode())
                return
            self._reply(HTTPStatus.OK)  # empty 2xx body: hook succeeds, no decision

        def do_OPTIONS(self) -> None:  # noqa: N802
            self._reply(HTTPStatus.FORBIDDEN, b"kein CORS")

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser(description="Live-Büroansicht aller Claude-Code-Sitzungen")
    parser.add_argument("--port", type=int, default=int(os.environ.get("BUERO_ANSICHT_PORT", DEFAULT_PORT)))
    args = parser.parse_args()
    office = Office()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), make_handler(office, args.port))
    server.daemon_threads = True
    print(f"Büro-Ansicht läuft: http://127.0.0.1:{args.port}/  (Strg+C beendet)")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBüro-Ansicht beendet.")


if __name__ == "__main__":
    main()
