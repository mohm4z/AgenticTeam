// lane-run.js — the run of a lane: the eight stages of CLAUDE.md «The pipeline» (the order) that follow Mohammad's yes —
// check-status → private-git → code → verify → hunt → refute → fix → merge-in-gate → report. It never waits for anyone: Miro, the questions, the
// spec, its argue and its correction are Claude's own, before the yes, and the run does nothing unless args.approved === true.
// A template: tools/pipeline/make_lane_flow.py copies it to <work folder>/L<n>/workflow.js with every line marked SET filled.
// Started with args { approved: true }; the commands are in /icode.
// The lane's folder <work folder>/L<n> is permanent and holds its state: the run starts by reading STATE.jsonl
// (tools/pipeline/lane_state.py) and goes on from the stage it names, so a lane started again — after the PC was off — repeats no
// finished stage; the result's `resumedFrom` names where it went on. Every stage's agent writes its text to logs/<stage>-r<round>.md
// (and logs/<stage>-r<round>.json where its answer has a schema) and only then its state line; a prompt names the files it reads
// by path. A stage whose agent, command or state line failed is not done: the run ends there — { stoppedAt, round, why, answer }.
// The checks and the fix: verify → hunt → refute, then, while something stands (a blocking item of the verifier that the refute left
// standing (every blocking item when the round had no refute), or a surviving in-scope finding, whatever the verdict) and fewer than
// MAX_FIXES fixes were made, fix and the same checks again — round 0 before any fix,
// round k after fix k. merge-in-gate runs only when nothing stands. The result holds `fixRounds` and `standing`.
// args.small (a small fix, CLAUDE.md «The pipeline») has no hunt and no refute — its loop is verify → fix; the result's `skipped`.
// The result's `seats.hunt` is the hunt seat's line — who answered, who was silent and why (tools/pipeline/seats.sh); a seat whose
// free models were asked and none answered goes to a Sonnet agent, its last resort (CLAUDE.md «Claude decides and verifies every
// other model», the review seats). `failed` names the seat when its script stopped on a missing input — an error, not a skip.
// FREE_SEATS (SET, seats.sh's switch) decides the hunt for the whole run. on: the free hunters, GLM 5.3 Flash and Qwen 3.8, on an
// excerpt a Sonnet agent chose (free_hunt.sh). postponed (Mohammad, 2026-11-02, Azure 1227): no excerpt, Codex Sol 6.2 hunts the
// lane's real change (hunt-sol.sh), the Sonnet refute checks its findings, and a hunt that asked no model stops the run there.
// CODER and FIXER: the code agent is always Opus at medium effort (Mohammad, 2026-12-02: «أريدك أن تغير المبرمج من سونيت ليكون Opus 5.5 في كل السيشنز… يقع كثيرا في الفيكس»; medium effort in every lane, chosen over mixed medium/high and high everywhere — it replaces Azure 2063's Sonnet coder) and the fix agent always Opus (Azure 2063, Mohammad 2026-11-19), in every lane; LANE_CODER, the T2 trial's switch (Azure 1984), is gone. Every other agent's model is fixed in its call.
// LEAN (Azure 1998, Mohammad 2026-11-13): the tools no lane agent uses, left out of every agent's start — −47 % of an agent's start context in the probe of 2026-11-13; a tool a lane agent needs is never on it.
// args.cut — the printed log of cut_lane.sh, when the main session ran it itself — stands in for the private-git job, and args.port
// — the printed log of port_locked.sh — for the merge-in-gate's: the job is then not asked, and the state line is the main session's
// to write (CLAUDE.md «Workers»; /icode gives the commands).
// Azure 1894: check-status also runs tools/pipeline/spec_check.py on the lane's SPEC.md, saving its whole output to
// logs/spec-check.log with «exit=<code>» as the last line — a spec that does not pass ends the run there, before private-git and
// before any other agent, so a spec edited after make_lane_flow.py wrote this file cannot start a run. It runs only on a start
// whose state holds no stage line — the brief's own condition, since a run's script starts no command — so a lane started again
// is a restart: its spec is not checked again, its spec-check.log is left as it is, and no finished stage is repeated for it.
// Azure 1429 (Mohammad, 2026-11-05/06): check-status also asks whether the branch is behind origin/main (main_sync.sh check) —
// «MAIN BEHIND <n>» ends the run there, before private-git and before any line, for the main session's sync; «MAIN UNKNOWN» goes
// on. Every later stage's own first agent runs main_sync.sh wait first: while a sync holds the lanes it waits, then it reads the
// state again — «REPLAN <state>» when the stage or round moved (a synced line voids the checks): the agent does nothing and the run
// goes to the stage the state gives, through the same dispatch — and «GO» admits the stage; «HOLD TIMEOUT» (180 minutes) ends the run.
// args.verify (Azure 2001, Mohammad 2026-11-27: «Codex دائمًا»): absent or 'sol' — Codex Sol 6.2 verifies each round of the run through
// verify-sol.sh, run by a Haiku job, with write access to run a test class (any change it leaves in the worktree stops the run at
// verify, no Sonnet asked), and no Sonnet verifier beside it; Sol silent or not asked (the script's ended log says so) → the Sonnet
// verifier as the last resort, the reason in the result's `verify`; Sol refused for its account's balance or quota (the SEAT line's
// «silent(refused: …)») → the same last resort, `verify.by` «sonnet (sol refused)», and no later round of this run asks Sol (the
// refusal is not kept: a run started again asks Sol); a job that cannot show the script ended stops the run at verify for Claude.
// Its checklist, and the Sonnet verifier's, is PROMPT_VERIFY.md's (the icode skill's). 'sonnet' — the Sonnet verifier alone, no Sol job.
// 'haiku-trial' (Azure 2064): the Sonnet verifier decides, and
// after each round's answer a Haiku verifier checks the same report beside it, into logs/verify-haiku-r<k>.*, for the comparison only
// (tools/pipeline/verify_compare.py) — its answer never decides. Any other value is refused before any agent.
export const meta = {
  name: 'lane-0-slug', // SET: lane-<n>-<short slug>
  description: 'Lane 0: what the lane does', // SET: Lane <n>: <what>
  phases: [{ title: 'check-status' }, { title: 'private-git' }, { title: 'code' }, { title: 'verify' }, { title: 'hunt' }, { title: 'refute' }, { title: 'fix' }, { title: 'merge-in-gate' }, { title: 'report' }],
}
const N = 0 // SET: the lane number
const WHAT = '' // SET: the register rows and what they change, one line
const ROWS = '' // SET: the register row ids
const WORK = '' // SET: the work folder (work_dir of common.sh), forward slashes — it holds L<n>/SPEC.md, STATE.jsonl, logs/, hunt/
const LANES = '' // SET: the lanes folder (BAYAN_LANES, or <primary checkout>/../lanes), forward slashes
const GATE_NAME = '' // SET: the gate worktree's folder under LANES, e.g. GATE61
const PIPE = '' // SET: the tools/pipeline folder whose scripts the run calls, forward slashes
const FREE_SEATS = '' // SET: on or postponed — seats.sh's switch (make_lane_flow.py)
const CODER = 'opus' // Mohammad 2026-12-02 (replacing Azure 2063's Sonnet): the model of the code agent, in every lane
const CODE_EFFORT = 'medium' // Mohammad 2026-12-02: the code agent's reasoning effort, in every lane (the workflow call's effort option)
const FIXER = 'opus' // Azure 2063 (Mohammad 2026-11-19): the model of the fix agent, in every lane and every fix round
const STAGES = ['private-git', 'code', 'verify', 'hunt', 'refute', 'fix', 'merge-in-gate', 'report'] // meta.phases' titles after check-status, the stages that write a state line: meta is a pure literal the tool reads, so the body names them itself
const LEAN = ['mcp__*', 'Agent', 'Artifact', 'ArtifactComments', 'ArtifactData', 'AskUserQuestion', 'Workflow', 'ScheduleWakeup', 'SearchPlugins', 'SuggestPluginInstall', 'SuggestSkills', 'SendUserFile', 'Skill', 'WebFetch', 'WebSearch', 'ListAgents', 'SendMessage', 'NotebookEdit', 'EnterWorktree', 'ExitWorktree', 'CronCreate', 'CronDelete', 'CronList', 'RemoteTrigger', 'PushNotification', 'ReportFindings'] // the tools no lane agent uses (3 days of lane transcripts, 2026-11-13): left out of every agent's start (Azure 1998, T9)
// Azure 2120: the same command started at 12,589 tokens as the lane job with LEAN and at 5,542 with Bash only (2026-11-21); JOB_OFF itself is measured after the merge
const JOB_OFF = [...LEAN, 'PowerShell', 'Edit', 'Write', 'Glob', 'Grep', 'TaskStop', 'Monitor', 'ToolSearch', 'LSP', 'TodoWrite', 'EnterPlanMode', 'ExitPlanMode', 'TaskCreate', 'TaskUpdate', 'TaskList', 'TaskGet', 'TaskOutput', 'KillShell', 'BashOutput', 'ReadMcpResourceTool', 'ListMcpResourcesTool', 'ReadMcpResourceDirTool', 'DesignSync', 'SendToProject', 'SendToProjectContext', 'ListPlugins', 'ListSkills', 'SearchSkills']
const MAX_FIXES = 2 // row 3238 (Mohammad, 2026-12-06): at most two fix rounds; what still stands after the second is Claude's at the gate
const GATE = `${LANES}/${GATE_NAME}`
const WT = `${LANES}/L${N}`
const LANE = `${WORK}/L${N}`
const ENV = `PIPELINE_WORK="${WORK}" BAYAN_LANES="${LANES}"`
// The filled FREE_SEATS decides the whole run: every hunt-stage script is given it on its command line, never the environment's.
const SOL = FREE_SEATS === 'postponed'
const HUNT_ENV = `${ENV} FREE_SEATS=${FREE_SEATS}`
const SMALL = !!args?.small
// Azure 2004 (the T15 trial): args.rules is absent, 'full' or 'lean'. Lean starts the Haiku jobs as bayan-lane-job and every other agent as
// bayan-lane-worker (.claude/agents/), both without the whole CLAUDE.md; the one function below is the only place an agent type is spelled.
const RULES = args?.rules === 'lean' ? 'lean' : 'full'
const agentFor = (model) => (RULES === 'lean' ? (model === 'haiku' ? 'bayan-lane-job' : 'bayan-lane-worker') : 'general-purpose')
const SKIPPED = SMALL ? ['hunt', 'refute'] : []
// Azure 2014 (Mohammad, 2026-11-14): the skills a stage reads, by path — the primary checkout's .claude/skills, beside the scripts
// the run calls, never the lane worktree's. A lane agent has no Skill tool (LEAN, Azure 1998), so each brief names the SKILL.md to Read.
const PRIMARY = PIPE.replace(/\/tools\/pipeline\/?$/, '')
const SKILLS = `${PRIMARY}/.claude/skills`
// Azure 2001: who verifies — Codex Sol unless the run was started with { verify: 'sonnet' } or 'haiku-trial'; PROMPT_VERIFY.md is what both verifiers check.
const BY_SOL = args?.verify === undefined || args.verify === 'sol'
const BY_HAIKU = args?.verify === 'haiku-trial'   // Azure 2064: the Sonnet verifier decides; a Haiku one beside it, for the comparison
const VERIFY_PROMPT = `${PIPE.replace(/\/tools\/pipeline$/, '')}/.claude/skills/icode/PROMPT_VERIFY.md`
const SAFE = `Never run git add, git commit, git stash, git checkout, git reset, git restore, git switch or git clean — in a lane worktree every change is uncommitted, the gate's own snapshot of the primary checkout's working tree included (393 paths when lane 600 was cut), so one of these destroys the lane's work and the gate's baseline together and no commit can bring either back; git clean is the worst of them, because most of a lane's new files are untracked (lane 600, 2026-11-13). Never open, read, print or copy any appsettings*.json, any *.lic, tools/postman/postman.settings.json or any credential. No server is started or stopped; nothing reaches the internet — npx runs only a tool the project already has, always as npx --no-install <tool> (Lane 240, 2026-10-19: a bare npx eslint fetched eslint from the npm registry). A package the spec approves was fetched before the run into the user's local caches (the lane's downloads/ folder says what and where): add it from there only — dotnet add package <id> --version <v> --source <the user's .nuget/packages folder>, npm install --offline <name>@<v>, which turns the lane's packages link into the lane's own folder (Lane 226, 2026-10-15; the primary checkout's is left as it is, and the gate and the main tree install the package at their own step) — and never an install that reaches the network. An npm command with --package-lock-only still rewrites node_modules/.package-lock.json, and a lane's node_modules is the primary checkout's through a junction (Lane 260, 2026-10-25): copy that file aside before the first npm command and put it back after the last, so the primary checkout's hidden lockfile matches its installed folders again. Every command is named «Lane ${N} …».`
// What a coder runs (Mohammad, 2026-11-05): a lane's own server classes; the gate runs test_select.py's selection and the full suite is CHECK's.
const AFFECTED_TESTS = `Run the affected server test classes with one dotnet test <project> --filter <the classes in that project> command per affected server test project — tests/Modules/Workflow/Bayan.Workflow.Tests for the workflow engine's own tests, tests/Bayan.Tests for the rest; when both are affected, both commands in turn, each filtered to its own classes, with tsc --noEmit (when a client file changed) and the client's vitest files, each in the foreground, one run at a time; do not run the full server suite, which is CHECK's and, selected by test_select.py, the gate's (the whole suite's count from --list-tests only where the spec asks for it). Report the classes run with their counts; counts before and after are of the same filter. A lane whose files reach no server test (the kit's or the client's alone) says so and runs none. Other lanes run suites on this PC at the same time — if a timing test fails, rerun once and say so. Run the client's tests with bash tools/pipeline/lane_vitest.sh "${WORK}" ${N}, which runs only the vitest files the lane's client files reach (the whole suite for a config, package, setup or deleted file; none when no client file changed). A single test file is run from frontend/bayan-web through the lane's own wrapper config, which the private-git step wrote: npx --no-install vitest run --config "${WORK}/l${N}.vitest.config.mts" --maxWorkers=4 <file> — the lane's node_modules is a junction to the primary checkout's, the repository's own config cannot resolve its packages from the lane, and a run without the wrapper fails every file and measures nothing (Lanes 704 and 705, 2026-11-15). Write each test run's whole output to a log under ${LANE}/logs (… > ${LANE}/logs/<name>.log 2>&1) and read back its summary lines and complete failure blocks only; use grep -nE 'Passed!|Failed!|Failed |FAIL|error|Error|Tests +[0-9]|Test Files' on that log to locate summary and failure lines, then read each failure block by line ranges, including its diagnostic text even when those lines do not match the grep; open more of the log only around a failure, and name each log in the report.`
// Azure 2015 (T20): the coder and the fixer start from the spec's CONTEXT, whose excerpts the check-status job proved equal to the
// files (spec_check.py S11), and name each file they opened beyond it — the measure of how much the section saved.
const FROM_CONTEXT = "The spec's CONTEXT holds the current code of every place it changes, proved equal to the files when the run started (spec_check S11): start from it, open a file only for what CONTEXT does not hold, and name in your report each file you opened beyond it."
const FROM_LSP = `For a C# symbol, ask the language server before grep: load the LSP tool once with ToolSearch («select:LSP»), then locate the requested symbol in the corresponding file under ${PRIMARY} and call goToDefinition or findReferences at that symbol's primary-checkout position, never at the lane copy's coordinates unconfirmed — the server loads the primary checkout's solution only, so a call on a file under ${WT} answers nothing — and read the lane's own copy under ${WT} before you edit it, even when CONTEXT already holds that code — an exception to opening only what CONTEXT does not hold, since the primary's line numbers may differ. If ToolSearch fails or returns no usable LSP tool, use grep in the lane's worktree and say why. If the corresponding primary file or the requested symbol is absent, use grep in the lane's worktree and say why; never query another symbol in its place. The first call can wait several minutes while the server loads the solution: after two calls for the same symbol that time out or end in a tool or server error, use grep in the lane's worktree and say why; the count starts again for each symbol, and an empty result such as «No references found» is an answer. Every LSP call counts, a failed one included, and ToolSearch does not; a call answered when it returned without a tool or server error. Write it as «LSP calls: <N>; answered: <M>», «LSP calls: 0; answered: 0» when none. Name in your report how many LSP calls you made and how many answered.`
const FROM_RANGES = "Read a file by line ranges — the Read tool's offset and limit, around the lines CONTEXT, a grep or the language server names — and read a file whole only when the change spans most of it or another instruction explicitly requires its complete contents; name in your report each file you read whole and why. This restriction does not shorten the mandatory complete read of SPEC.md, including its amendments."
// Lane 958 (rows 2425, 2431): one sentence each, used by every brief that needs it. The hook replaces any printed output over 4,096 bytes
// (context-mode 2.2.1, hook.mjs:2) and refuses a whole Read of a file over 16,384 bytes, so a job relays a few short lines, never a file.
const FOREGROUND = "Run every command in the foreground and never end your answer while one of yours still runs: this run ends with your answer, so a background command's notification never reaches you."
// The private-git and merge-in-gate jobs' second commands relay no stderr (the record's Bayan.Boards call prints there) and each of
// verify_port.py's last 4 lines cut to this many bytes, so their output stays under RELAY_BYTES (lane-run-relay's RL9).
const PORT_LINE_BYTES = 400
const READ_IN_PARTS ="Read a log or a report over 16,000 bytes in parts with the Read tool's offset and limit, never whole: a whole read of a larger file is refused and any output over 4,000 bytes comes back cut."
const TEST_ROWS = "For each row of the spec's COVERAGE table «| Test | Arrange | Act | Assert |», your report holds one line «<test> — <file>:<line>», the line of the assertion that checks its Assert cell."
const BASELINE_PROOF = `A proof at the lane's baseline — a new test's fail-first run against the code before the change, or a test filter's count before it — is run only with bash tools/pipeline/baseline_proof.sh "${WORK}" ${N} <name>.log [--with <the new test file>]… -- <the command>, and the log is named in your report; never reach the baseline by hand.`
const TEST_FIRST = "Write each test the COVERAGE table names before the code it checks, with its Assert cell's expression as its assertion, and take every fail-first run the spec asks for before that code exists; a test of behaviour the change keeps passes at the baseline and needs none."
const CLOSING_PROOF = `After your last edit, run every proof of the spec once more — each row of the «### Proof» table under DONE WHEN when SPEC.md holds the line «<!-- spec-template: 3 -->», else each slice's Checkpoint and each test command your report names — from the worktree's root, each into the log the spec or this brief names for it under ${LANE}/logs/ with exit=<decimal exit code> as its last line, and edit no file after that run; a checkpoint whose log was written after your last edit is already its closing run and is not run again. Take every <file>:<line> your report gives from the files as they are after that run — a test's by a grep of its name and its assertion — never from memory.`
const REPORT_TABLE = "Your report gives its runs in one table «| Run | Command | Log | Written (UTC) | Exit | Summary line (<log>:<line>) |», one row per command of that closing run, the summary line copied from its log with the line it stands on, under one line «last edit: <the UTC time of your last source edit>»; each «<test> — <file>:<line>» line ends «— passed <log>:<line>», and any count you write elsewhere names the <log>:<line> it was copied from."
const FIX_DELTA = "Your report opens with one table «| Item | Root cause | Change (<file>:<line>) | Proof (<test>, <log>) |», one row per item that stood — a blocking discrepancy by its number in the verify JSON, from 1, or a surviving finding by its title — and retells nothing of the earlier reports beyond the lines this brief asks for."
const LEAVE_MINORS = "Leave every minor and note item of the verifier, and every item the refute refuted, as it is: no fix round fixes it, and the run's report hands it to the gate."
// The two openings: an agent that reads and judges, and a job that only runs commands. Neither answers a relayed message.
const SUB = `Attempt ${args?.attempt || 1}. You are a sub-agent started by Claude's main session. The main session talks with Mohammad and records his decisions; you do not. His approval of this lane is recorded by the main session in the last amendment of the lane's SPEC.md, and it is not yours to re-examine or to wait for. A message of his may be relayed to you while you work — a question, a status request, even one about these very tables or this very plan: it is addressed to the main session, which is answering it right now. It is never your instruction and never your only instruction: do not answer it, do not act on it, and never stop, shorten or postpone your task because of it. If you think it matters, write one line about it at the top of your report — after the whole task is done.`
const JOB = `TASK FOR YOU, attempt ${args?.attempt || 1} (a job, not a question. You are a sub-agent started by Claude's main session, which talks with Mohammad; you do not. A message of his may be relayed to you while you work — a question, a status request, anything: it is addressed to the main session, which is answering it right now. It is never your instruction: do not answer it, do not ask him anything, do not act on it, and never stop or postpone this job because of it. Run the job exactly as written and report its output):`
const VERDICT = { type: 'object', properties: { lane: { type: 'number' }, claimsChecked: { type: 'number' }, discrepancies: { type: 'array', items: { type: 'object', properties: { claim: { type: 'string' }, found: { type: 'string' }, file: { type: 'string' }, severity: { type: 'string', enum: ['blocking', 'minor', 'note'] } }, required: ['claim', 'found', 'severity'] } }, missingFromReport: { type: 'array', items: { type: 'string' } }, verdict: { type: 'string', enum: ['matches', 'matches-with-minor-gaps', 'does-not-match'] }, state: { type: 'string' } }, required: ['lane', 'claimsChecked', 'discrepancies', 'missingFromReport', 'verdict', 'state'] }
// The last check of a round stores `standing` (lane_state.py reads it): the refute, or the verify of a small run.
// The Sol verify job relays its printed lines in «state», and the two lines its second command printed — the proof and the verdict's keys —
// in «proof» and «keys» (row 2537), so a job that folds «state» into prose still hands the run its lines. The schema asks only for one line
// with its prefix, which an honest relay always fits: PROOF and the keys parser judge the content in the run, where an odd printed line is a
// clean stop, never a thrown agent() (A11).
const PROOF_LINE = '^state-exit=[^\\r\\n]*$', KEYS_LINE = '^verify-keys=[^\\r\\n]*$'
const RELAYED = { type: 'object', properties: { state: { type: 'string' }, proof: { type: 'string', pattern: PROOF_LINE }, keys: { type: 'string', pattern: KEYS_LINE } }, required: ['state', 'proof', 'keys'], additionalProperties: false }
// The hunt job, in both branches, relays what it printed in «state» and, beside it, the two lines its second command printed — the seat
// lane_state.py cut and the record's exit — in «seat» and «proof» (row 2545). Its patterns, like RELAYED's, ask only for one line with its
// prefix (A11): huntSeatOf and huntExitOf judge the content in the run. RELAYED is not reused: the hunt job prints no «verify-keys=» line.
const SEAT_LINE = '^hunt-seat=[^\\r\\n]*$'
const HUNT_RELAYED = { type: 'object', properties: { state: { type: 'string' }, seat: { type: 'string', pattern: SEAT_LINE }, proof: { type: 'string', pattern: PROOF_LINE } }, required: ['state', 'seat', 'proof'], additionalProperties: false }
const LAST = (schema) => ({ ...schema, properties: { ...schema.properties, standing: { type: 'boolean' } }, required: [...schema.required, 'standing'] })
const REFUTE = { type: 'object', properties: { refuted: { type: 'boolean' }, severity: { type: 'string' }, inScope: { type: 'boolean' }, reason: { type: 'string' } }, required: ['refuted', 'severity', 'inScope', 'reason'] }
const TRIAGE = LAST({ type: 'object', properties: { items: { type: 'array', items: { type: 'object', properties: { source: { type: 'string' }, index: { type: 'number' }, title: { type: 'string' }, file: { type: 'string' }, line: { type: 'number' }, input: { type: 'string' }, actual: { type: 'string' }, verdict: REFUTE }, required: ['source', 'title', 'verdict'] } }, state: { type: 'string' } }, required: ['items', 'state'] })
// Lane 749 (Azure 2084): the one shape lane_state.py read writes a missing log in; an entry of any other shape is the status job's own words
const MISSING_LOG = new RegExp('^logs/(' + STAGES.join('|') + ')-r\\d+\\.md$')
// A review seat's line, «SEAT <seat> answered=<k> asked=<m> :: …» (the hunt job prints it as «hunt-seat=», cut by lane_state.py), or null when none.
// The last resort is taken only when a model was asked and none answered (answered=0, asked ≥ 1). A seat that asked no model is
// Claude's to read, never Sonnet's to replace, and reads three ways: a skip (asked=0 — the boundary refused the spec, no excerpt,
// every excerpt line stripped: Claude reads and fixes the spec), an error (asked=0 with «not-asked(error: …)» — an input of the
// script is missing: the result's `failed` names the seat, and the run goes on), and no line at all (the script died — its log).
// A log handed in place of a runner job (args.cut, args.port): the text itself, or null when it is no text or holds white space only.
const handed = (v) => (typeof v === 'string' && /\S/.test(v) ? v : null)
const everySilent = (line) => /answered=0 asked=[1-9]/.test(line || '')
const seatError = (line) => (line || '').includes('=not-asked(error: ')
// A script's own «exit=0» line — never run_wait.sh's «script-exit=0», which a script that printed «exit=1» also gets.
const clean = (text) => /^exit=0\s*$/m.test(text || '')
// The files of a stage and its state line (lane_state.py): the log first, the state second.
const log = (stage, round, ending = 'md') => `${LANE}/logs/${stage}-r${round}.${ending}`
const word = (text) => `'${String(text).replace(/'/g, `'\\''`)}'`
const record = (stage, round, data) => `python "${PIPE}/lane_state.py" "${LANE}" done ${stage} ${round}${data === undefined ? '' : ' ' + word(JSON.stringify(data))}`
const said = (stage, round) => `state: ${stage} r${round} done`
// The printed line, with or without its «state: » word: an agent that copied it into its JSON's «state» key as «verify r0 done» had
// written its line all the same (lane 460, 2026-11-08) — no other command prints «<stage> r<n> done».
// Or the command named back with its exit: an agent that answered «`lane_state.py done hunt 0` recorded the state line
// (`state-exit=0`)» had written it too (lane 465, 2026-11-11) — the name alone is not enough, the printed «state-exit=0» proves it ran.
const recorded = (answer, stage, round) => {
  const text = String((typeof answer === 'string' ? answer : answer?.state) ?? '')
  return text.includes(`${stage} r${round} done`) || (text.includes(`done ${stage} ${round}`) && /state-exit=0\b/.test(text))
}
// The last line of a job's printed text that starts with a prefix, and none other (lane 909): a model's own line before it never stands in.
const lastOf = (text, prefix) => String(text ?? '').split('\n').map((l) => l.replace(/\r$/, '')).filter((l) => l.startsWith(prefix)).pop()
// The proof line the verify job's second command prints from the log on disk after the script ended (Azure 2352), its one spelling.
const PROOF = /^state-exit=(\d+) ended=(?:script-exit=(\d{1,3})|none) verdict=(VERDICT (?:matches|matches-with-minor-gaps|does-not-match) discrepancies=\d{1,4} blocking=\d{1,4}|none) seat=(.+)$/
// A relayed line's two candidates (row 2537): the answer's own field when it is one line that starts with the prefix (one trailing LF or
// CRLF removed), else the last line of «state» that starts with it (lane 909) — a string answer has no field.
const stateLine = (answer, prefix) => lastOf(typeof answer === 'string' ? answer : answer?.state, prefix)
const ownLine = (answer, field, prefix) => {
  const own = typeof answer?.[field] === 'string' ? answer[field].replace(/\r?\n$/, '') : undefined
  return own !== undefined && own.startsWith(prefix) && !/[\r\n]/.test(own) ? own : undefined
}
const relayedLine = (answer, field, prefix) => ownLine(answer, field, prefix) ?? stateLine(answer, prefix)
// The hunt job's two relayed lines (row 2545), each judged on its own: the relay rule's candidate when its content is whole, else the last
// «state» line with the prefix by the same test — an invalid last line never revives an earlier one (lane 909).
const WHOLE_SEAT = /^hunt-seat=(?:none|SEAT hunt [^\r\n]+)$/
const wholeSeat = (line) => (WHOLE_SEAT.test(line ?? '') ? line : undefined)
const huntSeatOf = (answer) => {
  const seat = (wholeSeat(relayedLine(answer, 'seat', 'hunt-seat=')) ?? wholeSeat(stateLine(answer, 'hunt-seat=')))?.slice('hunt-seat='.length)
  return seat === undefined || seat === 'none' ? null : seat
}
const exitIn = (line) => {
  const m = (line ?? '').match(/^state-exit=(\d{1,3})$/)
  return m ? Number(m[1]) : null
}
const huntExitOf = (answer) => exitIn(relayedLine(answer, 'proof', 'state-exit=')) ?? exitIn(stateLine(answer, 'state-exit='))
const proofOf = (line) => {
  const m = line?.match(PROOF)
  return m ? { stateExit: Number(m[1]), ended: m[2] === undefined ? null : Number(m[2]), verdict: m[3] === 'none' ? null : m[3], seat: m[4] === 'none' ? null : m[4] } : null
}
// The proof: the «proof» field when it is whole, else the last «state» line that starts with «state-exit=», and none other — a malformed
// last one never lets an earlier one stand in. null when neither is whole.
const solProof = (answer) => proofOf(relayedLine(answer, 'proof', 'state-exit=')) ?? proofOf(stateLine(answer, 'state-exit='))
// Lane 958: the verdict's keys are the line lane_state.py «keys verify» printed — the JSON object, 'none' (no verdict file), 'over' (past
// the relay's cap), or null (no such line, or one that is no JSON object); never a copy the model made of verify-r<k>.json.
const keysOf = (line) => {
  const text = line?.slice('verify-keys='.length)
  if (text === undefined) return null
  if (text === 'none') return 'none'
  if (/^over \d+ bytes$/.test(text)) return 'over'
  try { const keys = JSON.parse(text); return keys && typeof keys === 'object' && !Array.isArray(keys) ? keys : null } catch { return null }
}
// The «keys» field first; a field that gives null (none, or no JSON object) leaves the last «state» line to decide (A1). An object is read
// through listOf (rows 2559, 2569): the counts form and the list form alike, null for neither.
const verifyKeys = (answer) => {
  const keys = keysOf(relayedLine(answer, 'keys', 'verify-keys=')) ?? keysOf(stateLine(answer, 'verify-keys='))
  return isPlain(keys) ? listOf(keys) : keys
}
const isVerifyKeys = (k, small) => Number.isFinite(k.lane) && Number.isFinite(k.claimsChecked) && VERDICT.properties.verdict.enum.includes(k.verdict)
  && Array.isArray(k.discrepancies) && k.discrepancies.every((d) => !!d && typeof d === 'object' && SEVERITIES.includes(d.severity))
  && Number.isInteger(k.missingFromReport) && k.missingFromReport >= 0 && (!small || typeof k.standing === 'boolean')
// Azure 2379: a state is never a job's retelling. The status job's commands print «lane-state=» (the line lane_state.py read --brief
// printed), «spec=» and «main=» lines; the run takes the state, the spec checker's line and main_sync.sh check's line from the last line
// of each prefix, and none other — a malformed last «lane-state=» never lets an earlier one stand in. A script cannot tell lane_state.py's
// own line from a whole copy a job wrote itself (as with solProof): what it refuses is every state lane_state.py could not have printed.
const isPlain = (v) => v !== null && typeof v === 'object' && !Array.isArray(v)
const isRound = (n) => Number.isInteger(n) && n >= 0 && n <= MAX_FIXES
// Rows 2559 and 2569: a verdict's severities reach the run in one of two forms — the list ({ discrepancies: [{ severity }…] }, which an
// older lane_state.py, main_sync.sh's REPLAN and a Sonnet verdict give) or the counts form lane_state.py prints with --counts
// ({ severities: { blocking, minor, note } }, a line that does not grow with the verdict). listOf gives the list form of either, and null
// for neither — both keys, a count that is no integer from 0 to MAX_SEVERITY_COUNT, or an item whose severity is none of the three. The
// counts are capped as the proof's VERDICT counters are ([0-9]{1,4}, solJob): a verdict the proof cannot carry the keys may not carry (A1).
const MAX_SEVERITY_COUNT = 9999
const SEVERITIES = VERDICT.properties.discrepancies.items.properties.severity.enum
// Row 3238 (A17): the verdicts listOf built from the counts form — their order is not the file's, so no position of theirs is known.
// A WeakSet keeps the mark on the very object the run holds as `verdict`, and adds no key to the verdict the result returns.
const fromCounts = new WeakSet()
const listOf = (v) => {
  if (!isPlain(v) || ('discrepancies' in v) === ('severities' in v)) return null
  if ('discrepancies' in v) return Array.isArray(v.discrepancies) && v.discrepancies.every((d) => isPlain(d) && SEVERITIES.includes(d.severity)) ? v : null
  const { severities, ...rest } = v
  if (!isPlain(severities) || Object.keys(severities).sort().join() !== [...SEVERITIES].sort().join()) return null
  if (!SEVERITIES.every((s) => Number.isInteger(severities[s]) && severities[s] >= 0 && severities[s] <= MAX_SEVERITY_COUNT)) return null
  if (SEVERITIES.reduce((sum, s) => sum + severities[s], 0) > MAX_SEVERITY_COUNT) return null
  // the blocking items first, then minor, then note: every reader counts them by severity; the refute's check reads no position of
  // this form (fromCounts, row 3238)
  const list = { ...rest, discrepancies: SEVERITIES.flatMap((s) => Array.from({ length: severities[s] }, () => ({ severity: s }))) }
  fromCounts.add(list)
  return list
}
const isLaneState = (s) => {
  if (!isPlain(s) || Object.keys(s).sort().join() !== 'fixRounds,last,missing,next,round') return false
  if (!STAGES.includes(s.next) || !isRound(s.round) || !isRound(s.fixRounds)) return false
  const early = s.next === 'private-git' || s.next === 'code'
  if (early ? s.round !== 0 || s.fixRounds !== 0 : s.round !== (s.next === 'fix' ? s.fixRounds + 1 : s.fixRounds)) return false
  if (!Array.isArray(s.missing) || !s.missing.every((m) => typeof m === 'string' && MISSING_LOG.test(m))) return false
  if (!isPlain(s.last)) return false
  const stages = Object.keys(s.last)
  if (!stages.every((k) => k !== 'report' && STAGES.includes(k) && isPlain(s.last[k]) && isRound(s.last[k].round) && s.last[k].round <= s.round && 'data' in s.last[k])) return false
  if (s.next === 'private-git') return stages.length === 0
  // lane_state.py goes on past private-git only with its line (round 0), and past code only with code's (round 0)
  return s.last['private-git']?.round === 0 && (s.next === 'code' ? !('code' in s.last) : s.last.code?.round === 0)
}
const statusOf = (answer) => {
  if (typeof answer !== 'string') return null
  let state = null
  try { state = JSON.parse(lastOf(answer, 'lane-state=')?.slice('lane-state='.length) ?? '') } catch { return null }
  if (!isLaneState(state)) return null
  return { state, spec: (lastOf(answer, 'spec=') ?? 'spec=').slice('spec='.length), main: (lastOf(answer, 'main=') ?? 'main=').slice('main='.length) }
}
// The script's printed log is the stage's own log unless another is named: verify-sol.sh writes logs/verify-r<k>.md itself.
const started = (stage, round, script, env = ENV, file = log(stage, round)) => `rm -f "${file}.running"; ${env} bash "${PIPE}/run_wait.sh" start "${file}" "${PIPE}/${script}"`
const endsText = (stage, round) => `When the whole task is done, and only then: (1) write your full final text to ${log(stage, round)} — the next stage's agent reads it from there and the state command refuses without it: it is another tool's input, not a document for a person; (2) run, named «Lane ${N} state», ${record(stage, round)} — it prints «${said(stage, round)}»; (3) return the same full text as your final message, that printed line last. If the task failed, a command it needs failed or the file could not be written, do not run the state command: say what failed.`
const endsJson = (stage, round) => `When the whole task is done, and only then: (1) write what you found, as text, to ${log(stage, round)} and your answer's JSON — the schema's keys without «state» — to ${log(stage, round, 'json')}: the next stage's agent reads both, and the state command takes its data from the JSON file and refuses without the text file, so they are another tool's input, not a document for a person; (2) run, named «Lane ${N} state», ${record(stage, round)} — it prints «${said(stage, round)}»; (3) return the same JSON with «state» set to that printed line. If the task failed or a file could not be written, do not run the state command: set «state» to what failed.`
const again = (what) => `The worktree may hold part of an earlier attempt at this same ${what} (a run that was cut off is started again here): run git status and read the spec first, keep what is right, finish the rest; your report covers the whole ${what}.`
// Azure 1429: the first words of a stage's own first agent — the wait for the main-branch sync, then the state read again. A script
// the admitted stage runs is told so (MAIN_SYNC_ADMITTED, the stage's marker), and is not asked again.
const holdFirst = (stage, rnd, schema = false) => `First of all, before reading any file, run with the Bash tool in the FOREGROUND, timeout 600000, named «Lane ${N} wait»: ${ENV} bash "${PIPE}/main_sync.sh" wait L${N} ${stage} ${rnd} — and while its last line says HOLD STILL UP, run that same command again (foreground). Its last line then says GO, REPLAN {…} or HOLD TIMEOUT — or, when the command failed, another line, such as «the lane's state was not read». On GO, do the task below. On any other last line do nothing else at all — no file, no command, no state line — and ${schema ? `return the schema's keys with «state» set to that last line — the run reads «state» alone on such a line, so any other key may hold any value its schema allows` : 'return that last line alone as your whole answer'}.`
const ADMITTED = (stage, rnd) => `MAIN_SYNC_ADMITTED="${LANE}/logs/${stage}-r${rnd}.stage.running"`
const MAX_REPLANS = 3
const lastLine = (answer) => String((typeof answer === 'string' ? answer : answer?.state) ?? '').trim().split('\n').pop().trim()
// fits(<value>, <schema>): whether an answer keeps a schema of this file — types, enums, required keys, nested; a workflow script
// cannot read a file, so a job's copy of a verdict is checked here (verify_answer.py checked the file itself).
const fits = (value, schema) => {
  if (schema.type === 'object') return !!value && typeof value === 'object' && !Array.isArray(value) && (schema.required || []).every((k) => k in value) && Object.entries(schema.properties || {}).every(([k, s]) => !(k in value) || fits(value[k], s))
  if (schema.type === 'array') return Array.isArray(value) && value.every((v) => fits(v, schema.items || {}))
  if (schema.type === 'number') return typeof value === 'number' && Number.isFinite(value)
  if (schema.type === 'boolean') return typeof value === 'boolean'
  if (schema.type === 'string') return typeof value === 'string' && (!schema.enum || schema.enum.includes(value))
  return true
}
const blockingOf = (v) => (v?.discrepancies || []).filter((d) => d.severity === 'blocking').length
const counts = (v) => ({ verdict: v.verdict, discrepancies: v.discrepancies.length, blocking: blockingOf(v), discrepancyList: v.discrepancies })
// The Sonnet verifier's brief: the checklist is PROMPT_VERIFY.md's (Azure 2001). `opening` comes first — the stage's own first agent
// waits for the main-branch sync (holdFirst); the last resort and the beside verifier come after that wait and do not wait again.
const verifyBrief = (rnd, opening, standing, ending) => `${SUB} ${opening}You verify a coder's report against the files on disk. Worktree: ${WT}. Spec: ${LANE}/SPEC.md (read it whole; the amendments at its end win). The report: ${rnd === 0 ? log('code', 0) : `${log('fix', rnd)}, fix round ${rnd}'s, on top of ${log('code', 0)}`}. Logs: ${LANE}/logs. Read-only on the repository: edit nothing in it; do not run the full suites (read their saved logs; you may run single test classes with outputs under the repository, naming each command «Lane ${N} verify …», and delete those outputs afterwards). ${SAFE} ${READ_IN_PARTS}\n\nRead ${VERIFY_PROMPT} and check exactly what it says.\n\nRead ${SKILLS}/verification-before-completion/SKILL.md first and judge every claim by it: a claim that a build, a test or a check passed with no saved command output, or with output older than the last source edit, is a note, not a blocking discrepancy: run the COVERAGE test it names yourself, one class or check file at a time, and call it blocking only when that run fails; its «Bayan's amendments» win over the rest of it. Name in the text you write to the log each skill you read.${standing ? ' Set «standing» to true when a discrepancy is blocking, whatever your verdict, else to false.' : ''}\n\n${ending}`
// The beside verifier of the Haiku trial (R10, A2, A4): its own two files, removed first so only this invocation's feed its entry, and no
// state command — the line it prints proves its JSON file was written by it.
// `stem` names its two files (verify-haiku); `by` names the deciding verifier.
const HAIKU_BESIDE = { stem: 'verify-haiku', by: 'a Sonnet verifier' }
const besideJson = (rnd, stem) => log(stem, rnd, 'json')
const besideFirst = (rnd, stem, by) => `This is a comparison only: ${by} verified this same report for the run, and your answer decides nothing in it. First of all, before reading any file, remove ${log(stem, rnd)} and ${besideJson(rnd, stem)} if they exist — an earlier attempt's. `
const besideEnds = (rnd, stem) => `When the whole task is done, and only then: (1) write what you found, as text, to ${log(stem, rnd)} and your answer's JSON — the schema's keys without «state» — to ${besideJson(rnd, stem)}; run no state command and write no other file; (2) run, named «Lane ${N} beside», test -s "${besideJson(rnd, stem)}" && echo "wrote ${besideJson(rnd, stem)}" — (3) return the same JSON with «state» set to the line that command printed. If the task failed or a file could not be written, set «state» to what failed.`
// Azure 2001: the Sol verify job — Haiku runs verify-sol.sh through run_wait.sh (its printed log logs/verify-sol-r<k>.log: the script
// writes logs/verify-r<k>.* itself) and writes the state line only when the SEAT line says Codex answered with a verdict.
const REFUSED_BY = 'sonnet (sol refused)', REFUSED_LABEL = `Lane ${N} Sonnet verifies (Sol refused)`
const solJob = (round) => `${JOB} ${holdFirst('verify', round, true)} The task: you run two commands and report (up to 17 minutes). The first, with the Bash tool in the FOREGROUND (never run_in_background), timeout 600000: ${started('verify', round, 'verify-sol.sh', ENV, log('verify-sol', round, 'log'))} L${N} "${WT}" ${round}${SMALL ? ' small' : ''} — and while its last line says RUN STILL RUNNING, run the command it names again (foreground). When it says RUN DONE, the second: L="${log('verify-sol', round, 'log')}"; ended=$(tail -n 1 "$L" | grep -xE 'script-exit=[0-9]{1,3}' || echo none); verdict=$(grep '^VERDICT ' "$L" | tail -n 1 | grep -E '^VERDICT (matches|matches-with-minor-gaps|does-not-match) discrepancies=[0-9]{1,4} blocking=[0-9]{1,4}$' || echo none); seat=$(python "${PIPE}/lane_state.py" "${LANE}" seat verify ${round} | sed 's/^verify-seat=//'); grep '^SEAT verify ' "$L" | tail -n 1 | grep -qE '^SEAT verify answered=1 asked=1 :: sol=answered\\(' && test "$ended" = 'script-exit=0' && ${record('verify', round)} > /dev/null 2>&1; rc=$?; python "${PIPE}/lane_state.py" "${LANE}" keys verify ${round} --counts; echo "state-exit=$rc ended=$ended verdict=$verdict seat=$seat" — Return three fields: in «proof» the one line the second command printed that starts with «state-exit=», character for character and nothing else; in «keys» the one line it printed that starts with «verify-keys=», character for character and nothing else; in «state» the first command's printed log exactly, then the second's output, word for word. ${SAFE} Never edit any file yourself.`
// The verify stage's one agent() call: the Sonnet verifier, the Sol job, the last resort and the beside verifier differ only in their
// brief, label, model and schema, and each carries LEAN. `type` is the agent type: the model's own unless the call names another (the
// Haiku verifier of the trial is a judging agent, never the command-job type).
const askVerify = (prompt, label, model, schema, type = agentFor(model), off = LEAN) => agent(prompt, { label: label, phase: 'verify', model: model, agentType: type, schema: schema, disallowedTools: off })
// R10, A2: a beside verifier never stops, blocks or decides; its entry is its counts, or { failed } when the agent failed, gave no answer,
// wrote no JSON of this invocation or answered off the VERDICT shape.
const askBeside = async (rnd, { stem, by }, label, model, type) => {
  let beside = null, failure = null
  try { beside = await askVerify(verifyBrief(rnd, besideFirst(rnd, stem, by), false, besideEnds(rnd, stem)), label, model, VERDICT, type) } catch (error) { failure = `the agent failed: ${String(error).split('\n')[0]}` }
  return failure ? { failed: failure }
    : !beside ? { failed: 'no answer' }
    : !String(beside.state ?? '').includes(`wrote ${besideJson(rnd, stem)}`) ? { failed: `no ${besideJson(rnd, stem)} of this invocation: ${lastLine(beside) || 'no state'}` }
    : !fits(beside, VERDICT) ? { failed: 'its answer is not the VERDICT shape' }
    : counts(beside)
}

if (args?.approved !== true) return { refused: 'not approved' }
if (!['on', 'postponed'].includes(FREE_SEATS)) return { refused: `FREE_SEATS is «${FREE_SEATS}», neither on nor postponed: fill the workflow again (make_lane_flow.py)` }
if (args?.verify !== undefined && !['sonnet', 'sol', 'haiku-trial'].includes(args.verify)) return { refused: 'verify must be sonnet, sol or haiku-trial' }
if (args?.rules !== undefined && !['full', 'lean'].includes(args.rules)) return { refused: 'rules must be full or lean' }
// Every result from here on carries `rules`, a refusal inside main too: the stages run inside main, and the last line adds the key.
const main = async () => {

// Where the lane is: one Haiku job reads the state, and asks whether the branch is behind origin/main. A log of a finished stage
// that is gone stops the run before any other agent; so does a branch behind main, before private-git and before any line.
phase('check-status')
// Azure 2004: a session loads its agent types when it starts, so a lean run started before the two definitions landed would fail at its first
// real agent. One call with a type that never exists starts no agent and its error lists the types the session has; `probe` is `agent` under
// another name because this call starts none, and the kit's call-site checks count the calls that do.
const probe = agent
if (RULES === 'lean') {
  let message = null
  try { await probe('preflight', { model: 'haiku', label: `Lane ${N} lean preflight`, phase: 'check-status', agentType: 'bayan-lane-none' }) } catch (error) { message = String(error?.message ?? error) }
  const listed = message === null ? null : message.match(/agent type 'bayan-lane-none' not found\. Available agents: ([^\r\n]*)/)
  if (!listed) return { stopped: `lean agents could not be checked: ${(message ?? 'the preflight call returned instead of throwing').slice(0, 200)}` }
  const loaded = listed[1].split(/[\s,]+/).map((name) => name.replace(/\.$/, ''))
  if (!['bayan-lane-job', 'bayan-lane-worker'].every((name) => loaded.includes(name))) return { stopped: 'lean agents not loaded: start this run from a session started after row 2004 was merged' }
}
const statusAnswer = await agent(`${JOB} you run three commands and return, as your whole answer, the lines they print, each exactly as it was printed, one per line — never a JSON object, a summary or a line of your own: the run reads only the lines that start «lane-state=», «spec=» and «main=». Run each with the Bash tool in the FOREGROUND, and in this order: the first, then the third, then the second — run the second ONLY when the third printed exactly «spec=exit=0», or when you did not run the third because this start is a restart; when you do not run it, no «main=» line is in your answer. The order is not a preference: the second can raise a hold that stops every lane of this change request in every session, and a lane whose spec its own check refuses must not raise it (Azure 1894). The first: s=$(python "${PIPE}/lane_state.py" "${LANE}" read --brief --counts) && echo "lane-state=$s" || echo "lane-state=none" — the second (Azure 1429: is the branch behind origin/main?): echo "main=$(${ENV} bash "${PIPE}/main_sync.sh" check L${N} 2>/dev/null | tail -n 1 | cut -b1-200)" — the third (Azure 1894: does the spec pass its own check?): python -I "${PIPE}/spec_check.py" --root "${GATE}" "${LANE}/SPEC.md" > "${LANE}/logs/spec-check.log" 2>&1; echo "exit=$?" >> "${LANE}/logs/spec-check.log"; echo "spec=$(tail -n 1 "${LANE}/logs/spec-check.log")" — and the third only on a start whose state holds no stage line: when the «lane-state=» line the first printed has any key inside its «last» object, this start is a restart whose spec was checked when the run was first started (Azure 1894), so do not run the third command, leave "${LANE}/logs/spec-check.log" as it is, and no «spec=» line is in your answer.\n${SAFE} Never edit any file yourself.`, { label: `Lane ${N} Haiku checks the status`, phase: 'check-status', model: 'haiku', agentType: agentFor('haiku'), disallowedTools: JOB_OFF })
const status = statusOf(statusAnswer)
if (!status) return { refused: 'the lane\'s state was not read', state: statusAnswer }
const { state, spec: specLine, main: mainLine } = status
const resumedFrom = state.next === 'private-git' ? null : state.next
let cursor = state.next, round = state.round, fixRounds = state.fixRounds, last = {}
let cut = null, report = null, verdict = null, excerpt = null, freeHunt = null, huntSeat = null, sonnetHunt = null, refuted = [], refuteDone = false, fixReport = null, port = null, replans = 0
// Row 3238 (R9, A13): each verifier item an accepted refute of this run refuted, once, for the gate; the rounds this run refuted
const verifyRefuted = [], refutedRounds = new Set()
const forgetRefutedFrom = (r) => {
  for (let at = verifyRefuted.length - 1; at >= 0; at--) if (verifyRefuted[at].round >= r) verifyRefuted.splice(at, 1)
  for (const k of [...refutedRounds]) if (k >= r) refutedRounds.delete(k)
}
const fixed = []
// K1: a minor or a note item starts no fix round; the run's report hands the rounds' counts to the gate. Counted from the severities
// the verdict the run already holds keeps (a Sol round's «verify-keys=» line, a Sonnet round's JSON, a resumed state's line) — never a retelling.
const minorsLeft = []   // { round, minor, note, log } per round accounted for with minor + note >= 1
const accounted = new Set()   // the rounds this run verified or counted from the state, each once
const severityCount = (v, severity) => (v?.discrepancies || []).filter((d) => d.severity === severity).length
const accountFor = (rnd, v) => {
  accounted.add(rnd)
  const at = minorsLeft.findIndex((e) => e.round === rnd)
  if (at >= 0) minorsLeft.splice(at, 1)
  const minor = severityCount(v, 'minor'), note = severityCount(v, 'note')
  if (minor + note > 0) minorsLeft.push({ round: rnd, minor, note, log: `logs/verify-r${rnd}.json` })
  minorsLeft.sort((a, b) => a.round - b.round)
}
// a resumed state's last verify round, when this run did not verify it: counted first, from its stored severities (A2, A8)
const countFromState = (s) => {
  const v = s?.last?.verify, data = isPlain(v?.data) ? listOf(v.data) : null
  if (Number.isInteger(v?.round) && !accounted.has(v.round) && data) accountFor(v.round, data)
}
const minorsText = () => {
  const entries = minorsLeft.map((e) => `r${e.round} minor=${e.minor} note=${e.note} (${e.log})`)
  const first = Math.min(...accounted)
  const omitted = accounted.size > 0 && first > 0 ? (first === 1 ? '; round r0 is not counted here: read logs/verify-r0.json' : `; rounds r0 to r${first - 1} are not counted here: read logs/verify-r0.json to logs/verify-r${first - 1}.json`) : ''
  return `${entries.join('; ') || 'none'}${omitted}`
}
// Azure 2001: per round, who verified, the script's SEAT line, why the last resort verified (null when Sol's verdict was taken), and
// the two verdicts side by side — beside only in the Haiku trial; in the result of every run but a 'sonnet' one.
const verifyLog = { by: [], seat: [], why: [], beside: [] }
let solRefused = null   // the round whose SEAT line said «refused: …»; once set, no later round of this run asks Sol
// The round of each verifyLog entry (seat, why, by): a round entered again (a REPLAN back to its verify) is logged once, so its
// entries, and any of a later round, are dropped before it is logged again.
const verifyRounds = []
const forgetFrom = (r) => {
  const at = verifyRounds.findIndex((k) => k >= r)
  if (at < 0) return
  verifyRounds.length = at
  for (const key of ['seat', 'why', 'by']) verifyLog[key].length = Math.min(verifyLog[key].length, at)
}
const blocking = () => (verdict?.discrepancies || []).filter((d) => d.severity === 'blocking')
// read --brief keeps an item that is no object with an object verdict as null in its place (A34): such an item survived nothing
const survived = () => refuted.filter((f) => isPlain(f) && isPlain(f.verdict) && !f.verdict.refuted)
// Row 3238 (R9, A2): a verifier's item the refute left standing goes to the fixer whatever its inScope; a round with no refute (a small
// run, a hunt by the last resort) keeps every blocking item of the verifier standing
const verifyStands = () => refuteDone ? survived().some((f) => f.source === 'verify') : blocking().length > 0
const toFix = () => survived().filter((f) => f.source === 'verify' || f.verdict.inScope)
const stands = () => refuteDone ? toFix().length > 0 : verifyStands() || toFix().length > 0
// Row 3238 (R8, A7, A10, A12): whether a refute's items judge every blocking item of the verdict, each a whole decision — null, or why not.
// The index check comes first; positions are the verify file's, 1-based, every severity counted. A list-form verdict (a Sonnet verify, a
// REPLAN) gives them, and the sorted indexes must equal them exactly. A counts-form verdict (fromCounts: Sol's keys, the status job's
// brief) gives none, so here the indexes need only be whole, distinct, within its total and as many as its blocking count (A17): the
// exact positions are `lane_state.py done refute`'s — the refuter's own state write reads logs/verify-r<k>.json and refuses with exit 2,
// nothing written, so `recorded()` below stops a refute whose positions are wrong.
const blockingPositions = (v) => (v?.discrepancies || []).flatMap((d, i) => (d.severity === 'blocking' ? [i + 1] : []))
const isIndex = (n) => typeof n === 'number' && Number.isInteger(n) && n >= 1
const standingOf = (items) => items.some((i) => i.source === 'verify' ? i.verdict.refuted === false : i.verdict.refuted === false && i.verdict.inScope === true)
const refuteFault = (answer, v) => {
  const items = Array.isArray(answer?.items) ? answer.items : []
  const got = items.filter((i) => isPlain(i) && i.source === 'verify').map((i) => i.index)
  const sorted = [...got].sort((a, b) => (isIndex(a) && isIndex(b) ? a - b : 0))
  const positions = blockingPositions(v)
  const total = (v?.discrepancies || []).length
  const judged = fromCounts.has(v)
    ? got.length === positions.length && got.every((n) => isIndex(n) && n <= total) && new Set(got).size === got.length
    : JSON.stringify(sorted) === JSON.stringify(positions)
  const expected = fromCounts.has(v) ? `${positions.length} whole, distinct index(es) from 1 to ${total}` : JSON.stringify(positions)
  if (!judged) return `the refuter did not judge every blocking item of the verifier: expected ${expected} got ${JSON.stringify(sorted)}`
  if (!Array.isArray(answer?.items)) return 'the refuter\'s answer is not whole: its «items» is not a list'
  if (!items.every((i) => isPlain(i) && isPlain(i.verdict) && typeof i.verdict.refuted === 'boolean' && typeof i.verdict.inScope === 'boolean')) return 'the refuter\'s answer is not whole: an item\'s verdict is no object, or its «refuted» or «inScope» is not true or false'
  if (items.some((i) => i.source === 'verify' && i.verdict.severity === 'note' && i.verdict.refuted === false)) return 'the refuter left a verifier item standing as a note: a paper item is refuted with severity «note», a standing one is not a note'
  return null
}
const after = () => (!stands() ? 'merge-in-gate' : fixRounds < MAX_FIXES ? 'fix' : 'report')
const stop = (stage, why, answer) => ({ stoppedAt: stage, round, why, answer, fixRounds, resumedFrom, skipped: SKIPPED, logs: `${LANE}/logs`, coder: CODER, ...(fixRounds > 0 ? { fixer: FIXER } : {}), ...(BY_SOL || BY_HAIKU ? { verify: verifyLog } : {}) })
// Azure 1894: a spec that does not pass its own check ends the run here, as MAIN BEHIND does. Only a start whose state holds no
// stage line is read: a lane started again is a restart (its spec was checked when the run was first filled and started). On such a
// start the checker's own «exit=0» is what admits the run — a missing or empty «spec=» line is no answer and admits nothing, so an
// agent that did not run the checker or did not report its line ends the run here too (A15: the check runs on every such start).
// The reason is the one sentence Azure 1894 names; the failures themselves are in logs/spec-check.log, which the result's `logs` gives.
if (!Object.keys(state.last || {}).length && specLine !== 'exit=0') return stop('check-status', 'the spec does not pass spec_check.py', state)
// A12: main_sync.sh check prints exactly one of «MAIN OK», «MAIN BEHIND <n>» and «MAIN UNKNOWN <reason>»; a start whose answer holds
// none of them did not run the hold check (Azure 1429) and goes no further.
const behind = mainLine.match(/^MAIN BEHIND (\d+)$/)
if (behind) return stop('check-status', `the branch is ${behind[1]} commit(s) behind origin/main: the main session runs main_sync.sh run, then starts this lane again`, state)
if (!/^MAIN (OK|UNKNOWN( .*)?)$/.test(mainLine)) return stop('check-status', 'main_sync.sh check did not print a status line', state)
// adopt(<the state>): where the run goes, and what an earlier start left for the stages it skips — only a check of the round in hand
// stands for it. The state's next stage after a round's checks is cross-checked against the answers it holds: the run merges, or
// fixes, on nothing it would not have decided itself. Read at the start, and again when a stage's agent answered REPLAN.
const adopt = (s) => {
  if (!isLaneState(s)) return { refused: 'the lane\'s state was not read', state: s }
  const lost = s.missing.find((m) => MISSING_LOG.test(m))
  if (lost) return { refused: `missing log ${LANE}/${lost}` }
  if (SMALL && (s.next === 'hunt' || s.next === 'refute')) return { refused: `the state goes on at ${s.next}, which a small run does not have` }
  cursor = s.next; round = s.round; fixRounds = s.fixRounds; last = s.last
  const checked = cursor === 'fix' ? round - 1 : round
  const kept = (stage) => (last[stage]?.round === checked ? last[stage].data : null)
  // the round's verify data in either form (rows 2559, 2569); data neither form reads is a state the run cannot read (A8), never a verify
  // taken as absent — a verify with no data object stays as it was
  const verifyData = isPlain(kept('verify')) ? listOf(kept('verify')) : kept('verify')
  if (last.verify?.round === checked && isPlain(last.verify.data) && verifyData === null) return { refused: 'the lane\'s state was not read', state: s }
  verdict = verifyData; huntSeat = kept('hunt')?.seat ?? null; excerpt = null; freeHunt = null
  sonnetHunt = kept('hunt')?.lastResort ? `source: sonnet (last resort)
(an earlier start of the run: ${LANE}/hunt/HUNT-sonnet.md)` : null
  // fix r1: a round entered again (a REPLAN back to its checks) forgets what this run refuted in it and after it; its refute comes again
  forgetRefutedFrom(['verify', 'hunt', 'refute'].includes(cursor) ? round : checked + 1)
  // Azure 2406: a state that lacks the verify (or the refute) of the round in hand is no ground for a merge, a fix or a report: with
  // `verdict` null, `stands()` is false and a lane that failed its verify would merge. Whole shapes only (A24, A29, A34).
  // Row 3238 (R8): it also judges every blocking item of the kept verdict, each a whole decision, its «standing» the items' own
  const refuteWhole = () => isPlain(kept('refute')) && Array.isArray(kept('refute').items) && kept('refute').items.every((i) => isPlain(i) && isPlain(i.verdict))
    && refuteFault(kept('refute'), verdict) === null && kept('refute').standing === standingOf(kept('refute').items)
  const noVerify = () => `the state goes on at ${cursor} with no verify of round ${checked} in it (${log('verify', checked, 'json')})`
  const noRefute = () => `the state goes on at ${cursor} with no refute of round ${checked} in it (${log('refute', checked, 'json')})`
  const verifyWhole = () => last.verify?.round === checked && VERDICT.properties.verdict.enum.includes(verdict?.verdict)
  // only the last resort's own line (lastResort: true, written by this run) spares the refute; any other value owes it (A21)
  const refuteOwed = !SMALL && kept('hunt')?.lastResort !== true
  refuteDone = refuteOwed && refuteWhole()   // R9: the round in hand was refuted by an earlier start
  // fix r1: only a refute the round owed and judged whole is read — a refute line left in a round the last resort hunted decides nothing
  refuted = refuteDone ? kept('refute').items : []
  if (cursor === 'report' && last['merge-in-gate']?.round !== checked) {
    // the report with nothing merged is the end of the fix rounds: the last fix is done and something still stands (R4, A7)
    if (!(fixRounds === MAX_FIXES && last.fix?.round === checked)) return { refused: `the state goes on at report with no merge in it while round ${checked} leaves a merge or a fix (${log('verify', checked, 'json')}, ${log('refute', checked, 'json')})` }
    if (!verifyWhole()) return { refused: noVerify() }
    if (refuteOwed && !refuteWhole()) return { refused: noRefute() }
    if (!stands()) return { refused: `the state goes on at report with no merge in it while round ${checked} leaves a merge or a fix (${log('verify', checked, 'json')}, ${log('refute', checked, 'json')})` }
  }
  if (['hunt', 'refute', 'fix', 'merge-in-gate'].includes(cursor) && !verifyWhole()) return { refused: noVerify() }
  if ((cursor === 'fix' || cursor === 'merge-in-gate') && refuteOwed && !refuteWhole()) return { refused: noRefute() }
  if (cursor === 'merge-in-gate' && stands()) return { refused: `the state goes on at merge-in-gate while something stands in round ${checked} (${log('verify', checked, 'json')}, ${log('refute', checked, 'json')})` }
  if (cursor === 'fix' && !stands()) return { refused: `the state goes on at fix while nothing stands in round ${checked} (${log('verify', checked, 'json')}, ${log('refute', checked, 'json')})` }
  countFromState(s)
  return null
}
const refusal = adopt(state)
// Row 3238 (A13): a run started again names the refute logs of the rounds an earlier start checked, which it did not refute itself
const earlierUpTo = ['fix', 'merge-in-gate', 'report'].includes(state.next) ? (state.next === 'fix' ? state.round - 1 : state.round) : state.round - 1
const refuteLogs = () => (resumedFrom === null || SMALL ? {} : { refuteLogs: Array.from({ length: Math.max(0, earlierUpTo + 1) }, (_, k) => k).filter((k) => !refutedRounds.has(k)).map((k) => log('refute', k, 'json')) })
// Row 3238 (R6, A6, A12; Mohammad 2026-12-06): the verifier's blocking items go through the refute too — refuted only on evidence, standing when unsure
const verifyItemsText = (rnd) => `The verifier's blocking discrepancies of this round are in ${log('verify', rnd, 'json')}: give one item for EACH of them as well — source «verify», index its 1-based position in that file's «discrepancies» (counting every severity), title its claim. A verifier's item is refuted=true only when its reason names evidence that disproves the specific blocking claim. A passing worktree run rebuts a claim that the named test fails on the worktree; it does not rebut a claim that the test asserts the wrong thing, passes on the lane's baseline, or misses the reported wrong behaviour. To rebut a wrong-assertion claim, cite the matching assertion inside the named test; to rebut a baseline-pass claim, cite evidence that the reported run was invalid, or a valid fail-first run in which the named test reaches and fails its assertion. If the item concerns only the report or its proof papers, set severity «note» and refuted=true, and name the evidence that shows the claim is about the papers only; when that is not established, refuted=false and a severity other than «note». When the evidence does not settle the claim — when you are unsure, refuted=false (Mohammad, 2026-12-06). The hunt's findings keep their own rule below.`
if (refusal) return refusal
// turn(<a stage's first answer>, stage, round): null when the stage ran (or simply did not record), else { end } — the run's result —
// or { replanned } when the agent answered REPLAN: the state it carries is adopted and the loop dispatches again.
// A wait that failed ends the run here too: main_sync.sh wait prints one of WAIT_FAILED's lines when it exits 1, the agent relays it
// and does nothing else (holdFirst), and a stage whose first agent writes no state line — the hunt's excerpt — would otherwise go on
// to its next agent without the sync's GO (verify r2 of lane 909).
const WAIT_FAILED = /^(the lane's state was not read|the stage could not be admitted)$/
// The «s» flag: the brief is JSON printed raw, and U+2028 or U+2029 inside one of its texts is a line terminator to «.» (fix r3 of lane 958)
const REPLAN_LINE = /^REPLAN (\{.*\})$/s
const turn = (answer, stage, rnd) => {
  const line = lastLine(answer)
  // A2 (lane 958): a job that waited and was told to replan ran no stage, whatever text the brief state it relays holds
  if (!REPLAN_LINE.test(line) && recorded(answer, stage, rnd)) return null
  if (/^HOLD TIMEOUT\b/.test(line)) return { end: stop(stage, 'held past 180 minutes by the main branch sync', answer) }
  if (WAIT_FAILED.test(line)) return { end: stop(stage, `main_sync.sh wait ended without GO: ${line}`, answer) }
  const plan = line.match(REPLAN_LINE)
  if (!plan) return null
  let s = null
  try { s = JSON.parse(plan[1]) } catch { return { end: stop(stage, 'the stage answered REPLAN with a state that is no JSON', answer) } }
  if (++replans > MAX_REPLANS) return { end: stop(stage, `the state moved ${MAX_REPLANS} times while stages waited (REPLAN): read ${LANE}/STATE.jsonl`, answer) }
  const refused = adopt(s)
  return refused ? { end: refused } : { replanned: true }
}

// The checks of a round and the fix that follows them. The hunt is the hunt seat's (CLAUDE.md «Claude decides and verifies…», the
// review seats: GLM 5.3 Flash and Qwen 3.8, the free hunters; a Sonnet agent on the real files only as the seat's last resort), never a
// model of the coder's kind; the verifier's kind only CHOOSES the excerpt; it does not hunt. The refute is for a free model's
// findings, made on an excerpt: the last resort's findings were made on the whole change, are not refuted by another Sonnet agent and
// go to Claude at the gate as they are (hunt.sonnetHunt, marked with their source) — its hunt then ends the round.
// While the free models are postponed the hunt is Codex Sol 6.2's on the lane's real files, with no excerpt; the refute checks its
// findings the same way, and the last resort hunts only when Sol was asked and was silent.
while (cursor !== 'report') {
  if (cursor === 'private-git') {
    phase('private-git')
    cut = handed(args?.cut) || await agent(`${JOB} ${holdFirst('private-git', 0)} The task: you run two commands and return what they printed, nothing else. The first, with the Bash tool in the FOREGROUND (never run_in_background), timeout 600000: ${started('private-git', 0, 'cut_lane.sh', `${ENV} ${ADMITTED('private-git', 0)}`)} ${GATE_NAME} ${N} — and while its last line says RUN STILL RUNNING, run the command it names again (foreground). When it says RUN DONE, the second: { grep -q '^exit=0' "${log('private-git', 0)}" && ${record('private-git', 0, { worktree: WT, work: LANE })}; echo "state-exit=$?"; } 2>/dev/null — Return the first's printed log exactly, then the second's output.\n${SAFE} Never edit any file yourself.`, { label: `Lane ${N} Haiku makes the private Git`, phase: 'private-git', model: 'haiku', agentType: agentFor('haiku'), disallowedTools: JOB_OFF })
    if (!handed(args?.cut)) { const t = turn(cut, 'private-git', 0); if (t?.end) return t.end; if (t) continue }
    // «state-exit=0» is printed only when the second command's grep found the log's own «exit=0» and the state line was written, so it
    // proves the cut as well: a job that returned a summary in place of the printed log no longer stops a cut that succeeded (lane 459,
    // 2026-11-08).
    if (!clean(cut) && !/state-exit=0\b/.test(cut || '')) return stop('private-git', 'cut_lane.sh did not end with exit=0', cut)
    if (!handed(args?.cut) && !recorded(cut, 'private-git', 0)) return stop('private-git', 'the state line was not written', cut)
    cursor = 'code'
    continue
  }
  if (cursor === 'code') {
    phase('code')
    report = await agent(`${SUB} ${holdFirst('code', 0)} You are the coder of Lane ${N} of Bayan (بيان): ${WHAT}. Read the whole spec at ${LANE}/SPEC.md first (every line, including the amendments at its end, which win over the lines above), and FINDINGS.md beside it if there is one; then do exactly what it says inside the worktree ${WT} only. ${FROM_CONTEXT} ${FROM_LSP} ${FROM_RANGES} ${TEST_ROWS} ${BASELINE_PROOF} ${TEST_FIRST} ${CLOSING_PROOF} ${REPORT_TABLE} Mohammad approved this plan. Before running checkpoints, set and export the shell variable LANE to this lane's absolute folder, and run each checkpoint from the lane worktree's root in Git Bash. When the spec's REQUIREMENTS are grouped under «### Slice <k>» headings, code the slices in order; after each, run its Checkpoint command and save its output as ${LANE}/logs/checkpoint-s<k>.log with exactly exit=<decimal exit code> as the last line; when a checkpoint fails, stop there, start no later slice, and report the slices done and the failing checkpoint's output. Before you write code, Read ${SKILLS}/csharp-refactoring/SKILL.md when the spec's GOAL or REQUIREMENTS rename, move, extract, inline, merge or split code, and ${SKILLS}/optimizing-ef-core-queries/SKILL.md when its FILES name a .cs file under backend/ that queries a database — a repository, a DbContext, or LINQ over a DbSet; read neither otherwise. Each opens with «Bayan's amendments», which win over the rest of it, and this brief and the spec win over both: the tests you run are the ones this brief names, never a whole suite a skill asks for. Name in your report each skill you read, or «skills read: none». ${again('task')}\n\nHard rules (the worktree's CLAUDE.md binds you):\n- ${SAFE} Never undo your own edit through git; write the file back instead. The changed paths the worktree was made with (${log('private-git', 0)}, «changed paths <k>») are your baseline and stay as they are.\n- ${AFFECTED_TESTS} Save every log under ${LANE}/logs/ with the exit code as its last line. ${FOREGROUND}\n- Keep each file's BOM and line endings as they are. Nothing left unused, one type per file in its folder's namespace, reuse proved, no schema change.\n- Your report is your final text, with the git log -1 --oneline and git status --porcelain | wc -l lines you ran first, every added test's name, and an UNVERIFIED line for anything not run (never claim a run you did not make).\n- ${endsText('code', 0)}`, { label: `Lane ${N} codes (${CODER}) ${ROWS}`, phase: 'code', model: CODER, effort: CODE_EFFORT, agentType: agentFor(CODER), disallowedTools: LEAN })
    const t = turn(report, 'code', 0); if (t?.end) return t.end; if (t) continue
    if (!recorded(report, 'code', 0)) return stop('code', 'the coder did not end with its state line', report)
    cursor = 'verify'
    continue
  }
  if (cursor === 'fix') {
    phase('fix')
    round = fixRounds + 1
    fixReport = await agent(`${SUB} ${holdFirst('fix', round)} You are the coder of Lane ${N} of Bayan, fix round ${round} of at most ${MAX_FIXES}. Worktree ${WT}; spec ${LANE}/SPEC.md (amendments win). ${FROM_CONTEXT} ${FROM_LSP} ${FROM_RANGES} ${TEST_ROWS} Read ${SKILLS}/systematic-debugging/SKILL.md first and find each failure's root cause by its phases before any edit; its «Bayan's amendments» win over the rest of it, and this brief wins over both. In the last round (round ${MAX_FIXES}), say in your report whether the design the spec chose is itself the cause, and why. Name in your report each skill you read. ${again('fix')} Fix exactly what still stands after the checks of round ${round - 1}, nothing else — each with a fail-first test (run against the code before your fix, paste the failure): ${SMALL ? `the verifier's blocking discrepancies (${log('verify', round - 1, 'json')})` : refuteDone ? `the verifier's blocking discrepancies that the refute left standing — items of source «verify» with refuted false in ${log('refute', round - 1, 'json')}, each by its index in ${log('verify', round - 1, 'json')}; the hunt's findings that the refute left standing with inScope true (${log('refute', round - 1, 'json')})` : `the verifier's blocking discrepancies — every blocking discrepancy of that file when the round had no refute (a small run, or a hunt by the last resort): ${log('verify', round - 1, 'json')}; do not read a refute file of that round`}. ${LEAVE_MINORS} ${CLOSING_PROOF} ${REPORT_TABLE} ${FIX_DELTA} ${AFFECTED_TESTS} ${READ_IN_PARTS} Logs under ${LANE}/logs/ named fix-*.log with the exit code last. ${SAFE} Keep BOM and line endings; nothing left unused. Your report is your final text (files and lines, tests added, the classes run with their counts, git status --porcelain | wc -l, UNVERIFIED lines).\n\n${endsText('fix', round)}`, { label: `Lane ${N} Opus fixes, round ${round}`, phase: 'fix', model: FIXER, agentType: agentFor(FIXER), disallowedTools: LEAN })
    const t = turn(fixReport, 'fix', round); if (t?.end) return t.end; if (t) continue
    if (!recorded(fixReport, 'fix', round)) return stop('fix', 'the coder did not end with its state line', fixReport)
    fixed.push(...toFix().filter((f) => f.source !== 'verify').map((f) => f.title))
    fixRounds = round; verdict = null; excerpt = null; freeHunt = null; huntSeat = null; sonnetHunt = null; refuted = []; refuteDone = false
    cursor = 'verify'
    continue
  }
  if (cursor === 'verify') {
    phase('verify')
    const schema = SMALL ? LAST(VERDICT) : VERDICT
    const asksSol = BY_SOL && solRefused === null   // A6: a round after a refusal is the Sonnet verifier's from its first agent, which waits for the main sync
    const first = asksSol
      ? { prompt: solJob(round), label: `Lane ${N} Sol verifies the report (Haiku runs verify-sol.sh)`, model: 'haiku', off: JOB_OFF }
      : { prompt: verifyBrief(round, `${holdFirst('verify', round, true)} ${BY_SOL ? `Codex Sol refused for its account's balance or quota in round ${solRefused} of this run, so you verify this round, as the last resort. ` : ''}`, SMALL, endsJson('verify', round)), label: BY_SOL ? REFUSED_LABEL : round === 0 ? `Lane ${N} Sonnet verifies the report` : `Lane ${N} Sonnet re-verifies fix ${round}`, model: 'sonnet', off: LEAN }
    let v
    try { v = await askVerify(first.prompt, first.label, first.model, asksSol ? RELAYED : schema, undefined, first.off) } catch (error) {
      // A11: a Sol job whose answer never fitted its schema throws; that is the clean stop, never a thrown run
      if (!asksSol) throw error
      return stop('verify', 'Sol completion could not be established', String(error?.message ?? error).slice(0, 200))
    }
    const t = turn(v, 'verify', round); if (t?.end) return t.end; if (t) continue
    let proved = false   // Sol's verdict taken on a proof line whose state-exit says the record wrote the round's line (Azure 2352)
    if (BY_SOL && !asksSol) {
      // The refused round itself, entered again, keeps its one entry: its refusal.
      if (round === solRefused) forgetFrom(round + 1)
      else { forgetFrom(round); verifyRounds.push(round); verifyLog.seat.push(null); verifyLog.why.push(`Sol refused earlier in this run (round ${solRefused})`); verifyLog.by.push(REFUSED_BY) }
    } else if (BY_SOL) {
      const job = v
      const keys = verifyKeys(job)   // lane 958: only the line the job's command printed; a key the model wrote in the answer is never read
      // A6: the second command's proof line, which bash prints from the log after the script ended (Azure 2352), is the one source of the
      // ended code, the seat and the verdict; without a finished log nothing else may run on the worktree.
      const proof = solProof(job)
      if (!job || !proof || proof.ended === null) return stop('verify', 'Sol completion could not be established', job)
      const seat = proof.seat
      forgetFrom(round); verifyRounds.push(round); verifyLog.seat.push(seat)
      // The seat's own state only: a refusal's detail is Codex's log text and may hold any words.
      if (proof.ended === 3 || /^SEAT verify answered=\d+ asked=\d+ :: sol=changed\(/.test(seat || '')) return stop('verify', 'the verifier changed the worktree', job)
      const seated = (seat || '').match(/^SEAT verify answered=[01] asked=[01] :: sol=(answered|silent|not-asked)\(.*\)$/)
      const line = proof.verdict?.match(/^VERDICT (\S+) discrepancies=(\d+) blocking=(\d+)$/)
      let why = null
      const refused = !!seated && /^SEAT verify answered=0 asked=1 :: sol=silent\((?:\d+ )?refused: /.test(seat)
      if (!seat) why = 'no SEAT line'
      else if (!seated) why = `a malformed SEAT line: ${seat}`
      else if (refused) why = `Sol refused (balance or quota): ${seat}`
      else if (seated[1] !== 'answered') why = `Sol ${seated[1]}: ${seat}`
      else if (!line) why = 'Sol answered without a valid VERDICT line'
      // rows 2559, 2569: Sol answered with a valid VERDICT line, so the verdict is Sol's — keys the run cannot read stop here for Claude,
      // never the last resort, whose lighter verdict would replace Sol's (lane 964's verify r3)
      else if (keys === 'none' || keys === 'over' || !keys || !isVerifyKeys(keys, SMALL)) {
        const reason = keys === 'none' ? 'its verdict file is not there' : keys === 'over' ? 'its keys are over the relay\'s cap' : 'its keys are not the run\'s shape'
        return stop('verify', `Sol answered (${proof.verdict}), but the run could not read its verdict: ${reason} — read logs/verify-r${round}.json; the state line is ${proof.stateExit === 0 ? 'written' : 'not written'}`, job)
      } else if (keys.verdict !== line[1] || keys.discrepancies.length !== Number(line[2]) || blockingOf(keys) !== Number(line[3])) return stop('verify', 'the job\'s verdict is not the file\'s', job)
      // The proof's state-exit is the exit of the command chain that ends with the record, so 0 says lane_state.py wrote the line; the
      // line the record printed is not asked for besides, since a job may keep the proof and drop it (lane 907's verify r0, 2026-11-29).
      else if (proof.stateExit !== 0) return stop('verify', 'the state line was not written', job)
      proved = !why
      if (proved) v = keys
      verifyLog.why.push(why)
      verifyLog.by.push(refused ? REFUSED_BY : why ? 'sonnet (sol silent)' : 'sol')
      if (refused) solRefused = round
      if (why) {
        const opening = refused ? `Codex Sol refused this round for its account's balance or quota (${why}), so you verify it, as the last resort. ` : `Codex Sol gave the run no verdict for this round (${why}), so you verify it, as the last resort. `
        v = await askVerify(verifyBrief(round, opening, SMALL, endsJson('verify', round)), refused ? REFUSED_LABEL : `Lane ${N} Sonnet verifies (Sol silent)`, 'sonnet', schema)
      }
    }
    verdict = v
    if (!proved && !recorded(verdict, 'verify', round)) return stop('verify', 'the verifier did not end with its state line', verdict)
    if (SMALL ? verdict.standing !== verifyStands() : 'standing' in verdict) return stop('verify', `the verifier's «standing» (${verdict.standing}) is not the run's (${SMALL ? verifyStands() : 'none: the refute ends the round'})`, verdict)
    accountFor(round, verdict)
    // Azure 2064: the Haiku verifier beside the deciding Sonnet one, after the decider's answer was taken, sequentially (the two share the worktree).
    if (BY_HAIKU) verifyLog.beside.push({ round, sonnet: counts(verdict), haiku: await askBeside(round, HAIKU_BESIDE, `Lane ${N} Haiku verifies beside Sonnet, round ${round}`, 'haiku', agentFor('sonnet')) })
    cursor = SMALL ? after() : 'hunt'
    continue
  }
  if (cursor === 'hunt') {
    phase('hunt')
    if (!SOL) {
      excerpt = await agent(`${SUB} ${holdFirst('hunt', round)} Lane ${N} of Bayan: choose the free models' hunt excerpt. Read the lane's change in ${WT} (spec ${LANE}/SPEC.md; the coder's report ${log('code', 0)}${round ? `, and the fix reports ${LANE}/logs/fix-r1.md to fix-r${round}.md` : ''}) and write to ${LANE}/hunt/FILE.ts the at most 50 most bug-prone lines of the CHANGED code, verbatim, whole blocks (a method or a branch), nothing rewritten — no paths, hosts, keys or names of people. Then return those lines. Do not judge or hunt them. Edit no repository file. ${SAFE}`, { label: `Lane ${N} Sonnet chooses the hunt excerpt`, phase: 'hunt', model: 'sonnet', agentType: agentFor('sonnet'), disallowedTools: LEAN })
      const t = turn(excerpt, 'hunt', round); if (t?.end) return t.end; if (t) continue
    }
    // With the free models postponed the job writes no state line while no hunter answered: the last resort writes it, or the run
    // stops at the hunt below and a start again hunts again.
    const hunters = SOL
      ? { script: 'hunt-sol.sh', silent: 'answered=0 asked=', none: 'no hunter answered: the last resort hunts, or the run stops at the hunt — no state line yet', label: `Lane ${N} Sol hunts the real files (Haiku runs it)` }
      : { script: 'free_hunt.sh', silent: 'answered=0 asked=[1-9]', none: 'every hunter asked was silent: the last resort hunts, no state line yet', label: `Lane ${N} GLM and Qwen hunt (Haiku runs them)` }
    try {
      freeHunt = await agent(`${JOB} ${SOL ? `${holdFirst('hunt', round, true)} The task: ` : ''}you run two commands and report (up to 12 minutes). The first, with the Bash tool in the FOREGROUND (never run_in_background), timeout 600000: ${started('hunt', round, hunters.script, HUNT_ENV)} L${N} "${WT}" — and while its last line says RUN STILL RUNNING, run the command it names again (foreground). When it says RUN DONE, the second: S=$(python "${PIPE}/lane_state.py" "${LANE}" seat hunt ${round}); grep -qE '^SEAT hunt ${hunters.silent}' "${log('hunt', round)}" && echo "${hunters.none}" || ${record('hunt', round)} > /dev/null 2>&1; rc=$?; echo "$S"; echo "state-exit=$rc" — Return three fields: in «seat» the one line the second command printed that starts with «hunt-seat=», character for character and nothing else; in «proof» the one line it printed that starts with «state-exit=», character for character and nothing else; in «state» the first's printed log exactly, then the second's output, word for word. ${SAFE} Never edit any file yourself.`, { label: hunters.label, phase: 'hunt', model: 'haiku', agentType: agentFor('haiku'), schema: HUNT_RELAYED, disallowedTools: JOB_OFF })
    } catch (error) {
      // A11: a job whose answer never fitted its schema throws; that is a clean stop at the hunt, never a thrown run
      return stop('hunt', 'the hunt job did not return its relay', String(error?.message ?? error).slice(0, 200))
    }
    if (SOL) { const t = turn(freeHunt, 'hunt', round); if (t?.end) return t.end; if (t) continue }
    huntSeat = huntSeatOf(freeHunt)   // A7: the line lane_state.py printed, never the display tail
    // A postponed hunt that asked no model — codex.exe not found, nothing to hunt, an input missing — is Claude's to read: no last
    // resort, no refute and no later stage. The counts are the line's head: a refusal's detail is Codex's log text.
    if (SOL && /^SEAT hunt answered=0 asked=0 ::/.test(huntSeat || '')) return stop('hunt', `no hunter was asked: ${huntSeat}`, freeHunt)
    if (everySilent(huntSeat)) {
      const hunted = await agent(`${SUB} You hunt Lane ${N} of Bayan (بيان) as the hunt seat's last resort: every free hunter that was asked was silent — ${huntSeat}. Read ${LANE}/hunt/PROMPT_HUNT.md and do exactly what it says. The code is the lane's whole change in the worktree ${WT}, the real files: run git status --porcelain and git diff there, read only, and read a new file whole. The spec is ${LANE}/SPEC.md (the amendments at its end win); the coder's report is ${log('code', 0)}${round ? `, with the fix reports ${LANE}/logs/fix-r1.md to fix-r${round}.md` : ''}. Run no suite. Write your findings to ${LANE}/hunt/HUNT-sonnet.md — the gate reads them there — and return them whole as your final message. Edit no repository file. ${SAFE} ${READ_IN_PARTS}\n\nWhen the hunt is done and its file written, and only then, run, named «Lane ${N} state», ${record('hunt', round, { seat: huntSeat, lastResort: true, standing: verifyStands() })} — it prints «${said('hunt', round)}»: put that printed line last in your final message. If the hunt failed or the file could not be written, do not run it: say what failed.`, { label: `Lane ${N} Sonnet hunts the real files, the last resort`, phase: 'hunt', model: 'sonnet', agentType: agentFor('sonnet'), disallowedTools: LEAN })
      if (!recorded(hunted, 'hunt', round)) return stop('hunt', 'the last resort did not end with its state line', hunted)
      sonnetHunt = `source: sonnet (last resort)\n${hunted}`
      cursor = after()
    } else {
      // the record's own output is not relayed (A7): its exit, printed beside, says whether the line was written — a whole «proof» field
      // alone decides; without one, the record's printed line or a zero exit read from «state» lets the refute run (a non-zero one never vetoes it)
      const exit = huntExitOf(freeHunt)
      const byField = exitIn(ownLine(freeHunt, 'proof', 'state-exit=')) !== null
      if (byField ? exit !== 0 : !recorded(freeHunt, 'hunt', round) && exit !== 0) return stop('hunt', 'the state line was not written', freeHunt)
      cursor = 'refute'
    }
    continue
  }
  if (cursor === 'refute') {
    phase('refute')
    const whoHunted = SOL
      ? `Codex Sol 6.2 hunted Lane ${N} of Bayan on the lane's real files — the whole change, not a ≤50-line excerpt — so a finding may still be wrong about another layer or about what the spec decided. Its output is ${log('hunt', round)} (the printed log) with ${LANE}/hunt/HUNT-sol.md — there only when it answered`
      : `The free models hunted Lane ${N} of Bayan on a ≤50-line excerpt; they saw nothing else, so many findings will be wrong about the surrounding code. Their output is ${log('hunt', round)} (the printed log) with ${LANE}/hunt/HUNT-glm.md and ${LANE}/hunt/HUNT-qwen.md — each there only when its model answered`
    const triage = await agent(`${SUB} ${holdFirst('refute', round, true)} ${whoHunted}; no finding gives an empty «items».${blocking().length > 0 ? ` ${verifyItemsText(round)}` : ''} For EACH hunt finding, try to REFUTE it against the real code in ${WT} (spec ${LANE}/SPEC.md — the amendments win): refuted=true when the real code ${SOL ? '' : 'outside the excerpt '}or another layer prevents it, or the spec decided it on purpose, or the evidence does not hold — default to refuted when unsure. Read ${SKILLS}/fp-check/SKILL.md and ${SKILLS}/fp-check/references/standard-verification.md first, and decide each finding by its standard route; its «Bayan's amendments» win over the rest of it, except that registering a surviving finding is the main session's, never yours; each item's reason names the gate or the evidence that decided it. Name in the text you write to the log each skill you read. For a finding that holds give the file, line, the input that breaks it, its real severity, and inScope: true only when fixing it stays inside this lane's spec and file list. Read-only on the repository: edit nothing in it. ${SAFE} ${READ_IN_PARTS}\n\nSet «standing» to true when at least one item of source «verify» has refuted false, or at least one hunt finding has refuted false and inScope true, else to false.\n\n${endsJson('refute', round)}`, { label: SOL ? `Lane ${N} Sonnet checks each Sol hunt finding` : `Lane ${N} Sonnet checks each free-hunt finding`, phase: 'refute', model: 'sonnet', agentType: agentFor('sonnet'), schema: TRIAGE, disallowedTools: LEAN })
    const t = turn(triage, 'refute', round); if (t?.end) return t.end; if (t) continue
    // R8 (A7): the index check, then the standing check, then the state line's receipt — a partial triage stops for its real reason
    const fault = refuteFault(triage, verdict)
    if (fault) return stop('refute', fault, triage)
    if (triage.standing !== standingOf(triage.items)) return stop('refute', `the refuter's «standing» (${triage.standing}) is not the run's (${standingOf(triage.items)})`, triage)
    if (!recorded(triage, 'refute', round)) return stop('refute', 'the refuter did not end with its state line', triage)
    refuted = triage.items; refuteDone = true; refutedRounds.add(round)
    for (const i of refuted) if (i.source === 'verify' && i.verdict.refuted === true && !verifyRefuted.some((e) => e.round === round && e.index === i.index)) verifyRefuted.push({ round, index: i.index, title: i.title })
    cursor = after()
    continue
  }
  if (cursor === 'merge-in-gate') {
    phase('merge-in-gate')
    // A merge that had already landed (merged.tree) is merged again from that tree, so nothing moves the second time. The state
    // line is written by lane_state.py only when port_locked.sh printed exit=0 and verify_port.py's summary misses no added line.
    const merge = handed(args?.port) || await agent(`${JOB} ${holdFirst('merge-in-gate', round)} The task: you run two commands and return what they printed, nothing else (the first may wait up to 60 minutes for another lane's merge-in-gate). The first, with the Bash tool in the FOREGROUND (never run_in_background), timeout 600000: ${started('merge-in-gate', round, 'port_locked.sh', `${ENV} ${ADMITTED('merge-in-gate', round)}`)} ${GATE_NAME} ${N} $(cat "${LANE}/merged.tree" 2>/dev/null) — and while its last line says RUN STILL RUNNING, run the command it names again (foreground). When it says RUN DONE, the second: { ${ENV} bash "${PIPE}/export_hunt_patches.sh" ${N}; python "${PIPE}/verify_port.py" "${GATE}" "${WORK}/L${N}.patch" > "${LANE}/logs/verify-port-r${round}.log" 2>&1; tail -n 4 "${LANE}/logs/verify-port-r${round}.log" | cut -b1-${PORT_LINE_BYTES}; ${record('merge-in-gate', round, { gate: GATE_NAME })}; echo "state-exit=$?"; } 2>/dev/null — Return the first's printed log exactly, then the second's output.\n${SAFE} Never edit any file yourself.`, { label: `Lane ${N} Haiku runs merge-in-gate`, phase: 'merge-in-gate', model: 'haiku', agentType: agentFor('haiku'), disallowedTools: JOB_OFF })
    if (!handed(args?.port)) { const t = turn(merge, 'merge-in-gate', round); if (t?.end) return t.end; if (t) continue }
    port = merge
    // lane_state.py writes the merge-in-gate line only when the log holds port_locked.sh's own «exit=0» (its «done» refuses
    // otherwise), so a written line proves the merge as well: a job that summarised the log in place of printing it no longer stops
    // a merge that landed (lane 465, 2026-11-11 — the private-git step's rule, the same reason).
    if (!clean(port) && !recorded(port, 'merge-in-gate', round)) return stop('merge-in-gate', 'port_locked.sh did not end with exit=0', port)
    if (!handed(args?.port) && !recorded(port, 'merge-in-gate', round)) return stop('merge-in-gate', 'the merge is not proved: verify_port.py misses an added line or a file, or the state line was not written', port)
    cursor = 'report'
  }
}
// only a merge of the round in hand is this run's merge: a report after the last fix can still hold an earlier round's line
if (port === null) port = last['merge-in-gate']?.round === round ? `merged by an earlier start of the run (${log('merge-in-gate', last['merge-in-gate'].round)})` : `merge-in-gate skipped: something still stands after ${fixRounds} fix round(s)`

phase('report')
reportRound = round   // Azure 2428: the round the report file is named by
minorsReportText = minorsText()   // K1: the report's line of the minor and note items no round fixed
return { port, cut, report, verdict, hunt: { excerpt, freeHunt, sonnetHunt }, seats: { hunt: huntSeat }, failed: seatError(huntSeat) ? ['hunt'] : [], findings: refuted, fixed, leftForRegister: survived().filter((f) => f.source !== 'verify' && !f.verdict.inScope).map((f) => f.title), verifyRefuted, ...refuteLogs(), minorsLeft, fixReport, fixRounds, standing: stands(), resumedFrom, skipped: SKIPPED, logs: `${LANE}/logs`, coder: CODER, ...(fixRounds > 0 ? { fixer: FIXER } : {}), ...(BY_SOL || BY_HAIKU ? { verify: verifyLog } : {}) }
}
// Azure 2428: the lane's item in Azure shows a stop and the report — each recorded by one Haiku job, after the run has ended, through
// lane_state.py (`stopped`, `reported`: the kit's own state write; each once, by its file). The job runs one command the run writes whole:
// the text through a quoted here-document (the shell expands nothing in it), the file's name chosen by the shell itself — the stop's
// stop-r<round>-<k>.md, <k> the next number no file of the logs folder holds, so an earlier stop's reason is never overwritten (A25) — then
// the event, then «exit=<its exit>». The job's answer must hold lane_state.py's «state:» line and «exit=0»; anything else, or a job that
// fails, is said in the value and changes nothing else.
const SNIPPET = 4000
const TEXT_END = 'BAYAN-EVENT-TEXT-END'
let reportRound = 0, minorsReportText = 'none'
const hereDocument = (text) => text.split('\n').filter((line) => line.trim() !== TEXT_END).join('\n')
const eventJob = async (what, recorded, command) => {
  const brief = `${JOB} you record ${what} in the lane's folder: run the command between COMMAND-BEGIN and COMMAND-END below (the markers themselves are not part of it) as ONE call of the Bash tool in the FOREGROUND, exactly as it is written, every line of it — it writes the file and then the lane's state — and answer with what it printed, nothing else. ${SAFE} Never write, edit or delete a file yourself: the command does.\nCOMMAND-BEGIN\n${command}\nCOMMAND-END`
  try {
    const answer = await agent(brief, { label: `Lane ${N} Haiku records ${what}`, phase: what === 'the report' ? 'report' : 'check-status', model: 'haiku', agentType: agentFor('haiku'), disallowedTools: JOB_OFF })
    const said = String(answer ?? '')
    return /^exit=0$/m.test(said) && recorded.test(said) ? null : `the ${what} was not recorded in the lane's state: the command answered «${said.trim().slice(-200)}»`
  } catch (error) {
    return `the ${what} was not recorded in the lane's state: ${String(error?.message ?? error).slice(0, 200)}`
  }
}
const recordStop = (r) => eventJob('the stop', /^state: stopped\b/m,
  `k=1; while [ -e "${LANE}/logs/stop-r${r.round}-$k.md" ]; do k=$((k+1)); done; cat > "${LANE}/logs/stop-r${r.round}-$k.md" <<'${TEXT_END}' && python "${PIPE}/lane_state.py" "${LANE}" stopped ${r.stoppedAt} ${r.round} "stop-r${r.round}-$k.md"; echo "exit=$?"\n`
  + `${hereDocument(`stopped at ${r.stoppedAt} (round ${r.round}): ${r.why}\n${(typeof r.answer === 'string' ? r.answer : JSON.stringify(r.answer ?? '')).slice(0, SNIPPET)}`)}\n${TEXT_END}`)
const recordReport = (r) => eventJob('the report', /^state: reported\b/m,
  `cat > "${LANE}/logs/report-r${reportRound}.md" <<'${TEXT_END}' && python "${PIPE}/lane_state.py" "${LANE}" reported report-r${reportRound}.md; echo "exit=$?"\n`
  + `${hereDocument(`Lane ${N}: report of the run, round ${reportRound}, ${r.fixRounds} fix round(s). standing: ${r.standing}. port: ${String(r.port ?? '').slice(0, 300)}\nverdict: ${r.verdict?.verdict ?? 'none'}. findings: ${(r.findings || []).length}. left for the register: ${(r.leftForRegister || []).join('; ') || 'none'}\nminor and note items no round fixed, for the gate (rounds accounted for): ${minorsReportText}`)}\n${TEXT_END}`)
let result = await main()
if (result?.stoppedAt) {
  const failed = await recordStop(result)
  if (failed) result = { ...result, stopRecord: failed }
} else if (result && Array.isArray(result.findings) && typeof result.standing === 'boolean') {
  const failed = await recordReport(result)
  if (failed) result = { ...result, reportRecord: failed }
}
return { ...result, rules: RULES }
