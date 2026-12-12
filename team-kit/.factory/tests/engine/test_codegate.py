"""The code gate: no coder write before the lane spec passes and its plan is approved; a Bug needs the spec only."""
import json
import os
import shutil
import unittest

import _util
from factory import boards as B
from factory import codegate, policy
from factory.lane_spec import check_file as lane_check

GOOD = os.path.join(_util.FIXTURES, "lane-spec", "good-v3.md")
EXCERPT = os.path.join(_util.FIXTURES, "lane-spec", "excerpt.txt")


class CodeGate(unittest.TestCase):
    def setUp(self):
        self.dir = _util.tempdir(self, "factory-gate-")
        self.wt = os.path.join(self.dir, "wt")
        rel = os.path.relpath(EXCERPT, _util.PROJECT)          # the fixture's excerpts name this path from the worktree's root
        os.makedirs(os.path.join(self.wt, os.path.dirname(rel)))
        shutil.copy(EXCERPT, os.path.join(self.wt, rel))
        self.boards = B.FakeBoards(os.path.join(self.dir, "boards.json"))
        self.item = self.boards.create("Task", {"System.Title": "x"})["id"]
        self.binding = {"item": self.item, "generation": 1, "worktree": self.wt, "state_dir": os.path.join(self.dir, "state"),
                        "feature": "F", "code_gate": True, "profile": "coder", "paths": ["src/**"], "pc": "dev1"}
        self.spec = os.path.join(self.wt, "specs", "F", "tasks", str(self.item), "SPEC.md")
        os.makedirs(os.path.dirname(self.spec))
        shutil.copy(GOOD, self.spec)

    def write_event(self):
        return {"tool_name": "Write", "tool_input": {"file_path": os.path.join(self.wt, "src", "A.cs")}, "cwd": self.wt}

    def test_without_a_gate_the_coder_writes_no_source(self):
        d = policy.decide(self.write_event(), self.binding)
        self.assertEqual(d.decision, policy.DENY)
        self.assertIn("factory code-gate", d.reason)

    def test_a_binding_without_the_gate_flag_is_unchanged(self):
        self.assertIsNone(codegate.refusal(dict(self.binding, code_gate=False)))

    def test_no_approved_plan_refuses_then_the_leads_approval_opens_the_gate(self):
        with self.assertRaises(codegate.Refused) as cm:
            codegate.open_gate(self.boards, self.binding, lane_check)
        self.assertIn("no approved plan", str(cm.exception))
        codegate.approve(self.boards, self.item, self.spec, "lead")
        gate = codegate.open_gate(self.boards, self.binding, lane_check)
        self.assertEqual(gate["spec_digest"], codegate.digest(self.spec))
        self.assertIsNone(codegate.refusal(self.binding))
        self.assertEqual(policy.decide(self.write_event(), self.binding).decision, policy.ALLOW)
        with open(os.path.join(self.binding["state_dir"], "spec-check.log"), encoding="utf-8") as f:
            self.assertEqual(f.read(), "exit=0\n")

    def test_a_spec_changed_after_its_gate_closes_it(self):
        codegate.approve(self.boards, self.item, self.spec, "lead")
        codegate.open_gate(self.boards, self.binding, lane_check)
        with open(self.spec, "a", encoding="utf-8") as f:
            f.write("\n")
        self.assertIn("changed after its gate", codegate.refusal(self.binding))
        with self.assertRaises(codegate.Refused) as cm:          # the approval names the old digest
            codegate.open_gate(self.boards, self.binding, lane_check)
        self.assertIn("another version of the spec", str(cm.exception))

    def test_a_failing_spec_never_opens_the_gate_and_keeps_its_log(self):
        with open(self.spec, "w", encoding="utf-8") as f:
            f.write("<!-- spec-template: 3 -->\n## STORY\n")
        codegate.approve(self.boards, self.item, self.spec, "lead")
        with self.assertRaises(codegate.Refused) as cm:
            codegate.open_gate(self.boards, self.binding, lane_check)
        self.assertIn("fails", str(cm.exception))
        with open(os.path.join(self.binding["state_dir"], "spec-check.log"), encoding="utf-8") as f:
            log = f.read()
        self.assertTrue(log.startswith("FAIL ") and log.endswith("exit=1\n"))
        self.assertIsNotNone(codegate.refusal(self.binding))

    def test_a_bug_needs_the_spec_but_no_approval(self):
        bug = self.boards.create("Bug", {"System.Title": "y"})["id"]
        spec = os.path.join(self.wt, "specs", "F", "tasks", str(bug), "SPEC.md")
        os.makedirs(os.path.dirname(spec))
        shutil.copy(GOOD, spec)
        b = dict(self.binding, item=bug)
        self.assertEqual(codegate.open_gate(self.boards, b, lane_check)["approval"], "bug")
        self.assertIsNone(codegate.refusal(b))

    def test_a_gate_of_another_claim_does_not_count(self):
        codegate.approve(self.boards, self.item, self.spec, "lead")
        codegate.open_gate(self.boards, self.binding, lane_check)
        self.assertIn("another claim", codegate.refusal(dict(self.binding, generation=2)))

    def test_the_spec_is_read_from_the_worktree_never_the_main_tree(self):
        os.remove(os.path.join(self.wt, os.path.relpath(EXCERPT, _util.PROJECT)))
        codegate.approve(self.boards, self.item, self.spec, "lead")
        with self.assertRaises(codegate.Refused):
            codegate.open_gate(self.boards, self.binding, lane_check)

    def test_the_approver_is_one_word(self):
        with self.assertRaises(codegate.Refused):
            codegate.approve(self.boards, self.item, self.spec, "the lead")


class Sprint(unittest.TestCase):
    def test_only_an_item_of_the_current_sprint_is_started(self):
        from factory import cycle
        d = _util.tempdir(self, "factory-sprint-")
        path = os.path.join(d, "boards.json")
        boards = B.FakeBoards(path)
        inside = boards.create("Task", {"System.IterationPath": "P\\Sprint 2"})
        outside = boards.create("Task", {"System.IterationPath": "P\\Sprint 1"})
        self.assertIsNone(cycle.in_current_sprint(boards, inside))           # a fake with no calendar refuses nothing
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        data["current_iteration"] = "P\\Sprint 2"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f)
        self.assertIsNone(cycle.in_current_sprint(boards, inside))
        self.assertIn("not the current sprint", cycle.in_current_sprint(boards, outside))


if __name__ == "__main__":
    unittest.main()
