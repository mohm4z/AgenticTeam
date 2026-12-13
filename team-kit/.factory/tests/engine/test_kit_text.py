"""The kit's own text: skills load, the two rule levels agree, citations point at real sections, the lean worker's rule
copy has not drifted, the agents keep their required sentences, and a planted secret never reaches a report."""
import glob
import json
import os
import re
import subprocess
import unittest

import _util
from factory import verify

KIT = _util.PROJECT   # paths in the kit's text are written from the product's root
HISTORY = {".claude/skills/PROVENANCE.md"}      # history may name what was removed
# The method removed with tools/pipeline (comparison report §9): no file outside HISTORY names it.
STALE = re.compile(r"tools/pipeline/|pipeline-manual|\bipush\b|ipush-to-main-branches|ipush-pr\.py|lane-job\.md|lane-run\.js|"
                   r"\b(cut_lane|port_locked|lane_state|main_sync|make_lane_flow|run_wait|make_gate|task_branch|task_pr|gate_check)\.(sh|py)\b")


def text(rel):
    with open(os.path.join(KIT, *rel.split("/")), encoding="utf-8", errors="replace") as f:
        return f.read().replace("\r\n", "\n")


def kit_markdown():
    # the kit's own files only: the product's other markdown is not the kit's text
    found = [os.path.join(KIT, "CLAUDE.md"), os.path.join(KIT, "AGENTS.md")]
    for top in (".claude", ".factory", ".azuredevops"):
        found += glob.glob(os.path.join(KIT, top, "**", "*.md"), recursive=True)
    for p in found:
        if os.path.exists(p):
            yield os.path.relpath(p, KIT).replace("\\", "/")


def frontmatter(t):
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m:
        return None
    fm, out, key = m.group(1), {}, None
    for line in fm.split("\n"):
        k = re.match(r"^([A-Za-z_-]+):\s*(.*)$", line)
        if k:
            key = k.group(1)
            out[key] = k.group(2).strip().strip('"')
        elif key and line.startswith((" ", "\t")):
            out[key] = (out[key] + " " + line.strip()).strip()
    return out


class Skills(unittest.TestCase):
    def test_every_skill_loads_with_its_folders_name_and_a_description(self):
        for p in glob.glob(os.path.join(KIT, ".claude", "skills", "*", "SKILL.md")):
            folder = os.path.basename(os.path.dirname(p))
            with self.subTest(skill=folder):
                fm = frontmatter(text(os.path.relpath(p, KIT).replace("\\", "/")))
                self.assertIsNotNone(fm, "no frontmatter")
                self.assertEqual(fm.get("name"), folder)
                desc = fm.get("description", "").lstrip(">|-").strip()
                self.assertGreaterEqual(len(desc), 10)

    def test_no_dollar_digit_the_loader_would_substitute(self):
        for p in glob.glob(os.path.join(KIT, ".claude", "skills", "*", "SKILL.md")) + \
                glob.glob(os.path.join(KIT, ".claude", "agents", "*.md")):
            rel = os.path.relpath(p, KIT).replace("\\", "/")
            with self.subTest(file=rel):
                self.assertIsNone(re.search(r"\$[0-9]|\$ARGUMENTS", text(rel)), "a $ and a digit are replaced at load")


class Rules(unittest.TestCase):
    def test_each_claude_md_section_has_its_details_section(self):
        for sec in re.split(r"\n(?=## )", text("CLAUDE.md")):
            head = re.match(r"## (.+)", sec)
            for f, named in re.findall(r"Details: `(\.factory/rules-details/[\w-]+\.md)`(?: «([^»]+)»)?", sec):
                with self.subTest(section=head.group(1), file=f):
                    heads = [h.strip() for h in re.findall(r"^## (.+)$", text(f), re.M)]
                    self.assertIn(named or head.group(1).strip(), heads)

    def test_every_cited_rules_section_exists(self):
        for rel in kit_markdown():
            for f, sec in re.findall(r"`?(\.factory/rules-details/[\w-]+\.md)`? «([^»]+)»", text(rel)):
                with self.subTest(file=rel, cites=f + " " + sec):
                    self.assertTrue(os.path.exists(os.path.join(KIT, f)), "no such file")
                    heads = [h.strip() for h in re.findall(r"^##+ (.+)$", text(f), re.M)]
                    self.assertTrue(any(h.startswith(sec.strip()) for h in heads), "no such section")

    def test_no_rule_is_cited_by_a_number(self):
        # CLAUDE.md: a rule is cited by its section name. The old ids (DES-8, DAT-4…) name no section anywhere.
        rule_id = re.compile(r"(?<![\w-])(?:DES|DAT|CON|RUN|SCR|SEC|OPS)-\d+\b")
        files = list(kit_markdown())
        for top in (".claude", ".factory/tools"):
            for ext in ("json", "py"):
                files += [os.path.relpath(p, KIT).replace("\\", "/")
                          for p in glob.glob(os.path.join(KIT, *top.split("/"), "**", "*." + ext), recursive=True)]
        for rel in files:
            if rel in HISTORY:
                continue
            with self.subTest(file=rel):
                self.assertEqual(rule_id.findall(text(rel)), [])

    def test_each_rule_citation_names_claude_md_sections(self):
        heads = {h.strip() for h in re.findall(r"^## (.+)$", text("CLAUDE.md"), re.M)}
        cited = []   # (where, the cell or line as written)
        for p in glob.glob(os.path.join(KIT, ".claude", "rules", "*.md")):
            rel = os.path.relpath(p, KIT).replace("\\", "/")
            lines = re.findall(r"Rules: (.+)$", text(rel), re.M)
            self.assertEqual(len(lines), 1, rel + ": one Rules line")
            cited.append((rel, lines[0].rstrip(".")))
        cat = ".factory/tools/guards/catalogue/CATALOGUE.md"
        rows = re.findall(r"^\| (\w+) \| ([^|]+) \|", text(cat), re.M)
        for guard, cell in rows[1:]:
            cited.append((cat + " " + guard, cell.strip()))
        man = json.loads(text(".factory/tools/guards/catalogue/manifest.json"))
        for g in man["guards"]:
            cited.append(("manifest.json " + g["name"], g["rules"]))
        self.assertTrue(len(rows) > 2 and man["guards"])
        for where, cell in cited:
            with self.subTest(where=where):
                names = re.findall(r"«([^»]+)»", cell)
                rest = re.sub(r"«[^»]+»", "", cell).replace(",", "").strip()
                self.assertTrue(names or rest == "every section", cell)
                self.assertIn(rest, ("", "every section"), "not a section name: " + rest)
                for n in names:
                    self.assertIn(n, heads)
        table = {g: c.strip() for g, c in rows[1:]}
        self.assertEqual(table, {g["name"]: g["rules"] for g in man["guards"] if g["name"] in table},
                         "the catalogue and its manifest cite the same sections")
        self.assertLessEqual(set(table), {g["name"] for g in man["guards"]})

    def test_the_full_rule_text_lives_in_rules_details_and_nothing_names_an_old_folder(self):
        # .claude/rules/ is Claude Code's path rules; the full text behind CLAUDE.md is .factory/rules-details/
        self.assertTrue(os.path.isdir(os.path.join(KIT, ".factory", "rules-details")))
        for gone in ("rules", "rule-details"):
            self.assertFalse(os.path.exists(os.path.join(KIT, ".factory", "docs", gone)), gone)
        old = re.compile("docs/" + r"(rules|rule-details)(?![\w-])")
        files = list(kit_markdown())
        for top in (".claude", ".factory"):
            for ext in ("json", "py", "ps1", "sh", "cmd", "yml"):
                files += [os.path.relpath(p, KIT).replace("\\", "/")
                          for p in glob.glob(os.path.join(KIT, top, "**", "*." + ext), recursive=True)]
        for rel in files:
            with self.subTest(file=rel):
                self.assertIsNone(old.search(text(rel).replace("\\", "/")))

    def test_no_kit_file_names_the_removed_rule_files_or_cites_a_section_number(self):
        # The old master-rules draft and another project's rules file were folded into rules-details and removed: a rule is
        # cited by its CLAUDE.md section name, never by a § number. A guide's or a template's own numbered sections
        # (dev-cycle.md §1, the HLD template's §10) are not rules; the rules and the code cite only dev-cycle.md that way.
        removed = ("MASTER" + "-RULES", "RULES" + "-RATIONALE")
        for name in removed:
            self.assertFalse(os.path.exists(os.path.join(KIT, ".factory", "docs", name + ".md")), name)
        rules_text = re.compile(r"^(CLAUDE\.md|AGENTS\.md|\.factory/rules-details/.+|\.claude/rules/.+|\.claude/agents/.+|"
                                r"\.factory/tools/.+\.py)$")
        files = [rel for rel in ("CLAUDE.md", "AGENTS.md") if os.path.exists(os.path.join(KIT, rel))]
        for top in (".claude", ".factory", ".azuredevops"):
            for here, dirs, names in os.walk(os.path.join(KIT, top)):
                dirs[:] = [d for d in dirs if d not in ("__pycache__", "worktrees")]
                files += [os.path.relpath(os.path.join(here, n), KIT).replace("\\", "/") for n in names]
        self.assertIn(".factory/tools/factory/boundary.py", files)
        for rel in files:
            body = text(rel)
            with self.subTest(file=rel):
                for name in removed:
                    self.assertNotIn(name, body)
                if rules_text.match(rel):
                    for line in body.split("\n"):
                        if "§" in line:
                            self.assertIn("dev-cycle.md", line, "a rule is cited by its section name, never by a § number")

    def test_no_text_names_the_removed_method(self):
        for rel in kit_markdown():
            if rel in HISTORY:
                continue
            with self.subTest(file=rel):
                self.assertIsNone(STALE.search(text(rel)))

    def test_the_lean_workers_rule_copy_restates_claude_md(self):
        claude = text("CLAUDE.md")
        for p in glob.glob(os.path.join(KIT, ".claude", "agents", "*.md")):
            rel = os.path.relpath(p, KIT).replace("\\", "/")
            fm = frontmatter(text(rel)) or {}
            if fm.get("omitClaudeMd") != "true":
                continue
            body = text(rel).split("---\n", 2)[2]
            with self.subTest(agent=rel):
                # each rule the copy restates must still stand in CLAUDE.md, in its words
                for phrase, rule in (("force-push", "Never a force-push"), ("git add -A", "`add -A`"),
                                     ("hard reset", "hard reset"), ("by the port or command line", "by address or command line"),
                                     ("creates, edits or deletes no source file", "never creates, edits or deletes a source file")):
                    if phrase in body:
                        self.assertTrue(rule.lower() in claude.lower() or rule in text(".factory/rules-details/environments-and-delivery.md")
                                        or rule in text(".factory/rules-details/pipeline-and-workers.md"), "%s: %s is gone" % (phrase, rule))


class SetupSteps(unittest.TestCase):
    """FACTORY.md «Adding the factory to a product»: the branches and their policies come first. Nothing needs a build agent
    or an Azure pipeline: the lead's PC runs CHECK again at the merge, and the risk that leaves is written down."""

    def steps(self):
        part = text(".factory/FACTORY.md").split("## Adding the factory to a product", 1)[1].split("\n## ", 1)[0]
        return re.findall(r"^(\d+)\. \*\*([^*]+)\*\*(.*?)(?=^\d+\. \*\*|\Z)", part, re.M | re.S)

    def test_the_steps_are_numbered_in_order_and_branches_come_first(self):
        steps = self.steps()
        self.assertEqual([int(n) for n, _, _ in steps], list(range(1, len(steps) + 1)))
        self.assertEqual(steps[0][1], "Branches and policies.")

    def test_the_branch_step_names_every_policy_the_merge_reads(self):
        body = self.steps()[0][2]
        for needed in ("Squash merge", "Automatically included reviewers", "Check for linked work items",
                       "Check for comment resolution", "Limit merge types", "release.targets", "Integration branch",
                       "Main branches", "Branch security", "factory doctor"):
            with self.subTest(needed=needed):
                self.assertIn(needed, body)

    def test_the_integration_branches_take_a_squash_for_tasks_and_a_basic_merge_for_the_sync(self):
        body = self.steps()[0][2]
        prefix = body.split("**The integration prefix**", 1)[1].split("\n   - **", 1)[0]
        for needed in ("Squash merge", "Basic merge (no fast-forward)", "factory merge"):
            with self.subTest(needed=needed):
                self.assertIn(needed, prefix)
        self.assertNotIn("Squash merge» only", prefix)
        sprint = text(".factory/FACTORY.md").split("## Each sprint (the lead)", 1)[1].split("\n## ", 1)[0]
        for needed in ("Basic merge (no fast-forward)", "factory sync"):
            with self.subTest(needed=needed):
                self.assertIn(needed, sprint)
        self.assertNotIn("the push stays yours", text(".claude/skills/lead-merge/SKILL.md"))

    def test_nothing_needs_a_build_agent_or_a_pipeline(self):
        self.assertFalse(os.path.exists(os.path.join(KIT, ".factory", "pipelines")))
        self.assertNotIn("Pipelines.", [name for _, name, _ in self.steps()])
        gone = re.compile(r"factory-publisher|factory-completer|factory-ci\b|gate-publish|gate-complete|protected\.yml|"
                          r"Required template|factory/publication|factory/completion|\.factory/pipelines")
        files = list(kit_markdown())
        for top in (".claude", ".factory/tools"):
            for ext in ("json", "py"):
                files += [os.path.relpath(p, KIT).replace("\\", "/")
                          for p in glob.glob(os.path.join(KIT, *top.split("/"), "**", "*." + ext), recursive=True)]
        for rel in files:
            if rel in HISTORY:
                continue
            with self.subTest(file=rel):
                self.assertIsNone(gone.search(text(rel)))

    def test_the_risk_of_no_protected_run_is_the_leads_and_written_down(self):
        risk = text(".factory/FACTORY.md").split("## Accepted risk: no protected run", 1)
        self.assertEqual(len(risk), 2, "FACTORY.md names the accepted risk")
        for needed in ("the lead", "factory merge", "CHECK"):
            self.assertIn(needed, risk[1].split("\n## ", 1)[0])


class SplitRules(unittest.TestCase):
    """lead-split cuts by feature: a task is a vertical slice a user can see and its developer can try alone; a layer cut is
    the exception, and its tasks say what the whole feature is and what the other half does."""

    def cut(self):
        return text(".claude/skills/lead-split/SKILL.md").split("## Where to cut", 1)[1].split("\n## ", 1)[0]

    def test_a_small_story_is_one_task_and_comes_first(self):
        first = self.cut().strip().split("\n- ", 1)[0]
        self.assertIn("small", first)
        self.assertIn("one task", first)

    def test_the_default_cut_is_a_vertical_slice(self):
        cut = self.cut()
        for needed in ("vertical slice", "from the table to the screen", "try alone"):
            with self.subTest(needed=needed):
                self.assertIn(needed, cut)

    def test_a_layer_cut_is_the_exception_and_names_the_whole_feature(self):
        cut = self.cut()
        self.assertIn("only when", cut)
        self.assertIn("what the whole feature is", cut)
        self.assertIn("what the other half does", cut)
        self.assertNotIn("Cut at the seams the code already has", cut)

    def test_no_text_cuts_at_the_codes_seams_by_default(self):
        self.assertNotIn("cuts tasks at the code's seams", text(".factory/docs/dev-cycle.md"))
        self.assertIn("vertical slice", text(".factory/docs/dev-cycle.md").split("## 2.", 1)[1].split("\n## ", 1)[0])


class AgentSentences(unittest.TestCase):
    REQUIRED = {
        "coder.md": ["git add", "factory test-select", "Checkpoint"],
        "qa-verifier.md": ["PROMPT_VERIFY", "blocking"],
        "critic.md": ["read-only", "PROMPT_ARGUE"],
        "pr-reviewer.md": ["refut", "fp-check"],
        "command-runner.md": ["foreground", "never opens, prints or edits"],
    }

    def test_each_agent_keeps_the_sentences_its_checks_rely_on(self):
        for name, phrases in self.REQUIRED.items():
            body = text(".claude/agents/" + name)
            for phrase in phrases:
                with self.subTest(agent=name, phrase=phrase):
                    self.assertIn(phrase, body)


class Sentinel(unittest.TestCase):
    def test_a_planted_secret_never_reaches_the_log_the_evidence_or_the_report(self):
        d = _util.tempdir(self, "factory-sentinel-")
        git = lambda *a: subprocess.run(["git"] + list(a), cwd=d, check=True, capture_output=True)
        git("init", "-q"); git("config", "user.email", "t@t"); git("config", "user.name", "t")
        with open(os.path.join(_util.FIXTURES, "factory.json"), encoding="utf-8") as f, \
                open(os.path.join(d, "factory.json"), "w", encoding="utf-8") as g:
            g.write(f.read())
        with open(os.path.join(d, ".gitignore"), "w") as f:
            f.write(".verify/\n")
        git("add", "-A"); git("commit", "-qm", "base")
        base = subprocess.run(["git", "rev-parse", "HEAD"], cwd=d, capture_output=True, text=True).stdout.strip()
        os.makedirs(os.path.join(d, "src", "Orders.Api"))
        with open(os.path.join(d, "src", "Orders.Api", "A.cs"), "w") as f:
            f.write("class A {}\n")
        sentinel = "sentinel-7f3a9c1e5b2d"
        gh = "ghp_" + "A1b2C3d4E5f6G7h8I9j0K1l2M3n4"
        os.environ["FACTORY_TEST_TOKEN"] = sentinel
        self.addCleanup(os.environ.pop, "FACTORY_TEST_TOKEN", None)
        ev = verify.run(d, base, runner=lambda argv, cwd: (0, "token=%s %s\nPassed!  - Failed: 0, Passed: 1, Skipped: 0, Total: 1"
                                                          % (sentinel, gh)))
        self.assertTrue(ev["ok"])
        for name in os.listdir(os.path.join(d, ".verify")):
            p = os.path.join(d, ".verify", name)
            if os.path.isfile(p):
                with open(p, encoding="utf-8", errors="replace") as f:
                    body = f.read()
                self.assertNotIn(sentinel, body, name)
                self.assertNotIn(gh, body, name)
        self.assertNotIn(sentinel, verify.tests_section(ev))
        self.assertNotIn(sentinel, json.dumps(ev))


if __name__ == "__main__":
    unittest.main()
