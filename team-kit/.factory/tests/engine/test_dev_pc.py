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
        root = self.root = tempfile.mkdtemp(prefix="factory-hook-")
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
                # the one command to copy, from this clone's own path, then what to say to Claude
                self.assertIn('powershell -ExecutionPolicy Bypass -File "%s\\.factory\\tools\\dev-pc\\setup.ps1"'
                              % self.root, err)
                self.assertIn("ابدأ التجهيز", err)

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


class PcSetupSkill(unittest.TestCase):
    """Claude leads a new PC's setup: a skill that answers «start the setup» in both languages, and the rules file names it."""

    def skill(self):
        with open(os.path.join(KIT, ".claude", "skills", "pc-setup", "SKILL.md"), encoding="utf-8") as f:
            return f.read()

    def test_it_answers_the_words_a_developer_uses(self):
        head = self.skill().split("---", 2)[1]
        for phrase in ("start the setup", "set up this PC", "ابدأ التجهيز", "جهّز الجهاز", "factory doctor"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, head)

    def test_it_walks_the_checklist_and_never_reads_a_secret(self):
        body = self.skill().split("---", 2)[2]
        for needed in ("setup.ps1 -Check", "-ExecutionPolicy Bypass", "Notepad", "claude auth status", "factory doctor",
                       "new terminal", "never read", "blocked-words.txt", "factory.env"):
            with self.subTest(needed=needed):
                self.assertIn(needed, body)

    def test_the_rules_route_a_new_pc_to_it(self):
        with open(os.path.join(KIT, "CLAUDE.md"), encoding="utf-8") as f:
            rules = f.read()
        section = rules.split("## Running locally", 1)[1].split("\n## ", 1)[0]
        self.assertIn("pc-setup", section)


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

    def run_functions(self, body):
        """The script's own functions, taken from its syntax tree, then <body>; a stand-in winget answers instead of the real one."""
        ps = self.powershell()
        script = ("$e=$null; $ast=[System.Management.Automation.Language.Parser]::ParseFile('%s',[ref]$null,[ref]$e); "
                  "$ast.FindAll({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] }, $false) | "
                  "ForEach-Object { . ([scriptblock]::Create($_.Extent.Text)) }; "
                  "function Update-SessionPath { }; "
                  "function winget { $global:asked = $args; Write-Output 'stand-in winget progress'; $global:LASTEXITCODE = 7 }; "
                  % SETUP.replace("'", "''")) + body
        return subprocess.run([ps, "-NoProfile", "-NonInteractive", "-Command", script], capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=120)

    def test_winget_never_waits_on_a_hidden_prompt(self):
        # dev1: winget's first-run «accept the source agreements?» went into a captured stream, and winget waited for ever
        r = self.run_functions("(Get-WingetArgs 'Python.Python.3.13' $null) -join ' '")
        self.assertEqual(r.stdout.strip(), "install --exact --id Python.Python.3.13 --accept-source-agreements "
                                           "--accept-package-agreements --disable-interactivity --silent", r.stderr)

    def test_the_install_is_never_captured_and_a_failure_names_its_exit_code(self):
        r = self.run_functions("$got = Install-Winget 'Python.Python.3.13' $null 'python'; "
                               "Write-Output ('captured=' + @($got).Count + ' code=' + $script:wingetCode); "
                               "Write-Output ('asked=' + ($global:asked -join ' ')); Get-WingetFailure 'Python.Python.3.13' 'python'")
        out = r.stdout
        self.assertIn("captured=0 code=7", out, r.stderr)           # nothing of winget's stream lands in a variable
        self.assertIn("stand-in winget progress", out)               # it reaches the developer's screen instead
        self.assertIn("--accept-source-agreements", out)
        self.assertIn("UAC", out)                                    # said before the long step
        self.assertIn("winget exit 7", out)
        self.assertIn("winget install --exact --id Python.Python.3.13 --accept-source-agreements", out)
        text = self.script().decode("utf-8-sig")
        self.assertNotRegex(text, r"=\s*\(?\s*Install-Winget")      # no caller captures it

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


def _user_env(name):
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            return winreg.QueryValueEx(k, name)[0]
    except OSError:
        return None


def _installed_sdks():
    try:
        out = subprocess.run(["dotnet", "--list-sdks"], capture_output=True, text=True, timeout=60).stdout
    except OSError:
        return []
    return [line.split()[0] for line in out.splitlines() if line.strip()]


@unittest.skipUnless(sys.platform == "win32", "setup.ps1 is for Windows PCs")
@unittest.skipIf(_user_env("FACTORY_ENV") or _user_env("FACTORY_PCS"), "this PC sets FACTORY_ENV or FACTORY_PCS for the user")
class SetupInAClone(unittest.TestCase):
    """-Check in a made-up clone at <work folder>\pc1\repo: the script finds what dotnet, doctor and the layout find."""

    def clone(self, pin, build="backend/Shop.sln"):
        top = tempfile.mkdtemp(prefix="factory-pc-")
        self.addCleanup(shutil.rmtree, top, True)
        repo = os.path.join(top, "pcs", "pc1", "repo")
        devpc = os.path.join(repo, ".factory", "tools", "dev-pc")
        os.makedirs(devpc)
        os.makedirs(os.path.join(repo, ".factory", "tools", "factory"))
        shutil.copy(SETUP, devpc)
        with open(os.path.join(devpc, "dev-pc.manifest.json"), "w", encoding="utf-8") as f:
            json.dump({"tools": [{"cmd": "dotnet", "winget": "Microsoft.DotNet.SDK.10", "required": True, "for": "the API"}],
                       "dotnetTools": [], "npmGlobals": [], "userSettings": []}, f)
        with open(os.path.join(repo, "factory.json"), "w", encoding="utf-8") as f:
            json.dump({"verify": {"build": ["dotnet", "build", build]}}, f)
        os.makedirs(os.path.join(repo, "backend"))
        with open(os.path.join(repo, "backend", "global.json"), "w", encoding="utf-8") as f:
            json.dump({"sdk": {"version": pin}}, f)
        return top, os.path.join(devpc, "setup.ps1")

    def check(self, script, **env):
        ps = shutil.which("powershell") or shutil.which("pwsh")
        full = dict(os.environ, FACTORY_PCS="", FACTORY_ENV="")
        full.update(env)
        r = subprocess.run([ps, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-File", script, "-Check"],
                           capture_output=True, timeout=300, env=full, stdin=subprocess.DEVNULL)
        out = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        self.assertEqual(r.returncode, 0, out[-2000:])
        return out

    def line(self, out, name):
        for row in out.splitlines():
            if "[%s]" % name in row:
                return row
        self.fail("no [%s] item in:\n%s" % (name, out[-2000:]))

    @unittest.skipUnless(_installed_sdks(), "no .NET SDK on this PC")
    def test_a_later_patch_satisfies_the_pin_like_dotnet_itself(self):
        sdks = _installed_sdks()
        pins = []
        for have in sdks:                                   # a pin only a later patch satisfies: 10.0.405 here, pin 10.0.404
            major, minor, patch = have.split("-")[0].split(".")
            pin = "%s.%s.%d" % (major, minor, int(patch) - 1)
            if int(patch) % 100 and pin not in sdks:
                pins.append(pin)
        if not pins:
            self.skipTest("no SDK here has an earlier patch missing")
        top, script = self.clone(pins[0])
        npm = os.path.join(top, "npm")
        os.makedirs(npm)
        with open(os.path.join(npm, "claude.cmd"), "w") as f:                               # a broken npm install of claude
            f.write("@echo off\r\necho Error: Cannot find module 'cli.js' 1>&2\r\nexit /b 1\r\n")
        os.makedirs(os.path.join(top, "pcs", ".secrets"))
        with open(os.path.join(top, "pcs", ".secrets", "pilot.env"), "w", encoding="utf-8") as f:
            f.write("AZDO_ORG=o\n")
        out = self.check(script, FACTORY_PCS=os.path.join(top, "pcs"), PATH=npm + os.pathsep + os.environ["PATH"])
        self.assertIn("✓", self.line(out, "dotnet"))
        claude = self.line(out, "claude")
        self.assertIn("✗", claude)
        self.assertIn("npm uninstall -g @anthropic-ai/claude-code", claude)
        self.assertNotIn("not signed in", claude)
        token = self.line(out, "token file")                       # the file doctor finds without FACTORY_ENV
        self.assertIn("✓", token)
        self.assertIn("pilot.env", token)
        pc = self.line(out, "pc name")
        self.assertIn("✓", pc)
        self.assertIn("pc1", pc)

    def test_a_missing_pin_names_the_sdk_and_an_unknown_layout_is_not_guessed(self):
        _, script = self.clone("99.0.100")
        out = self.check(script)
        dotnet = self.line(out, "dotnet")
        self.assertIn("✗", dotnet)
        self.assertIn("99.0.100 (or a later patch)", dotnet)
        self.assertIn("✗", self.line(out, "pc name"))
        token = self.line(out, "token file")
        self.assertIn("✗", token)
        self.assertIn("FACTORY_ENV", token)


if __name__ == "__main__":
    unittest.main()
