# team-kit

One folder. Copy everything inside it to the root of any repository; Claude Code reads `CLAUDE.md` and `.claude/` from there
by itself, and the hooks in `.claude/settings.json` point at `tools/` by `$CLAUDE_PROJECT_DIR`.

```
team-kit/
├── CLAUDE.md                  the rules every session reads (code rules + how work is done)
├── AGENTS.md                  rules for Codex and other agents: read CLAUDE.md, their role, what they never do
├── .claude/
│   ├── settings.json          wires the two guards (prompt guard, command guard) as hooks
│   ├── agents/                12 agents, one file each
│   ├── skills/<name>/SKILL.md 98 skills, one folder each (pipeline-manual = the full pipeline manual)
│   └── rules/                 7 path rules: loaded only when a matching file is touched
├── docs/
│   ├── rules/                 10 files: each CLAUDE.md section's full text («Details:» points here)
│   ├── MASTER-RULES.md        the stack-independent engineering rules
│   ├── CONCURRENCY-POLICY.md  RULES-RATIONALE.md  team-rules.md  dev-cycle.md  DEV-SETUP.reference.md
├── tools/
│   ├── hooks/                 prompt_guard.py, command_guard.py, run.py (+ kit-hooks.json for the factory launcher)
│   ├── guards/                command-rules.json, blocked-words.example.txt, catalogue/ (guard-test catalogue)
│   ├── factory/               the task engine (claim, start, verify, evidence, test-select, spec-check, publish …)
│   ├── bin/                   factory, factory.cmd — the engine's command
│   ├── pipeline/              the lane pipeline: scripts (argue, hunt, verify, gate, merge, task branch and PR) + checks/
│   └── db/                    Add-Migration.ps1 — regenerate the database create files for both engines
├── pipelines/                 Azure Pipelines yml
├── .azuredevops/              pull_request_template.md
└── tests/                     engine/ (163 tests), hooks/ (guard tests)
```

## After copying

1. Copy `tools/guards/blocked-words.example.txt` to `tools/guards/blocked-words.txt` and fill it.
2. Fill the «Project values» table at the top of `CLAUDE.md` (26 rows: stack, layout, environments, branches, tracker,
   lead, answer language, limits, policies). The rules cite these rows by name; nothing else needs editing.
3. Write `factory.json` at the root for the engine (shape: `tests/engine/fixtures/factory.json`).

## State

| Part | State |
|---|---|
| `tools/factory` + `tests/engine` | runs: 163 of 163 tests pass |
| `tools/hooks/prompt_guard.py` | runs: 30 of 30 tests pass |
| `tools/hooks/command_guard.py` | runs: 463 of 463 checks pass (`python -I tests/hooks/command-guard.check.py tools/hooks`) |
| `tools/pipeline/*` | copied whole; expects the source project's layout and the `KIT_*` variables; not yet run here |
| `.claude/agents`, `.claude/skills` | files only; load when the folder is copied into a project |

Open: `tools/pipeline/*` outside the source layout; `tools/pipeline/checks/lane-state.check.py` still names a rules file the kit
no longer has.
