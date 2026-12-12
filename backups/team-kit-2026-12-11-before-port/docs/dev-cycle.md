# The development cycle — install and how-to

From a request someone wrote by hand to merged pull requests: the team lead turns it into a spec and tasks on Azure Boards, each
developer codes one task in a Claude session bound to it, and the lead merges through the factory's gates. The analysts' steps,
deployments and releases are not part of this cycle yet.

| Who | Does | Skill (plugin `factory-cycle`) | Commands |
|---|---|---|---|
| Team lead | files the request, clarifies it, writes the spec | `lead-intake` | `factory request`, `factory spec-check` |
| Team lead | splits it into tasks with paths and dependencies | `lead-split` | `factory publish` |
| Developer | takes one task to an open pull request | `dev-task` | `factory start`, `factory open`, `factory verify`, `factory finish` |
| Team lead | reviews and merges | `lead-merge` | `factory merge` |

## 1. Set up a PC (once, lead and developers alike)

**Tools.** The versions the trial ran on are in brackets.

| Tool | Why | Check |
|---|---|---|
| Git for Windows, with Git Credential Manager (git 2.56) | clones, worktrees, pushes; signs you in to Azure Repos | `git --version` |
| Python 3 (3.15.0) | the factory CLI and its hooks: standard library only | `python --version` |
| .NET SDK 10.0.401 (pinned by `orders/global.json`) | the API's build and tests | `dotnet --version` |
| Node.js 24 (24.22) | the storefront's install, type check and tests | `node --version` |
| Claude Code CLI | the coding sessions | `claude --version` |

Install Claude Code with the native installer (PowerShell):

```powershell
irm https://claude.ai/install.ps1 | iex
```

Then run `claude` once and sign in in the browser. If an npm install of Claude Code says `claude native binary not installed`,
the optional package was skipped: reinstall with `npm install -g @anthropic-ai/claude-code@latest` (with no `--omit=optional`),
or use the native installer above.

**Folders.** One work folder per PC, for example `D:\factory-work`:

```
D:\factory-work\
  factory\            the kit (a clone of the factory repository)
  <pc>\orders\        your clone of the product repository; <pc> is your PC's name in the factory (dev1, lead …)
  <pc>\wt\<id>\       one worktree per task, made by factory start
  <pc>\.factory\      claims, bindings and session settings, written by the factory only
  lead\requests\      the lead's requests, specs and splits (outside any repository)
```

```powershell
git clone https://dev.azure.com/ZaAllWork/TestTeamWork/_git/factory D:\factory-work\factory
git clone https://dev.azure.com/ZaAllWork/TestTeamWork/_git/orders D:\factory-work\dev1\orders
```

The first clone opens the browser once to sign you in (Git Credential Manager); later fetches and pushes use that sign-in.

**Your token.** Create a personal access token in Azure DevOps (User settings → Personal access tokens) for the organisation, with
three scopes: **Work Items** Read & write, **Code** Read & write, **Build** Read & execute. Save it in a file outside every
repository, for example `%USERPROFILE%\.factory\factory.env`, written in Notepad (never typed on a command line):

```
AZDO_ORG=ZaAllWork
AZDO_PROJECT=TestTeamWork
AZDO_PAT=<your token>
```

The factory reads only this file, pins every call to that one project, and never prints the token.

**Environment.** Set three user variables once, then open a new terminal:

```powershell
[Environment]::SetEnvironmentVariable('FACTORY_ENV', "$env:USERPROFILE\.factory\factory.env", 'User')
```

```powershell
[Environment]::SetEnvironmentVariable('FACTORY_PCS', 'D:\factory-work', 'User')
```

```powershell
[Environment]::SetEnvironmentVariable('Path', [Environment]::GetEnvironmentVariable('Path', 'User') + ';D:\factory-work\factory\plugins\factory-core\bin', 'User')
```

Check: `factory --help` lists the commands.

**The lead's skills.** The lead talks to an ordinary Claude session, so the lead installs the cycle's skills once:

```powershell
cd D:\factory-work
claude plugin marketplace add ./factory
claude plugin install factory-cycle@factory
```

After a `git pull` of the kit: `claude plugin marketplace update factory`, then `claude plugin update factory-cycle@factory`.
Developers install nothing: `factory open` loads every plugin of the kit into the task's session.

## 2. The lead: from a request to tasks

1. Save the request as it came (an e-mail, a message) in `lead\requests\<date>-<short-name>.txt`. Do not edit it.
2. Open Claude in your clone, so it can read the code: `cd D:\factory-work\lead\orders`, `claude`.
3. Say **"new request"** and give the file. The `lead-intake` skill files it at once (`factory request <file>`: a User Story tagged
   `request`, the text as received), reads the repository's rules and code, and asks you every unclear point as a question with
   options. Answer them; it writes `SPEC.md` beside the request (story, acceptance `AC-n`, scenarios, paths, non-goals, reuse,
   tests, risks), runs `factory spec-check`, and files the spec on the story (`factory request <file> --spec <SPEC.md>`).
4. Say **"split it"**. The `lead-split` skill cuts tasks at the code's seams (data, server, screen), one pull request of 1–3 days
   each, every `AC-n` covered, paths that do not overlap, and what each task waits for (`none`, `data`, `code`, `contract`,
   `order`). It shows you the table, writes `split.json`, runs `factory publish <split.json> --dry-run`, then `factory publish`:
   the tasks appear in the sprint as Ready, assigned, with their paths. Running `publish` again changes nothing.

Before you publish, check two things the trial found: a screen task's paths must include the styles folder, and a server task's
paths the files its guards regenerate (the contract, the client's generated constants). If one of your guard tests calls a class
a task must change, change the guard first in a task of your own.

## 3. The developer: one task

```powershell
git -C D:\factory-work\dev1\orders fetch origin
factory start 3280 --pc dev1 --repo D:\factory-work\dev1\orders
```

`start` claims the task and prepares its worktree (`dev1\wt\3280`, branch `feature/3280-…` from `origin/main`). It is refused while
a task this one waits for has not landed, and says which; wait for the lead's word.

```powershell
factory open 3280 --pc dev1
```

`open` runs Claude in the worktree, bound to the task. Say **"work on 3280"**: the `dev-task` skill reads the task and the spec,
writes the failing tests first, codes inside the task's paths, runs `factory verify --base <sha>`, writes `.verify/report.md`
(keep it near 2,500 characters: it becomes the PR's description, and Azure takes 4,000) and commits by name. The guard refuses a
write outside the task's paths and any person's command.

Leave the session, then, in your terminal:

```powershell
factory finish 3280 --pc dev1
```

`finish` verifies again, pushes exactly the verified commit, opens the PR linked to the task and queues the publisher check. Send
the lead the PR number it prints. For review comments: `factory open` again, fix, commit, leave, `factory finish` again (the same PR
is refreshed).

## 4. The lead: review and merge

Say **"review PR 262"**. The `lead-merge` skill reads the PR and its task's acceptance, reviews the diff line by line, and writes
each problem as a PR comment for the developer. When it is good and the PR's checks are green (its build and
`factory/publication`):

```powershell
factory merge 262
```

`merge` records your approval and runs the completer, which re-checks everything and squash-merges; every task the PR links is
marked landed (`Custom.FactoryLanded`), so the tasks waiting for it can start. Tell those developers.

## 5. When something is refused

| Message | What to do |
|---|---|
| `item X waits for KEY (item N) to land first` | wait until the lead merges N |
| `no env file: set FACTORY_ENV` · `no token in the env file` | §1 «Your token» and «Environment», in a new terminal |
| `the claude command is not on PATH` | install Claude Code (§1) and sign in |
| `verify failed` with a test's name | open the session again, fix, commit, finish again; the log is `.verify/verify.log` in the worktree |
| `the description is N characters, over Azure's 4000` | shorten `.verify/report.md`, then finish again |
| `NETSDK1004 … project.assets.json not found` (in a new worktree) | run `dotnet restore` once in the worktree before `dotnet ef` |
| the migration guard: «differs from the file the generator wrote» | the manifest's hashes: the file's UTF-8 text without its BOM, LF line ends; compare with an existing entry |
| a write refused outside the task's paths | the file belongs to another task or to the lead: ask the lead, do not work around it |

## 6. What this cycle does not do yet

- The analysts' and architects' steps, Codex reviews, deployments to Test and later environments, and releases.
- A task is not closed when it lands: it stays Active with its landed mark until it is verified on an environment.
- The bound session's guard was proven by the kit's tests and by the trial's played sessions, not yet in a live Claude CLI session
  on a developer PC.
