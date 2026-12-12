---
name: pipeline-manual
description: The operating manual of the project's pipeline — the commands that run the argue, the hunt and the gate, the worker call shape, the model roster and effort flags, the lessons of failed runs, the explainer-graphic method, and the history of how the four source standards were merged. The rules themselves (what must be true, who does what, what the output must satisfy) live in the repository's CLAUDE.md and are not copied here. Use when running a non-trivial build, review or refactor through the pipeline, when a stage will not run, when a model or effort flag must be checked, or when the request says "many agents", "use the pipeline", "argue it first", or names a worker model. Not for one-line edits, questions, or debugging a known failure.
---

# pipeline-manual — the operating manual

**The rules are the repository's `CLAUDE.md`.** the lead, 2026-10-08: whatever is a rule lives in the rules file; this skill
keeps the commands, the tools and the know-how, and nothing is written in both. Where a step below needs a rule, it names
the `CLAUDE.md` section and stops. Part 3 records the conflicts resolved when the four source standards were merged
(2026-09), Part 4 where each source section lives now.

| Stage | The rule (the repository's `CLAUDE.md`) | Here |
|---|---|---|
| Register the task | «Every task is registered first» | [The register — the commands](#the-register--the-commands) |
| Understand, plan | «The pipeline», «Ask when anything is unclear» | [Set these first](#set-these-first) |
| A lane — the argue, the start, a start again | «The pipeline», the order | [A lane](#a-lane--the-argue-the-start-a-start-again) |
| Argue the spec | «The pipeline», «Claude decides and verifies every other model» | [Stage 2 commands](#stage-2--argue-the-commands) |
| Code | «Workers — who does what», «Code quality standard», «Nothing left unused», «Reuse is proved» | [Stage 3](#stage-3--code) |
| Hunt the code | «The pipeline» (the hunt, the boundary) | [Stage 4 commands](#stage-4--hunt-the-commands) |
| Run things, search, translate | «Workers — who does what» | [Stage 5 call shape](#stage-5--workers-the-call-shape) |
| Gate | «The pipeline» (the gate review, the eleven steps), «Parallel lanes, one gate» | [Stage 6 commands](#stage-6--gate-the-commands) |
| The start of a CR | «Parallel lanes, one gate» (the one-month retention) | [The retention](#the-start-of-a-cr--the-retention) |
| Answer | «Answers» | [Explainer graphics — the method](#explainer-graphics--the-method) |
| What the output must satisfy | Part 2 of this file is a pointer table | [Part 2](#part-2--what-the-output-must-satisfy-pointers) |

---

# PART 1 — RUNNING THE PIPELINE

## Who runs which tool — the cost

The roster and the checks on every worker's report are the repository's `CLAUDE.md` «Workers — who does what». What this
section adds is the measurement behind delegating reads: **reading is the expensive one.** A 100 KB file costs roughly
30K tokens of context that cannot be reclaimed. Measured on 2026-09-25: 330k tokens to read one PL/SQL procedure, 222k for
two Miro boards, 60k for one `git push` — on Opus. That is why a deep search goes to a worker and a brief is short and
self-contained.

## Effort — always verified first

Vocabularies differ. Check before passing anything. `reasoning_options` is an **array** of option objects, not an object
with `.values`:

```bash
node -e "const m=require(require('os').homedir()+'/.cache/opencode/models.json');const r=(m[process.argv[1]]?.models?.[process.argv[2]])?.reasoning_options;const e=(r||[]).find(o=>o.type==='effort');console.log(e?e.values.join(' | '):'(no effort control)')" opencode mimo-v2.6-flash-free
```

That models file is written by opencode at its first run (`docs/DEV-SETUP.md`, «Provisioning»): on a PC where opencode never
ran, the command finds no file.

| Model | Flag to pass |
|---|---|
| `opencode/glm-5.3-flash-free` (hunt starter since 2026-10-19) | **nothing — its default**; it offers `low` · `high` · `max`, and the seat passes none |
| `qwen/qwen3.8-27b` on Groq, through `tools/pipeline/direct_call.py` (hunt starter since 2026-10-15) | **nothing — its default effort**. Measured 2026-10-15 on a 50-line excerpt with a known defect: 6 s, 9,777 characters, mostly its reasoning before the final lines; it reached the defect in its reasoning and then dropped it, 0 false claims. Kimi K3 (`moonshotai/kimi-k3`, NVIDIA build) held the seat until it answered HTTP 410 «Gone» on 2026-10-15 |
| `opencode/deepseek-v4.1-flash-free` (argue starter) | **nothing — its default**; it offers `low` · `high` · `max`, and the seat passes none |
| `opencode/minimax-m3.1-flash-free` (argue bench, second, since 2026-10-21) | **nothing — its default**, through opencode with no `--variant` |
| `openai/gpt-oss-120b` on Groq, through `direct_call.py` (argue bench) | `DIRECT_CALL_EFFORT=high` (sent as `reasoning_effort`; 2026-10-10: 23 s, four findings in the prompt's shape) |
| `nvidia/deepseek-ai/deepseek-v4-pro-0813` | `"reasoning_effort": "max"` (direct API only) — NVIDIA build left the kit on 2026-10-21; kept as history |
| Sonnet 5.5 / Haiku 5.5 / Opus 5.5 sub-agents (`model: "sonnet"` · `"haiku"` · `"opus"`) | none to pass — the sub-agent's effort is its own |
| Codex Sol 6.2 `gpt-6.2-sol` (`codex exec`) | `--model gpt-6.2-sol -c 'model_reasoning_effort="high"'` — both flags always, because `~/.codex/config.toml` is the lead's and is not changed (the rule and its date: `CLAUDE.md` «Claude decides and verifies every other model») |
| `opencode/mimo-v2.6-flash-free` | **nothing — no effort control** |
| `opencode/nemotron-3.5-lightning-free` | **nothing — no effort control** |

`xhigh` and `max` are **not interchangeable**. Kimi and DeepSeek reject `xhigh`; Muse Spark has no `max`. The wrong one is
silently ignored and never reported — see lesson 3. Never pass an effort flag to a model with no effort control; it does
nothing except create a false belief that the model ran hot.

## Set these first

No `<placeholder>` survives into a real command. Export once, in the target folder, and fail loudly. This skill and the
pipeline's scripts live in the repository (`.claude/skills/pipeline-manual`, `tools/pipeline` — its `README.md` lists every script,
its stage and its arguments; the tools and the keys are `docs/DEV-SETUP.md`), so every path below starts from the
repository root. The pipeline's work folder — specs, logs, patches, each lane's state — is the CR's permanent folder,
`<the work root>/CR-<n>` — `work/CR-<n>` beside the primary checkout, `KIT_WORK` naming another root (`CLAUDE.md` «Parallel lanes, one gate»; `PIPELINE_WORK` names
another folder only for a check or a one-off run), and `common.sh` answers it:

```bash
REPO="$(git rev-parse --show-toplevel)"    # run from inside the repository (the primary checkout or a lane worktree)
SKILL="$REPO/.claude/skills/pipeline-manual"
PIPE="$REPO/tools/pipeline"
WORK="$(source "$PIPE/common.sh" && work_dir)" || exit 1   # one sentence and no folder when the branch is not CRs/CR-<n>
WS="$WORK/<lane folder, e.g. L226>"
SPEC="$WS/SPEC.md"
FILE="$WS/thing.ext"                        # the implementation under review
TASK="Create NOTES.md containing: # test"   # literal instruction for the worker, NOT a path

for v in REPO SKILL WORK WS SPEC FILE; do case "${!v}" in /*|?:/*) ;; *) echo "ABORT: $v not absolute"; exit 1;; esac; done
[ -n "$TASK" ] || { echo "ABORT: TASK empty"; exit 1; }
```

The spec is written from `$SKILL/SPEC_TEMPLATE.md` — its eleven headings, the CONTEXT section, the slices and the COVERAGE
table — and `python -I "$PIPE/spec_check.py" "$SPEC"` refuses one that breaks that shape, an excerpt of CONTEXT that is not
its file's lines included (S10, S11; the argue and the run's start both run it themselves). What the shape means and what
makes a requirement measurable are `CLAUDE.md` «The pipeline», the plan.

**The scout, before the spec**. Right after registering, brief a Sonnet scout with `$SKILL/PROMPT_SCOUT.md`
and its four inputs — the row's id, the row's text, GOAL and the candidate file list; it asks for effort medium in its text,
because a sub-agent takes no effort flag (the table above):

```
Agent({
  subagent_type: "general-purpose", model: "sonnet",
  description: "Lane <n> Sonnet scouts the code before the spec",
  prompt: "Read <REPO>/.claude/skills/pipeline-manual/PROMPT_SCOUT.md and do exactly what it says, at effort medium. The row's text:
           <the row>. ROW ID: <the row's Azure id>. GOAL: <the spec's GOAL>. The candidate file list: <the files>. The lane's
           folder, where SCOUT.md goes: <WORK>/L<n>. Read-only on the repository: edit no file of it."
})
```

Then read `$WS/SCOUT.md` and write CONTEXT from it before the rest of the spec: its seven subheadings copied across, every
excerpt kept verbatim with its `<path>:<a>-<b>` (S11 proves each against the file), what the scout could not settle checked
by hand.

## The register — the commands

The register is Azure Boards (`CLAUDE.md` «Every task is registered first»); every command is `tools/Boards`, run from
the repository root (its `origin` remote names the organisation and the project; the token is the developer's own, from
`git credential fill`). What each command takes and does is `tools/pipeline/README.md`, «The register is Azure Boards».

```bash
B() { dotnet run --project "$REPO/tools/Boards" -v q -- "$@"; }   # one line per item: id TAB type TAB state TAB title
B add "$WS/rows.json"            # step 1: New items — [{ "title", "type", "priority", "severity"?, "tags"?, "description"?, "acceptanceCriteria"?, "parent"?, "asA"?, "want"?, "soThat"? }]; a "System": no priority, no parent; a User Story's three parts all three or none, never with "description"
B show 1234 TSK-35               # a row by its Azure id, or by its old id (a tag)
B activate 1234                  # a row set Active by hand, its board column «قيد العمل» with it; a lane's rows are claimed by lane_state.py … open
B column 1234 review             # Active and the column «قيد المراجعة» (or `merged`: «مدموج — بانتظار التحقق»); never backwards — task_pr.sh runs it
B task 1234                      # prints «1234 TAB type TAB NN» for an item assigned to you, New or Active, in a Sprint NN — task_branch.sh asks it
B note 1234 "$WS/note.txt"       # a comment on the way
B update "$WS/edits.json"        # an item's title, description, acceptance criteria, parent, a story's three parts — [{ "id", "title"?, "description"?, "acceptanceCriteria"?, "parent"?, "asA"?, "want"?, "soThat"? }]; parent: a story under an Epic, an Epic under a System
B note 1234 "$WS/SPEC.md"        # before the close: the lane's final spec, on each row the lane carried
B close 1234 "$WS/closed.txt"    # after the gate: Closed (column «مغلق»), the note how it was verified as its comment
```

**The team's way.** `KIT_ROLE` (`lead` or `developer`) is set once per PC. A lane's number is the Azure id of
the work item it carries and its folder is `<work root>/sprint-NN/L<n>`; a team gate is `GATE<id>`, the id of the task. A task starts with
`bash tools/pipeline/task_branch.sh <id> <slug>` (the branch from `origin/sprint/NN`, pushed empty) and ends with
`bash tools/pipeline/task_pr.sh <id>` after CHECK passes on the task branch with `origin/sprint/NN` merged in (`main_sync.sh run`); the
job that ran CHECK writes `<work folder>/task-<id>/check-<tree id>.txt` first. `CRs/the change request` finishes under the CR commands above.

The one-time setup, Haiku's from Claude's brief: `B setup` (the lead's token); a run cut off is started again as it is and
writes nothing twice, and a refusal names the scope the token lacks. Lane 471's one move, Haiku's after that setup, on the lead's token:
`B split-stories` — exit 0 when every story was processed, 1 on a conflict or a failure (said on stderr); a second run writes nothing.

## A lane — the argue, the start, a start again

The order, and who does each step, are `CLAUDE.md` «The pipeline», the order; what each script takes is
`tools/pipeline/README.md`. These are the commands. Steps 1, 3 and 4 are Claude's own and step 2 the scout's; they need none but the register's: the row, the scout's `SCOUT.md` with the story,
the questions, and `SPEC.md` written into the lane's folder, `$WORK/L<n>/` (`WORK` as set above).

**The argue (step 5), before his yes.** One command starts Codex and the free arguers together and waits for both — Haiku
runs it from a brief that names it, or the main session itself when a message of the lead's is in the turn (`CLAUDE.md`
«Workers»):

```bash
bash "$PIPE/argue.sh" L<n> GATE<g>   # → L<n>/ARGUE-codex.md, L<n>/ARGUE-<label>.md for each free arguer that answered, L<n>/logs/argue-codex.log, L<n>/logs/argue-free.log
```

**While the free models are postponed** (`FREE_SEATS` in `tools/pipeline/seats.sh`, `postponed` since the lead's word of
2026-11-02, a work item; `on` brings them back): the same command, and Codex argues alone — `free_argue.sh` checks its inputs,
asks no free model and runs no boundary check, and its line reads `SEAT argue answered=0 asked=0 :: deepseek=not-asked(postponed
by the lead, 2026-11-02) ; …` with «free models postponed — free argue skipped». That is no last resort's sign (`asked=0`): the
Sonnet agent below argues only when Codex left no answer (`L<n>/ARGUE-codex.md` missing, `argue-codex-inline.sh`'s exit not 0).

Its last line is the argue seat's `SEAT` line — who answered, who was silent or not asked, and why. «free argue skipped»
with `asked=0` (and no word «postponed») means the boundary check refused the copy: its lines are in `L<n>/logs/argue-free.log` — read them, fix the
spec, run the command again. Labels that say `not-asked(error: …)` are not that skip but a missing input of the script: put
it in place and run it again. `answered=0` with `asked` ≥ 1 — every free arguer that was asked was silent — asks the seat's
last resort, one Sonnet agent on the real spec:

```
Agent({
  subagent_type: "general-purpose", model: "sonnet", run_in_background: true,
  description: "Lane <n> Sonnet argues, the last resort",
  prompt: "You argue the spec of Lane <n> as the argue seat's last resort: <the SEAT line>. Read <WORK>/L<n>/PROMPT_ARGUE.md
           and do exactly what it says about <WORK>/L<n>/SPEC.md — the real spec, not the copy under free/. You may read the
           files the spec names under <the gate worktree>, read only. Write your findings to <WORK>/L<n>/ARGUE-sonnet.md and
           return them whole. Edit no repository file."
})
```

**The correction (step 6).** A ruling on every finding, appended to `SPEC.md` as amendments, each rejection with its reason;
what would add something a user sees, or costs a table, a column or a new mechanism, goes into the plan for the lead
(`CLAUDE.md` «The pipeline», the order). Then the plan goes to him, in Arabic, with what the argue changed.

**The start, on his yes.** Make the lane's run from the template and start it:

```bash
python "$PIPE/lane_state.py" "$WORK" open GATE<g> "<what>" "<row ids>" [--from CR-<k>/L<m>]   # $WORK = <work>/CR-<n>; the lane is L<its Azure item's id>, printed last as «opened L<id>»
python "$PIPE/lane_state.py" "$WORK/L<n>" opened GATE<g> "<what>" "<row ids>" [--from CR-<k>/L<n> | --backfill]   # only a carry that keeps its number, an old lane's backfill, or (plain) a number taken by hand before 977: ≤ 1015 with SPEC.md or CLAIM.md
python "$PIPE/lane_state.py" "$WORK/L<n>" carried <L<m> | CR-<k>/L<m>>
python "$PIPE/lane_state.py" "$WORK/L<n>" dropped <why file under logs/>
python "$PIPE/make_lane_flow.py" GATE<g> <n> <slug> "<what the lane does, one line>" "<row ids>"
# → $WORK/L<n>/workflow.js (name lane-<n>-<slug>, description «Lane <n>: …»); refused while L<n>/ holds no SPEC.md
# The code agent is always Opus 5.5 at medium effort and the fix agent always Opus 5.5: the run's result names them in `coder` and, once a fix round ran, `fixer`
```

Then the Workflow tool, with the script `$WORK/L<n>/workflow.js` and `args: { approved: true }` — for a small fix («The
pipeline», the line under small fixes) `args: { approved: true, small: true }`: no hunt and no refute run, and the result
carries `skipped: ['hunt', 'refute']`. Without `approved: true` the run returns `{ refused: 'not approved' }` and asks no
agent. It waits for no one and returns
`{ port, cut, report, verdict, hunt, seats, failed, findings, fixed, leftForRegister, minorsLeft, fixReport, fixRounds, standing, resumedFrom, skipped, logs }`:
`port` is the merge's log, or «merge-in-gate skipped: something still stands after <n> fix round(s)»; `fixRounds` (0 to 2)
and `standing` say how the fix loop ended, and `minorsLeft` the minor and note items no round
fixed; `seats.hunt` is the hunt seat's `SEAT` line and `failed` names the seat when its
script stopped on a missing input — the run went on without it, and the gate reads it; `hunt.sonnetHunt` holds the last
resort's findings on the real files (marked `source: sonnet (last resort)`, not refuted by a Sonnet agent: they are Claude's
to check at the gate). The refute also judges each blocking item of the verifier (source «verify», its index in the verify JSON): every one it leaves standing goes to the fixer regardless of inScope, and a refuted one goes to the gate in `findings`. After the second fix, what still stands is Claude's at the gate: fix it there, reject it with its reason or register it, then a by-hand merge-in-gate (`port_locked.sh`, `lane_state.py done merge-in-gate`) or none. Every stage's text is in `L<n>/logs/<stage>-r<round>.md` — `private-git-r0.md`, `code-r0.md`,
`verify-r1.md` — with `<stage>-r<round>.json` beside it where the answer has a schema; a run that went on from a later
stage returns `null` for the texts of the stages it did not ask again (`cut`, `report`), and they are read there.

**A start again — after the PC was off, or after a stage failed.** Every stage writes one line in `L<n>/STATE.jsonl` when
it has succeeded (`tools/pipeline/lane_state.py`). Start the same lane's run again — the Workflow tool, the same script,
`args: { approved: true }` (with `small: true` when it was small), as a new run and never with `resumeFromRunId`, which
would answer the state's job from the earlier run's cache: it reads the state, asks no finished stage again, and its
result's `resumedFrom` names the stage it went on from. A run that ends on a failed stage returns
`{ stoppedAt, round, why, answer }` and writes no line for it: read `L<n>/logs/`, repair the cause, start again. A run
that returns `{ refused: 'missing log …' }` found the state naming a finished stage whose log is gone: put the file back
before anything else. A run that ends at check-status because the branch is behind `origin/main` is synced
by the main session with `bash "$PIPE/main_sync.sh" run` — again after each exit 8 (still waiting) or 6 (the listed
conflicts resolved); 4 names what still runs, 7 a protected path for the lead — and then started again the same way;
`/ipush-to-main-branches`'s own merge of `origin/main` (its step 3) is unchanged. Where a lane stands, without starting anything:

```bash
python "$PIPE/lane_state.py" "$WORK/L<n>" read   # { next, round, fixRounds, last, missing }
```

A script that a worker left running is picked up with `bash "$PIPE/run_wait.sh" wait <its log>`; `attempt: 2` (then 3 …)
beside the args changes every prompt, so a step is asked again and not answered from the tool's cache.

**When a runner job answers a message in place of running its script.** Seen on 2026-10-11: four Haiku jobs in a
row answered «lanes status ?» in place of running `cut_lane.sh`, the relay note in their prompts, and a job started later in
the same turn got the same message. A worker started in a turn that holds a message of the lead's receives it (measured five
times that day; the tool's documents describe no switch for it), and a run's script has «no step that runs a command»: every
script of a run is started by an agent. So no wording keeps a message from an agent — the note lowers the odds (it held for
the Opus coders, LL229, and not for Haiku that day), is kept, and is promised by nothing. What the kit offers in its place
is that these two steps need no worker at all: the jobs stay Haiku's, and one that stopped is the main session's to run
(`CLAUDE.md` «Workers»). It shows in the run's result — `stoppedAt` is `private-git` or `merge-in-gate`, and the `answer`
holds no `exit=<code>` line. Then, in this order:

1. read `L<n>/logs/private-git-r0.md` or `L<n>/logs/merge-in-gate-r<round>.md` (`bash "$PIPE/run_wait.sh" wait <that log>`):
   a log that holds the script's `exit=` line is the job's work done;
2. otherwise run the script once, its output to that log — `cut_lane.sh GATE<g> <n>` (a rerun on a lane already made
   changes nothing) or `port_locked.sh GATE<g> <n>`:
   `bash "$PIPE/run_wait.sh" start "$WORK/L<n>/logs/private-git-r0.md" "$PIPE/cut_lane.sh" GATE<g> <n>`;
3. write the stage's state line, as the job would have:
   `python "$PIPE/lane_state.py" "$WORK/L<n>" done private-git 0 '{"worktree":"<the lanes folder>/L<n>","work":"<WORK>/L<n>"}'` —
   the two full paths, which the retention later deletes as one pair — or, for the merge, `bash "$PIPE/export_hunt_patches.sh" <n>`,
   then `python "$PIPE/verify_port.py" <the gate worktree> "$WORK/L<n>.patch" > "$WORK/L<n>/logs/verify-port-r<round>.log"`,
   then `python "$PIPE/lane_state.py" "$WORK/L<n>" done merge-in-gate <round> '{"gate":"GATE<g>"}'`, which is refused unless
   the merge ended `exit=0` and no added line is missing;
4. start the run again: with the line written it goes on past that stage by itself. The log may be handed in the args
   too — `cut: "<the log's text>"` or `port: "<the log's text>"` — and then stands in for the job; never a retry with
   `attempt` in the same turn: the next job would be handed the same message.

A `port` handed while something still stands changes nothing: the result still says «merge-in-gate skipped».

## Stage 2 — Argue: the commands

The rules — who argues, the ten minutes, the review seats and the Sonnet last resort, 3 rounds, the spec patched with what
survives, `SOUND` / `REVIEW FAILED`, `NOT EXPANDED` — are `CLAUDE.md` «Claude decides and verifies every other model» and
«The pipeline». The prompt is `PROMPT_ARGUE.md` in this folder; it is copied into the worker's workspace and passed by a
relative path (lesson 1 and the «if a stage will not run» table say why). The argue of a lane's spec is one command,
`bash "$PIPE/argue.sh" L<n> GATE<g>` ([A lane](#a-lane--the-argue-the-start-a-start-again)): it starts `argue-codex-inline.sh` and
`free_argue.sh` (the boundary check, then `argue-free.sh` on the copy it passed) together. An argue of anything that is not
a lane's spec, when the lead asks for one, runs the same way: the text as `SPEC.md` in a folder of the work folder, and the
command with that folder's name. `argue-codex.sh` is Codex alone, by hand, reading the repository itself. The lines below
are what the scripts run:

```bash
source "$PIPE/seats.sh"   # OPENCODE_FENCE, the fence every opencode call is given; seats.sh only declares
cp "$SKILL/PROMPT_ARGUE.md" "$WS/" && cd "$WS"
# Codex. It writes its answer to the file named by -o; the prompt asks for the findings there too.
CODEX=$(ls -d "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe | head -1)
"$CODEX" exec -C "$WS" -s read-only -m gpt-6.2-sol -c 'model_reasoning_effort="high"' --skip-git-repo-check -o ./ARGUE-codex.md "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. You are in a read-only sandbox: do NOT create or write any file. Put your complete findings in your FINAL MESSAGE; -o saves it. Respond in English." < /dev/null &
# The free arguers, beside it, on the redacted copy, ten minutes each: the two starters together, both through opencode, one
# instruction naming each one's answer file (the bench's key: GROQ_API_KEY).
: "${OPENCODE_FENCE:?source seats.sh first}" && OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run -m opencode/deepseek-v4.1-flash-free "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-deepseek.md and output nothing else. Respond in English." &
: "${OPENCODE_FENCE:?source seats.sh first}" && OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run -m opencode/mimo-v2.6-flash-free "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-mimo.md and output nothing else. Respond in English." &
wait
# The bench, asked once and together: the first model when one starter gave no answer, both when neither did; a bench model
# that gives none is not replaced.
[ -s ./ARGUE-deepseek.md ] && [ -s ./ARGUE-mimo.md ] || DIRECT_CALL_EFFORT=high timeout 600 python "$PIPE/direct_call.py" groq openai/gpt-oss-120b ./PROMPT_ARGUE.md ./SPEC.md > ./ARGUE-gpt-oss.md &   # bench
[ -s ./ARGUE-deepseek.md ] || [ -s ./ARGUE-mimo.md ] || { : "${OPENCODE_FENCE:?source seats.sh first}" && OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run -m opencode/minimax-m3.1-flash-free "Read ./SPEC.md then read ./PROMPT_ARGUE.md and do exactly what that prompt file says. Write your findings to ./ARGUE-minimax.md and output nothing else. Respond in English."; } &   # bench
wait
```

`direct_call.py` refuses a Groq message above 24,000 characters (the free plan's budget) before sending it — the model is
`not-asked(over the provider's limit: too long: <n> characters, limit 24000)`, and a spec is never cut to fit; a message under
it that Groq still refuses for its size (HTTP 413, «Request too large … tokens per minute (TPM): Limit 8000», LL252) is
`not-asked(over the provider's limit: too large for groq: Limit <n>, Requested <n>)` too, never silent; when both starters were silent the seat
asks MiniMax M3.1 Flash, through opencode, in the same round. `argue-free.sh` is these four calls with the seat's bookkeeping (`seats.sh`): each
model's state in `<label>.seat`, the files of an earlier invocation removed first, and the `SEAT argue …` line last. Measured payoff of this stage across runs: geometric impossibilities, a scale factor that clipped content at wide
viewports, a rule with no resolution path, a contrast budget measured against the wrong background, and a completeness
rule that forbade the very merging it was meant to produce — all caught before a line existed. Measured cost of waiting
past the cap: one model answered in 5 minutes and the other was still silent at 20 with its process alive; the four
findings from the one that answered were all confirmed and applied, and the twenty minutes bought nothing.

## Stage 3 — Code

Who codes, what the spec names and what the coder reports: `CLAUDE.md` «Workers — who does what». What Claude checks in
the diff: «Code quality standard», «Nothing left unused», «Reuse is proved, and data access has one home». Parallel coders
only on disjoint file sets («Parallel lanes, one gate»). The coder works inside the lane's run, `tools/pipeline/lane-run.js`
([A lane](#a-lane--the-argue-the-start-a-start-again)).

## Stage 4 — Hunt: the commands

The rules — who hunts, real input first, 2 rounds, `CLEAN` / `REVIEW FAILED`, what «confirmed» means, the
boundary and the redaction rule — are `CLAUDE.md` «The pipeline», the hunt and the boundary. Measured, the reason the real
input comes first: a reader that had just passed its own unit tests showed, on three real cards, «سنة الصنع» answering with
the chassis number and «هوية المالك» doing the same — both accepted any run of digits and the chassis line was the nearest
thing with some; the same run showed a value glued to its label and a two-column card emitted in an order no list could
untangle. Four defects, one command, no worker. Two model hunts in the same session returned zero findings between them,
one after fifty-five minutes and one after eight.

**The boundary check**, run here, never by the worker (a worker's sandbox rejects reading outside its workspace and
returns nothing rather than failing loudly). No process substitution (`<(...)` fails on Windows Git Bash) and no relative
`../..`:

```bash
IDS="$WS/ids.txt"                             # REPO, SKILL and WS as set in «Set these first»
# Never write a dollar sign followed by a digit, or the word ARGUMENTS after a dollar sign, anywhere in this
# file: the skill loader replaces those with the words of the invocation before the text reaches the reader.
# This line used ripgrep's capture-group replacement, which is spelled that way, and was served as -r 'the',
# -r 'make' and -r 'new' on successive loads — collapsing 217 class names to one literal word, so the check
# below would have called a file full of project entities "clean, safe to send". sed does the job unarmed.
rg -o --no-filename "\b(class|interface|enum|record|struct) +[A-Z][A-Za-z0-9_]{3,}" "$REPO/backend" --glob '*.cs' --glob '!bin' --glob '!obj' | sed -E 's/^[a-z]+ +//' > "$IDS"
rg -o --no-filename "\b(interface|type|class|enum) +[A-Z][A-Za-z0-9_]{3,}" "$REPO/frontend/project-web/src" --glob '*.ts' --glob '*.tsx' | sed -E 's/^[a-z]+ +//' >> "$IDS"
rg -o --no-filename -i "CREATE TABLE +\"?[A-Z_]{4,}" "$REPO/deploy" --glob '*.sql' | sed -E 's/^[A-Za-z]+ +[A-Za-z]+ +"?//' >> "$IDS"
sort -u -o "$IDS" "$IDS"
rg -o -w -f "$IDS" "$FILE" | sort -u || echo "0 — clean, safe to send"
```

| Result | How to hunt |
|---|---|
| Zero matches | Send the file whole to the hunt seat's starters. |
| **Any match** | **Do not send it whole.** The excerpt of ≤50 lines goes with every line naming one deleted — `STRIP=1 python "$PIPE/project_names.py" <tree> <excerpt>`, which `free_hunt.sh` runs — and `$SPEC` only through `boundary_check.py`. |

Measured on redaction: of five findings from one redacted excerpt, **two were artifacts of the redaction** — an ellipsis
rewritten as three ASCII dots, and a header renamed to mask it; both reported as spec violations, correctly, against the
text supplied. If the changed region is a self-contained slice with no identifiers in it — a stylesheet, a pure algorithm —
extract that slice whole and send it unredacted instead.

In a lane's run the hunt is `bash "$PIPE/free_hunt.sh" L<n> <the lane's worktree>` on `L<n>/hunt/FILE.ts`, the excerpt the
verifier chose: the boundary on the spec and the excerpt, then `hunt-free.sh` on `L<n>/hunt` — the same command by hand. The
lane diffs the gate review reads come from `bash "$PIPE/export_hunt_patches.sh" <n>…`.

**While the free models are postponed** the run's hunt is
Codex Sol 6.2 on the lane's real change, with no excerpt — the same command by hand:

```bash
bash "$PIPE/hunt-sol.sh" L<n> <the lane's worktree>   # → L<n>/hunt/CHANGE.diff, excluded.txt, sol-prompt.txt, HUNT-sol.md; the SEAT hunt line last
```

The script makes the change itself — the lane's tree now against `L<n>/baseline.tree`, every `appsettings*.json`, `*.lic` and
`tools/postman/postman.settings.json` left out and named «not shown» — and sends it with the spec and `PROMPT_HUNT.md` on
stdin; Codex works read-only in the worktree, told never to open a credential file or run a git command that prints contents.
`sol=silent(…)` (`answered=0 asked=1`) asks the last resort, as for the free hunters; `asked=0` — `codex.exe not found`, `no
change to hunt`, or an error — stops a lane's run at the hunt for Claude to read. A filled `workflow.js` keeps the mode it was
filled with (`make_lane_flow.py` reads `FREE_SEATS`): to change a lane's mode, fill it again.

```bash
source "$PIPE/seats.sh"   # OPENCODE_FENCE, the fence every opencode call is given; seats.sh only declares
cp "$SKILL/PROMPT_HUNT.md" "$WS/" && cd "$WS"
# The hunt seat's two starters, GLM 5.3 Flash and Qwen 3.8 27B, started together, ten minutes each, on what the boundary check
# allows: the whole file when it came back clean, otherwise a redacted excerpt of at most 50 lines. Qwen needs GROQ_API_KEY.
: "${OPENCODE_FENCE:?source seats.sh first}" && OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE" timeout 600 opencode run -m opencode/glm-5.3-flash-free "Read ./SPEC.md then read ./FILE then read ./PROMPT_HUNT.md and do exactly what that prompt file says. Hunt the code in ./FILE, not the spec. Read nothing outside this folder. Write your findings to ./HUNT-glm.md and output nothing else. Respond in English." &
timeout 600 python "$PIPE/direct_call.py" groq qwen/qwen3.8-27b ./PROMPT_HUNT.md ./FILE > ./HUNT-qwen.md &
wait
```

A directly called model reads no files and runs nothing: everything it gets is the one message `direct_call.py` sends — the
prompt, then each file under its name. Qwen's message holds the prompt and the excerpt and **no spec** (Groq's 24,000-character limit), at its
default effort (the effort table). `hunt-free.sh` is these two calls
with the seat's bookkeeping, the `SEAT hunt …` line last; GLM 5.3 Flash is not asked when the boundary refused the spec, and
Qwen still is. Measured on the round cap (with Kimi K3, 2026-10-10): round 1 returned 5 findings, 4 real; round 2 returned 3, all false
alarms arguing its own definitions.

## Stage 5 — Workers: the call shape

Every run, push, search, database operation and translation goes to the worker `CLAUDE.md` «Workers — who does
what» names, from a self-contained brief, and Claude verifies its report the way that section says. The sub-agent call:

```
Agent({
  subagent_type: "command-runner" for a haiku command job | "lane-job" for a haiku job that needs another tool | "general-purpose" for sonnet and opus,
  model: "haiku" | "sonnet" | "opus", run_in_background: true,
  description: "<Lane n …> what it does",
  prompt: "<a brief that stands alone: paths, branch, ports, the exact command, that it must not create, edit or delete a source file,
           what not to touch, what to report — numbers, not adjectives>"
})
```

A Haiku command job starts as `command-runner` — Bash and Read only, no `CLAUDE.md` (a work item, 2026-11-21: one command started at 5,542
tokens with Bash only, against 12,589 as `lane-job` and the lane's LEAN list); a job that needs another tool, such as the browser
pane, starts as `lane-job`. Its message still names every prohibition the job needs.

## Stage 6 — Gate: the commands

The gate review, the eleven steps, their order and what each one decides are `CLAUDE.md` «The pipeline», the gate; the gate worktree and
merge-in-gate are «Parallel lanes, one gate». A lane's private Git is made from the gate with `tools/pipeline/cut_lane.sh`, and the lane is merged back by its
run's merge-in-gate phase, with `port_locked.sh` (`port_lane.sh` under the gate's merge lock, never alone) — by hand too: a fix
round is `port_locked.sh` with its third argument, the lane's `merged.tree` — checked with
`verify_port.py` on the lane's patch from `export_hunt_patches.sh`, the same patch the gate review reads; `merge3.sh` merges a patch file by file and `fix_usings.py` adds the usings a
merge-in-gate's build reports missing — each one's arguments and who runs it are `tools/pipeline/README.md`. A merge-to-my-local-branch
(`merge_to_my_local_branch.sh GATE<n>`) that stopped and was finished by hand is recorded, once Claude's note `GATE<n>/main-resolved.md` in
the work folder says «resolved by hand», holds the verification's `summary:` line and maps each missing line it lists as
`missing: <file>: <the line> => <what replaced it>`, with `bash tools/pipeline/main_resolved.sh GATE<n> <work folder>/GATE<n>/main-resolved.md`. The commands:

```bash
dotnet build   # or: npm run build | node --check "$FILE"   — the command named in the spec's RULES
dotnet test    # or: npm test — the tests the spec's RULES name, not just the worker's own (the gate runs test_select.py's selection, CHECK the full suite)
git status --porcelain   # anything beyond the allowlisted path is a scope violation
rg -n "overflow\s*:\s*(hidden|clip)|display\s*:\s*none|visibility\s*:\s*hidden|aria-hidden" "$FILE"   # step 4
# step 5: navigate, wait for a painted frame and for every transition to end, then computed styles + getBoundingClientRect
```

Step 3, the merged diff's `.cs` files: read `.claude/skills/analyzing-dotnet-performance/SKILL.md`, then
`.claude/skills/optimizing-ef-core-queries/SKILL.md`, before those files — each opens with «the project's amendments», which win over
the rest of it, and each anti-pattern either one points to is a lead until the gate review confirms it in the real code.

Step 7, where else this lives:

```bash
# the shape you replaced must exist nowhere but the shared file
rg -n "<the old markup / the old helper / the old constant>" frontend backend --glob '!node_modules'
# and nothing may be defined twice
rg -n "^(export )?function ComponentName" frontend/project-web/src   # expect exactly one hit
```

Step 8, every class name a component asks for is defined somewhere:

```bash
# --no-filename matters: without it the paths themselves are read as class names and every run is noise.
# The sed/tr pair splits "row wrap small" into three names rather than matching the first word of it.
rg -o --no-filename 'className="[^"{]+"' <the changed files> \
  | sed 's/^className="//; s/"$//' | tr ' ' '\n' | rg '^[a-z][a-z0-9-]{2,}$' | sort -u > /tmp/used.txt
while read c; do rg -q "\.$c\b" frontend/project-web/src --glob '*.css' || echo "NOT DEFINED: $c"; done < /tmp/used.txt
```

Utility names a framework generates are expected misses. Measured on the run that produced this check: **two** undefined
classes in one file — `form-grid`, the one that was reported, and `col` beside it, which nobody had noticed and which meant
its `gap` had never applied; the real class was `.stack`, used thirteen times elsewhere. The first version of the command
missed both, because it printed file paths as class names and drowned them.

Step 9, nothing written for this machine (the classification table of the hits is `CLAUDE.md` «Built once, configured per
environment» and `docs/RULES-RATIONALE.md`):

```bash
rg -n "localhost|127\.0\.0\.1|[0-9]{1,3}(\.[0-9]{1,3}){3}|[A-Z]:\\\\" backend frontend \
  --glob '!node_modules' --glob '!*.json' --glob '!*.svg' --glob '!*/dist/*' --glob '!*/obj/*' --glob '!*/bin/*'
```

Running it the first time returned seven hits, one of which was a real violation: the CORS fallback and the two
design-time connection strings pass (configuration wins, nothing dials them); the `web.config` drive-letter path is the IIS
deployment file itself; the dev-server proxy to `localhost:5310` is never shipped; the operator link hard-coded to
`http://localhost:5601` in a component was the violation; and a fallback connection string carrying `Password=…` literally
passed only because reading the code proved the method builds an EF model for the migration tool and never opens a
connection — leave a comment at such a line so the next grep answers itself. Exclude `*.svg` or the decimal numbers in
path data drown the result.

Step 10, tier placement — both must return nothing:

```bash
find backend -type f \( -name "*.html" -o -name "*.css" -o -name "*.js" -o -name "*.ts*" \) | grep -v "/obj/\|/bin/"
find frontend -name "*.cs" -not -path "*/node_modules/*"
```

Step 11, the vulnerable-package check — on the developer's PC and `Local` only, the one command here that reaches
the internet (`CLAUDE.md` «Nothing needs the internet», where it is one of the four named sends); the script refuses any
other environment with exit 2, and what it sends is the package list and nothing else:

```bash
bash "$PIPE/vuln_check.sh" Local "$WORK/<gate folder>/vuln"   # two summary lines; exit 0 = no vulnerable package, 1 = one named or no answer
```

Its outputs (`vuln-dotnet.json`, `vuln-npm.json`) and the packages they name (`vuln-packages.txt`) are in that folder; the
two summary lines go in the gate's report.

## The start of a CR — the retention

The rule — a merged lane older than one month is deleted, its private worktree and its folder; an unmerged one is kept and
listed for the lead — is `CLAUDE.md` «Parallel lanes, one gate». At the start of every CR, after the next branch, Haiku runs
it on Claude's word:

```bash
python "$PIPE/retention.py"           # one line per lane and gate: name, age in days, merged or not, DELETE or KEEP — nothing is touched
python "$PIPE/retention.py" --apply   # the same lines, then each DELETE removed; the last line: deleted, kept, failed
```

Read the first run's lines before the second is asked for, and give the lead its closing list — «older than a month, not
merged». The script removes a worktree's `node_modules` junction as a link and counts the main tree's packages before and
after; exit 3 means that count changed and it stopped.

## Lessons of failed runs

The caps on silence (five minutes for a worker, ten for an arguer or a hunter, never polled) are `CLAUDE.md` «Claude
decides and verifies every other model» and «Workers». The rest is tool know-how:

1. **Long prompts go in a file**, never as a command argument. Inline prompts are silently truncated and the model
   answers a question it never received. Cost three separate failures. Copy the file into the worker's workspace and
   pass a relative path — see Stage 2.
2. **Measured, the reason the gate waits for paint and for transitions** (`CLAUDE.md` gate step 5): `getBoundingClientRect`
   before the first rAF tick returns pre-layout positions — everything stacked at the origin — three false alarms in one
   session; setting `location.hash` and reading the result in the same script reads the value from before the event
   fired; two rAF ticks plus 60ms is not enough for a 180ms `transition` — a switch whose off state reads 4.28:1 settled
   reported 1.81:1 mid-travel, and a theme swapped in the same synchronous block returned the *other* theme's tokens.
3. **Effort flags are not validated.** `opencode run --variant <anything>` accepts `xhigh`, `max`, `banana` — silently,
   with no error and no effect. Nothing will ever tell you the value was wrong, so the effort table is the only source of
   truth. A successful run is **not** evidence the effort applied. This has already produced two wrong claims: `max`
   reported as working on Muse Spark, and `xhigh` passed to MiMo.
4. **Token budget applies to direct API calls only.** `opencode run` has **no `--max-tokens` flag**. When calling NVIDIA
   or OpenRouter directly, pass `max_tokens` of 8000+ for reasoning models or they fill `reasoning_content` and never
   write an answer, and the response looks empty. GLM 5.3 and Nemotron 550B both fail this way (NVIDIA build left the kit on 2026-10-21; kept as history). The kit's `direct_call.py`
   sends `max_tokens` 16000 and counts only `content` as an answer: thinking text alone is an empty answer, the seat falls, and the
   thinking is never written to an answer file (2026-10-10: GLM-5.3 and Apodex returned thinking only).
5. **Verify a model is live before trusting any catalogue.** `OPENCODE_DISABLE_EXTERNAL_SKILLS=1 OPENCODE_CONFIG_CONTENT="$OPENCODE_FENCE"
   opencode run -m "$M" "Reply with exactly: OK"`. A non-empty
   `OK` means live. The bundled registry is stale — it has listed models that were EOL, models that do not exist, and
   models named `-free` that are not free.
6. **Windows paths in Git Bash lose backslashes** — `\test3` becomes a tab, `\a` a bell, `\b` a backspace. Use forward
   slashes, or the file tools. This applies to `printf` too; it ate `%LOCALAPPDATA%\agy\bin` into `%LOCALAPPDATA%gyin`.
7. **Kimi K3 rate-limits hard** on NVIDIA's free tier. Excellent when it answers — it once predicted, from spec text
   alone, the exact defect that later appeared in the build — but not dependable enough to be primary. Measured
   2026-10-10 as a hunter on NVIDIA build: the prompt and a 4,943-character excerpt **without the spec** — 200 s, «CLEAN»;
   with the whole spec (52,803 characters) — HTTP 504 at about 300 s, three times, streamed or not (NVIDIA build left the kit on 2026-10-21; kept as history).
8. **Run every command in this file before trusting it.** Three model review rounds all declared the Stage 4 boundary
   check sound; it was broken twice over. Models read commands, they do not execute them. Only the gate runs things,
   which is why the gate outranks every model opinion.
9. **Have workers write findings to a file, not stdout.** Terminal capture truncates, and a truncated review looks like
   a short one. Then read the file.
10. **A skill file is only loaded if it is named `SKILL.md` and starts with YAML frontmatter** containing `name:` and
    `description:`. Three of this file's four sources had neither and had never once been loaded.
11. **A direct call is streamed.** NVIDIA's gateway drops a connection that has said nothing for about 300 s (HTTP 504 at
    302–303 s, 2026-10-10), and an unstreamed read met its own 180 s time-out first. Streamed, the connection speaks from the
    model's first word — which does not help a model that needs longer than that to begin (lesson 12). `direct_call.py`
    always streams, and `DIRECT_CALL_IDLE_SECONDS` (180) is the longest silence it allows (NVIDIA build left the kit on 2026-10-21; kept as history).
12. **A hunter on NVIDIA build gets no whole spec.** With the spec in the message Kimi K3 and GLM-5.3 both met the 504 before
    their first word; with the prompt and the excerpt alone Kimi answered in 200 s. So `hunt-free.sh` gives Kimi
    `PROMPT_HUNT.md` and `FILE.ts` only (the rule's one exception: `CLAUDE.md` «Claude decides and verifies every other model») (NVIDIA build left the kit on 2026-10-21; kept as history).
13. **opencode needs no lock.** opencode 1.18.30 ran six at once with no lock, busy or limit line in any log (2026-10-10:
    four small runs started together all answered in 11–26 s; of six hunt-sized ones Muse Spark answered 3 of 3 in
    147–433 s, and MiMo's three ran out their ten minutes — as MiMo alone did on the same job, so that is its own pace).
    The seats' models therefore start together, and lanes do not wait on each other for them.
14. **The private-git step takes a lock.** Four `git worktree add` started at once gave «packed object … is corrupt» once (2026-10-10,
    transient): every gate's worktrees share one object store, so `cut_lane.sh` makes one lane's private Git at a time (`take_lock`). The
    step also takes the gate's merge lock for its snapshot: a lane whose private Git was made during another's merge-in-gate held 322 of the gate's 365
    paths.
15. **A rate refusal is read from the provider's own code, never from a link.** 2026-10-10: Groq's ordinary refusal — code
    `rate_limit_exceeded`, type `tokens`, «Please try again in 16.8375s» — carried the word «billing» only inside its upgrade
    link, and the word match silenced GPT-OSS at once where 17 s would have answered. `direct_call.py` now reads the
    body's `code` and `type` first, reads the words only when neither names a kind and never inside a link, and waits what
    the provider asks.
16. **A runner job can answer a relayed message** in place of running its script (2026-10-11, LL246: four Haiku jobs of the
    private-git step, the note in their prompts). The run's result then holds no `exit=` line, and the main session runs the
    script and writes its state line — «When a runner job answers a message in place of running its script», under «A lane».
17. **«script-exit=0» is not a script's success.** `run_wait.sh` appends the exit code of the script it started, and
    `port_locked.sh` ends 0 after printing `exit=1` for a merge with a conflict. The run reads a script's own `exit=0` line,
    and `lane_state.py` writes a merge-in-gate line only on that line and on `verify_port.py`'s summary.
18. **`verify_port.py` counts a removed line as «still present» when the same text stands elsewhere in the file.** Measured
    2026-10-12 on the change request's own merge, fully applied: 69 of 2,829 removed lines, 32 of them a lone brace. So the count of added
    lines missing proves a merge and the other count is read, not obeyed.
19. **opencode's shell asks for a folder outside its own only on some commands.** opencode 1.18.30 asks `external_directory`
    for `cd`, `rm`, `cp`, `mv`, `cat` and a few more, never for `ls`, `find` or `grep -r` — so a free model's
    `ls -la .. && ls -la ../..` ran, and the names of the CR work folder's files reached it. Every opencode
    call now carries the fence (`OPENCODE_FENCE` in `seats.sh`, given as `OPENCODE_CONFIG_CONTENT`): it denies the shell
    outright, the web, sub-agents and skills, and keeps every read and write inside the seat's folder. opencode's refusal lists
    every rule of the permission to the model, and its skill discovery adds an allow per skill folder it finds
    (`~/.claude/skills/…`, `~/.agents/skills/…`), so the run turns the discovery off with `OPENCODE_DISABLE_EXTERNAL_SKILLS=1`.

## A small finding
A lane fixes it itself and opens no register row — the rule is `CLAUDE.md` «Every task is registered first» (a small finding is fixed where it is found). A small lead met while the spec is written goes into the spec as a numbered step of the lane, with its file and its test; one the hunt leaves standing is fixed in the lane's fix round («The pipeline», the order, step 14).

## If a stage will not run

| Symptom | Cause | Fix |
|---|---|---|
| Worker returns instantly with no findings | it was asked to read outside its workspace and auto-rejected | copy the prompt in, pass a relative path |
| A worker reports success and the result is not there | its brief lacked the path, the branch or the port, and it worked somewhere else | put every path and name in its brief; verify with `git rev-parse`, `curl`, a row count — never re-run a git sequence or a deploy on a void report, it is not idempotent |
| The worker reports a server healthy and the port is dead | it started the server inside a session's process tree (attached, or with `Start-Process`), and the tree ended with the worker or the session (the API on 5310, twice, 2026-11-12/13: its log ended mid-run with no error) | the Haiku brief starts it through WMI (`Invoke-CimMethod Win32_Process Create`, CLAUDE.md «Running locally»), from a stable folder (`<root>/the project\run\api-5310`, in the workspace's `run` folder, wherever `KIT_WORK` puts the work root), with a hidden window (`ProcessStartupInformation` = `New-CimInstance -ClassName Win32_ProcessStartup -Property @{ ShowWindow = [uint16]0 } -ClientOnly`) — a visible console window closed by hand took the API with it (2026-11-13); verify the port, `/health`, that its parent chain reaches `WmiPrvSE.exe`, and that the `cmd.exe`'s `MainWindowHandle` is 0 |
| The worker is silent for five minutes | queued, stuck or reading too much | drop it, do the step here, say so in one clause |
| `opencode.exe` "not compatible with this version of Windows" | the binary is **0 bytes** — truncated install | close every running OpenCode, then `npm install -g --allow-scripts=opencode-ai opencode-ai` |
| `codex: command not found` | the CLI is bundled with the desktop app under a build-numbered folder and is not on PATH | glob `$LOCALAPPDATA/OpenAI/Codex/bin/*/codex.exe`; the folder moves with every app update |
| Codex writes nothing to the `-o` file | it answered on stdout only, or the cap cut it | read `$OUT.log`; a silent ten minutes is a drop, said in one clause |
| The `-o` file says only *"Couldn't write … read-only sandbox"* | the prompt told Codex to write its findings to a file; `-s read-only` forbids that, so it spent its final message apologising and the findings were lost | tell it to put the findings in its **final message** and never to write a file — `-o` saves the final message. Measured 2026-09-23: one full argue round lost this way |
| `EBUSY` on reinstall | a running OpenCode holds the binary | close it first |
| Model replies in Arabic unprompted | the account language | add "Respond in English." to the prompt |
| `ProviderModelNotFoundError` | stale registry | lesson 5 — ping before relying |
| A seat's line says `not-asked(NO KEY: … is not set — … is not asked)` | the provider's key is in neither the process nor the user's variables | set the Windows **user** variable (`GROQ_API_KEY`; `docs/DEV-SETUP.md`) — `NVIDIA_API_KEY` was the other key until NVIDIA build left the kit on 2026-10-21 (kept as history); the developer sets his own, and no key is ever typed into a command |
| A seat's line says `gpt-oss=not-asked(too long: … characters, limit 24000)` | the composed message is over Groq's free budget; `direct_call.py` never cuts a spec | expected, nothing to fix — when both starters gave no answer the next bench model, MiniMax M3.1 Flash, is asked in the same round; the bench is asked once, so with one silent starter nothing replaces GPT-OSS |
| A seat's line says `not-asked(error: …)` for every label, `answered=0 asked=0`, and the result's `failed` names the seat | an input of the script is missing — the reason says which (`no SPEC.md`, `no FILE.ts`, `no folder`, `no work folder`, `usage` …); it is an error, not the boundary's skip | read the step's log (`L<n>/logs/argue-free.log`, `L<n>/logs/hunt-r<round>.md`), put the input in place, and ask the step again — the argue with `argue.sh`; the hunt's line is the gate's to read, the run went on |
| The run returns `{ stoppedAt, round, why, answer }` | a stage's agent, its command or its state line failed, so the stage is not done and no later stage was asked | read `L<n>/logs/` and the `answer`, repair the cause, and start the run again with `approved: true`: it goes on at that stage |
| The run returns `{ refused: 'not approved' }` | it was started without `approved: true` — the lead's yes, recorded by the main session | start it with `args: { approved: true }` once he has said yes; nothing was asked |
| A seat's line says `silent(… HTTP 429 …)` | the provider asked for a wait longer than the cap has left, or refused 20 times, or named payment — the last is never asked twice (`CLAUDE.md` «The pipeline», the boundary) | none for the seat: its next model is asked, as for any silent model |
| `HTTP 504` at about 300 s from NVIDIA build | the message is too large for that model: the gateway gave up before its first word | send less — a hunter gets the prompt and the excerpt without the spec (lesson 12); the seat falls as for any silent model (NVIDIA build left the kit on 2026-10-21; kept as history) |
| A script ends `exit=9` — «… lock not taken … (held by …)» — and no such private-git step or merge is running | a killed script left its lock folder behind: its exit never ran | make sure nothing of that owner runs (the text after «held by» names it), then remove the lock folder and its `.owner` file by hand — in the lanes folder, `cut.lock`, `<gate>.port-lock` or `main.port-lock` |
| Build fails with a file-lock error | the app is running and holds its own DLL | stop it, build, restart |
| **A verification tool refuses or disappears mid-session** — the browser pane, a device, a preview | usually a permission state or a classifier, not the action; retrying the same call hits the same refusal | do not retry it and do not stall; reason from the source and report the step `UNVERIFIED` in the shape `CLAUDE.md` «When rules conflict…» gives |

## Explainer graphics — the method

When a graphic is owed, its limits (one concept, fifty words, Arabic and English on separate lines, no copyrighted
characters) and how it is rendered are `CLAUDE.md` «Answers». This is the method, merged from the `explainer-graphic`
skill (its v2, the lead's edit of 2026-09-23), which is no longer separate. It is not for a diagram of what the system
already is — that is a drawing of a fact, and this is an argument made out of an analogy.

### Step 1 — find the analogy before anything else

| Category | Example analogies | Best for |
|---|---|---|
| Everyday life | Kitchen, closet, mailbox, filing cabinet, remote control | Organisation, storage, interfaces |
| Jobs and roles | Receptionist, translator, librarian, bouncer, air-traffic controller | Routing, filtering, managing |
| Construction | Blueprint, foundation, scaffolding, plumbing, wiring | Architecture, infrastructure |
| Cooking | Recipe, ingredients, oven, blender, mise en place | Processes, combining inputs |
| Sports | Playbook, coach, referee, training camp, relay race | Strategy, teamwork, hand-offs |
| Gaming | Skill tree, inventory, quest log, respawn, power-ups | Progression, upgrades, systems |
| Nature | Root system, beehive, food chain, ecosystem, seasons | Networks, hierarchies, cycles |
| Familiar products | Swiss army knife, streaming queue, GPS navigation | Multi-tool, curated content, routing |

An analogy qualifies only if **it clicks in under three seconds**, a ten-year-old follows it, it maps cleanly onto
**at least three** parts of the concept, and it is fresh rather than tired. If a major part does not map, the analogy
is wrong — change it rather than forcing the part. Universal, never niche; the simple one over the clever one.

### Step 2 — map it, in a table

| Real concept | Analogy equivalent | Visual element | Why the mapping works |
|---|---|---|---|
| Part 1 | Analogy part | What to show | Connection |
| Part 2 | Analogy part | What to show | Connection |
| Part 3 | Analogy part | What to show | Connection |
| Part 4 | Analogy part | What to show | Connection |

Every important part of the concept must map naturally. Four rows is the usual size.

### Step 3 — choose the layout from what the content is

| Layout | Structure | Best for |
|---|---|---|
| Split panel | Two halves side by side | Comparisons, before and after, concept versus analogy |
| Circular flow | Elements in a circle with arrows | Cycles, feedback loops, recurring processes |
| Stacked steps | Vertical sequence | Processes, hierarchies, funnels |
| Comparison grid | 2×2 or 3×3 cards | Feature comparisons, category breakdowns |
| Before and after | Old way on the left, new way on the right | Transformations, upgrades, improvements |
| Pyramid | Layers building from a base | Foundations and priority levels |
| Hub and spoke | Central element with branches | One-to-many relationships and ecosystems |
| Timeline | Left-to-right progression | Evolution, history, sequential steps |

Not from what looks good: the layout is the content's.

### Step 4 — the graphic's brief, complete only with all of this

- **Title** — one punchy line, **eight words or fewer**.
- **Canvas** — social post 1080×1080 · infographic 1080×1920 · slide 1920×1080 · blog graphic 800×1200. Inline in
  the chat, the slide ratio, drawn to the pane's width.
- **Palette** — five hex colours: background, primary, accent, main text, secondary text. Inline, these are the
  theme's CSS variables, not literal hex.
- **Layout description** — the placement and relative size of every major element on the canvas.
- **Sections** — for each: a label · an analogy visual (a specific drawable scene or object) · the real meaning ·
  a text overlay of one or two short lines · one icon or emoji.
- **Connection lines** — style (solid, dashed, curved, dotted), colour, an optional label, the direction of flow.
- **Key insight callout** — one highlighted sentence with the main takeaway, visually distinct by size, weight,
  colour or border.
- **Image-generation prompt** — where an image tool exists, a production-ready prompt naming composition, style,
  palette, dimensions or aspect ratio, required objects, typography constraints, and «no unnecessary empty space».

### Output, when the graphic is the ask

In this order: 1 the chosen analogy and one sentence of rationale · 2 the mapping table · 3 the layout and why ·
4 the complete brief · 5 the final on-graphic copy with its word count · 6 the image-generation prompt · 7 the
accessibility alt text. Beside a closing answer, the graphic alone is returned and the answer keeps its three parts.

## Codex — where it is and how it is called

What Codex does and never does, its model and flags, its cap and what it may read are `CLAUDE.md` «Claude
decides and verifies every other model», «Workers — who does what» and «The pipeline» (the boundary). The mechanics:

- **Where it is.** The desktop app's bundled CLI, not on PATH: `%LOCALAPPDATA%\OpenAI\Codex\bin\<build>\codex.exe`. The
  `<build>` folder changes with every app update, so glob it rather than writing it down —
  `ls -d "$LOCALAPPDATA"/OpenAI/Codex/bin/*/codex.exe | head -1`. Measured 2026-10-05: `codex-cli 0.160.0` pinged `OK`
  on `gpt-6.1-sol` (2026-09-21: `0.155.0-alpha.9.2`, `OK` in 10 seconds).
- **The command.** Non-interactive is `codex exec`; `-C` sets the working directory, `-s` the sandbox (`read-only` for
  every review, `workspace-write` for a task, `danger-full-access` only when a task must reach outside the workspace),
  `-o` writes its last message to a file, `--skip-git-repo-check` lets it run in a scratch folder. Approval flags belong
  to the interactive command and are not passed to `exec`. Its review of the whole solution is under `docs/reviews/`.

## Model roster, verify before trusting

| Model | Max effort | Seat (the rule: `CLAUDE.md`, the review seats) and measured |
|---|---|---|
| Codex Sol 6.2 `gpt-6.2-sol` | run at `high` (Sol 6.2 from 2026-11-20; `high` from 2026-10-05; `gpt-6-astra` at `medium` from 2026-09-28 before) | Argues every lane's spec, in no seat, before the lead's yes; reads the repository itself (a paid account, so the free-model boundary does not apply); does not hunt since 2026-09-23 — except while the free models are postponed (2026-11-02): it hunts the lane's real change in the run (`hunt-sol.sh`) |
| `opencode/mimo-v2.6-flash-free` | none | **Argue starter**, through `opencode`. Successor of `mimo-v2.5-free`, which is gone (`ProviderModelNotFoundError`, 2026-09-22); the "sharpest free model" measurement was v2.5's, and v2.6's first argue round exited 0 with no file |
| `opencode/deepseek-v4.1-flash-free` | none passed (its default; it offers `low` · `high` · `max`) | **Argue starter** since 2026-10-17, through `opencode` — the lead's choice after NVIDIA build's first starter answered 503, 404 or empty; 200,000-token context; 2026-10-17: answered the test in 19 s and found 4 of 4 planted defects of a generic spec in 10 s; opencode Zen's page says its provider keeps no data and does not train on it |
| `openai/gpt-oss-120b` (Groq's free plan, `direct_call.py`) | `high` | **Argue bench**, first; 2026-10-10 at high: 23 s on 20,221 characters, four findings in the prompt's shape; a message of at most 24,000 characters (about 8,000 tokens a minute, 200,000 a day); a message Groq refuses for its size (HTTP 413) is not-asked |
| `opencode/minimax-m3.1-flash-free` (MiniMax M3.1 Flash) | none passed (its default, no `--variant`) | **Argue bench**, second, since 2026-10-21: 205 s, 6 of 7 planted gaps — the lead's choice after a test of three free models |
| `nvidia/nemotron-3-super-120b-a12b` — left the argue bench 2026-10-21: NVIDIA build answered 404 for this account | — | — |
| `opencode/glm-5.3-flash-free` (GLM 5.3 Flash) | none passed (its default; it offers `low` · `high` · `max`) | **Hunt starter** since 2026-10-19, through `opencode`, ten minutes — the lead's choice after a test of three free models; 200,000-token context; 2026-10-19: a 51-line generic test file with six planted defects, at its default effort, answered in 41 s and found 6 of 6 |
| `qwen/qwen3.8-27b` (Groq, `direct_call.py`) | its default (none passed) | **Hunt starter** since 2026-10-15 (the lead's choice after Kimi K3's HTTP 410); the prompt and the excerpt, no spec; 6 s on a 50-line excerpt. Kimi K3 (`moonshotai/kimi-k3`, NVIDIA build) held the seat until 2026-10-15 |
| Sonnet 5.5 sub-agent (`model: "sonnet"`) | none to pass | **Last resort of both seats**, only when a free model of the seat was asked and none answered: the argue of the real spec (Claude starts it — «A lane»), the hunt of the lane's real files (`lane-run.js`); while the free models are postponed, the argue only when Codex left no answer and the hunt only when Sol was asked and silent |
| `opencode/nemotron-3.5-lightning-free` | none | Cheaper second opinion |
| `nvidia/deepseek-ai/deepseek-v4-pro-0813` | `max` | Generation when reachable; slow — exceeded 150s on a one-word ping (NVIDIA build left the kit on 2026-10-21; kept as history) |

---

# PART 2 — WHAT THE OUTPUT MUST SATISFY (pointers)

Every standard that this file used to carry is a section of the repository's `CLAUDE.md`; nothing is restated here.

| Former section here | Now |
|---|---|
| The authority split — one list, not three | «The authority split», «Logic lives in the logic layer only», «The screen offers exactly what the server accepts» |
| Where a file lives | «Where a file lives» |
| Every table has its own Id | «Database schema», rule 5 |
| One approach, never two | «One approach, never two» |
| One concept, one source of truth (incl. a shared shape is a component) | «One concept, one source of truth» |
| Nothing in the code simulates | «No simulation in the code» |
| An integration and its mock move together | «An integration and its mock move together» |
| Reference data is seeded | «Reference data is seeded» |
| Built once, configured per environment | «Built once, configured per environment», «Repository hygiene» (the committed `appsettings*.json` decision), «Nothing needs the internet» |
| The response contract, banned fields, the correlation header, the self-documenting API | «API responses» |
| Errors, the status map, `details` | «Errors» |
| Pagination | «Performance», «API responses» |
| DTOs and data access | «API responses», «Reuse is proved, and data access has one home» |
| Database, caching | «Performance», «Caching» |
| Async, concurrency, background work, offline | «A request happens more than once», «Code quality standard» (design) |
| External integrations, frontend, budgets and regression, anti-patterns, performance versus security, review before done | «Performance» |
| Logging, audit, observability | «Technical logs and business audit are two things», «Errors» |

---

# PART 3 — Conflicts resolved (history of the 2026-09 merge)

Each row: what the sources said, which won, why. Rows 1–6 are source-versus-source or source-versus-system on the
response contract; rows 7–10 are a source asserting something about the system that is not true. The rule each row
settled is in `CLAUDE.md` now; the row stays as the record of the decision.

| # | The disagreement | Winner | Why |
|---|---|---|---|
| 1 | API-standard returns `totalCount`; the system returns `count` | **`count`** | Renamed across the whole system on request; the entity, the client and the repository's own `CLAUDE.md` all say `count`. A standard that names a field the code does not have is worse than no standard. |
| 2 | API-standard uses `SCREAMING_SNAKE` codes (`DECLARATION_ALREADY_SUBMITTED`); the system uses two letters and five digits (`CF00007`) | **two letters + five digits** | The format is enforced by a test that fails the build on a duplicate, a malformed code, a prefix disagreeing with its category, or a gap in the numbering. The examples in the source were illustrative and were never the real catalog. |
| 3 | API-standard's `details` is `{ field, code, message }`; the system's is `{ field, message }` | **`{ field, message }`** | The per-field `code` was never consumed — the error's own code already identifies the rule. An unused field is a field that can drift. |
| 4 | API-standard says an application `code` "should only exist when it adds information beyond the HTTP status"; the system puts a code on every error | **every error carries a code** | The code is the provenance and the only thing published. Support quotes it. Making it conditional means the one failure someone phones about is the one with nothing to quote. |
| 5 | API-standard says a correlation id "may be returned or provided through a header"; the system bans it from the body and mandates the header | **header only, always** | "May" produced two places to look. A body field also has to be added per response type; a header is set once in middleware and cannot be forgotten. |
| 6 | Performance standard says "APIs must return only what the client needs" while the client/server standard encourages the client to sort and filter | **both, at their own scope** | The server filters for *authorization and page bounds*; the client sorts and filters *within the page it already holds*. These were never in conflict, only stated at different altitudes. |
| 7 | Performance standard says "Use **Elsa Workflows** for workflow orchestration" | **the system's own workflow engine** | Verified: Elsa is not referenced in any project file. The system has its own engine under `Project.Logic/Workflow`. The rule that survives — do not confuse workflow orchestration with background job execution — is kept; the product name is dropped. |
| 8 | Performance standard lists **Redis** as a cache layer | **in-memory cache, or Redis** | Verified: `Cache:Provider` is `Memory` (`IMemoryCache`) or `Redis` — `StackExchange.Redis` referenced by `Project.Cache` alone. The caching *rules* (TTL, invalidation, ownership, failure behaviour) are kept and apply to whatever the layer is. |
| 9 | Performance standard says "**Oracle** is a critical performance boundary" | **Oracle, in the data layer** | The system runs on Oracle alone (the lead, 2026-12-02), and a repository rule keeps engine-specific SQL, store types and error numbers inside the data layer. |
| 10 | Performance standard names a specific legacy integration by an old product name | **"the legacy system"** | Renamed across the documentation in a prior change. The integration rules are unchanged. |
| 11 | Process standard said a push is agy's job, and also that "the irreversible one is the user's call" — read as leaving the command to Claude | **the user's yes gates it; who types it does not matter** | Corrected twice in one day. The approval is the safeguard; who types the command is not a safety property. Row 12 finishes the thought. |
| 12 | This file said "ops is agy's without exception"; every session since had run ops directly | **optional, with a disclosure** (superseded 2026-09-25 by the Haiku/Sonnet roster in `CLAUDE.md` «Workers») | Measured: seven consecutive agy runs ended in a print timeout with a void report, and the next session invoked agy **zero times in fifteen work turns** under a rule that called it compulsory. A rule nobody follows devalues the rules beside it. |
| 13 | Codex was required in both argue and hunt, and the roster says argue and hunt must be different models | **Codex argues; it stopped hunting on 2026-09-23** | the lead's decisions of 2026-09-21 and 2026-09-23. A second reviewer beside it is what keeps a spec from being hunted only by the model that argued it. |
| 14 | Stage 3 said the code is never delegated; the lead asked for the low rows to be built by Opus 5.5 | **every lane is coded by the Opus 5.5 coder, any priority, from Claude's spec, under Claude's review at every step** (since 2026-09-25; the low-rows-only split of 2026-09-23 is gone) | the lead, 2026-09-23 night: *«ask Opus 5.5 to work on the low issues in the backlog and you dive in at every step»*, widened 2026-09-25 with the parallel lanes. |
| 15 | The closing-answer shape says three parts «and nothing else»; the lead merged the explainer-graphic skill in so that explanations come with a graphic he can understand later | **three parts of text, plus a rendered graphic when the answer explains a mechanism** | the lead, 2026-09-23 night. The shape exists to stop prose from growing; a widget beside it is not prose, and its own limits keep it from becoming the fourth part by another name. |
| 16 | This file carried every rule of the pipeline and of the output beside `CLAUDE.md`, and the two had drifted (A/B/C severities, `gpt-6-astra`, `dotnet user-secrets`, "mandatory in hunt") | **rules in `CLAUDE.md` only; this file keeps commands, tools, know-how and history** | the lead, 2026-10-08: *«take whatever is rules from it and put it in the rule file; keep the skill for other matters»*, and no duplication. |

# PART 4 — Where each source section lives now

Every numbered section of every source (the many-agents process, the performance standard, the API-response standard,
the client/server standard, the explainer-graphic skill) was merged into this file in 2026-09 and is locatable; on
2026-10-08 the rules moved on to the repository's `CLAUDE.md`. By source:

- **Process source** (many-agents): roster, who runs which tool, stages 0–6, register, caps → `CLAUDE.md` «Workers — who
  does what», «Claude decides and verifies every other model», «Every task is registered first», «Parallel lanes, one
  gate», «The pipeline»; be concise → «Answers»; operating priority, understand in two stages → «The pipeline»; set
  these first, effort, rules earned from failures, if a stage will not run, model roster → Part 1 of this file; boundary →
  «The pipeline» (the rule) and Stage 4 here (the command).
- **Performance source** §1–27 → `CLAUDE.md` «Performance» (principles, feature analysis, API design, database, ORM,
  pagination, frontend, large tables, dashboards, budgets, testing, regression, AI coding rules, anti-patterns,
  performance vs security, mandatory review, final principle), «Caching», «A request happens more
  than once», «Technical logs
  and business audit are two things» (§17 memory, §18 logging, §19 audit vs logging, §20 observability), «An integration
  and its mock move together» and «Performance».
- **API-response source** §1–26 → `CLAUDE.md` «API responses» (principles, no `isSuccess`, `code` not `statusCode`, no
  controller/action, pagination metadata and performance, success response, errors separate, correlation, HTTP is the
  primary contract, DTO rules, no architecture theater, final standard), «Errors» (error contract, business and technical
  errors, unhandled exceptions, the status map, `details`), «The authority split» (security rule, no duplicated work, AI
  decision rule), «Performance» (performance requirement, compliance and precedence).
- **Explainer-graphic source** (the cowork skill, v2, 2026-09-23): the method (steps 1–4, output format) → this file;
  when a graphic is owed and its limits → `CLAUDE.md` «Answers».
- **Client/server source**: golden rule, backend must own, frontend should own, shared processing, security test (the
  eight questions), permissions, workflow → `CLAUDE.md` «The authority split» and «The screen offers exactly what the
  server accepts»; API response rules, large data → «API responses»; performance decision, AI implementation requirement,
  final principle → «Performance».

# PART 5 — Rules deliberately dropped

**None.** Every normative rule of the four sources is in the repository's `CLAUDE.md`, merged with its duplicates or reworded,
and locatable through Part 4; what this file keeps is the way to run them. What was removed in the 2026-09 merge was
repetition and cross-references, product and engine names the codebase contradicted, and example
values that were never real, kept as examples and labelled as such. What was removed on 2026-10-08 was the second copy.
