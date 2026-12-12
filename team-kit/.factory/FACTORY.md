# The factory — an AI development team inside the product's repository

The factory is four things copied once into the root of the product's repository and committed there: `CLAUDE.md`,
`AGENTS.md`, `.claude/` and `.factory/` (with `.azuredevops/` on Azure DevOps). From then on every
Claude session opened in a clone of the product (the lead's and each developer's task) loads the rules (`CLAUDE.md`), the
agents and skills (`.claude/`), the two guards (`.claude/settings.json`) and the `factory` command (`.factory/tools/bin`). There is no
second repository and nothing to install as a plugin. The PC setup and the daily cycle are `.factory/docs/dev-cycle.md`.

```
<product>/
├── CLAUDE.md                  the rules: code rules + how work is done; its «Project values» table is the product's to fill
├── AGENTS.md                  rules for Codex and other agents: read CLAUDE.md, their role, what they never do
├── .claude/                   what Claude Code loads by itself from the project's root
│   ├── settings.json          wires the two guards (prompt guard, command guard) as hooks; the project-lsp plugin
│   ├── agents/                11 agents, one file each
│   ├── skills/<name>/SKILL.md 48 skills, one folder each
│   └── rules/                 7 path rules: loaded only when a matching file is touched
├── .azuredevops/              pull_request_template.md: Azure DevOps fills every new pull request's description from it
└── .factory/                  everything else of the factory, in one folder
    ├── FACTORY.md             this file
    ├── .gitattributes         line endings inside .factory only
    ├── docs/
    │   ├── rule-details/      9 files: each CLAUDE.md section's full text («Details:» points here; not .claude/rules/)
    │   ├── MASTER-RULES.md    the stack-independent engineering rules
    │   └── RULES-RATIONALE.md  team-rules.md  dev-cycle.md
    ├── tools/
    │   ├── hooks/             prompt_guard.py, command_guard.py, run.py (+ kit-hooks.json for a task's session)
    │   ├── guards/            command-rules.json, blocked-words.example.txt, catalogue/ (guard-test catalogue)
    │   ├── factory/           the task engine (claim, start, verify, evidence, test-select, spec-check, publish …)
    │   ├── bin/               factory, factory.cmd — the engine's command
    │   ├── dev-pc/            dev-pc.manifest.json — the tools and settings `factory doctor` checks
    │   ├── claude-marketplace/ project-lsp — the C# and TypeScript language servers
    │   ├── skills-archive/    skills kept out of the session's reach
    │   └── db/                Add-Migration.ps1 — regenerate the database create files for both engines
    ├── pipelines/             Azure Pipelines yml: the protected template, the publisher, the completer, the CI example
    └── tests/                 engine/ (the engine's tests), hooks/ (guard and token-probe checks)
```

## Adding the factory to a product (once)

1. **Copy.** Copy `CLAUDE.md`, `AGENTS.md`, `.claude/`, `.azuredevops/` and `.factory/` into the product's root. Before
   copying, look for a file the product already has at the same path (usually `AGENTS.md`, `CLAUDE.md`,
   `.claude/settings.json`): merge it by hand instead of overwriting it.
2. **Project values.** Fill the «Project values» table at the top of `CLAUDE.md` (26 rows: stack, layout, environments,
   branches, tracker, lead, answer language, limits, policies). The rules cite these rows by name.
3. **The command guard's values.** In `.factory/tools/guards/command-rules.json`:
   - `top_level.allowed`: every entry at the top of the product's repository (a write that would add another is refused);
   - `secret_files.names`: the product's secret files (settings with real values, licences, `.env`);
   - `worker_writes.allowed_inside`: where a sub-agent may write (the worktrees folder).
4. **Path rules.** In `.claude/rules/`, replace each file's example paths (`frontend/…`, `src/Orders/…`) with the product's. Keep each file's `Rules:` line: it names CLAUDE.md sections, never a number, and a kit test checks it.
5. **The engine.** Write `factory.json` at the root (shape: `.factory/tests/engine/fixtures/factory.json`): its `reviewer` block names the
   second-family reviewer's model and effort for `factory argue` and `factory hunt`; `verify` may add `typecheck`, `lint`
   (`{"command", "baseline"}` for the ESLint count ratchet), `client_build` and `vuln` (`[{"command", "fail_when",
   "environments"}]`); the client test command carries its worker bound and may write a JSON report to `{report}`;
   `generated` lists the generated files a merge never resolves by hand; `release.targets` lists the main branches
   `factory release-prs` opens pull requests to, in order. The reader refuses an unknown top-level key (a key starting with
   `_` is a comment) and `__proto__` anywhere.
6. **Pipelines.** In `.factory/pipelines/templates/ci.yml`, replace `<Solution>.slnx` and `<client folder>` with the product's. Create the
   pipelines `factory-publisher` and `factory-completer` in Azure Pipelines from `.factory/pipelines/publisher.yml` and
   `.factory/pipelines/completer.yml`, and protect the agent pool with a «Required template» check naming
   `.factory/pipelines/templates/protected.yml` on `refs/heads/main`.
7. **The tracker's fields.** The project must use an inherited process: a system one cannot take a field, so first make an
   inherited child of it and move the project to it (Organization settings → Process). With a token that also has
   **Process: Read, write, & manage** (`.factory/docs/dev-cycle.md` §1 «Your token»), run `factory setup`: a dry run that only reads and
   lists what it would do. Then `factory setup --apply` creates the kit's `Custom.Factory*` fields, adds them to Task, Bug,
   User Story and Enhancement, and creates Enhancement on the Requirements backlog when the process lacks it. A second run
   keeps everything; a refusal shows Azure's own message.
8. **Each PC.** Copy `.factory/tools/guards/blocked-words.example.txt` to `.factory/tools/guards/blocked-words.txt` (git ignores it) and add the
   project's words; until it lists one word, the prompt guard stops every message. Then `.factory/docs/dev-cycle.md` §1.

Check after the copy, from `.factory`: `python -m unittest discover -s tests/engine`, `python -I tests/hooks/command-guard.check.py
tools/hooks`, `python -I tests/hooks/token-probe.check.py tools/hooks`, and in a new Claude session in the product's folder `/agents` lists
the 11 agents.

## State

| Part | State |
|---|---|
| `.factory/tools/factory` + `.factory/tests/engine` | runs: every test passes (`python -m unittest discover -s .factory/tests/engine`) |
| `.factory/tools/hooks/prompt_guard.py` | runs: every test passes (`python -m unittest .factory/tests/hooks/test_prompt_guard.py`) |
| `.factory/tools/hooks/command_guard.py` | runs: every check passes (`python -I .factory/tests/hooks/command-guard.check.py .factory/tools/hooks`) |
| `.factory/tools/hooks/token_probe.py` | runs: every check passes (`python -I .factory/tests/hooks/token-probe.check.py .factory/tools/hooks`) |

Ran against a real Azure DevOps project (2026-12-12): `factory setup`, its dry run and `--apply`, then a second dry run that kept
everything. Open: `factory release-prs` and the two gate pipelines have not run against a real Azure DevOps organisation.
