# team-kit

The factory is its own repository, cloned once per PC beside the product's clone; nothing of it is copied into the product.
Three things connect them: the `factory` command (`tools/bin` on `PATH`), the kit loaded into Claude Code as one plugin
(`.claude-plugin/plugin.json`: its skills and agents), and a few files the product carries (below). The install, step by step,
is `docs/dev-cycle.md` §1.

```
team-kit/
├── .claude-plugin/           plugin.json (the kit as one plugin) and marketplace.json (to install it)
├── CLAUDE.md                  the rules template a product copies once (code rules + how work is done)
├── AGENTS.md                  rules for Codex and other agents: read CLAUDE.md, their role, what they never do
├── .claude/
│   ├── settings.json          wires the two guards (prompt guard, command guard) as hooks
│   ├── agents/                11 agents, one file each
│   ├── skills/<name>/SKILL.md 48 skills, one folder each
│   └── rules/                 7 path rules: loaded only when a matching file is touched
├── docs/
│   ├── rules/                 10 files: each CLAUDE.md section's full text («Details:» points here)
│   ├── MASTER-RULES.md        the stack-independent engineering rules
│   ├── RULES-RATIONALE.md  team-rules.md  dev-cycle.md
├── tools/
│   ├── hooks/                 prompt_guard.py, command_guard.py, run.py (+ kit-hooks.json for the factory launcher)
│   ├── guards/                command-rules.json, blocked-words.example.txt, catalogue/ (guard-test catalogue)
│   ├── factory/               the task engine (claim, start, verify, evidence, test-select, spec-check, publish …)
│   ├── bin/                   factory, factory.cmd — the engine's command
│   ├── dev-pc/                dev-pc.manifest.json — the tools and settings `factory doctor` checks
│   ├── claude-marketplace/    project-lsp — the C# and TypeScript language servers
│   ├── skills-archive/        skills kept out of the session's reach
│   └── db/                    Add-Migration.ps1 — regenerate the database create files for both engines
├── pipelines/                 Azure Pipelines yml
├── .azuredevops/              pull_request_template.md
└── tests/                     engine/ (252 tests), hooks/ (guard and token-probe checks)
```

## What the product carries

Once, when a product joins the factory, its repository gets these files from the kit; the kit itself stays outside it.

1. `CLAUDE.md`, `AGENTS.md` and `docs/rules/`: fill the «Project values» table at the top of `CLAUDE.md` (26 rows: stack,
   layout, environments, branches, tracker, lead, answer language, limits, policies). The rules cite these rows by name.
2. `.claude/rules/` (path rules; replace each file's example paths with the product's) and `.azuredevops/pull_request_template.md`.
3. The blocked words: copy `tools/guards/blocked-words.example.txt` to a file outside every repository, fill it, and point
   the user variable `KIT_BLOCKED_WORDS` at it.
4. `factory.json` at the root for the engine (shape: `tests/engine/fixtures/factory.json`); its `reviewer` block names the second-family reviewer's model and effort for `factory argue` and `factory hunt`; `verify` may add `typecheck`, `lint` (`{"command", "baseline"}` for the ESLint count ratchet), `client_build` and `vuln` (`[{"command", "fail_when", "environments"}]`); the client test command carries its worker bound and may write a JSON report to `{report}`; `generated` lists the generated files a merge never resolves by hand; `release.targets` lists the main branches `factory release-prs` opens pull requests to, in order. The reader refuses an unknown top-level key (a key starting with `_` is a comment) and `__proto__` anywhere.

## State

| Part | State |
|---|---|
| `tools/factory` + `tests/engine` | runs: 252 of 252 tests pass |
| `tools/hooks/prompt_guard.py` | runs: 30 of 30 tests pass |
| `tools/hooks/command_guard.py` | runs: 464 of 464 checks pass (`python -I tests/hooks/command-guard.check.py tools/hooks`) |
| `tools/hooks/token_probe.py` | runs: 80 of 80 checks pass (`python -I tests/hooks/token-probe.check.py tools/hooks`) |
| `.claude/agents`, `.claude/skills` | load as the plugin `factory` (`claude plugin validate .` passes; `--plugin-dir` lists 48 skills, 11 agents) |

Open: `factory setup` and `factory release-prs` have not run against a real Azure DevOps organisation. The two guards
(`prompt_guard.py`, `command_guard.py`) still guard only a session opened in the kit's own folder: wiring them into the lead's
sessions in a product's clone is not built (a task's session is guarded by `tools/factory/policy.py` through the launcher).
