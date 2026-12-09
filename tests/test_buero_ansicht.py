"""Tests for buero-ansicht: office state from hook events and the local HTTP guards."""

import http.client
import json
import sys
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "buero-ansicht"))
import buero_ansicht as ba  # noqa: E402


def event(name, sid="s1", cwd="/home/x/Projekte/demo", **extra):
    return {"session_id": sid, "hook_event_name": name, "cwd": cwd, **extra}


class OfficeStateTest(unittest.TestCase):
    def setUp(self):
        self.office = ba.Office()

    def desk(self, sid="s1"):
        return {d["id"]: d for d in self.office.snapshot()["sitzungen"]}[sid]

    def test_lifecycle(self):
        self.office.apply(event("SessionStart", source="startup"), now=0)
        self.assertEqual(self.desk()["zustand"], "bereit")
        self.office.apply(event("UserPromptSubmit", prompt="Baue   die Suche"), now=1)
        self.assertEqual(self.desk()["zustand"], "arbeitet")
        self.assertEqual(self.desk()["titel"], "Baue die Suche")
        self.office.apply(event("PreToolUse", tool_name="Bash",
                                tool_input={"command": "pytest", "description": "Tests"}), now=2)
        self.assertEqual(self.desk()["taetigkeit"], "Bash: Tests")
        self.office.apply(event("PermissionRequest", tool_name="Edit",
                                tool_input={"file_path": "/a/b/datei.py"}), now=3)
        self.assertEqual(self.desk()["zustand"], "wartet")
        self.assertEqual(self.desk()["taetigkeit"], "Freigabe: Edit: datei.py")
        self.office.apply(event("Stop"), now=4)
        self.assertEqual(self.desk()["zustand"], "bereit")
        self.assertEqual(self.desk()["seit"], 4)
        self.office.apply(event("UserPromptSubmit", prompt="zweiter Auftrag"), now=5)
        self.assertEqual(self.desk()["titel"], "Baue die Suche")  # first prompt stays the title
        self.office.apply(event("StopFailure", error="rate_limit"), now=6)
        self.assertEqual(self.desk()["zustand"], "fehler")
        self.assertEqual(self.desk()["taetigkeit"], "Abbruch: rate_limit")
        self.office.apply(event("SessionEnd", reason="other"), now=7)
        self.assertEqual(self.desk()["zustand"], "beendet")

    def test_session_title_wins(self):
        self.office.apply(event("SessionStart", source="resume", session_title="Normen v24"), now=0)
        self.office.apply(event("UserPromptSubmit", prompt="weiter"), now=1)
        self.assertEqual(self.desk()["titel"], "Normen v24")

    def test_markup_prompt_is_no_title(self):
        self.office.apply(event("UserPromptSubmit", prompt='  <relay from="x">Auftrag</relay>'), now=0)
        self.assertEqual(self.desk()["titel"], "")
        self.office.apply(event("UserPromptSubmit", prompt="Hooks eintragen"), now=1)
        self.assertEqual(self.desk()["titel"], "Hooks eintragen")

    def test_notifications(self):
        self.office.apply(event("Notification", notification_type="permission_prompt",
                                message="Claude needs your permission"), now=0)
        self.assertEqual(self.desk()["zustand"], "wartet")
        self.office.apply(event("Notification", notification_type="idle_prompt"), now=1)
        self.assertEqual(self.desk()["zustand"], "bereit")
        self.office.apply(event("Notification", notification_type="auth_success"), now=2)
        self.assertEqual(self.desk()["zustand"], "bereit")

    def test_helpers(self):
        self.office.apply(event("SubagentStart", agent_id="a", agent_type="mistral-team"), now=0)
        self.office.apply(event("SubagentStart", agent_id="b", agent_type="Explore"), now=0)
        self.assertEqual(self.desk()["helfer"], [{"id": "a", "art": "mistral-team"}, {"id": "b", "art": "Explore"}])
        self.office.apply(event("SubagentStop", agent_id="a"), now=1)
        self.assertEqual(self.desk()["helfer"], [{"id": "b", "art": "Explore"}])

    def test_activity_log(self):
        self.office.apply(event("UserPromptSubmit", prompt="Suche"), now=0)
        self.office.apply(event("SubagentStart", agent_id="a", agent_type="mistral-team"), now=1)
        self.office.apply(event("SubagentStop", agent_id="a"), now=2)
        self.office.apply(event("PermissionRequest", tool_name="Bash", tool_input={"command": "git push"}), now=3)
        self.office.apply(event("Stop"), now=4)
        arten = [e["art"] for e in self.office.snapshot()["verlauf"]]
        self.assertEqual(arten, ["fertig", "wartet", "rueckgabe", "uebergabe", "neu"])
        self.office.apply(event("PostToolUse"), now=5)
        self.office.apply(event("PostToolUse"), now=6)
        self.assertEqual(len(self.office.snapshot()["verlauf"]), 5)  # routine tool calls stay out of the log

    def test_qs_order_is_a_hand_off(self):
        befehl = "/u/claude-tools/qs/beauftragen.py auftrag architektur --titel api --fragen f.md --gegenstand src"
        self.office.apply(event("PreToolUse", tool_name="Bash", tool_use_id="t1",
                                tool_input={"command": befehl}), now=0)
        self.assertEqual(self.desk()["helfer"], [{"id": "t1", "art": "qs-architektur"}])
        self.office.apply(event("PostToolUse", tool_name="Bash", tool_use_id="t2"), now=1)
        self.assertEqual(len(self.desk()["helfer"]), 1)  # another tool call does not end the order
        self.office.apply(event("PostToolUse", tool_name="Bash", tool_use_id="t1"), now=2)
        self.assertEqual(self.desk()["helfer"], [])
        texte = [e["text"] for e in self.office.snapshot()["verlauf"]]
        self.assertIn("QS-Büro architektur liefert das Gutachten", texte)
        self.assertIn("beauftragt QS-Büro architektur", texte)

    def test_rooms(self):
        self.assertEqual(ba.room_of("/u/Projekte/qs-ort/buero-ux"), ("qs-ux", "QS-Büro ux"))
        self.assertEqual(ba.room_of("/u/Projekte/qs-ort/buero-fue/eingang"), ("qs-fue", "QS-Büro fue"))
        self.assertEqual(ba.room_of("/u/Projekte/rep-mailer/"), ("projekt-rep-mailer", "rep-mailer"))

    def test_ended_desks_are_pruned(self):
        self.office.apply(event("SessionEnd", sid="alt"), now=0)
        self.office.apply(event("Stop", sid="neu"), now=ba.ENDED_KEEP_SECONDS + 1)
        ids = [d["id"] for d in self.office.snapshot()["sitzungen"]]
        self.assertEqual(ids, ["neu"])

    def test_rejects_incomplete_event(self):
        with self.assertRaises(ValueError):
            self.office.apply({"cwd": "/x"})


class HttpGuardTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.office = ba.Office()
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), ba.BaseHTTPRequestHandler)
        port = cls.server.server_address[1]
        cls.server.RequestHandlerClass = ba.make_handler(cls.office, port)
        cls.port = port
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        conn.request(method, path, body=body, headers=headers or {})
        response = conn.getresponse()
        data = response.read()
        conn.close()
        return response.status, data

    def test_post_needs_custom_header(self):
        body = json.dumps(event("Stop", sid="h1"))
        status, _ = self.request("POST", "/ereignis", body, {"Content-Type": "application/json"})
        self.assertEqual(status, 403)
        status, data = self.request("POST", "/ereignis", body,
                                    {"Content-Type": "application/json", "X-Buero-Ansicht": "1"})
        self.assertEqual((status, data), (200, b""))
        self.assertIn("h1", [d["id"] for d in self.office.snapshot()["sitzungen"]])

    def test_post_with_origin_is_rejected(self):
        status, _ = self.request("POST", "/ereignis", json.dumps(event("Stop")),
                                 {"X-Buero-Ansicht": "1", "Origin": "https://example.org"})
        self.assertEqual(status, 403)

    def test_foreign_host_is_rejected(self):
        status, _ = self.request("GET", "/", headers={"Host": "example.org"})
        self.assertEqual(status, 403)

    def test_page_is_served(self):
        status, data = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"EventSource", data)

    def test_bad_json(self):
        status, _ = self.request("POST", "/ereignis", "[1]", {"X-Buero-Ansicht": "1"})
        self.assertEqual(status, 400)


if __name__ == "__main__":
    unittest.main()
