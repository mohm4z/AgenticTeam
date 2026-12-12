# the project — a developer's PC

What a new PC needs, besides a clone of this repository, to build the project, run its suites and run the lane pipeline (TSK-25,
2026-10-09). The rules of the pipeline are `CLAUDE.md` «The pipeline» and «Parallel lanes, one gate»; its scripts are
`tools/pipeline/` (`README.md` there lists them). **Every skill the work uses is in `.claude/skills/`** — 22 on 2026-11-13,
the project's own five among them: `pipeline-manual` (the pipeline's operating manual), `ipush` (push the current branch),
`ipush-to-main-branches` (delivery: the four pull requests), `schema-change` (a table, column or index, step by step) and
`react-rtl-screen` (Arabic right-to-left React screens); the other seventeen, where each came from and under which licence,
are B6 and `.claude/skills/SKILLS-PROVENANCE.md`; eight more travel with the clone but out of reach in `tools/skills-archive/`. How to run the system itself is `CLAUDE.md` «Running locally»; how to
deploy it is `docs/DEPLOYMENT.md`. What a clone brings by itself and what one script installs is «What travels with the clone»,
below; the list it reads is `tools/dev-pc/dev-pc.manifest.json`.

## From a brand-new PC to a running the project — step by step

the lead, 2026-11-13: a Windows PC with nothing installed, to the project running — the database, the mock server, the API and the
client — and then the lane pipeline. Do the steps in order; each ends with its check, and the next step starts only when it passes.
Part A runs the system; part B adds the pipeline. The versions measured on the development PC are «The tools», below.

**Part A — run the project**

**A1 · Windows.** Windows 10 or 11, 64-bit, with an administrator account for the installers and the internet for the installs
(nothing the project runs needs it afterwards — `CLAUDE.md` «Nothing needs the internet»). Docker Desktop needs WSL 2: in PowerShell
opened as administrator, `wsl --install`, then restart. Check: `wsl --status` names version 2.

**A2 · Install the tools, in this order** (the installer's defaults unless the line says otherwise):
1. **Git for Windows** — gitforwindows.org. Keep Git Bash, Git Credential Manager and «Checkout Windows-style, commit Unix-style»
   (`core.autocrlf=true`, which `.gitattributes` assumes). Check: `git --version`.
2. **.NET SDK 10.0, x64** — dotnet.microsoft.com/download/dotnet/10.0, the **SDK** (the runtime alone cannot build). Check:
   `dotnet --version` prints `10.0.…`. Then `dotnet tool install -g dotnet-ef --version 10.*` (used only for a schema change).
3. **Node.js 24 LTS, x64** — nodejs.org, the Windows installer; npm comes with it. The client needs 22.12 or later. Check:
   `node --version`, `npm --version`.
4. **Python 3.14** — python.org, with «Add python.exe to PATH» ticked. Check: `python --version`. The kit's scripts and the
   delivery helper need it; the system does not.
5. **Docker Desktop** — docker.com, with the WSL 2 engine. On every developer's PC: each developer's Oracle runs in it (the lead,
   2026-12-04: «On each developer's PC»). The one exception is the lead's own PC (192.168.8.12), which never runs Docker Desktop;
   his database stays on the hosting PC. Check: `docker --version`,
   and Docker Desktop shows «Engine running».
6. Optional, the developer's choice: an editor (Visual Studio, VS Code or Rider) and a database client (SQL Developer
   for Oracle).
7. **Or let the repository install them.** Once Git is in and the clone is there (A4), `tools\dev-pc\Setup-DevPc.ps1 -Install`
   installs items 1 to 5 and the rest of the list from winget, and the two language servers; without `-Install` it only prints
   what is missing. It installs no key and no sign-in. «What travels with the clone», below, is what it does and what it cannot do.

Close every terminal and open a new one, so the new `PATH` is read.

**A3 · Azure DevOps — access and the personal access token.** The repository and the register (Azure Boards) are in the
organisation `ZaAllWork`, project `the project`.
1. **the lead** adds the developer's account to the project as a member of «the project Team», at the **Basic** access level
   (Stakeholder cannot read the code).
2. **The developer** makes his own token: dev.azure.com/ZaAllWork → User settings (top right) → Personal access tokens →
   New Token. Organization `ZaAllWork`; an expiry date of his choice (Azure allows up to one year); Scopes → «Custom defined»,
   «Show all scopes», and tick exactly:

   | Scope | Level | Why |
   |---|---|---|
   | Code | Read & write | clone, fetch, push, the pull requests (`/ipush`, `/ipush-to-main-branches`, `task_branch.sh`, `task_pr.sh`) |
   | Work Items | Read & write | the register: `Boards add`, `activate`, `note`, `close`, the lanes board, «لوحات القصص» |
   | Project and Team | Read | the team the lanes board shows |

   Azure shows the token once. It goes only into Git's credential manager (A4) — never into a file, a message, a chat or a
   command line. When it expires, he makes a new one and replaces it in Windows' Credential Manager (A4's last line).
3. Only the lead, once per Azure project: the setup's two extra scopes («The Azure DevOps setup», below). A new developer never
   needs them.

**A4 · Clone.** The layout this PC uses, inside any folder: the clone at `the project/the project`, the lanes beside it at `the project/lanes`,
every work file at `the project/work` (the sprint folders, `sprint-NN`, under it) and the API's builds at `the project/run`, the hand-off notes at `the project/handoff`, the documents at `the project/Docs` («Outside the repository», below). In Git Bash, from the
folder chosen:
```bash
git config --global user.name "<his full name, as Azure DevOps shows it>"
git config --global user.email "<his work e-mail, the one his Azure DevOps account uses>"
git config --global credential.https://dev.azure.com.provider generic
mkdir -p the project/lanes the project/handoff the project/work the project/run && cd the project
git clone https://dev.azure.com/ZaAllWork/the project/_git/the project
```
The first two lines are the name and e-mail every commit carries — without them Git refuses to commit. The third makes Git Credential Manager ask for a username and a password instead of opening a Microsoft sign-in (which would
store a token of its own, holding Code only, so the register would refuse it). At the prompt: the username is his Azure sign-in
name, the password is the token of A3. Check, from the clone: `python tools/hooks/token_probe.py` prints `ok: …` and exits 0
(`refused: …`, exit 3, is a token without «Work Items: Read & write»; `silent: …`, exit 4, is Azure not answering). A wrong
token is replaced in Control Panel → Credential Manager → Windows Credentials → the `git:https://dev.azure.com` entry → Remove,
then any `git fetch` asks again.

The clone starts from `main`. **`KIT_ROLE` is set once per PC** — a Windows user environment variable, `lead` or `developer`
(`setx KIT_ROLE developer`) — and the kit reads it: on a developer's PC only a task branch is delivered, and `command_guard` lets a developer push
only their own task branch. A task starts with `bash tools/pipeline/task_branch.sh <work item id> <slug>` (it makes `feature/<id>-<slug>` or
`bugfix/<id>-<slug>` from `origin/sprint/NN`, pushed empty at once) and ends with `bash tools/pipeline/task_pr.sh <id>` after CHECK passes (the
task pull request into the sprint, the work item linked); a lane's number is its work item's Azure id.

**A5 · The packages.** From the clone: `dotnet restore Project.slnx`; then in `frontend/project-web`: `npm ci`. Check: both exit 0.

**A6 · The database.** the project's database is Oracle (the lead, 2026-12-02: Oracle is the one engine; the job store moves to Oracle in step 2). `backend/Host/Project.Api/appsettings.Local.json`
holds its connection string in `Database:Oracle` — the host, the port, the service, the user and the password. The developer opens that
file in his editor; it is never printed, pasted or sent. Each developer's Oracle is his own container in Docker Desktop on his own PC
(the lead, 2026-12-04), `localhost` in `Database:Oracle`; nobody else's work lives in it, so he drops and rebuilds it freely.
`deploy/oracle/000_create_schema_user.sql` runs in it as a DBA, then `001_project_schema.sql` as `KIT` — `deploy/oracle/README.md`,
step by step (its commands name the container `oracle`). the lead's own PC (192.168.8.12) is the one exception: it never runs
Docker Desktop, and his database stays on the hosting PC. The administrator password is his own, never on a command line.
- **Once, before the first start after a work item** (the workflow engine's seven tables move to their own schema, `KIT_WORKFLOW`):
  every developer database is **rebuilt** — the move refuses, naming the tables, while an old engine table holds
  a row. On Oracle the DBA account (its password is the lead's to type) first gives `KIT` the new grants of
  `000_create_schema_user.sql` — `CREATE USER` and `ALTER USER`, and its three table privileges `WITH ADMIN OPTION` — because `KIT`
  makes the schema's owner itself at the first start. To rebuild a local Oracle, the DBA drops both users, then runs `000` again:
  `DROP USER KIT_WORKFLOW CASCADE;` then `DROP USER KIT CASCADE;` (the owner, its tables and its history go with them; a start that
  stopped halfway while making the owner leaves a partial schema, and this is its recovery on a developer's PC). The API's first start
  then migrates the project's set, then the owner, then the engine's.
- **Once, before the first start after a work item** (Identity's fourteen tables move to their own schema, `KIT_IDENTITY`): every
  developer database is **rebuilt** the same way — the move refuses, naming the tables, while an old Identity table holds a row.
  `KIT` already holds the grants above and makes this second owner, `KIT_IDENTITY`, itself at the first start, with the same proxy
  grant (`ALTER USER "KIT_IDENTITY" GRANT CONNECT THROUGH "KIT"`) the engine's owner has. To rebuild a local Oracle, the DBA drops
  the three users, then runs `000` again: `DROP USER KIT_IDENTITY CASCADE;`, `DROP USER KIT_WORKFLOW CASCADE;`, then
  `DROP USER KIT CASCADE;`. The API's first start then migrates the project's set, then for each module in the order of the schemas'
  names — Identity's, then the engine's — its owner, then its set.

Check: `docker ps` shows the container `Up`. The image tag the team's PCs run is in «Ask the lead», below.

**A7 · The internal mock server** — every outside system on `Local` (NIC, Najm, the risk engine, X-ray, the barrier, the
document reader) answers from it. In its own terminal, from the clone:
```bash
dotnet run --project tools/Project.MockServer
```
Check: it listens on `http://localhost:5330` and logs the collection it serves (`tools/postman/the project-outside-systems.postman_collection.json`).

**A8 · The API**, in a second terminal, from the clone:
```bash
dotnet run --project backend/Host/Project.Api --launch-profile http
```
The profile sets `ASPNETCORE_ENVIRONMENT=Local` and `http://localhost:5310`. The first start creates every table on the empty
database, seeds it (roles, permissions, the airports, settings, the inspection workflow, the development users) and, on
`Local`, the two simulation schemas — the old system's and the risk engine's. Its first log line warns that it runs as `Local`;
that is right on a developer's PC. Check: `http://localhost:5310/health` answers 200, and the API reference opens at
`http://localhost:5310/docs`. The first start takes longer than the next ones.

**A9 · The client**, in a third terminal, in `frontend/project-web`:
```bash
npm run dev -- --host --port 5173 --strictPort
```
Open `http://localhost:5173`. On `Local` the sign-in asks for the username only: `admin`, or any user the seed made. Check: the
start page draws, in Arabic, right to left, and the browser's console shows no red error. The client forwards `/api` and
`/hubs` to the API on 5310, so the API must be up first.

Every day after: start the database container (`docker start oracle`), then A7, A8, A9, in that order. A crash at A8 is read
in its own terminal: a refused connection is the database (A6), a missing Arabic description is a schema change made without
`tools/Add-Migration.ps1`.

**Part B — the pipeline** (needed to work the way `CLAUDE.md` «The pipeline» describes)

**B1 · Claude Code — through the Claude desktop app.** Install the Claude desktop app for Windows (claude.ai/download), sign in
with the developer's own account, and open its Code tab on the clone's folder: the repository's skills (`.claude/skills/`) and
`CLAUDE.md` load by themselves, and the app brings its own Claude Code build, its browser pane and its terminal panel — the
development PC runs every session and every lane this way. The npm package (`npm install -g @anthropic-ai/claude-code`) is not
needed; on the development PC its `claude` answered «claude native binary not installed» (2026-11-13), so a script that needs a
command-line Claude uses the app's own build, the path `CLAUDE_CODE_EXECPATH` names inside a session. Check: a new session in the
Code tab answers, and its skill list shows `pipeline-manual`, `ipush`, `ipush-to-main-branches`, `schema-change` and
`react-rtl-screen` — and the seventeen beside them (B6), since every skill is in the clone.
One plugin loads too (2026-11-13): `project-lsp`, from the repository's own marketplace `tools/claude-marketplace/`, declared in
`.claude/settings.json` (`extraKnownMarketplaces`, `enabledPlugins`). It arrives with the clone and loads at a session's start
once the developer accepts the folder as trusted — nothing to install and no command to run; it installs no binary and runs no
hook, it only tells the session which language server answers for `.cs` and for the TypeScript files, and its two binaries are
`csharp-ls` and `typescript-language-server` in «The tools». Anthropic's own `csharp-lsp` and `typescript-lsp` plugins claim the
same extensions and must not be enabled beside it. Check: `/plugin` lists `project-lsp` and its Errors tab is empty.

**B2 · Codex** — the Codex desktop app, signed in to the account the lead names («Ask the lead»); it argues every lane's spec
and, while the free models are postponed, hunts. Check: the command of its row in «The tools».

**B3 · The rest of the kit's tools** — `agy` for translations («Ask the lead» for its source), `npm install -g newman`, and k6
for the load test. opencode and the `GROQ_API_KEY` belong to the free models, postponed since 2026-11-02 (`CLAUDE.md`, «The free
models are postponed»): install them only when the lead brings them back (Provisioning, steps 5 and 6).

**B4 · The work folders** — Provisioning, steps 2 and 7 to 9, below: the lanes folder, the sprint's work folder `<work root>/sprint-NN`, the first gate
(`tools/pipeline/make_gate.sh` — a team gate is its task's id) and the retention.

**B6 · The skills — nothing to do** (the lead, 2026-11-13; rewritten twice the same day, as they moved and were then pruned).
There is no step here any more: **every skill the work uses is in `.claude/skills/` in the repository**, so the clone brings all
22 and Claude Code reads them at a session's start once the folder is trusted. Before that day the five were in the repository
and twenty-one were on one PC — eight installed by hand into `<home>/.claude/skills/`, thirteen synced from the Claude account —
and a new developer had none of them. Nothing is copied from anybody's PC now.

| Group | How many | What they are for |
|---|---|---|
| the project's own | 5 | `pipeline-manual`, `ipush`, `ipush-to-main-branches`, `schema-change`, `react-rtl-screen` |
| The ones the answers and the screens need | 2 | `explainer-graphic` («Answers»), `ui-ux-pro-max` (a screen's design, Arabic right to left) |
| Research, Office and PDF | 5 | `deep-research` (it wrote `Docs/reports/`), `xlsx`, `docx`, `pptx`, `pdf` |
| The gate's live check, and writing a skill | 4 | `webapp-testing` (Playwright on the running client), `built-in-browser`, `chrome-browser`, `skill-creator` |
| .NET and review, added that day after reading each one | 6 | `optimizing-ef-core-queries`, `analyzing-dotnet-performance`, `csharp-refactoring`, `fp-check`, `systematic-debugging`, `verification-before-completion` |

Where each one came from, under which licence, and what was removed from the six added that day, is `.claude/skills/SKILLS-PROVENANCE.md`.
The six carry their `LICENSE.txt` and each opens with «the project's amendments»: what of it does not apply here, and which rule wins.

**Ten left this folder the same day, and why it is a rule and not tidiness.** A skill's **description** is loaded at every
session's start and at every sub-agent's start, whether the skill is ever called or not; its **body** is read only when it is
called. So the number of skills in `.claude/skills/` is a standing cost and their size on disk is not: the 32 descriptions came
to 4,293 tokens, of which 1,212 were skills the work here had never called — paid again at every agent start of a ten-lane run
(«Keep the cost down»). the lead's decision: **two deleted, eight archived**, leaving 22 and 3,081 tokens.

- **Deleted outright**: `docs` and `web-artifacts-builder`. Both end in something published to claude.ai, and «Nothing needs the
  internet» makes every deliverable a file on the developer's PC. `docs` still reaches this PC from the Claude account as
  `anthropic-skills:docs`; the rule, not the file's absence, is what keeps it unused.
- **Archived to `tools/skills-archive/`**, which Claude Code does not read, so they travel with the clone and cost nothing:
  `google-workspace`, `computer-use`, `morning`, `canvas-design`, `mcp-builder`, `theme-factory`, `brand-guidelines`,
  `import-memory`. That folder's `README.md` gives each one's cost and when it would be worth bringing back; to restore one,
  move its folder into `.claude/skills/` and add its name to `inRepository` in `tools/dev-pc/dev-pc.manifest.json`.
  `Setup-DevPc.ps1` reports an archived one that reappears as «BACK IN REACH», and a deleted one as «MUST NOT BE HERE».

**Never install one by hand again.** A skill of the same name in `<home>/.claude/skills/` **shadows** the repository's copy, so
the developer would read his own and nobody else's. The eight were deleted from that PC after the copy, and
`tools\dev-pc\Setup-DevPc.ps1` reports any that comes back as «SHADOWED». Check: in a new Claude Code session the skill list
shows the names above, and the script's skill rows all read «OK».

**B7 · Inside Claude — the AI's own tools** (the lead, 2026-11-13). The work of `CLAUDE.md` relies on tools that run inside the
Claude desktop app, not on Windows. Each tool below is the app's, a connector of the developer's Claude account, — since
2026-11-13 — the one MCP server the repository declares, or — since 2026-11-18 — Figma's server, which each developer registers
for every folder on the PC.

| Tool | Used for | Ready, or set by the developer | Check |
|---|---|---|---|
| Sub-agents on Opus, Sonnet and Haiku (`Agent`) | the coder, the verify, the refute, every Haiku job («Workers») | ready — the developer's Claude plan must offer all three models | a session briefs a Haiku worker and gets its report |
| `Workflow` | every lane's run (`tools/pipeline/lane-run.js`) | ready in the Code tab | `make_lane_flow.py`'s run file starts as a Workflow |
| `Monitor`, `TaskStop`, background tasks | waiting on a worker or a long command without polling | ready | a background task notifies when it ends |
| `ListAgents`, `SendMessage` | telling a running session of a change that touches it («Keep the cost down») | ready — sessions on the same PC | `ListAgents` lists the other open sessions |
| The browser pane (`mcp__Claude_Browser__*`) | the gate's render step, a live check of the running app | ready | a worker opens `http://localhost:5173` in it |
| The terminal panel (`mcp__terminal__*`) | a command the developer should see and control | ready | — |
| `show_widget` | the explainer graphic of an answer («Answers») | ready | — |
| The session guard (`tools/pipeline/command_guard.py`) | who runs what, the secret files, the forbidden git and process commands | loaded from `.claude/settings.json` — the developer accepts the folder as trusted the first time he opens it, or the hook does not run | in a session, `git add -A --dry-run` is refused with «command_guard» |
| The Microsoft Learn documentation server (`.mcp.json`, HTTP, read-only) | reading Microsoft's own .NET, EF Core, SignalR and Azure DevOps documentation instead of remembering it | it arrives with the clone and is **not** pre-approved: each session is asked once and may decline — a lane's long run declines it rather than wait. «Nothing needs the internet» puts it under «Reading needs no exception, but a question is a send» (the lead, 2026-11-13): reading it is free, and what Claude types into it names the technology, never a the project entity, table, column, endpoint, label, business rule, port code, setting value, personal value or credential | `/mcp` lists `microsoft-learn` |
| `project-lsp`, the C# and TypeScript language servers | diagnostics after an edit, go-to-definition, find references | it arrives with the clone (B1); its two binaries are in «The tools» | `/plugin` lists it with no error |
| Figma's own MCP server (`figma`, HTTP, user scope — the lead, 2026-11-18) | reading a Figma frame by its link — its layout, colours, variables and a screenshot — to build a screen from it | optional, and never in the clone: `tools\dev-pc\Setup-DevPc.ps1 -Install -Optional` registers it for every folder on the PC (by hand: `claude mcp add --transport http --scope user figma https://mcp.figma.com/mcp`), then the developer signs in to Figma once (`/mcp`, then `figma`, then Authenticate). «Nothing needs the internet»: reading a design is free, and what Claude types into it names the technology, never a the project entity, label, business rule or personal value; its write tools (a FigJam diagram, anything sent into a Figma file) are a send outside the four named channels and are not used without the lead's word | `claude mcp get figma` reads «Connected» |
| Claude in Chrome | a live check in the developer's own Chrome | optional: the Chrome extension, signed in | — |

**The personal settings** (Claude's own settings file, `<home>/.claude/settings.json`, or the app's settings screen), as the
development PC has them: the model `opus[1m]` for the main session (`CLAUDE.md` «Keep the cost down»: the main session runs on
Opus, never Fable); the output style «Concise»; Workflow's usage warning switched off (`skipWorkflowUsageWarning`). The
development PC runs its sessions in the bypass-permissions mode, the session guard holding the rules; a developer who keeps the
default mode answers each permission prompt himself.

**The token-saving settings** (the lead, 2026-11-13/14, the token-saving test plan): three more keys of the same personal file,
which the clone does not carry — a new PC types them by hand:

| Key | Value | What it saves |
|---|---|---|
| `subagentPromptCacheTtl` | `"1h"` | a sub-agent's prompt cache lives an hour instead of five minutes, so a lane's agents stop rebuilding it after a pause (T1: −31 % median per lane, measured) |
| `autoCompactWindow` | `500000`, and the same value as `modelSettings.<model>.autoCompactWindow` for `claude-opus-5-5` and `claude-opus-5` | a main session compacts at 500k tokens of context instead of running to the model's whole window (T4; raised from 300000 on 2026-11-14 after a session stopped at that edge) |
| `bashOutputMaxChars` | `12000` | a command's output above 12,000 characters goes to a file the agent reads in part, not whole into its context (T11) |

Check: `tools/dev-pc/Setup-DevPc.ps1` reads these keys by name and prints each `OK` or `MISSING` with the value it expects —
never anything else of the file; a session started before they were saved keeps its old values until it is
restarted. What the repository carries itself needs nothing here: the lane agents' trimmed tool list (`disallowedTools: LEAN`,
a work item) is in `tools/pipeline/`; the lane agent definitions
`lane-job`, `lane-worker` and `command-runner` arrive with the clone but load only when a
session starts, so a run with `rules: 'lean'` is started from a session opened after the clone or after they changed — the
script checks the three files are there. The code graph of the T7 pilot (`code-review-graph`) was rejected and is not
part of the setup.

**Never used, and refused by the guard**: Artifacts and the documents connector — nothing of the work is kept on a cloud service
(`CLAUDE.md` «Nothing needs the internet»).

**B5 · Check the whole setup** — «Check the setup — offline», at the end of this file: the release build, both suites, the
client's build and the kit's own checks. A test that fails on a clean clone is a finding with its register row, not a setup step.

## What travels with the clone, and the one script that installs the rest

the lead, 2026-11-13: every tool and every skill used on this PC must come back on a new PC when the repository is cloned.
So the list of them is a file in the repository — `tools/dev-pc/dev-pc.manifest.json` — and one script installs or checks it:

```
.\tools\dev-pc\Setup-DevPc.ps1                     # check: one table, installs nothing, exit 1 if a required item is missing
.\tools\dev-pc\Setup-DevPc.ps1 -Install            # installs what the manifest marks required
.\tools\dev-pc\Setup-DevPc.ps1 -Install -Optional  # the optional ones too
.\tools\dev-pc\Setup-DevPc.ps1 -SkillsFrom <path>  # also copies the personal Claude Code skills from <path>
```

It runs on Windows PowerShell 5.1 and on PowerShell 7, is safe to run again, and installs **no key and no sign-in** — those
stay «Where each key and credential goes» and «Ask the lead». A tool installed from its own source rather than from winget
(the Claude desktop app, the Codex app) is found by the manifest's `probe`, not reported missing. `Docker.DockerDesktop` is in
the manifest with its licence warning and is installed only when named with `-Only`.

**What arrives by itself, and what does not.**

| What | Where it lives | On a new PC |
|---|---|---|
| **Every skill — all 22 of them** | `.claude/skills/` in this repository | they arrive with the clone; nothing to install. Where each came from and under which licence is `.claude/skills/SKILLS-PROVENANCE.md` |
| `project-lsp`, the C# and TypeScript language servers | `tools/claude-marketplace/` — a directory marketplace, declared in `.claude/settings.json` (`extraKnownMarketplaces`, `enabledPlugins`) | it loads at the session's start once the developer trusts the folder; its two binaries are installed by the script |
| The thirteen that also come from the Claude account | `~/.claude/skills/synced/`, written by Claude Code from the developer's own account | they arrive **twice** on a PC signed in to an account that has them — once from the account, once from the clone. Only the clone's copy is the same for everybody |
| A skill installed by hand into `~/.claude/skills` | the user profile | **it shadows the clone's copy of the same name.** The eight that were there were copied in and deleted on 2026-11-13; `Setup-DevPc.ps1` reports any that comes back as «SHADOWED» |
| The Microsoft Learn documentation server | `.mcp.json` at the repository's root | it arrives with the clone and each developer approves it at his first session (it is not pre-approved) |
| Figma's MCP server | the developer's own user config (`<home>/.claude.json`), so every folder on the PC has it | it does **not** arrive with the clone: the script registers it with `-Install -Optional`, and each developer signs in to Figma with their own account |
| The pipeline's own scripts and prompts | `tools/pipeline/`, `.claude/skills/pipeline-manual/` | they arrive with the clone |

**Two things the repository cannot carry.** A plugin or a skill of Claude Code loads only after the developer accepts the
folder-trust dialog; if he declines, nothing says why. And `explainer-graphic`, which `CLAUDE.md` «Answers» requires for an
answer that explains a mechanism, states no licence, so it is not committed here — it is copied from the old PC until its
source is known.

**The internet.** The Microsoft Learn server is read from the developer's PC, and `CLAUDE.md` «Nothing needs the internet»
(the lead, 2026-11-13) governs it under «Reading needs no exception, but a question is a send»: reading documentation is free
and needs no exception, but what Claude **types** into it names the technology and never a the project entity, table, column,
endpoint, label, business rule, port code, setting value, personal value or credential. The server is read-only, holds no key,
is not pre-approved, and is never read from a server.

## The tools

Measured on the development PC on 2026-10-09 with the command in the second column (a row measured later carries its own
date). The last column names where each tool is installed from; the other PC reaches the internet (the lead, 2026-10-10), so
every tool is installed there from its own source — and every sign-in and every key is the developer's own step, below.

| Tool | Command | Measured | Used for | Installed from |
|---|---|---|---|---|
| .NET SDK | `dotnet --version` | `10.0.401` | the API, the mock server, the schema tool, the server suite | Microsoft's .NET download page (dotnet.microsoft.com), SDK 10.0 |
| `dotnet-ef` (a global .NET tool) | `dotnet tool list -g` | `dotnet-ef 10.0.11` (2026-10-10) | `tools/Add-Migration.ps1` (the `schema-change` skill) | `dotnet tool install -g dotnet-ef --version 10.*` |
| Node.js | `node --version` | `v24.22.0` (2026-10-19) | the client (`frontend/project-web`), the syntax check of a workflow script (below) | nodejs.org, the Windows installer; it brings npm |
| npm | `npm --version` | `12.0.2` | the client's scripts (`npm ci` once, `npm run …`) | comes with Node.js |
| Python | `python --version` | `Python 3.14.6` | `tools/pipeline/*.py`, the `ipush-to-main-branches` helper | python.org, the Windows installer, with «Add python.exe to PATH» ticked |
| Git for Windows (with Git Bash) | `git --version`, `echo $BASH_VERSION` in Git Bash | `git version 2.56.0.windows.2`, bash `5.3.15(2)-release` | the repository, the worktrees, every `tools/pipeline/*.sh` | gitforwindows.org; the installer's defaults (Git Bash, the credential manager, `core.autocrlf=true`, which `.gitattributes` assumes) |
| Windows PowerShell | `powershell -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'` | `5.1.26100.9444` (2026-10-10) | `tools/Add-Migration.ps1`, `deploy/publish.ps1`, `tools/postman/Add-ToPostman.ps1`, the junction `cut_lane.sh` and `make_gate.sh` make | part of Windows |
| ripgrep | `rg --version` | `ripgrep 14.1.1 (rev eecfd55deb)` (2026-10-11) | the boundary check and the gate's greps (`/pipeline-manual`) | nothing to install: no `rg` program is on this PC — `rg` is a shell function Claude Code defines in its own Bash, running the ripgrep built into Claude Code (`declare -f rg` prints it); a script started with `bash <file>` does not have it, and no script of the kit calls it |
| `csharp-ls` (a global .NET tool) | `csharp-ls --version` | `0.28.0` (2026-11-13) | the C# half of the `project-lsp` plugin: diagnostics after an edit, go-to-definition, find references | `dotnet tool install --global csharp-ls`; it installs a real `csharp-ls.exe` in `%USERPROFILE%\.dotnet\tools`, which must be on `PATH` |
| `typescript-language-server` with `typescript` (npm, global) | `typescript-language-server --version` | `6.1.0`, with `typescript` `7.0.2` (2026-11-13) | the TypeScript half of the same plugin | `npm install -g typescript-language-server typescript`; npm writes only `.cmd` and `.ps1` shims on Windows, so the plugin starts it through `cmd /c` (`tools/claude-marketplace/plugins/project-lsp/README.md`) |
| `jq` | `jq --version` | `1.8.2` (2026-11-13) | JSON on the command line: `az`, `newman` and `dotnet` output, and the documented hook examples | `winget install --id jqlang.jq -e` |
| `gitleaks` | `gitleaks version` | `8.30.1` (2026-11-13) | an offline secret scan. It flags the committed `appsettings*.json` by design (`CLAUDE.md` «When rules conflict»), so it needs a `.gitleaks.toml` allowlist for those paths before it is useful | `winget install --id Gitleaks.Gitleaks -e` |
| `osv-scanner` | `osv-scanner --version` | `2.7.0` (2026-11-13) | a second advisory database beside the gate's `dotnet list package --vulnerable` and `npm audit`; its offline mode sends no project data | `winget install --id Google.OSVScanner -e` |
| PowerShell 7 | `pwsh -NoProfile -Command '$PSVersionTable.PSVersion.ToString()'` | `7.7.0` (2026-11-13) | nothing of the kit yet — every `.ps1` of the repository still runs on Windows PowerShell 5.1, which has no `&&`, no ternary and no `??`; 7 is there for new scripts | `winget install --id Microsoft.PowerShell -e` (needs administrator rights) |
| Docker | `docker --version` | `Docker version 29.7.2, build a7dcaa6` | the developer's own Oracle container | Docker Desktop for Windows (docker.com), on every developer's PC — never on the lead's own PC (192.168.8.12) |
| Codex CLI (bundled with the Codex desktop app) | `ls -d "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe`, then `<that exe> --version` | build folder `2e5e00daee91c61d`, `codex-cli 0.162.0-alpha.17.2` (2026-10-11) | the argue on Codex's turn — `argue-codex-inline.sh` in a lane's run, `argue-codex.sh` by hand | the Codex desktop app, from OpenAI; the sign-in is the developer's own; its installer's source and its account are in «Ask the lead» |
| opencode | `opencode --version` | `1.18.30` | MiMo, DeepSeek and GLM 5.3 Flash (`argue-free.sh`, `hunt-free.sh`, which `free_argue.sh` and `free_hunt.sh` call) | `npm install -g --allow-scripts=opencode-ai opencode-ai`; `<home>/.cache/opencode/models.json`, which `/pipeline-manual`'s effort check reads, is written by opencode at its first run |
| k6 | `k6 version` | not installed on this PC (`k6: command not found`, 2026-10-11) | the load test | Grafana k6's releases (k6.io); which build: «Ask the lead», when the load test is first run |
| agy | `"$LOCALAPPDATA"/agy/bin/agy.exe --version` | `1.3.1` (2026-10-11); the program replaces itself — an `agy.exe.<number>.old` of 2026-10-06 sits beside the `agy.exe` of 2026-10-08 | translations and text chores (`CLAUDE.md` «Workers») | the program is in the user profile; where it comes from: «Ask the lead» |
| newman | `newman --version` | not installed on this PC (`newman: command not found`, 2026-10-11) | the Postman collection's run against the internal mock (`CLAUDE.md` «An integration and its mock move together») | `npm install -g newman` |
| The browser of the gate's render step | none for Claude Code's browser pane — it has no version command; Microsoft Edge: `powershell -NoProfile -Command '(Get-Item (Join-Path ${env:ProgramFiles(x86)} "Microsoft\Edge\Application\msedge.exe")).VersionInfo.ProductVersion'` | Edge `155.0.4283.45` (2026-10-11) | gate step 5 (`CLAUDE.md` «The pipeline», the gate): the client opened in Claude Code's browser pane (`.claude/launch.json` names its dev server), Microsoft Edge without a window standing in when the pane draws nothing | nothing to install: the pane is part of Claude Code, Edge part of Windows |
| Claude Code | `claude --version` | `2.1.278 (Claude Code)` (2026-10-11) | the main session and every lane's run: `tools/pipeline/lane-run.js` runs only in its Workflow tool, with its sub-agents (Opus, Sonnet, Haiku — `CLAUDE.md` «Workers — who does what»), and the four skills load there | npm (`npm install -g @anthropic-ai/claude-code`; this PC's `claude` is npm's global one) or the Claude desktop app; the sign-in is the developer's own. The session that ran this file's lanes was the desktop app's own build — `echo "$CLAUDE_CODE_EXECPATH"` names it: `%APPDATA%\Claude\claude-code\2.1.295\…\claude.exe` (2026-10-11) — and npm's build was never used for a lane's run here |

The Codex build folder changes with every update of the desktop app, so the scripts glob it and nothing records it.

**The database** (Oracle) runs in Docker Desktop on each developer's own PC (the lead, 2026-12-04), which `Database:Oracle` names as
`localhost`; the lead's own PC runs no Docker Desktop, and his database is on the hosting PC.
The repository names no image (there is no compose file; `deploy/` holds scripts only). What is recorded: Oracle ran on
`gvenzl/oracle-free` and
later on Oracle XE. The image tags in use are what `docker ps -a --format "{{.Names}}  {{.Image}}"`
prints on a developer's PC; the tag every developer's container runs is in «Ask the lead».

**The shared cache (Redis)** runs on no developer's PC: no Redis server and no container (the lead, 2026-12-01). A developer's
cache is `Memory`, `Cache:Provider`'s default; Valkey runs only in the cluster on the second PC. The Redis tests reach a real Valkey
only when the developer sets `KIT_REDIS_ADDRESS` and `KIT_REDIS_PASSWORD` for that run — for example to the cluster's Valkey
through an SSH tunnel — and otherwise are reported skipped, with their reason.

## Where each key and credential goes

Named by place only. Never open one of these files to show it, never print a value, never put one on a command line.

| What | Where | Read by |
|---|---|---|
| Connection strings, signing key, the secret settings' key, seed passwords | `backend/Host/Project.Api/appsettings.{Environment}.json`, sections `Database` (`Oracle`), `Jwt` (`SigningKey`), `Secrets` (`Key`), `Seed` (`AdminPassword`, `DevPassword`); committed with real values by the lead's decision (`CLAUDE.md` «When rules conflict») | the API |
| The OCR licence | `backend/Project.Logic/Ocr/Aspose/AsposeKey.lic`, published as `ocr\AsposeKey.lic` beside the API (`Ocr.LicensePath`) | the API's OCR |
| The mock server's admin key | `tools/Project.MockServer/appsettings.json`, `MockServer:AdminKey` (the environment variable `MockServer__AdminKey` overrides it) | the mock server, the project's seed |
| A developer's Postman key | `tools/postman/postman.settings.json` — git-ignored, each developer's own | `tools/postman/Add-ToPostman.ps1` |
| Groq's free plan | the Windows **user** environment variable `GROQ_API_KEY` | `tools/pipeline/direct_call.py` |
| Codex | the desktop app's sign-in, in the user profile; `~/.codex/config.toml` is the developer's own and is not changed | `codex.exe` |
| opencode | its sign-in file, `<home>/.local/share/opencode/auth.json` (present on this PC, seen by name only); whether the free models answer without it could not be told here | `opencode` |
| Claude Code | its sign-in and the user's own settings, in the user profile; the project's travel in the repository: `.claude/skills/`, `.claude/launch.json` | Claude Code |
| agy | its sign-in, in the user profile («Ask the lead») | `agy.exe` |
| Git | `core.autocrlf=true` — a setting and no key; `.gitattributes` assumes it | `git` |
| Azure DevOps | the credential Git's credential manager holds for `dev.azure.com` (the one `git push` uses): each developer's own personal access token, with the scopes «Code: Read & write», «Work Items: Read & write» and «Project and Team: Read» — and, for `Boards setup` alone, the lead's with «Work Items: Read, write, & manage» and «Process: Read, write, & manage» | `git`, `.claude/skills/ipush-to-main-branches/ipush-pr.py` and `tools/Boards` (through `git credential fill`) |
| DBA passwords not in a settings file (Oracle `sys`) | nowhere; the lead types them | — |

No key and no setting of their own: the .NET SDK, `dotnet-ef`, `csharp-ls`, `typescript-language-server`, Node.js, npm, Python,
Windows PowerShell, PowerShell 7, ripgrep, `jq`, `gitleaks`, `osv-scanner`, Docker, k6, newman, the browser.

**After a winget install, open a new terminal.** `jq`, `gitleaks` and `osv-scanner` land in
`%LOCALAPPDATA%\Microsoft\WinGet\Packages\<id>\`, and winget adds each of those folders to the **user** `PATH` — there is no
`WinGet\Links` folder on this PC and none is needed (2026-11-13). A process that was already running keeps the `PATH` it
started with, so a session or a terminal opened before the install cannot find them by name while a new one can;
`Setup-DevPc.ps1` reports exactly that as «NOT ON PATH». Never repair it with `setx PATH "%PATH%;…"`: `%PATH%` there is the
machine's and the user's joined, and `setx` writes at most 1024 characters, so that one command both duplicates the machine's
entries into the user's `PATH` and truncates it. This PC's user `PATH` is already 1045 characters long (2026-11-13).

## The Azure DevOps setup

`dotnet run --project tools/Boards -- setup`, from inside the checkout, with the lead's token holding both scopes:
«Work Items: Read, write, & manage» (the fields, the forms, the queries) and «Process: Read, write, & manage» (the process, its
types and its backlog levels — new in lane 276). A refusal names the scope it lacks, and a token without «Process» stops at the
first process call, before anything is written. On any Azure project it finds or makes, in this order, and keeps what is there:

1. The inherited process «the project», Agile's child (reference name `the project`). On a project still on Agile it is made, and the one step
   Azure's REST API cannot take is printed — Organization settings → Process → the project → Projects → Change process — and the setup
   ends 1; it is run again after that step. A project on any other process stops it.
2. The types «Claude» (`Project.Claude`, the kit's branches, gates and lanes, on no backlog), «Enhancement» (`Project.Enhancement`, on
   the Stories level beside User Story and Bug), «System» (`Project.System`) and «Board» (`Project.Board`, a story board of «لوحات
   القصص», on no backlog) — each New, Active and Closed. A type whose states differ is reported and left as it is; a name and a
   reference name that point at different types stop the setup before any write.
3. The process's own User Story, derived from Agile's: kept when the process holds one, made when it does not — the
   type a User Story's three parts go on.
4. The portfolio backlog level «Systems», «System» its default, ranked above the Epics — Backlogs shows Systems → Epics → Stories.
5. The fields `Project.ClaudeKind` (a pick list of Branch, Gate and Lane — the retired value Board is taken out once no «Claude» item
   uses it), `Project.LaneNumber`, `Project.LaneState`, `Project.LiveWindow` on «Claude», `Project.BoardContent` on «Board», Azure's
   Priority on «Enhancement», and `Project.StoryAsA`, `Project.StoryWant`, `Project.StorySoThat` (multi-line plain text, shown «بصفتي»,
   «أريد», «لكي») on the User Story — each on its type and on its form, in a group of its own.
6. The shared queries `Shared Queries/the project` «Open by priority» and «Closed this week», leaving out Issue, Claude and Board.

Each step prints one line — created, kept, updated, or the manual step — and a second run prints «kept» on every line and writes
nothing.

## Outside the repository

The rules name seven things that are not in the repository; none of them holds a rule.

| What | Where (relative to the clone) | What it is | Who gives it |
|---|---|---|---|
| The documents folder `Docs/` | `<clone>/../Docs/` | the RFP's own files under `DTO-LPMS/playable/`, the stories' text `DTO-LPMS/all_stories.txt`, which no rule names — the boards are the source of truth — and the large analysis folders; the master rules, the token plan and the analysis notes moved into the repository on 2026-11-14 (`docs/AI_ENGINEERING_MASTER_RULES.md`, `docs/token-usage/`, `docs/analysis/`) | a copy from the lead |
| The transcripts `migration/out/` | `<clone>/../../migration/out/` | the outside systems' real contracts, with real people's data (`CLAUDE.md` «An integration and its mock move together») | the lead |
| The work root `work/` | `<clone>/../work/` (`KIT_WORK` names another) | every work file the pipeline and the register's tools keep, directly in it: `sprint-NN/`, `azure-boards.json`, `token-check.json`, `token-warned/`, `azure-outbox/` | made by the first script that needs it; kept for the CR and for a month after a lane is merged |
| The builds `run/` | `<clone>/../run/` | the API's stable build folder `run/api-5310` (the one the API on 5310 runs from, relaunch recipe `run/api-5310-relaunch.txt`), the mock's, and the load harness's `run/load/` | rebuilt freely |
| The hand-off folder `handoff/` | `<clone>/../handoff/` (`CLAUDE.md` «Keep the cost down» spells this PC's own path) | the note a session leaves for the next when a CR's pull requests are completed | made empty; the last note from the lead when a CR is open |
| The workspace `CLAUDE.md` | `<clone>/../../CLAUDE.md` | the project list only | written by hand |
| Claude's memory | `<home>/.claude/projects/<the workspace folder's name>/memory/` | the lead's words and reasons, no rule | Claude Code keeps it per user; a copy is kept in `docs/claude-memory/` (2026-11-14) — on a new PC copy those files into that folder, the folder's name being the clone's path with `:`, `\` and `/` each written `-` |

### Claude Code's user settings (the token plan, `docs/token-usage/`)
`<home>/.claude/settings.json` is the developer's own and the clone does not carry it: its values are «The personal settings»
and «The token-saving settings» in B7, the one place they are written.

## Ask the lead

What this PC and the repository cannot say — a download source, an account, a copy: each is a fact to ask him, not a register row.

| What | For |
|---|---|
| agy: where the program comes from, and how it signs in | the translations and text chores (`CLAUDE.md` «Workers») |
| The Codex desktop app: the installer's source and the account — a paid one (`CLAUDE.md` «The pipeline», the boundary) | Codex's argue of every lane |
| k6: which build | the load test, when it is first run |
| A copy of `Docs/`, of `migration/out/` and of the last hand-off note | «Outside the repository», above |
| Access for the developer's own account to the Azure DevOps project — its repository and its work items, as a member of «the project Team» | the order's Register and Scout steps; `git fetch`, `/ipush` and `/ipush-to-main-branches` |
| The database: the Oracle image tag every developer's own Docker container runs | `Database:Oracle`; A6; provisioning, step 4 |
| opencode's account — only when the first ping asks for a sign-in | MiMo, DeepSeek and GLM 5.3 Flash |

## Provisioning — once, on a new PC

These steps may reach the package sources; nothing after them does.

1. Install the tools of the table above, each from the source its last column names; Git for Windows brings Git Bash. The
   three that are one command: `dotnet tool install -g dotnet-ef --version 10.*`,
   `npm install -g --allow-scripts=opencode-ai opencode-ai` and `npm install -g newman`.
2. Clone the repository; create the lanes folder beside the clone (`<clone>/../lanes`) — `tools/pipeline` finds it there, or
   set `KIT_LANES` to another folder.
3. `dotnet restore Project.slnx`, and in `frontend/project-web` `npm ci`.
4. In Docker Desktop on this PC, pull the Oracle image and start the developer's own container (`oracle`); `Database:Oracle` names it
   at `localhost`. Not on the lead's own PC, whose database stays on the hosting PC.
5. **The developer's own steps** — nobody and no script does them for him, and nothing in the repository carries a key: set
   `GROQ_API_KEY` as a Windows **user** environment variable, from his own free-plan account (a
   session opened before the key was set still finds it); sign in to Claude Code; sign
   in to Codex and to opencode; make his own Azure DevOps personal access token with the scopes the table above names, and
   let Git's credential manager store it at the first `git fetch` (the register is Azure Boards, TSK-35: a token without
   «Work Items» is refused, and `Boards` names the scope it lacks; while Azure refuses it, a Claude session in this repository does nothing but read, a work item). The one command that checks it: `python tools/hooks/token_probe.py`, from the clone — `ok: …`, exit 0; `refused: …`, exit 3, is the token's «Work Items: Read & write» to fix; `silent: …`, exit 4, is Azure not answering. The kit's own check that it answers:
   `dotnet run --project tools/Boards -- show 1`, from the clone — one line, exit 0 or 1, never exit 3 and «refused the token». Every such run also leaves the organisation and project — no token — in `azure-boards.json` of the work root (`<clone>/../work`), where the API built into a folder of its own finds the lanes board's team.
6. Run opencode once before the first lane, fenced as every seat is — `source tools/pipeline/seats.sh &&
   OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" opencode run -m opencode/mimo-v2.6-flash-free
   "Reply with exactly: OK"` (`/pipeline-manual`, lesson 5) — which writes `models.json` and shows whether a sign-in is asked (`opencode auth login`, the
   developer's own step).
7. Nothing is set per session: a `tools/pipeline` script keeps its files in the sprint's permanent work folder,
   `<work root>/sprint-NN` — the work root is `KIT_WORK` when it is set to an absolute path, else `<clone>/../work`, so the folder is `<KIT_WORK>/sprint-NN` or `<clone>/../work/sprint-NN` — `NN` read from the checkout's branch `sprint/NN`, or from a task branch's recorded sprint (`git config branch.<b>.kitSprint`), the folder made when
   missing (`tools/pipeline/common.sh`, `work_dir`) — one folder per lane inside it, with the state file a lane goes on from
   after the PC was off. `PIPELINE_WORK` names another folder only for the kit's own checks and a one-off run.
8. Per gate, before its first lane: `bash tools/pipeline/make_gate.sh <gate number>` makes the gate worktree
   `<lanes folder>/GATE<n>` from the checkout it runs in when that is on a sprint or task branch (a developer's linked worktree; in a
   sprint the gate's number is the task's id), else from the primary checkout, as it is — detached at its HEAD, its uncommitted state applied, the
   client's packages linked, the vitest wrapper written. A lane's private Git is then made from it (`cut_lane.sh`, in the
   lane's run); the gate's full checks are `gate_check.sh` and its way back into that same checkout `merge_to_my_local_branch.sh`, run from it
   (`tools/pipeline/README.md`).
9. Per CR, at its start: `python tools/pipeline/retention.py` lists every lane and gate — its age, merged or not, `DELETE`
   or `KEEP` — and touches nothing; `--apply` deletes each merged one older than a month, its worktree and its work folder
   (`CLAUDE.md` «Parallel lanes, one gate»).

## Check the setup — offline

No command here restores, installs or pulls, and none names a remote endpoint. Run them from the repository root, in Git
Bash, one at a time.

| Check | Command | A pass looks like |
|---|---|---|
| Release build | `dotnet build backend/Host/Project.Api -c Release --no-restore` | `Build succeeded.`, `0 Warning(s)`, `0 Error(s)`, exit 0 |
| Server suite | `dotnet test Project.slnx --nologo --no-restore` | The suite runs under Umm al-Qura by default. One `Passed!` line per test project (`Project.Tests`, `Project.Workflow.Tests`), each `Failed: 0`, exit 0 (the counts grow with the suite) |
| Client types | in `frontend/project-web`: `npx tsc --noEmit -p tsconfig.json` | no compiler output — only npm's own two `npm notice run …` lines — and exit 0 |
| Client suite | in `frontend/project-web`: `npx vitest run` | `Test Files  181 passed (181)`, `Tests  2039 passed (2039)`, exit 0 — the main tree runs the plain command; a lane runs `bash tools/pipeline/lane_vitest.sh <work folder> <n>` (only the files its change reaches; the whole suite for a config, package, setup or deleted file), through its wrapper config `<work folder>/l<n>.vitest.config.mts`, and a single file with `npx vitest run --config <work folder>/l<n>.vitest.config.mts <file>`; the whole-suite counts were measured in Lane 199 |
| Client build | in `frontend/project-web`: `npm run build` | vite's `✓ built in 26.34s` (the seconds vary), then the PWA plugin's `precache  73 entries` and `files generated`; one warning, `[PLUGIN_TIMINGS]` (the PWA plugin's `closeBundle` hook outlasts the build); exit 0 |
| Pipeline scripts | `for f in tools/pipeline/*.sh tools/pipeline/checks/*.sh; do bash -n "$f"; done`, `for f in tools/pipeline/*.py tools/pipeline/checks/*.py; do python -m py_compile "$f"; done`, `node -e "const f=require('fs').readFileSync('tools/pipeline/lane-run.js','utf8').replace(/^export /m,'');new (Object.getPrototypeOf(async function(){}).constructor)(f)"` — a workflow script is an async function's body with a top-level `return`, which `node --check` refuses (`Illegal return statement`, Node 24.22.0, 2026-10-19) | no output, exit 0 each; then delete the `__pycache__` folders the second command leaves |
| The kit's own checks | `bash tools/pipeline/checks/run_checks.sh . <log folder> setup`, with `PIPELINE_WORK` set | thirty-one lines, each `<n> PASS, 0 FAIL, exit=0` — 632 cases — in about six minutes; no model is asked: the stubs are checked to be the `opencode` and the `python` on PATH before any case runs, and the private-git step, the merges and the retention run in scratch repositories of the checks' own |
| Pipeline folders | `bash -c 'source tools/pipeline/common.sh; lanes_dir; work_dir'`; `bash tools/pipeline/cut_lane.sh` | the lanes folder's path, then the work folder's, `…/work/sprint-NN`; the usage line and exit 2 |

A test that fails on a clean clone is a finding with its register row, not a setup step.

**One online check, kept apart**: `python .claude/skills/ipush-to-main-branches/ipush-pr.py probe` calls Azure DevOps with the stored
credential; a pass is `api ok: HTTP 200 …`. It is run when delivery needs it (`/ipush-to-main-branches`), never as part of the offline checks.

**The gate's online check, kept apart too** — the vulnerable-package check, one of the four sends `CLAUDE.md` «Nothing
needs the internet» names (beside the pipeline's reviewers and Azure DevOps): on a developer's PC and on `Local` only, never on a
server; the script refuses any other environment with exit 2 and sends the package list and nothing else.

| Check | Command | A pass looks like |
|---|---|---|
| Vulnerable packages | `bash tools/pipeline/vuln_check.sh Local <output folder>` | two lines, `dotnet: 0 vulnerable package(s) — critical 0, high 0, moderate 0, low 0, other 0 — …` and the same for `npm:`, exit 0; a vulnerable package makes it exit 1 and is a register row, not a setup step. Run in Lane 199 on 2026-10-10: the `dotnet` line as above, `npm: 4 vulnerable package(s) — critical 0, high 2, moderate 1, low 1, other 0`, exit 1 |
