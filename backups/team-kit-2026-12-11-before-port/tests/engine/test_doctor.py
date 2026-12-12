"""factory doctor: each check's verdict, and that no token value is ever printed."""
import json
import os
import tempfile
import unittest
from unittest import mock

import _util  # noqa: F401  (puts the factory's lib on the path)
from factory import doctor, launcher


class Out:
    def __init__(self, stdout="", stderr=""):
        self.stdout, self.stderr = stdout, stderr


class DoctorTests(unittest.TestCase):
    def test_claude_missing_old_or_signed_out_fails(self):
        def refused():
            raise launcher.LaunchRefused("Claude Code 2.1.327 is older than 2.1.332")
        self.assertEqual(doctor.check_claude(find=refused)[0], doctor.FAIL)
        found = lambda: ("C:/c.exe", (2, 1, 340))
        self.assertEqual(doctor.check_claude(run=lambda *a, **k: Out('{"loggedIn": false}'), find=found)[0], doctor.FAIL)
        status, text, fix = doctor.check_claude(run=lambda *a, **k: Out('{"loggedIn": true}'), find=found)
        self.assertEqual((status, fix), (doctor.OK, None))
        self.assertIn("2.1.340", text)

    def test_token_file_keys_are_named_never_their_values(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "f.env")
        secret = "zz" + "q" * 50
        with open(p, "w", encoding="utf-8") as f:
            f.write("AZDO_ORG=org\nAZDO_PAT=%s\n" % secret)
        with mock.patch.dict(os.environ, {"FACTORY_ENV": p}):
            status, text, fix = doctor.check_env_file()
        self.assertEqual(status, doctor.FAIL)
        self.assertIn("AZDO_PROJECT", text)
        self.assertNotIn(secret, text + (fix or ""))
        with open(p, "a", encoding="utf-8") as f:
            f.write("AZDO_PROJECT=p\n")
        with mock.patch.dict(os.environ, {"FACTORY_ENV": p}):
            status, text, _ = doctor.check_env_file()
        self.assertEqual(status, doctor.OK)
        self.assertNotIn(secret, text)

    def test_azure_refusal_and_acceptance(self):
        self.assertEqual(doctor.check_azure(call=lambda *a, **k: (401, {}))[0], doctor.FAIL)
        self.assertEqual(doctor.check_azure(call=lambda *a, **k: (200, {"name": "p"}))[0], doctor.OK)

    def test_old_tool_fails_and_missing_optional_tool_warns(self):
        self.assertEqual(doctor.check_tool("Node", ["node"], 20, "fix", run=lambda *a, **k: Out("v18.2.0"))[0], doctor.FAIL)

        def missing(*a, **k):
            raise OSError("not found")
        self.assertEqual(doctor.check_tool("x", ["x"], 1, "fix", run=missing, required=False)[0], doctor.WARN)

    def test_the_guard_answers_on_this_pc(self):
        env = {k: v for k, v in os.environ.items() if k != "FACTORY_BINDING"}
        with mock.patch.dict(os.environ, env, clear=True):
            status, text, _ = doctor.check_hooks()
        self.assertEqual(status, doctor.OK, text)

    def test_run_all_never_raises_and_reports_every_check(self):
        def boom(*a, **k):
            raise RuntimeError("no processes here")
        with mock.patch.object(doctor, "check_hooks", lambda run=None: (doctor.OK, "stub", None)), \
                mock.patch.object(doctor, "check_azure", lambda call=None: (doctor.FAIL, "stub", "fix")):
            rows = doctor.run_all(run=boom)
        self.assertEqual(len(rows), 10)
        self.assertTrue(all(r["status"] in (doctor.OK, doctor.WARN, doctor.FAIL) for r in rows))
        json.dumps(rows)


if __name__ == "__main__":
    unittest.main()
