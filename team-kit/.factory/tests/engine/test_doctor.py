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

    def test_the_token_file_is_the_one_the_azure_client_reads_even_without_factory_env(self):
        from factory import envfile
        d = tempfile.mkdtemp()
        p = os.path.join(d, "pilot.env")
        with open(p, "w", encoding="utf-8") as f:
            f.write("AZDO_ORG=o\nAZDO_PROJECT=p\nAZDO_PAT=x\n")
        env = {k: v for k, v in os.environ.items() if k != "FACTORY_ENV"}
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(envfile, "find", lambda: p):
            status, text, _ = doctor.check_env_file()
        self.assertEqual(status, doctor.OK, text)
        self.assertIn(p, text)
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(envfile, "find", lambda: None):
            self.assertEqual(doctor.check_env_file()[0], doctor.FAIL)

    def test_an_unset_work_folder_warns_and_names_the_folder_used_instead(self):
        env = {k: v for k, v in os.environ.items() if k != "FACTORY_PCS"}
        with mock.patch.dict(os.environ, env, clear=True):
            status, text, _ = doctor.check_pcs()
        self.assertEqual(status, doctor.WARN)
        self.assertIn(os.path.join(os.getcwd(), "pcs"), text)

    def test_a_credential_helper_set_for_the_whole_system_counts(self):
        def run(cmd, **k):
            if "--global" in cmd:
                return Out("")
            return Out({"credential.helper": "manager", "core.longpaths": "true"}.get(cmd[-1], ""))
        self.assertEqual(doctor.check_git_config(run=run)[0], doctor.OK)

    def test_the_git_config_fix_names_only_the_settings_that_failed(self):
        values = {"credential.helper": "manager", "core.longpaths": ""}
        run = lambda cmd, **k: Out(values.get(cmd[-1], ""))
        with mock.patch.object(doctor.os, "name", "nt"):
            status, text, fix = doctor.check_git_config(run=run)
        self.assertEqual(status, doctor.WARN)
        self.assertIn("core.longpaths true", fix)
        self.assertNotIn("credential.helper", fix + text)
        values.update({"credential.helper": "", "core.longpaths": "true"})
        with mock.patch.object(doctor.os, "name", "nt"):
            status, text, fix = doctor.check_git_config(run=run)
        self.assertIn("credential.helper manager", fix)
        self.assertNotIn("longpaths", fix + text)

    def test_a_claude_that_exits_non_zero_shows_what_it_printed(self):
        class R:
            returncode, stdout, stderr = 1, "", "Error: Cannot find module 'cli.js'\n  at x"
        env = {k: v for k, v in os.environ.items() if k != launcher.CLAUDE_ENV}
        with mock.patch.dict(os.environ, env, clear=True), self.assertRaises(launcher.LaunchRefused) as e:
            launcher.find_claude(which=lambda n: "C:/npm/claude.CMD", run=lambda *a, **k: R())
        self.assertIn("Cannot find module 'cli.js'", str(e.exception))
        self.assertNotIn("at x", str(e.exception))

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
                mock.patch.object(doctor, "check_azure", lambda call=None: (doctor.FAIL, "stub", "fix")),                 mock.patch.object(doctor, "check_branch_policies", lambda: (doctor.WARN, "stub", "fix")), \
                mock.patch.object(doctor, "check_team", lambda others_failed: (doctor.WARN, "stub", "fix")):
            rows = doctor.run_all(run=boom)
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(r["status"] in (doctor.OK, doctor.WARN, doctor.FAIL) for r in rows))
        json.dumps(rows)
        with mock.patch.object(doctor, "check_hooks", lambda run=None: (doctor.OK, "stub", None)):
            offline = doctor.run_all(run=boom, offline=True)
        self.assertNotIn("azure", [r["check"] for r in offline])
        self.assertNotIn("branch policies", [r["check"] for r in offline])
        self.assertNotIn("team", [r["check"] for r in offline])


class BlockedWords(unittest.TestCase):
    """Until the list holds one word the PC is in setup mode (messages not checked): doctor says so first, and never prints a word."""

    def check(self, content):
        d = tempfile.mkdtemp(prefix="factory-words-")
        path = os.path.join(d, "blocked-words.txt")
        if content is not None:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
        return doctor.check_blocked_words(path)

    def test_a_missing_or_empty_list_fails_with_the_fix(self):
        for content in (None, "", "# only a comment\n\n"):
            with self.subTest(content=content):
                status, _, fix = self.check(content)
                self.assertEqual(status, doctor.FAIL)
                self.assertIn("blocked-words.example.txt", fix)

    def test_a_list_with_words_is_ok_and_no_word_is_printed(self):
        status, found, _ = self.check("# words\nzebrafish\nquokka\n")
        self.assertEqual(status, doctor.OK)
        self.assertIn("2", found)
        self.assertNotIn("zebrafish", found)
        self.assertNotIn("quokka", found)

    def test_run_all_has_the_check(self):
        with mock.patch.object(doctor, "check_blocked_words", lambda *a: (doctor.OK, "x", None)):
            names = [r["check"] for r in doctor.run_all(offline=True)]
        self.assertIn("blocked words", names)


class PcSetup(unittest.TestCase):
    MANIFEST = {"tools": [{"cmd": "git", "winget": "Git.Git", "required": True}, {"cmd": "jq", "winget": "jq", "required": False}],
                "dotnetTools": [{"id": "dotnet-ef", "required": True}], "npmGlobals": [],
                "userSettings": [{"key": "a.b", "value": 5}], "conflictingPlugins": ["csharp-lsp"],
                "skillDescriptionTokenBudget": 1}

    def test_a_required_tool_missing_fails_and_an_optional_one_warns(self):
        listing = lambda *a, **k: Out("dotnet-ef 10.0.0")
        self.assertEqual(doctor.check_manifest_tools(self.MANIFEST, which=lambda c: None, run=listing)[0], doctor.FAIL)
        self.assertEqual(doctor.check_manifest_tools(self.MANIFEST, which=lambda c: c == "git", run=listing)[0], doctor.WARN)
        self.assertEqual(doctor.check_manifest_tools(self.MANIFEST, which=lambda c: c, run=listing)[0], doctor.OK)
        self.assertEqual(doctor.check_manifest_tools(self.MANIFEST, which=lambda c: c, run=lambda *a, **k: Out(""))[0], doctor.FAIL)

    def test_the_settings_shadowed_skills_and_conflicting_plugins(self):
        home = tempfile.mkdtemp(prefix="factory-home-")
        kit = tempfile.mkdtemp(prefix="factory-kit-")
        self.addCleanup(__import__("shutil").rmtree, home, True)
        self.addCleanup(__import__("shutil").rmtree, kit, True)
        self.assertEqual(doctor.check_user_settings(self.MANIFEST, home)[0], doctor.WARN)
        with open(os.path.join(home, "settings.json"), "w") as f:
            json.dump({"a": {"b": 5}, "enabledPlugins": {"csharp-lsp@x": True}}, f)
        self.assertEqual(doctor.check_user_settings(self.MANIFEST, home)[0], doctor.OK)
        self.assertEqual(doctor.check_plugin_conflicts(self.MANIFEST, home, kit)[0], doctor.WARN)
        os.makedirs(os.path.join(kit, ".claude", "skills", "dev-task"))
        with open(os.path.join(kit, ".claude", "skills", "dev-task", "SKILL.md"), "w") as f:
            f.write("---\nname: dev-task\ndescription: a long enough description\n---\nbody\n")
        self.assertEqual(doctor.check_shadowed_skills(home, kit)[0], doctor.OK)
        os.makedirs(os.path.join(home, "skills", "dev-task"))
        status, found, _ = doctor.check_shadowed_skills(home, kit)
        self.assertEqual((status, "dev-task" in found), (doctor.FAIL, True))
        self.assertEqual(doctor.check_skill_descriptions(self.MANIFEST, kit)[0], doctor.WARN)

    def test_the_kits_manifest_loads(self):
        m = doctor._manifest()
        self.assertTrue(all({"cmd", "winget", "required"} <= set(t) for t in m["tools"]))


if __name__ == "__main__":
    unittest.main()


def _policy(kind, ref, match="Exact", repo="r1", blocking=True, **settings):
    names = {"reviewers": "Required reviewers", "workitems": "Work item linking", "comments": "Comment requirements",
             "merge": "Require a merge strategy"}
    settings["scope"] = [{"repositoryId": repo, "refName": ref, "matchKind": match}]
    return {"isEnabled": True, "isBlocking": blocking, "type": {"displayName": names[kind]}, "settings": settings}


def _branch(ref, match="Exact", squash_only=False, squash=True, rebase=False):
    merge = {"allowSquash": squash, "allowNoFastForward": not squash_only, "allowRebase": rebase, "allowRebaseMerge": False}
    return [_policy("reviewers", ref, match), _policy("workitems", ref, match), _policy("comments", ref, match),
            _policy("merge", ref, match, **merge)]


SPRINT = "refs/heads/sprint/"


class BranchPolicies(unittest.TestCase):
    """Read-only: what the lead still has to set on the main branches and the integration branches. No pipeline, no agent:
    nothing is asked of a build, a status or a build service."""

    def complete(self):
        return _branch("refs/heads/main", squash=False) + _branch(SPRINT, "Prefix")

    def test_a_project_with_every_policy_is_ok_and_names_the_branches(self):
        status, found, fix = doctor.branch_policy_verdict(self.complete(), "r1", ["main"])
        self.assertEqual((status, fix), (doctor.OK, None))
        self.assertIn("main", found)
        self.assertIn("sprint/", found)

    def test_no_build_status_or_build_service_is_asked_for(self):
        status, found, _ = doctor.branch_policy_verdict(self.complete(), "r1", ["main"])
        self.assertEqual(status, doctor.OK)
        for word in ("Build", "publication", "completion", "author"):
            self.assertNotIn(word, found)

    def test_an_integration_branch_whose_merge_strategy_refuses_squash_fails(self):
        configs = _branch("refs/heads/main", squash=False) + _branch(SPRINT, "Prefix", squash=False)
        status, found, _ = doctor.branch_policy_verdict(configs, "r1", ["main"])
        self.assertEqual(status, doctor.FAIL)
        self.assertIn("squash", found)

    def test_an_integration_branch_without_a_basic_merge_warns(self):
        # the lead's sync from main is a basic merge: squashed, it leaves main's commits outside sprint/NN and the next
        # sync conflicts
        configs = _branch("refs/heads/main", squash=False) + _branch(SPRINT, "Prefix", squash_only=True)
        status, found, _ = doctor.branch_policy_verdict(configs, "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("Basic merge", found)

    def test_a_main_branch_that_allows_a_squash_warns(self):
        # the kit's rule: into main only a basic merge, so the sprint's commits stay main's ancestors
        configs = _branch("refs/heads/main") + _branch(SPRINT, "Prefix")
        status, found, _ = doctor.branch_policy_verdict(configs, "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("main: the merge strategy is not", found)

    def test_an_integration_branch_that_allows_a_rebase_warns(self):
        configs = _branch("refs/heads/main", squash=False) + _branch(SPRINT, "Prefix", rebase=True)
        status, found, _ = doctor.branch_policy_verdict(configs, "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("rebase", found)

    def test_no_integration_prefix_with_policies_warns(self):
        status, found, _ = doctor.branch_policy_verdict(_branch("refs/heads/main", squash=False), "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("integration", found)

    def test_a_main_branch_with_no_policy_warns_and_names_what_is_missing(self):
        status, found, _ = doctor.branch_policy_verdict(_branch(SPRINT, "Prefix"), "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        for name in ("main", "Required reviewers", "Work item linking", "Comment requirements", "Require a merge strategy"):
            self.assertIn(name, found)

    def test_a_policy_of_another_repository_or_not_blocking_does_not_count(self):
        configs = self.complete()
        configs[0]["settings"]["scope"][0]["repositoryId"] = "other"
        configs[1]["isBlocking"] = False
        status, found, _ = doctor.branch_policy_verdict(configs, "r1", ["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("Required reviewers", found)
        self.assertIn("Work item linking", found)

    def test_a_policy_for_every_repository_counts(self):
        configs = self.complete()
        for c in configs:
            c["settings"]["scope"][0]["repositoryId"] = None
        self.assertEqual(doctor.branch_policy_verdict(configs, "r1", ["main"])[0], doctor.OK)

    def test_no_release_targets_warns(self):
        self.assertEqual(doctor.branch_policy_verdict(self.complete(), "r1", [])[0], doctor.WARN)

    def test_the_check_only_reads(self):
        calls = []

        def call(method, path, **kw):
            calls.append((method, path))
            if path.startswith("git/repositories/"):
                return 200, {"id": "r1"}
            return 200, {"value": self.complete()}
        status, _, _ = doctor.check_branch_policies(call=call, repo="Product", targets=["main"])
        self.assertEqual(status, doctor.OK)
        self.assertEqual({m for m, _ in calls}, {"GET"})
        self.assertIn(("GET", "git/repositories/Product"), calls)

    def test_a_refused_read_warns_with_azures_status(self):
        status, found, _ = doctor.check_branch_policies(call=lambda m, p, **k: (403, {}), repo="Product", targets=["main"])
        self.assertEqual(status, doctor.WARN)
        self.assertIn("403", found)

    def test_the_repository_name_comes_from_the_origin_remote(self):
        for url in ("https://dev.azure.com/Org/Proj/_git/Product", "https://Org@dev.azure.com/Org/Proj/_git/Product/",
                    "git@ssh.dev.azure.com:v3/Org/Proj/Product"):
            with self.subTest(url=url):
                self.assertEqual(doctor.repo_from_remote(url), "Product")
