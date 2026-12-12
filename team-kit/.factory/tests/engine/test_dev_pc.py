"""A new PC: the clone's own hooks say so when Python is missing (and still block), and one PowerShell script, which needs no
Python, sets the PC up from the manifest."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

import _util

KIT = os.path.dirname(_util.ROOT)
SETTINGS = os.path.join(KIT, ".claude", "settings.json")
SETUP = os.path.join(_util.ROOT, "tools", "dev-pc", "setup.ps1")
MANIFEST = os.path.join(_util.ROOT, "tools", "dev-pc", "dev-pc.manifest.json")
NO_PYTHON = "Python غير مثبّت أو غير موجود في PATH"


def hook_commands():
    with open(SETTINGS, encoding="utf-8") as f:
        s = json.load(f)
    return [h["command"] for groups in s["hooks"].values() for g in groups for h in g["hooks"] if h.get("type") == "command"]


def git_bash():
    """The shell Claude Code runs a hook command in on Windows: Git's bash, never the WSL one in System32."""
    found = os.environ.get("CLAUDE_CODE_GIT_BASH_PATH")
    if found and os.path.exists(found):
        return found
    git = shutil.which("git")
    if git:
        for rel in (("..", "bin", "bash.exe"), ("..", "..", "bin", "bash.exe"), ("..", "usr", "bin", "bash.exe")):
            p = os.path.normpath(os.path.join(os.path.dirname(git), *rel))
            if os.path.exists(p):
                return p
    bash = shutil.which("bash")
    if bash and "system32" not in bash.lower():
        return bash
    return None


class NoPythonHooks(unittest.TestCase):
    """Every hook of the clone's settings checks that Python answers before it runs a guard: without it the hook prints what
    to do, in Arabic and English, and still blocks (exit 2), never a silent failure."""

    def test_every_hook_names_the_fix_when_python_is_missing(self):
        cmds = hook_commands()
        self.assertTrue(cmds)
        for cmd in cmds:
            with self.subTest(cmd=cmd[:60]):
                for needed in (NO_PYTHON, "Python is not installed or not on PATH", "setup.ps1", "exit 2", "exec python"):
                    self.assertIn(needed, cmd)

    def run_hook(self, cmd, path, guard_exit=0):
        bash = git_bash()
        if not bash:
            self.skipTest("no Git bash on this PC")
        root = tempfile.mkdtemp(prefix="factory-hook-")
        self.addCleanup(shutil.rmtree, root, True)
        hooks = os.path.join(root, ".factory", "tools", "hooks")
        os.makedirs(hooks)
        for name in ("prompt_guard.py", "command_guard.py"):
            with open(os.path.join(hooks, name), "w", encoding="utf-8") as f:
                f.write("import sys\nsys.stdout.write('guard ran:' + sys.stdin.read())\nsys.exit(%d)\n" % guard_exit)
        env = {"PATH": path, "CLAUDE_PROJECT_DIR": root.replace("\\", "/"), "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
        r = subprocess.run([bash, "-c", cmd], input=b"{}", env=env, capture_output=True, timeout=60)
        return r.returncode, r.stdout.decode("utf-8", "replace"), r.stderr.decode("utf-8", "replace")

    def test_without_python_the_hook_blocks_with_the_message(self):
        empty = tempfile.mkdtemp(prefix="factory-nopy-")
        self.addCleanup(shutil.rmtree, empty, True)
        for cmd in hook_commands():
            with self.subTest(cmd=cmd[:60]):
                code, out, err = self.run_hook(cmd, empty)
                self.assertEqual(code, 2)
                self.assertIn(NO_PYTHON, err)
                self.assertIn("setup.ps1", err)
                self.assertNotIn("guard ran", out)

    def test_the_store_alias_that_answers_nothing_counts_as_missing(self):
        fake = tempfile.mkdtemp(prefix="factory-alias-")
        self.addCleanup(shutil.rmtree, fake, True)
        with open(os.path.join(fake, "python"), "w", newline="\n") as f:
            f.write("#!/bin/sh\nexit 49\n")                  # the Windows Store alias exits 9009 (49 as a byte) and prints nothing
        os.chmod(os.path.join(fake, "python"), 0o755)
        for cmd in hook_commands():
            with self.subTest(cmd=cmd[:60]):
                code, _, err = self.run_hook(cmd, fake)
                self.assertEqual(code, 2)
                self.assertIn(NO_PYTHON, err)

    def test_with_python_the_guard_runs_and_its_own_exit_stands(self):
        here = os.path.dirname(sys.executable)
        for guard_exit in (0, 2):
            for cmd in hook_commands():
                with self.subTest(cmd=cmd[:60], guard_exit=guard_exit):
                    code, out, err = self.run_hook(cmd, here, guard_exit)
                    self.assertEqual(code, guard_exit)
                    self.assertIn("guard ran:{}", out)           # the hook's input reaches the guard
                    self.assertNotIn(NO_PYTHON, err)


class SetupScript(unittest.TestCase):
    """setup.ps1 needs no Python: it reads the manifest itself, installs what is missing with winget, and sets the PC's
    variables without setx."""

    def script(self):
        with open(SETUP, "rb") as f:
            return f.read()

    def test_it_is_utf8_with_a_bom_for_windows_powershell(self):
        self.assertTrue(self.script().startswith(b"\xef\xbb\xbf"))

    def test_it_reads_the_manifest_and_sets_the_pc_up(self):
        text = self.script().decode("utf-8-sig")
        for needed in ("dev-pc.manifest.json", "winget install", "https://claude.ai/install.ps1", "blocked-words.example.txt",
                       "FACTORY_PCS", "FACTORY_ENV", "SetEnvironmentVariable", "factory doctor", "notepad", "core.longpaths",
                       "9009", "-Check"):
            with self.subTest(needed=needed):
                self.assertIn(needed, text)
        self.assertNotIn("setx", text.lower())
        self.assertNotIn("AZDO_PAT=$", text)                    # the token is typed by the developer, never by the script

    def test_it_handles_every_section_of_the_manifest_and_every_step_the_kit_needs(self):
        text = self.script().decode("utf-8-sig")
        for needed in ("dotnetTools", "npmGlobals", "userSettings", "claude auth status", "ls-remote", "dotnet restore",
                       "npm ci", "credential.helper", "Work Items", "Code"):
            with self.subTest(needed=needed):
                self.assertIn(needed, text)

    def test_every_doctor_check_has_its_place_in_the_script(self):
        # one list: each of doctor's checks is either done by the script or named there as doctor's alone
        import re
        with open(os.path.join(_util.ROOT, "tools", "factory", "doctor.py"), encoding="utf-8") as f:
            src = f.read()
        body = src.split("def run_all", 1)[1].split("\ndef ", 1)[0]
        names = re.findall(r'\("([a-z ]+)", ', body)
        self.assertIn("blocked words", names)
        text = self.script().decode("utf-8-sig")
        for name in names:
            with self.subTest(check=name):
                self.assertRegex(text, r"# doctor: %s(\s|$| —)" % re.escape(name))

    def test_every_manifest_tool_can_be_installed(self):
        with open(MANIFEST, encoding="utf-8") as f:
            tools = json.load(f)["tools"]
        for t in tools:
            with self.subTest(tool=t["cmd"]):
                self.assertTrue(t.get("winget"))

    def powershell(self):
        ps = shutil.which("powershell") or shutil.which("pwsh")
        if not ps:
            self.skipTest("no PowerShell on this PC")
        return ps

    def test_it_parses_without_errors(self):
        ps = self.powershell()
        r = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command",
                            "$e=$null; [void][System.Management.Automation.Language.Parser]::ParseFile('%s',[ref]$null,[ref]$e); "
                            "$e | ForEach-Object { $_.Message }; exit $e.Count" % SETUP.replace("'", "''")],
                           capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_check_reports_every_manifest_tool_and_changes_nothing(self):
        ps = self.powershell()
        with open(MANIFEST, encoding="utf-8") as f:
            tools = [t["cmd"] for t in json.load(f)["tools"]]
        home = tempfile.mkdtemp(prefix="factory-setup-")
        self.addCleanup(shutil.rmtree, home, True)
        env = dict(os.environ, FACTORY_PCS="", FACTORY_ENV="")
        r = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", SETUP, "-Check"],
                           capture_output=True, timeout=300, env=env, stdin=subprocess.DEVNULL)
        out = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        self.assertEqual(r.returncode, 0, out[-2000:])
        for cmd in tools + ["claude"]:
            with self.subTest(tool=cmd):
                self.assertIn("[%s]" % cmd, out)
        self.assertIn("check only", out)
        self.assertRegex(out, r"(?m)^\s*1\. [✓✗]")               # a numbered checklist


if __name__ == "__main__":
    unittest.main()
