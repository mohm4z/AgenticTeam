"""The register's commands over the fake boards, and setup over a stand-in Azure."""
import json
import os
import unittest

import _util
from factory import boards as B
from factory import register


class Register(unittest.TestCase):
    def setUp(self):
        self.d = _util.tempdir(self, "factory-register-")
        self.boards = B.FakeBoards(os.path.join(self.d, "boards.json"))

    def file(self, name, body):
        path = os.path.join(self.d, name)
        with open(path, "w", encoding="utf-8") as f:
            f.write(body if isinstance(body, str) else json.dumps(body))
        return path

    def test_add_checks_every_row_first_and_a_second_run_creates_nothing(self):
        rows = [{"type": "Epic", "title": "Orders"}, {"type": "Bug", "title": "Total wrong", "tags": "finding",
                                                       "severity": "2 - High", "description": "line 1\nline <2>"}]
        out = register.add(self.boards, self.file("rows.json", rows))
        self.assertEqual([("created" in r) for r in out["rows"]], [True, True])
        bug = self.boards.get(out["rows"][1]["created"])
        self.assertEqual(bug["fields"][register.FIELD_DESCRIPTION], "line 1<br>line &lt;2&gt;")
        again = register.add(self.boards, self.file("rows.json", rows))
        self.assertTrue(all("kept" in r for r in again["rows"]))

    def test_a_bad_row_sends_nothing(self):
        rows = [{"type": "Task", "title": "fine"}, {"type": "Bug", "title": "a finding", "tags": "finding"},
                {"type": "Story", "title": "x", "colour": "red"}]
        with self.assertRaises(register.Refused) as cm:
            register.add(self.boards, self.file("rows.json", rows))
        self.assertIn("Severity", str(cm.exception))
        self.assertIn("unknown keys colour", str(cm.exception))
        self.assertEqual(self.boards.find("Task", "fine"), [])

    def test_a_secret_in_a_row_or_a_note_stops_before_anything_leaves(self):
        token = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        with self.assertRaises(register.Refused):
            register.add(self.boards, self.file("rows.json", [{"type": "Task", "title": "t", "description": "use " + token}]))
        item = self.boards.create("Task", {"System.Title": "t"})["id"]
        with self.assertRaises(register.Refused):
            register.note(self.boards, item, self.file("note.md", "token " + token))

    def test_show_full_reads_plain_text_and_the_parent(self):
        epic = self.boards.create("Epic", {"System.Title": "E"})["id"]
        story = self.boards.create("User Story", {"System.Title": "S", register.FIELD_ACCEPTANCE: "<ul><li>one</li><li>two</li></ul>",
                                                  register.FIELD_DESCRIPTION: "<div>why</div>"}, parent_id=epic)["id"]
        out = register.show(self.boards, [story, 99999])
        self.assertEqual((out["items"][0]["kind"], out["items"][0]["title"]), ("User Story", "S"))
        self.assertEqual(out["items"][0]["parent"], epic)
        self.assertEqual(out["items"][0]["acceptance"], "- one\n- two")
        self.assertEqual(out["items"][0]["description"], "why")
        self.assertEqual(len(out["missing"]), 1)

    def test_activate_then_close_needs_a_note_and_a_closed_item_is_not_reopened(self):
        item = self.boards.create("Task", {"System.Title": "t"})["id"]
        register.activate(self.boards, item)
        self.assertEqual(self.boards.get(item)["fields"]["System.State"], "Active")
        with self.assertRaises(register.Refused):
            register.close(self.boards, item, self.file("empty.md", " "))
        register.close(self.boards, item, self.file("note.md", "verified on Development"))
        self.assertEqual(self.boards.get(item)["fields"]["System.State"], "Closed")
        with self.assertRaises(register.Refused):
            register.activate(self.boards, item)


class Setup(unittest.TestCase):
    PROJECT_ID = "6f1c2a90-0000-4000-8000-000000000001"

    def azure(self, customization="inherited", have=(), type_custom="inherited", project_status=200):
        calls = []

        def call(method, path, body=None, org_level=False, version=None):
            calls.append((method, path, body))
            # Azure as probed on 2026-12-12: the project by name gives its id; the properties take the id alone, a name answers 400
            if path == "projects/p":
                return (200, {"id": self.PROJECT_ID, "name": "p"}) if project_status == 200 else (project_status, {"message": "TF400813: refused"})
            if path == "projects/%s/properties" % self.PROJECT_ID:
                return 200, {"value": [{"name": "System.ProcessTemplateType", "value": "pid"}]}
            if path.startswith("projects/"):
                return 400, {"message": "The project id is not valid."}
            if path == "work/processes/pid":
                return 200, {"name": "Team", "customizationType": customization}
            if path == "wit/fields" and method == "GET":
                return 200, {"value": [{"referenceName": r} for r in have]}
            if path == "work/processes/pid/workitemtypes" and method == "GET":
                return 200, {"value": [{"name": "Task", "referenceName": "Team.Task", "customization": type_custom}]}
            if path == "work/processes/pid/workitemtypes":
                return 200, {"referenceName": "Team.Task"}
            if path.endswith("/fields") and method == "GET":
                return 200, {"value": [{"referenceName": r} for r in have]}
            return 200, {}
        return call, calls

    def test_a_dry_run_writes_nothing_and_says_what_it_would_do(self):
        call, calls = self.azure()
        out = register.setup(call=call)
        self.assertFalse(any(m == "POST" for m, _, _ in calls))
        self.assertIn("field Custom.FactoryPlan: would be created", out["steps"])

    def test_apply_creates_the_missing_and_a_second_run_keeps_everything(self):
        call, calls = self.azure(type_custom="system")
        register.setup(call=call, apply=True)
        posts = [p for m, p, _ in calls if m == "POST"]
        self.assertIn("work/processes/pid/workitemtypes", posts)
        self.assertEqual(posts.count("wit/fields"), len(register.KIT_FIELDS))
        call, calls = self.azure(have=[r for r, _, _ in register.KIT_FIELDS])
        register.setup(call=call, apply=True)
        self.assertFalse(any(m == "POST" for m, _, _ in calls))

    def test_a_system_process_is_refused_with_the_manual_step(self):
        call, _ = self.azure(customization="system")
        with self.assertRaises(register.Refused) as cm:
            register.setup(call=call, apply=True)
        self.assertIn("inherited child", str(cm.exception))

    def test_the_properties_are_read_by_the_project_id_after_the_project(self):
        call, calls = self.azure()
        register.setup(call=call)
        paths = [p for _, p, _ in calls]
        self.assertEqual(paths[:2], ["projects/p", "projects/%s/properties" % self.PROJECT_ID])

    def test_a_400_shows_azures_own_message_and_names_no_scope(self):
        call, _ = self.azure(project_status=400)
        with self.assertRaises(register.Refused) as cm:
            register.setup(call=call)
        self.assertIn("HTTP 400 — Azure: TF400813: refused", str(cm.exception))
        self.assertNotIn("the token needs", str(cm.exception))

    def test_a_refused_token_names_the_scope_it_needs(self):
        call, _ = self.azure(project_status=403)
        with self.assertRaises(register.Refused) as cm:
            register.setup(call=call)
        self.assertIn("HTTP 403", str(cm.exception))
        self.assertIn("«Project and Team: Read»", str(cm.exception))


if __name__ == "__main__":
    unittest.main()
