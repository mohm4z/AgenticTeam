// The kit's check of what tools/pipeline/lane-run.js tells its coder and its verifier, and of the spec check at its first act
// (Lane 600, a work item, 1896, 1898): node lane-run-briefs.check.mjs <path to lane-run.js>
// The stub harness runs the template as a function (lane_run_harness.mjs — no model is called, no script is run) and the cases
// read the prompts the agents were actually given, not the file's text.
// LB1 and LB2: the whole sentence the coder and the verifier are given — the slices with their checkpoints, and the COVERAGE table.
// LB3: the spec check at check-status — a spec that does not pass ends the run there, before any other agent and with no state
// line; a spec that passes lets the run go on; a start with no stage line and no «exit=0» line at all ends the run the same way;
// a lane whose state already holds a stage line is a restart, is not stopped, and is told not to run the checker again (so its
// log is left as it is).
// LB4–LB7: the skill the code, fix, verify and refute briefs name by path, and the clause asking each agent to name
// the skill it read; LB8: every path they and the gate's Stage 6 sentence name exists; LB9: the Skill tool stays in LEAN.
// LB11 (Lane 706, a work item): the coder and the fixer start from the spec's CONTEXT and name each file they opened beyond it.
// A keyword assertion would pass with the instruction deleted or reversed, so each case asserts the WHOLE sentence its
// requirement asks for, exactly once and immediately after its anchor, and proves that assertion by running itself against a
// copy of lane-run.js with one clause cut out: the mutant must fail the case while the old keyword is still in the file.
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { load, run as runBody, checker, FRESH, BLOCKING } from './lane_run_harness.mjs'

const file = process.argv[2]
if (!file) { console.log('FAIL LB0 — usage: node lane-run-briefs.check.mjs <path to lane-run.js>'); process.exit(1) }
const pipe = dirname(file).replaceAll('\\', '/')
const scratch = `${(process.env.PIPELINE_WORK || '').replaceAll('\\', '/')}/checks-work/lane-run-briefs`
if (!process.env.PIPELINE_WORK) { console.log('FAIL LB0 — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
rmSync(scratch, { recursive: true, force: true })
mkdirSync(scratch, { recursive: true })
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
const source = readFileSync(file, 'utf8')
// A prompt is read as one line of words: the whole sentence a requirement asks for, exactly once, immediately after its anchor.
const squash = (text) => String(text).replace(/\s+/g, ' ').trim()
const once = (prompt, text) => squash(prompt).split(squash(text)).length === 2
const rightAfter = (prompt, anchor, text) => squash(prompt).includes(`${squash(anchor)} ${squash(text)}`)

// mutant(<what to cut>): the template with that text gone, loaded from a copy of its own, for the fail-first proof.
let mutants = 0
const mutant = (cut, put = '') => {
  if (!source.includes(cut)) return null
  const path = `${scratch}/lane-run-mutant-${++mutants}.js`
  writeFileSync(path, source.replace(cut, () => put))
  return load(path, 'X:/work', pipe)
}

// ---- LB3: the spec check at check-status
const lane = `${scratch}/spec`
mkdirSync(`${lane}/L7/logs`, { recursive: true })
const checkerPath = `${pipe}/spec_check.py`
// The checker is run for real on a spec of this check's own, so the log and the line the case feeds the run are its own output.
const checked = (text) => {
  const spec = `${lane}/L7/SPEC.md`
  writeFileSync(spec, text)
  const ran = spawnSync('python', ['-I', checkerPath, spec], { encoding: 'utf8' })
  const log = `${ran.stdout}${ran.stderr}exit=${ran.status}\n`
  writeFileSync(`${lane}/L7/logs/spec-check.log`, log)
  return { code: ran.status, line: log.trim().split('\n').pop(), log }
}
const GOOD = readFileSync(`${dirname(file)}/checks/fixtures/spec-check/good-min.md`, 'utf8')
const bad = checked('# Lane 7 — a spec in the old shape\n\nIt has none of the ten headings.\n')
const good = checked(GOOD)
const body = load(file, 'X:/work', pipe)
const withSpec = (spec, rest = FRESH) => ({ state: { ...rest, main: 'MAIN OK', spec } })
const NOT_READ = 'the lane\'s state was not read'
// what lane_state.py read prints: FRESH without the two keys the status job's other commands print
const five = (({ spec, main, ...rest }) => rest)(FRESH)

const lb3a = await runBody(body, { approved: true }, withSpec(bad.line))
check('LB3a a spec that does not pass the checker, reported at check-status: the run ends { stoppedAt: check-status, why: «the spec does not pass spec_check.py» }, no other agent is asked, and the checker\'s own log ends with its exit code',
  lb3a.result.stoppedAt === 'check-status' && lb3a.result.why === 'the spec does not pass spec_check.py' && lb3a.agents.length === 1
  && bad.code === 1 && bad.line === 'exit=1' && bad.log.includes('FAIL S1'),
  JSON.stringify({ result: lb3a.result, agents: lb3a.agents.map((a) => a.label), bad }))

const lb3b = await runBody(body, { approved: true }, withSpec(good.line))
check('LB3b a spec that passes (the checker printing exit=0): check-status admits the run, the private-git job is asked and the lane merges',
  good.code === 0 && good.line === 'exit=0' && lb3b.agents.length > 1 && lb3b.agents[1]?.phase === 'private-git' && !lb3b.result.stoppedAt,
  JSON.stringify({ result: { stoppedAt: lb3b.result.stoppedAt, why: lb3b.result.why }, agents: lb3b.agents.map((a) => a.label), good }))

const started = { next: 'verify', round: 0, fixRounds: 0, last: { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null } }, missing: [] }
const lb3c = await runBody(body, { approved: true }, withSpec(bad.line, started))
check('LB3c a lane whose state already holds a stage line is a restart: the same failing line does not stop it — it goes on at verify, asks no private-git job and no coder, and repeats no finished stage',
  !lb3c.result.stoppedAt && lb3c.result.resumedFrom === 'verify' && same(lb3c.agents.slice(1).map((a) => a.phase), ['verify', 'hunt', 'hunt', 'refute', 'merge-in-gate']),
  JSON.stringify({ result: { stoppedAt: lb3c.result.stoppedAt, why: lb3c.result.why, resumedFrom: lb3c.result.resumedFrom }, agents: lb3c.agents.map((a) => a.label) }))

// Lane 749, then a work item: «missing» holds only a log path lane_state.py read can print — logs/<stage>-r<round>.md; a
// sentence the status job wrote there is no state lane_state.py printed (it stopped lane 764's run before the run read the printed
// line itself), and a path that really is missing still stops the run.
const STAGE_LIST = JSON.parse(source.match(/^const STAGES = (\[[^\]]*\])/m)[1].replaceAll("'", '"'))
const SENTENCE = 'The log for the code stage of round 0 was not found in the logs folder.'
const lb3j = await runBody(body, { approved: true }, withSpec(good.line, { ...FRESH, missing: [SENTENCE] }))
check('LB3j a «missing» entry that is a sentence, not a log path, is no lane state: the run is refused «the lane\'s state was not read» and no other agent is asked',
  lb3j.result.refused === NOT_READ && lb3j.agents.length === 1,
  JSON.stringify({ result: lb3j.result, agents: lb3j.agents.map((a) => a.label) }))

const restarted = { ...FRESH, next: 'verify', last: { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null } } }
const lost = 'missing log X:/work/L7/logs/code-r0.md'
const lb3k = await runBody(body, { approved: true }, withSpec(good.line, { ...restarted, missing: ['logs/code-r0.md'] }))
check('LB3k a log path that really is missing still refuses the run, naming it, with no other agent asked',
  lb3k.result.refused === lost && lb3k.agents.length === 1, JSON.stringify({ result: lb3k.result, agents: lb3k.agents.map((a) => a.label) }))

const shapes = ['logs/not-a-stage-r0.md', 'prefix/logs/code-r0.md', 'logs/code-r0.md.bak', 'logs/code-r0.5.md', 'logs/code-r-1.md']
const lb3l = []
for (const value of shapes) {
  const r = await runBody(body, { approved: true }, withSpec(good.line, { ...FRESH, missing: [value] }))
  if (r.result.refused !== NOT_READ || r.agents.length !== 1) lb3l.push(value)
}
check('LB3l an entry in any shape but logs/<stage>-r<whole number>.md (an unknown stage, a prefix, a suffix, a fraction, a negative round) is no lane state: refused «the lane\'s state was not read», no other agent', lb3l.length === 0, JSON.stringify(lb3l))

const lb3m = await runBody(body, { approved: true }, withSpec(good.line, { ...restarted, missing: ['A sentence.', 'logs/code-r0.md'] }))
check('LB3m a sentence before a real missing log makes the state no lane state: refused «the lane\'s state was not read», the real log is not named', lb3m.result.refused === NOT_READ && lb3m.agents.length === 1, JSON.stringify(lb3m.result))
const lb3n = await runBody(body, { approved: true }, withSpec(good.line, { ...restarted, missing: ['A sentence.', 'logs/code-r0.md', 'logs/private-git-r0.md'] }))
const lb3nPaths = await runBody(body, { approved: true }, withSpec(good.line, { ...restarted, missing: ['logs/code-r0.md', 'logs/private-git-r0.md'] }))
check('LB3n a sentence before several real missing logs makes the state no lane state: refused «the lane\'s state was not read»; of several real missing logs alone the first is named; one agent each',
  lb3n.result.refused === NOT_READ && lb3n.agents.length === 1 && lb3nPaths.result.refused === lost && lb3nPaths.agents.length === 1, JSON.stringify([lb3n.result, lb3nPaths.result]))

// the REPLAN path: the first private-git agent answers REPLAN with a state, adopted by the same adopt()
const replanned = async (state) => {
  let first = true
  const wrapped = (args, agent, phase) => body(args, async (prompt, opts = {}) => {
    const got = await agent(prompt, opts)
    if (opts.phase === 'private-git' && first) { first = false; return `REPLAN ${JSON.stringify(state)}` }
    return got
  }, phase)
  return runBody(wrapped, { approved: true }, withSpec(good.line))
}
const lb3o = await replanned({ ...five, missing: ['A sentence.'] })
check('LB3o a REPLAN state whose «missing» is a sentence is no lane state: refused «the lane\'s state was not read», the two agents asked are the status job and private-git', lb3o.result.refused === NOT_READ && lb3o.agents.length === 2,
  JSON.stringify({ result: lb3o.result, agents: lb3o.agents.map((a) => a.label) }))
const lb3p = await replanned({ ...five, missing: ['A sentence.', 'logs/code-r0.md'] })
const lb3pPath = await replanned({ ...five, missing: ['logs/code-r0.md'] })
check('LB3p a REPLAN state with a sentence before a real missing log is no lane state: refused «the lane\'s state was not read»; one with the real missing log alone refuses the run naming it; two agents each',
  lb3p.result.refused === NOT_READ && lb3p.agents.length === 2 && lb3pPath.result.refused === lost && lb3pPath.agents.length === 2,
  JSON.stringify([lb3p, lb3pPath].map((r) => ({ result: r.result, agents: r.agents.map((a) => a.label) }))))
// a work item (R3, A33, A37): a REPLAN state is held to the shape lane_state.py read prints, as the start's is
const verifyless = { next: 'merge-in-gate', round: 0, fixRounds: 0, last: { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null }, hunt: { round: 0, data: {} }, refute: { round: 0, data: { standing: false, items: [] } } }, missing: [] }
const lb3r = [await replanned({ ...five, spec: 'exit=0' }),await replanned({ next: 'verify', round: 0, fixRounds: 0, last: { 'private-git': { round: 0, data: {} } }, missing: [] }), await replanned(verifyless)]
check('LB3r a REPLAN state with a sixth key, one at verify whose code line is gone, and one at merge-in-gate whose verify is missing: the first two are refused «the lane\'s state was not read» (no verify agent), the third with the verify refusal; two agents each',
  lb3r[0].result.refused === NOT_READ && lb3r[1].result.refused === NOT_READ && !lb3r[1].agents.some((a) => a.phase === 'verify')
  && lb3r[2].result.refused === 'the state goes on at merge-in-gate with no verify of round 0 in it (X:/work/L7/logs/verify-r0.json)' && lb3r.every((r) => r.agents.length === 2),
  JSON.stringify(lb3r.map((r) => ({ result: r.result, agents: r.agents.map((a) => a.label) }))))

// every stage and a round above 9 keep the shape's admission
const lb3q = []
for (const stage of STAGE_LIST) for (const round of [0, 1, 12]) {
  const path = `logs/${stage}-r${round}.md`
  const r = await runBody(body, { approved: true }, withSpec(good.line, { ...FRESH, missing: [path] }))
  if (r.result.refused !== `missing log X:/work/L7/${path}` || r.agents.length !== 1) lb3q.push(path)
}
check('LB3q every stage of STAGES with rounds 0, 1 and 12 is a log path that refuses', lb3q.length === 0, JSON.stringify(lb3q))

const lb3h = await runBody(body, { approved: true }, withSpec(''))
check('LB3h a start whose state holds no stage line and whose «spec» is an empty text — the checker was not run, or its line was not reported — ends the run at check-status too: A15 asks for the check on every such start, so no answer is no admission',
  lb3h.result.stoppedAt === 'check-status' && lb3h.result.why === 'the spec does not pass spec_check.py' && lb3h.agents.length === 1,
  JSON.stringify({ result: { stoppedAt: lb3h.result.stoppedAt, why: lb3h.result.why }, agents: lb3h.agents.map((a) => a.label) }))

const SPEC_COMMAND = `python -I "${pipe}/spec_check.py" --root "X:/lanes/GATE9" "X:/work/L7/SPEC.md" > "X:/work/L7/logs/spec-check.log" 2>&1; echo "exit=$?" >> "X:/work/L7/logs/spec-check.log"; echo "spec=$(tail -n 1 "X:/work/L7/logs/spec-check.log")"`
const MAIN_SUFFIX = 'main_sync.sh" check L7 2>/dev/null | tail -n 1 | cut -b1-200)"'
const MAIN_COMMAND = `echo "main=$(PIPELINE_WORK="X:/work" KIT_LANES="X:/lanes" bash "${pipe}/${MAIN_SUFFIX}`
const STATE_COMMAND = `s=$(python "${pipe}/lane_state.py" "X:/work/L7" read --brief --counts) && echo "lane-state=$s" || echo "lane-state=none"`
const WHOLE_ANSWER = 'return, as your whole answer, the lines they print, each exactly as it was printed, one per line — never a JSON object, a summary or a line of your own: the run reads only the lines that start «lane-state=», «spec=» and «main=»'
const holdsCommands = (r) => r.agents[0].schema === undefined && [SPEC_COMMAND, MAIN_COMMAND, STATE_COMMAND, WHOLE_ANSWER].every((text) => once(r.agents[0].prompt, text))
check('LB3d the check-status brief holds, once each and with no schema, the checker\'s command writing the log with exit=<code> as its last line and printing «spec=» + its last line, the state read (lane_state.py read --brief, printed as «lane-state=») and main_sync.sh check with its environment (printed as «main=»), and the sentence asking for the printed lines as the whole answer',
  holdsCommands(lb3a), lb3a.agents[0].prompt.slice(0, 1800))
const statusMutant = mutant('echo "main=$(${ENV} bash', 'echo "status=$(${ENV} bash')
const lb3status = statusMutant ? await runBody(statusMutant, { approved: true }, withSpec(bad.line)) : null
check('LB3d2 fail-first: with «main=» changed to «status=» in the second command, LB3d\'s assertion fails although main_sync.sh check is still in the brief — the case proves the prefix the run reads, not a keyword',
  !!lb3status && !lb3status.result.threw && !holdsCommands(lb3status) && lb3status.agents[0].prompt.includes(MAIN_SUFFIX),
  statusMutant ? lb3status.agents[0].prompt.slice(0, 800) : 'the text LB3d2 changes is not in lane-run.js')

// The checker runs on a start whose state holds no stage line, so a restart neither checks the spec again nor rewrites its log
// (A15, LB3c): the condition is the brief's, because the run's own script starts no command.
const SPEC_RESTART = '— and the third only on a start whose state holds no stage line: when the «lane-state=» line the first printed has any key inside its «last» object, this start is a restart whose spec was checked when the run was first started, so do not run the third command, leave "X:/work/L7/logs/spec-check.log" as it is, and no «spec=» line is in your answer.'
const holdsRestart = (prompt) => once(prompt, SPEC_RESTART) && rightAfter(prompt, SPEC_COMMAND, SPEC_RESTART)
check('LB3f the check-status brief holds the whole restart condition of A15, exactly once and immediately after the checker\'s command: on a start whose state holds a stage line the checker is not run and its log is left as it is',
  holdsRestart(lb3a.agents[0].prompt), squash(lb3a.agents[0].prompt).slice(0, 1600))

const cutRestart = mutant(' — and the third only on a start whose state holds no stage line: when the «lane-state=» line the first printed has any key inside its «last» object, this start is a restart whose spec was checked when the run was first started, so do not run the third command, leave "${LANE}/logs/spec-check.log" as it is, and no «spec=» line is in your answer.')
const lb3restart = cutRestart ? await runBody(cutRestart, { approved: true }, withSpec(bad.line)) : null
check('LB3g fail-first: with the restart condition cut out of the template, LB3f\'s assertion fails although the checker\'s command is still in the brief — the case proves the condition, not a keyword',
  !!lb3restart && !lb3restart.result.threw && !holdsRestart(lb3restart.agents[0].prompt) && lb3restart.agents[0].prompt.includes(SPEC_COMMAND),
  cutRestart ? squash(lb3restart.agents[0].prompt).slice(0, 600) : 'the clause LB3g cuts is not in lane-run.js')

const cutStop = mutant("if (!Object.keys(state.last || {}).length && specLine !== 'exit=0') return stop('check-status', 'the spec does not pass spec_check.py', state)")
const lb3mutant = cutStop ? await runBody(cutStop, { approved: true }, withSpec(bad.line)) : null
check('LB3e fail-first: with the stop cut out of the template, LB3a\'s assertion fails although the command is still in the brief — the case proves the stop, not a keyword',
  !!lb3mutant && !lb3mutant.result.threw && lb3mutant.result.stoppedAt !== 'check-status' && lb3mutant.agents.length > 1 && lb3mutant.agents[0].prompt.includes('spec_check.py'),
  cutStop ? JSON.stringify({ stoppedAt: lb3mutant.result.stoppedAt, agents: lb3mutant.agents.length, threw: lb3mutant.result.threw }) : 'the clause LB3e cuts is not in lane-run.js')

// ---- LB2: what the verifier is told about the COVERAGE table — in PROMPT_VERIFY.md, the one checklist both
// verifiers read (Lane 702, a work item); the Sonnet verifier's prompt names that file (lane-run-verify W1d)
// a work item (R2): the sentence follows the severity clause and no longer makes a stale log or a missing proof paper blocking.
const ANCHOR_VERIFY = "each with the severity the answer's rules below give it."
const SENTENCE_VERIFY = "Check the spec's COVERAGE table: each test it names exists in the worktree and asserts what its requirement says."
const verifyFile = `${resolve(pipe, '../..').replaceAll('\\', '/')}/.claude/skills/pipeline-manual/PROMPT_VERIFY.md`
const verifyText = existsSync(verifyFile) ? readFileSync(verifyFile, 'utf8') : ''
const holdsVerify = (text) => once(text, SENTENCE_VERIFY) && rightAfter(text, ANCHOR_VERIFY, SENTENCE_VERIFY)

const lb2 = await runBody(body, { approved: true }, {})
check("LB2a the verifier is given the whole COVERAGE sentence of a work item, as a work item left it, in PROMPT_VERIFY.md, exactly once and immediately after «…the answer's rules below give it.»",
  holdsVerify(verifyText), verifyText ? squash(verifyText).slice(0, 1400) : `no ${verifyFile}`)

const cutExists = 'each test it names exists in the worktree and '
const verifyMutant = verifyText.includes(cutExists) ? verifyText.replace(cutExists, '') : null
check('LB2b fail-first: with the test-existence clause cut out of PROMPT_VERIFY.md, LB2a\'s assertion fails although «COVERAGE table» is still in the file — the case proves the sentence, not a keyword',
  verifyMutant !== null && !holdsVerify(verifyMutant) && verifyMutant.includes('COVERAGE table'),
  verifyMutant !== null ? squash(verifyMutant).slice(0, 600) : 'the clause LB2b cuts is not in PROMPT_VERIFY.md')

// ---- LB3238a–d: blocking is three kinds only — an unmet requirement, a COVERAGE test missing, failing or proving
// nothing, wrong behaviour; every item about the report and its proof papers is a note the gate reads once.
const verifyLines = verifyText.split(/\r?\n/)
const blockingBullet = squash(verifyText.slice(Math.max(0, verifyText.indexOf('- `blocking` —')), Math.max(0, verifyText.indexOf('- `does-not-match`'))))
const checkParagraph = squash(verifyLines.find((l) => l.startsWith('Check every checkable claim')) || '')
{
  const t = verifyText
  check('LB3238a PROMPT_VERIFY.md names only three blocking kinds and sends the paper items to the gate as notes; the old clauses that made a missing proof or a log with no line blocking are gone',
    t.includes('Only these three are blocking') && t.includes('the gate runs the tests again and reads the notes once') && !t.includes('a proof the spec asks for that is missing') && !t.includes('as is a required proof with no log'),
    squash(t).slice(0, 1400))
}
{
  const sonnetVerifies0 = await runBody(body, { approved: true, verify: 'sonnet' }, {})
  const p = sonnetVerifies0.agents.find((a) => a.phase === 'verify')?.prompt || ''
  check('LB3238b the Sonnet verifier of round 0 is told a claim with no saved or with stale output is a note, to run the COVERAGE test itself, and no longer that it is blocking',
    p.includes('is a note, not a blocking discrepancy: run the COVERAGE test it names yourself') && !p.includes('older than the last source edit, is a blocking discrepancy'),
    squash(p).slice(-900))
}
{
  const b = blockingBullet, w = checkParagraph
  check("LB3238c the blocking bullet and the What-to-check paragraph each make a fail-first exit=0 blocking only from the lane's baseline.tree, the spec's command and allowed with-files, and each name the note for another baseline, command or file, whatever its exit",
    [b, w].every((x) => x.includes('baseline.tree') && x.includes('the command the spec names') && x.includes("only test, check or the spec's fixture files") && x.includes('exit=0') && /another baseline or command/.test(x) && /whatever its exit/.test(x)),
    JSON.stringify({ b: b.slice(0, 700), w: w.slice(-900) }))
}
{
  const w = checkParagraph
  check("LB3238d the What-to-check paragraph lets the named test's own assertion decide: a citation error alone is a note, an assertion found only in another test does not count, and a missing test is blocking",
    w.includes('the citation error alone is a note') && w.includes('a matching assertion found only in another test does not count') && w.includes('A missing test'),
    w.slice(0, 1600))
}

// ---- LB1: what the coder is told about the slices and their checkpoints
const ANCHOR_CODE = 'the lead approved this plan.'
const SENTENCE_CODE = "Before running checkpoints, set and export the shell variable LANE to this lane's absolute folder, and run each checkpoint from the lane worktree's root in Git Bash. When the spec's REQUIREMENTS are grouped under «### Slice <k>» headings, code the slices in order; after each, run its Checkpoint command and save its output as X:/work/L7/logs/checkpoint-s<k>.log with exactly exit=<decimal exit code> as the last line; when a checkpoint fails, stop there, start no later slice, and report the slices done and the failing checkpoint's output."
const codePrompt = (r) => r.agents.find((a) => a.phase === 'code')?.prompt || ''
const holdsCode = (r) => once(codePrompt(r), SENTENCE_CODE) && rightAfter(codePrompt(r), ANCHOR_CODE, SENTENCE_CODE)

check('LB1a the coder is given the whole checkpoint instruction of a work item, exactly once and immediately after «the lead approved this plan.», the lane path filled in',
  holdsCode(lb2), squash(codePrompt(lb2)).slice(0, 1600))

const cutStopAtFailure = mutant('; when a checkpoint fails, stop there, start no later slice, and report the slices done and the failing checkpoint\'s output.')
const lb1mutant = cutStopAtFailure ? await runBody(cutStopAtFailure, { approved: true }, {}) : null
check('LB1b fail-first: with the stop-on-failure clause cut out, LB1a\'s assertion fails although «Checkpoint command» is still in the prompt — the case proves the instruction, not a keyword',
  !!lb1mutant && !lb1mutant.result.threw && !holdsCode(lb1mutant) && codePrompt(lb1mutant).includes('Checkpoint command'),
  cutStopAtFailure ? squash(codePrompt(lb1mutant)).slice(0, 600) : 'the clause LB1b cuts is not in lane-run.js')

// LB3i, LB3j (lane 600's gate, 2026-11-13, Sol's hunt): the brief gave the three commands no order, so main_sync.sh check — which
// raises the hold that stops every lane of the change request in every session — could run before the spec check refused the lane.
const SPEC_ORDER = 'and in this order: the first, then the third, then the second — run the second ONLY when the third printed exactly «spec=exit=0», or when you did not run the third because this start is a restart; when you do not run it, no «main=» line is in your answer. The order is not a preference: the second can raise a hold that stops every lane of this change request in every session, and a lane whose spec its own check refuses must not raise it.'
const holdsOrder = (prompt) => once(prompt, SPEC_ORDER)
check('LB3i the check-status brief orders its three commands and skips main_sync.sh check when the spec check did not print exit=0, so a refused spec never raises the change request\'s hold',
  holdsOrder(lb3a.agents[0].prompt), squash(lb3a.agents[0].prompt).slice(0, 1600))

const cutOrder = mutant(', and in this order: the first, then the third, then the second — run the second ONLY when the third printed exactly «spec=exit=0», or when you did not run the third because this start is a restart; when you do not run it, no «main=» line is in your answer. The order is not a preference: the second can raise a hold that stops every lane of this change request in every session, and a lane whose spec its own check refuses must not raise it.')
const lb3order = cutOrder ? await runBody(cutOrder, { approved: true }, withSpec(bad.line)) : null
check('LB3j fail-first: with the ordering and the skip cut out, LB3i\'s assertion fails although the checker\'s command and main_sync.sh check are both still in the brief — the case proves the order, not a keyword',
  !!lb3order && !lb3order.result.threw && !holdsOrder(lb3order.agents[0].prompt)
  && lb3order.agents[0].prompt.includes(SPEC_COMMAND) && lb3order.agents[0].prompt.includes('main_sync.sh" check L7'),
  cutOrder ? squash(lb3order.agents[0].prompt).slice(0, 600) : 'the clause LB3j cuts is not in lane-run.js')

// ---- LB4–LB9: the skill each stage reads, by path. A lane agent has no Skill tool (LEAN,
// a work item), so the brief names the SKILL.md to Read; the path is the primary checkout's, made from the run's PIPE.
const skills = `${pipe.replace(/\/tools\/pipeline\/?$/, '')}/.claude/skills`
const maxFixes = (source.match(/^const MAX_FIXES = (\d+)/m) || [])[1]
const fixed = await runBody(body, { approved: true }, { verdicts: [BLOCKING] })
const fixPrompt = (r) => r.agents.find((a) => a.phase === 'fix')?.prompt || ''
const refutePrompt = (r) => r.agents.find((a) => a.phase === 'refute')?.prompt || ''
// a work item (Lane 706): the sentence the coder and the fixer are given about the spec's CONTEXT section.
const FROM_CONTEXT = "The spec's CONTEXT holds the current code of every place it changes, proved equal to the files when the run started (spec_check S11): start from it, open a file only for what CONTEXT does not hold, and name in your report each file you opened beyond it."
// a work item (Lane 727): the sentence the coder and the fixer are given about the C# language server, rendered for a worktree.
const primary = pipe.replace(/\/tools\/pipeline\/?$/, '')
const FROM_LSP = (wt) => `For a C# symbol, ask the language server before grep: load the LSP tool once with ToolSearch («select:LSP»), then locate the requested symbol in the corresponding file under ${primary} and call goToDefinition or findReferences at that symbol's primary-checkout position, never at the lane copy's coordinates unconfirmed — the server loads the primary checkout's solution only, so a call on a file under ${wt} answers nothing — and read the lane's own copy under ${wt} before you edit it, even when CONTEXT already holds that code — an exception to opening only what CONTEXT does not hold, since the primary's line numbers may differ. If ToolSearch fails or returns no usable LSP tool, use grep in the lane's worktree and say why. If the corresponding primary file or the requested symbol is absent, use grep in the lane's worktree and say why; never query another symbol in its place. The first call can wait several minutes while the server loads the solution: after two calls for the same symbol that time out or end in a tool or server error, use grep in the lane's worktree and say why; the count starts again for each symbol, and an empty result such as «No references found» is an answer. Every LSP call counts, a failed one included, and ToolSearch does not; a call answered when it returned without a tool or server error. Write it as «LSP calls: <N>; answered: <M>», «LSP calls: 0; answered: 0» when none. Name in your report how many LSP calls you made and how many answered.`
const RANGES_CORE = "Read a file by line ranges — the Read tool's offset and limit, around the lines CONTEXT, a grep or the language server names — and read a file whole only when the change spans most of it"
const RANGES_EXCEPTION = " or another instruction explicitly requires its complete contents"
const RANGES_TAIL = "; name in your report each file you read whole and why."
const RANGES_KEEPS_SPEC = " This restriction does not shorten the mandatory complete read of SPEC.md, including its amendments."
const FROM_RANGES = RANGES_CORE + RANGES_EXCEPTION + RANGES_TAIL + RANGES_KEEPS_SPEC
// Lane 752: the sentence that follows FROM_RANGES in both briefs, before the fix brief's skill sentence (LB5) and LB15.
const TEST_ROWS = "For each row of the spec's COVERAGE table «| Test | Arrange | Act | Assert |», your report holds one line «<test> — <file>:<line>», the line of the assertion that checks its Assert cell."
const codeWt = (r) => (codePrompt(r).match(/inside the worktree (\S+) only\./) || [])[1]
const fixWt = (r) => (fixPrompt(r).match(/Worktree (\S+);/) || [])[1]
// The Sonnet verifier's brief (lane-run.js verifyBrief, args.verify === 'sonnet'; the default gives the Sol job instead): since Lane 702
// its checklist is PROMPT_VERIFY.md, named by path, and the skill sentence follows that line.
const verifyPrompt = (r) => r.agents.find((a) => a.phase === 'verify')?.prompt || ''
const VERIFY_LINE = `Read ${pipe.replace(/\/tools\/pipeline$/, '')}/.claude/skills/pipeline-manual/PROMPT_VERIFY.md and check exactly what it says.`
const SKILL_CASES = [
  { id: 'LB4', stage: 'code', prompt: codePrompt, args: {}, anchor: "report the slices done and the failing checkpoint's output.",
    sentence: `Before you write code, Read ${skills}/csharp-refactoring/SKILL.md when the spec's GOAL or REQUIREMENTS rename, move, extract, inline, merge or split code, and ${skills}/optimizing-ef-core-queries/SKILL.md when its FILES name a .cs file under backend/ that queries a database — a repository, a DbContext, or LINQ over a DbSet; read neither otherwise. Each opens with «Project's amendments», which win over the rest of it, and this brief and the spec win over both: the tests you run are the ones this brief names, never a whole suite a skill asks for. Name in your report each skill you read, or «skills read: none».`,
    cut: ' Name in your report each skill you read, or «skills read: none».', keeps: 'csharp-refactoring/SKILL.md' },
  { id: 'LB5', stage: 'fix', prompt: fixPrompt, args: { verdicts: [BLOCKING] }, anchor: `spec X:/work/L7/SPEC.md (amendments win). ${FROM_CONTEXT} ${FROM_LSP(fixWt(fixed))} ${FROM_RANGES} ${TEST_ROWS}`,
    sentence: `Read ${skills}/systematic-debugging/SKILL.md first and find each failure's root cause by its phases before any edit; its «Project's amendments» win over the rest of it, and this brief wins over both. In the last round (round ${maxFixes}), say in your report whether the design the spec chose is itself the cause, and why. Name in your report each skill you read.`,
    cut: ' Name in your report each skill you read. ${again', cutTo: ' ${again', keeps: 'systematic-debugging/SKILL.md' },
  { id: 'LB6', stage: 'verify', prompt: verifyPrompt, args: {}, anchor: VERIFY_LINE,
    sentence: `Read ${skills}/verification-before-completion/SKILL.md first and judge every claim by it: a claim that a build, a test or a check passed with no saved command output, or with output older than the last source edit, is a note, not a blocking discrepancy: run the COVERAGE test it names yourself, one class or check file at a time, and call it blocking only when that run fails; its «Project's amendments» win over the rest of it. Name in the text you write to the log each skill you read.`,
    cut: ' Name in the text you write to the log each skill you read.${standing', cutTo: '${standing', keeps: 'verification-before-completion/SKILL.md' },
  { id: 'LB7', stage: 'refute', prompt: refutePrompt, args: {}, anchor: 'default to refuted when unsure.',
    sentence: `Read ${skills}/fp-check/SKILL.md and ${skills}/fp-check/references/standard-verification.md first, and decide each finding by its standard route; its «Project's amendments» win over the rest of it, except that registering a surviving finding is the main session's, never yours; each item's reason names the gate or the evidence that decided it. Name in the text you write to the log each skill you read.`,
    cut: ' Name in the text you write to the log each skill you read. For a finding', cutTo: ' For a finding', keeps: 'fp-check/SKILL.md' },
]
const holdsSkill = (c, r) => once(c.prompt(r), c.sentence) && rightAfter(c.prompt(r), c.anchor, c.sentence)
const sonnetVerifies = await runBody(body, { approved: true, verify: 'sonnet' }, {})
for (const c of SKILL_CASES) {
  const r = c.stage === 'fix' ? fixed : c.stage === 'verify' ? sonnetVerifies : lb2
  check(`${c.id}a the ${c.stage} brief names its skill by path: the whole sentence of a work item, exactly once and immediately after «${c.anchor}»`,
    holdsSkill(c, r), squash(c.prompt(r)).slice(0, 1600))
  // the mutant cuts the closing «Name … each skill you read» clause and keeps the skill's path in the brief
  const cutBody = c.cutTo === undefined ? mutant(c.cut) : (source.includes(c.cut) ? (() => {
    const path = `${scratch}/lane-run-mutant-${++mutants}.js`
    writeFileSync(path, source.replace(c.cut, c.cutTo))
    return load(path, 'X:/work', pipe)
  })() : null)
  const m = cutBody ? await runBody(cutBody, { approved: true, ...(c.stage === 'verify' ? { verify: 'sonnet' } : {}) }, c.args) : null
  check(`${c.id}b fail-first: with the clause that asks the ${c.stage} agent to name the skill it read cut out, ${c.id}a's assertion fails although «${c.keeps}» is still in the brief`,
    !!m && !m.result.threw && !holdsSkill(c, m) && c.prompt(m).includes(c.keeps),
    cutBody ? squash(c.prompt(m)).slice(0, 600) : `the clause ${c.id}b cuts is not in lane-run.js`)
}

// LB10 (Lanes 704 and 705, 2026-11-15; Lane 792, a work item part P2): the coders ran vitest with the repository's own config, which
// cannot resolve the packages through the lane's node_modules junction, so every file failed and the run measured nothing; the
// brief names the wrapper config the private-git step writes for the lane. Lane 792: the client's run is
// tools/pipeline/lane_vitest.sh, which picks the vitest files the lane's change reaches and runs them through that same wrapper
// config; the single-file command keeps the wrapper itself. Both commands quote the work folder (a space in it, C2).
const laneOf = (r) => (codePrompt(r).match(/Lane (\d+) /) || [])[1]
const SCRIPT = (r, work = 'X:/work') => `bash tools/pipeline/lane_vitest.sh "${work}" ${laneOf(r)}`
const SINGLE = (r, work = 'X:/work') => `npx --no-install vitest run --config "${work}/l${laneOf(r)}.vitest.config.mts" --maxWorkers=4 <file>`
const holdsWrapper = (r) => !!codePrompt(r) && once(codePrompt(r), SCRIPT(r)) && once(fixPrompt(fixed), SCRIPT(r))
const holdsSingle = (r, f = fixed, work = 'X:/work') => !!codePrompt(r) && once(codePrompt(r), SINGLE(r, work)) && once(fixPrompt(f), SINGLE(r, work))
check("LB10a the coder and the fixer are each told, exactly once, to run the client's tests with lane_vitest.sh, the work folder quoted and the lane's number filled in",
  holdsWrapper(lb2), squash(codePrompt(lb2)).slice(0, 400))
const cutScript = mutant(' bash tools/pipeline/lane_vitest.sh "${WORK}" ${N}')
const lb10mutant = cutScript ? await runBody(cutScript, { approved: true }, {}) : null
check("LB10b fail-first: with the script's name cut out of the template, LB10a's assertion fails although «vitest run» is still in the brief",
  !!lb10mutant && !lb10mutant.result.threw && !once(codePrompt(lb10mutant), SCRIPT(lb2)) && codePrompt(lb10mutant).includes('vitest run'),
  cutScript ? squash(codePrompt(lb10mutant)).slice(0, 400) : 'the clause LB10b cuts is not in lane-run.js')
const spaced = load(file, 'X:/work folder', pipe)
const lb10spaceCode = await runBody(spaced, { approved: true }, {})
const lb10spaceFix = await runBody(spaced, { approved: true }, { verdicts: [BLOCKING] })
check("LB10-path-space: with a work folder holding a space, each brief holds each quoted command exactly once",
  !!codePrompt(lb10spaceCode) && once(codePrompt(lb10spaceCode), SCRIPT(lb2, 'X:/work folder')) && once(fixPrompt(lb10spaceFix), SCRIPT(lb2, 'X:/work folder'))
    && once(codePrompt(lb10spaceCode), SINGLE(lb2, 'X:/work folder')) && once(fixPrompt(lb10spaceFix), SINGLE(lb2, 'X:/work folder')),
  squash(codePrompt(lb10spaceCode)).slice(0, 500))
check("LB10-single-wrapper: each brief holds the complete single-file command once, the wrapper quoted and --maxWorkers=4",
  holdsSingle(lb2), squash(codePrompt(lb2)).slice(0, 400))
const cutSingle = mutant(' --config "${WORK}/l${N}.vitest.config.mts"')
const lb10single = cutSingle ? await runBody(cutSingle, { approved: true }, {}) : null
check("LB10-single-wrapper-mutant: with only the single-file command's --config clause cut, LB10a still passes and LB10-single-wrapper fails",
  !!lb10single && !lb10single.result.threw && once(codePrompt(lb10single), SCRIPT(lb2)) && !once(codePrompt(lb10single), SINGLE(lb2)),
  cutSingle ? squash(codePrompt(lb10single)).slice(0, 400) : 'the clause this check cuts is not in lane-run.js')

// ---- LB11: the coder and the fixer start from the spec's CONTEXT — the whole sentence, once in each brief,
// right after the code brief's «…inside the worktree X:/work/… only.» and the fix brief's «…SPEC.md (amendments win).»
const ANCHOR_CONTEXT_CODE = (r) => { const wt = (codePrompt(r).match(/inside the worktree (\S+) only\./) || [])[1]; return `then do exactly what it says inside the worktree ${wt} only.` }
const ANCHOR_CONTEXT_FIX = 'spec X:/work/L7/SPEC.md (amendments win).'
const holdsContext = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix)
  && once(codePrompt(code), FROM_CONTEXT) && rightAfter(codePrompt(code), ANCHOR_CONTEXT_CODE(code), FROM_CONTEXT)
  && once(fixPrompt(fix), FROM_CONTEXT) && rightAfter(fixPrompt(fix), ANCHOR_CONTEXT_FIX, FROM_CONTEXT)
check("LB11a the coder and the fixer start from CONTEXT: the whole sentence of a work item once in the code brief, right after «…inside the worktree <WT> only.», and once in the fix brief, right after «…SPEC.md (amendments win).»",
  holdsContext(lb2, fixed), `${squash(codePrompt(lb2)).slice(0, 700)} || ${squash(fixPrompt(fixed)).slice(0, 400)}`)
const cutOpened = mutant(', and name in your report each file you opened beyond it')
const lb11code = cutOpened ? await runBody(cutOpened, { approved: true }, {}) : null
const lb11fix = cutOpened ? await runBody(cutOpened, { approved: true }, { verdicts: [BLOCKING] }) : null
check("LB11b fail-first: with «name in your report each file you opened beyond it» cut out of the template, LB11a's assertion fails although «CONTEXT» is still in both briefs",
  !!lb11code && !!lb11fix && !lb11code.result.threw && !lb11fix.result.threw && !holdsContext(lb11code, lb11fix)
  && codePrompt(lb11code).includes('CONTEXT') && fixPrompt(lb11fix).includes('CONTEXT'),
  cutOpened ? squash(codePrompt(lb11code)).slice(0, 600) : 'the clause LB11b cuts is not in lane-run.js')

// ---- LB12: the coder and the fixer ask the C# language server on the primary checkout before grep — the whole
// sentence once in each brief, right after FROM_CONTEXT, and in no other brief; the PRIMARY and SKILLS declarations are read from the source.
const otherLspBriefs = (r) => r.agents.filter((a) => a.phase !== 'code' && a.phase !== 'fix' && squash(a.prompt).includes('goToDefinition'))
const holdsLsp = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix)
  && once(codePrompt(code), FROM_LSP(codeWt(code))) && rightAfter(codePrompt(code), FROM_CONTEXT, FROM_LSP(codeWt(code)))
  && once(fixPrompt(fix), FROM_LSP(fixWt(fix))) && rightAfter(fixPrompt(fix), FROM_CONTEXT, FROM_LSP(fixWt(fix)))
  && otherLspBriefs(code).length === 0 && otherLspBriefs(fix).length === 0
const sourceDeclares = source.split("const PRIMARY = PIPE.replace(/\\/tools\\/pipeline\\/?$/, '')").length === 2
  && source.includes('const SKILLS = `${PRIMARY}/.claude/skills`')
  && source.split('/\\/tools\\/pipeline\\/?$/').length === 2
check("LB12a the coder and the fixer ask the C# server: the whole sentence of a work item once in the code brief and once in the fix brief, each right after the CONTEXT sentence, in no other brief; lane-run.js declares PRIMARY once and SKILLS from it",
  holdsLsp(lb2, fixed) && sourceDeclares, `${squash(codePrompt(lb2)).slice(0, 700)} || ${squash(fixPrompt(fixed)).slice(0, 400)} || declared=${sourceDeclares}`)
const cutCount = mutant(' Name in your report how many LSP calls you made and how many answered.')
const lb12code = cutCount ? await runBody(cutCount, { approved: true }, {}) : null
const lb12fix = cutCount ? await runBody(cutCount, { approved: true }, { verdicts: [BLOCKING] }) : null
check("LB12b fail-first: with «Name in your report how many LSP calls you made and how many answered.» cut out of the template, LB12a's assertion fails although «LSP» is still in both briefs",
  !!lb12code && !!lb12fix && !lb12code.result.threw && !lb12fix.result.threw && !holdsLsp(lb12code, lb12fix)
  && codePrompt(lb12code).includes('LSP') && fixPrompt(lb12fix).includes('LSP'),
  cutCount ? squash(codePrompt(lb12code)).slice(0, 600) : 'the clause LB12b cuts is not in lane-run.js')
const pluginOk = (m) => m?.lspServers?.csharp?.requestTimeout === 300000
  && m?.lspServers?.typescript?.workspaceFolder === '${CLAUDE_PROJECT_DIR}/frontend/project-web'
const plugin = JSON.parse(readFileSync(resolve(pipe, '../claude-marketplace/plugins/project-lsp/.claude-plugin/plugin.json'), 'utf8'))
const withTimeout60 = structuredClone(plugin); withTimeout60.lspServers.csharp.requestTimeout = 60000
const withoutFolder = structuredClone(plugin); delete withoutFolder.lspServers.typescript.workspaceFolder
const leanLine = (source.match(/^const LEAN = .*$/m) || [''])[0]
const keepsLsp = (a) => !a.disallowedTools.includes('LSP') && !a.disallowedTools.includes('ToolSearch')
// a work item: every agent whose model is not haiku keeps them; the predicate before it asked every agent with a list
const nonHaikuKeep = (agents) => agents.filter((a) => a.model !== 'haiku' && a.disallowedTools).every(keepsLsp)
const allKeep = (agents) => agents.filter((a) => a.disallowedTools).every(keepsLsp)
const coderWithholds = (tool) => lb2.agents.map((a) => (a.phase === 'code' && a.disallowedTools ? { ...a, disallowedTools: [...a.disallowedTools, tool] } : a))
check("LB12c LEAN keeps LSP and ToolSearch, every agent whose model is not haiku keeps them (the Haiku command jobs withhold them: a work item) — the old all-agents predicate refuses the run, and the new one refuses a coder withholding LSP or ToolSearch — and plugin.json holds the two fields: csharp requestTimeout 300000, typescript workspaceFolder ${CLAUDE_PROJECT_DIR}/frontend/project-web, the predicate rejecting a copy with 60000 and a copy without the folder",
  leanLine !== '' && !/'LSP'|'ToolSearch'/.test(leanLine) && nonHaikuKeep(lb2.agents) && !allKeep(lb2.agents)
  && lb2.agents.some((a) => a.phase === 'code' && a.disallowedTools) && !nonHaikuKeep(coderWithholds('LSP')) && !nonHaikuKeep(coderWithholds('ToolSearch'))
  && pluginOk(plugin) && !pluginOk(withTimeout60) && !pluginOk(withoutFolder),
  JSON.stringify({ leanLine: leanLine.slice(0, 200), nonHaiku: nonHaikuKeep(lb2.agents), all: allKeep(lb2.agents), csharp: plugin.lspServers.csharp, folder: plugin.lspServers.typescript.workspaceFolder }))

// ---- LB13: the coder and the fixer read by line ranges — the whole sentence once in each brief, right after FROM_LSP,
// with the exception that keeps the spec's complete read (Lane 745, A5).
const holdsRanges = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix)
  && once(codePrompt(code), FROM_RANGES) && rightAfter(codePrompt(code), FROM_LSP(codeWt(code)), FROM_RANGES)
  && once(fixPrompt(fix), FROM_RANGES) && rightAfter(fixPrompt(fix), FROM_LSP(fixWt(fix)), FROM_RANGES)
check("LB13a the coder and the fixer read by line ranges: the whole sentence of a work item, with its mandatory-read exception, once in the code brief and once in the fix brief, each right after the language-server sentence; the code brief still tells the coder to read every line of SPEC.md",
  holdsRanges(lb2, fixed) && squash(codePrompt(lb2)).includes('Read the whole spec at X:/work/L7/SPEC.md first (every line, including the amendments at its end'),
  `${squash(codePrompt(lb2)).slice(0, 1200)} || ${squash(fixPrompt(fixed)).slice(0, 400)}`)
const cutRanges = mutant(RANGES_CORE + RANGES_EXCEPTION + RANGES_TAIL + RANGES_KEEPS_SPEC)
const lb13mutants = []
for (const cut of [RANGES_CORE + RANGES_EXCEPTION + RANGES_TAIL + RANGES_KEEPS_SPEC, RANGES_KEEPS_SPEC, RANGES_EXCEPTION]) {
  const m = mutant(cut)
  lb13mutants.push(m ? { code: await runBody(m, { approved: true }, {}), fix: await runBody(m, { approved: true }, { verdicts: [BLOCKING] }) } : null)
}
const failsRanges = (m) => !!m && !m.code.result.threw && !m.fix.result.threw && !holdsRanges(m.code, m.fix)
check("LB13b fail-first: with the whole line-range sentence cut out of the template, LB13a's assertion fails although the language-server sentence is still in both briefs",
  failsRanges(lb13mutants[0]) && !!cutRanges && squash(codePrompt(lb13mutants[0].code)).includes('goToDefinition'),
  lb13mutants[0] ? squash(codePrompt(lb13mutants[0].code)).slice(0, 600) : 'the sentence LB13b cuts is not in lane-run.js')
check("LB13c fail-first: with only the mandatory-read sentence cut out, and with only «or another instruction explicitly requires its complete contents» cut out, LB13a's assertion fails each time, and the code brief still tells the coder to read every line of SPEC.md",
  failsRanges(lb13mutants[1]) && failsRanges(lb13mutants[2])
  && squash(codePrompt(lb13mutants[1].code)).includes('Read the whole spec at X:/work/L7/SPEC.md first (every line, including the amendments at its end'),
  lb13mutants.slice(1).map((m) => (m ? squash(codePrompt(m.code)).slice(0, 300) : 'the clause is not in lane-run.js')).join(' || '))

// ---- LB14: the coder and the fixer write each test run to a log and read back its summary and failure blocks —
// the sentence ends AFFECTED_TESTS, so it stands once in each brief; the source holds ${LANE}, the brief the lane's folder.
const LOG_DIAGNOSTIC = " including its diagnostic text even when those lines do not match the grep"
const LOG_SOURCE = "Write each test run's whole output to a log under ${LANE}/logs (… > ${LANE}/logs/<name>.log 2>&1) and read back its summary lines and complete failure blocks only; use grep -nE 'Passed!|Failed!|Failed |FAIL|error|Error|Tests +[0-9]|Test Files' on that log to locate summary and failure lines, then read each failure block by line ranges," + LOG_DIAGNOSTIC + "; open more of the log only around a failure, and name each log in the report."
const LOG_SENTENCE = LOG_SOURCE.replaceAll('${LANE}', 'X:/work/L7')
const holdsLog = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix) && once(codePrompt(code), LOG_SENTENCE) && once(fixPrompt(fix), LOG_SENTENCE)
check("LB14a the coder and the fixer write each test run's output to a log and read back its summary and complete failure blocks: the whole sentence of a work item once in the code brief and once in the fix brief, the lane's folder filled in; the vitest wrapper-config clause is still there once",
  holdsLog(lb2, fixed) && holdsSingle(lb2),
  `${squash(codePrompt(lb2)).slice(-900)} || ${squash(fixPrompt(fixed)).slice(-500)}`)
const logMutants = []
for (const cut of [' ' + LOG_SOURCE, LOG_DIAGNOSTIC]) {
  const m = mutant(cut)
  logMutants.push(m ? { code: await runBody(m, { approved: true }, {}), fix: await runBody(m, { approved: true }, { verdicts: [BLOCKING] }) } : null)
}
const failsLog = (m) => !!m && !m.code.result.threw && !m.fix.result.threw && !holdsLog(m.code, m.fix)
check("LB14b fail-first: with the log-and-grep sentence cut out of the template, LB14a's assertion fails although the vitest wrapper clause is still in both briefs",
  failsLog(logMutants[0]) && squash(codePrompt(logMutants[0].code)).includes('vitest run --config'),
  logMutants[0] ? squash(codePrompt(logMutants[0].code)).slice(-400) : 'the sentence LB14b cuts is not in lane-run.js')
check("LB14c fail-first: with only «including its diagnostic text even when those lines do not match the grep» cut out, LB14a's assertion fails",
  failsLog(logMutants[1]), logMutants[1] ? squash(codePrompt(logMutants[1].code)).slice(-400) : 'the clause LB14c cuts is not in lane-run.js')

// ---- LB15: the report gives a file and line per row of the Tests table (Lane 752, a work item) — the TEST_ROWS sentence once in the
// coder's brief and once in the fixer's, each right after the line-range sentence.
const holdsTestRows = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix)
  && once(codePrompt(code), TEST_ROWS) && rightAfter(codePrompt(code), FROM_RANGES, TEST_ROWS)
  && once(fixPrompt(fix), TEST_ROWS) && rightAfter(fixPrompt(fix), FROM_RANGES, TEST_ROWS)
check("LB15a TEST_ROWS: the sentence asking for one «<test> — <file>:<line>» line per Tests row stands once in the code brief and once in the fix brief, each right after the line-range sentence",
  holdsTestRows(lb2, fixed), `${squash(codePrompt(lb2)).slice(0, 1800)} || ${squash(fixPrompt(fixed)).slice(0, 900)}`)
const noTestRows = mutant(TEST_ROWS)
const lb15mutant = noTestRows ? { code: await runBody(noTestRows, { approved: true }, {}), fix: await runBody(noTestRows, { approved: true }, { verdicts: [BLOCKING] }) } : null
check("LB15b fail-first: with the TEST_ROWS sentence cut out of the template, LB15a's assertion fails in both briefs although the line-range sentence is still in them",
  !!lb15mutant && !lb15mutant.code.result.threw && !lb15mutant.fix.result.threw && !holdsTestRows(lb15mutant.code, lb15mutant.fix)
  && once(codePrompt(lb15mutant.code), FROM_RANGES) && once(fixPrompt(lb15mutant.fix), FROM_RANGES),
  lb15mutant ? squash(codePrompt(lb15mutant.code)).slice(0, 600) : 'the sentence LB15b cuts is not in lane-run.js')

// ---- LB16: a proof at the lane's baseline goes through baseline_proof.sh (Lane 752, a work item) — the BASELINE_PROOF sentence, its
// work folder and lane number filled in, once in the coder's brief right after TEST_ROWS, and not in the fixer's.
const BASELINE_COMMAND = 'bash tools/pipeline/baseline_proof.sh "${WORK}" ${N} <name>.log [--with <the new test file>]… -- <the command>'
const BASELINE_SENTENCE = (r) => "A proof at the lane's baseline — a new test's fail-first run against the code before the change, or a test filter's count before it — is run only with "
  + BASELINE_COMMAND.replace('${WORK}', 'X:/work').replace('${N}', laneOf(r)) + ", and the log is named in your report; never reach the baseline by hand."
const holdsBaselineProof = (code, fix) => !!codePrompt(code) && !!fixPrompt(fix)
  && once(codePrompt(code), BASELINE_SENTENCE(code)) && rightAfter(codePrompt(code), TEST_ROWS, BASELINE_SENTENCE(code))
  && !squash(fixPrompt(fix)).includes('baseline_proof.sh')
check("LB16a BASELINE_PROOF: the sentence naming bash tools/pipeline/baseline_proof.sh, with the work folder and the lane's number filled in, stands once in the code brief right after the TEST_ROWS sentence, and the fix brief does not name the script",
  holdsBaselineProof(lb2, fixed), `${squash(codePrompt(lb2)).slice(0, 1800)} || ${squash(fixPrompt(fixed)).slice(0, 900)}`)
const noBaselineProof = mutant(BASELINE_COMMAND)
const lb16mutant = noBaselineProof ? { code: await runBody(noBaselineProof, { approved: true }, {}), fix: await runBody(noBaselineProof, { approved: true }, { verdicts: [BLOCKING] }) } : null
check("LB16b fail-first: with the baseline_proof.sh command cut out of the template, LB16a's assertion fails although the TEST_ROWS sentence is still in the code brief",
  !!lb16mutant && !lb16mutant.code.result.threw && !lb16mutant.fix.result.threw && !holdsBaselineProof(lb16mutant.code, lb16mutant.fix)
  && once(codePrompt(lb16mutant.code), TEST_ROWS) && !squash(codePrompt(lb16mutant.code)).includes('baseline_proof.sh'),
  lb16mutant ? squash(codePrompt(lb16mutant.code)).slice(0, 700) : 'the command LB16b cuts is not in lane-run.js')

const named = [...new Set(SKILL_CASES.flatMap((c) => c.sentence.match(/[^ ]+\/SKILL\.md/g)))]
  .concat([`${skills}/analyzing-dotnet-performance/SKILL.md`, `${skills}/fp-check/references/standard-verification.md`])
// the briefs name the skills from PRIMARY, which keeps a relative lane-run.js path relative (tools/pipeline/.claude/skills when the
// check is run from the repository's root): each named path is looked for under the root the check's own lane-run.js resolves to
const skillsOnDisk = `${resolve(pipe, '../..').replaceAll('\\', '/')}/.claude/skills`
const absent = named.filter((p) => !existsSync(p.replace(skills, skillsOnDisk)))
check(`LB8 every file the briefs and the gate's Stage 6 sentence name exists on disk: ${named.length} paths (5 SKILL.md of the four briefs, the gate's analyzing-dotnet-performance, fp-check's standard-verification.md)`,
  named.length === 7 && absent.length === 0, JSON.stringify({ named, absent }))

check("LB9 the Skill tool is still left out of every lane agent (LEAN, a work item): the skills reach the agents by path, never by reopening the tool",
  /^const LEAN = \[[^\]]*'Skill'[^\]]*\]/m.test(source) && lb2.agents.filter((a) => a.disallowedTools).every((a) => a.disallowedTools.includes('Skill')),
  (source.match(/^const LEAN = .*$/m) || [''])[0].slice(0, 400))

// ---- a work item (lane 955): the run records its stop and its report in the lane's state, through lane_state.py, one job each
// S1: the spec's case — a run resumed at verify r2 whose Sol verify gives no proof stops there
const CODED = { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null } }
const AT_VERIFY2 = {
  ...FRESH, next: 'verify', round: 2, fixRounds: 2, missing: [],
  last: { ...CODED, verify: { round: 1, data: { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }] } }, hunt: { round: 1, data: null }, refute: { round: 1, data: { standing: true, items: [] } }, fix: { round: 2, data: null } },
}
const stopped = await runBody(body, { approved: true, verify: 'sol' }, { state: AT_VERIFY2, solVerify: null })
const stopJobs = stopped.eventJobs.filter((j) => /records the stop/.test(j.label))
// verify r3 and r4 of lane 955 (items 6, 7): the value returned is today's, whole — stop()'s fields and the run's rules (main()'s wrapper),
// each with the value it has without the stop's record, and no other field
const TODAYS_STOP = {
  stoppedAt: 'verify', round: 2, why: 'Sol completion could not be established', answer: null, fixRounds: 2, resumedFrom: 'verify', skipped: [],
  logs: 'X:/work/L7/logs', coder: 'opus', fixer: 'opus', verify: { by: [], seat: [], why: [], beside: [] }, rules: 'full',
}
const canonical = (v) => Array.isArray(v) ? v.map(canonical) : v && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().map((k) => [k, canonical(v[k])])) : v
const stopUnchanged = JSON.stringify(canonical(stopped.result)) === JSON.stringify(canonical(TODAYS_STOP))
const STOP_COMMAND = `k=1; while [ -e "X:/work/L7/logs/stop-r2-$k.md" ]; do k=$((k+1)); done; cat > "X:/work/L7/logs/stop-r2-$k.md" <<'KIT-EVENT-TEXT-END' && python "${pipe}/lane_state.py" "X:/work/L7" stopped verify 2 "stop-r2-$k.md"; echo "exit=$?"`
check("S1 a run resumed at verify r2 whose Sol verify gives no proof stops there and ends with one job whose one command writes logs/stop-r2-<k>.md and runs lane_state.py «stopped verify 2 stop-r2-<k>.md»; the value the run returns is the stop's own, today's whole value and no other field (no stopRecord)",
  stopUnchanged && stopped.result.stoppedAt === 'verify' && stopped.result.round === 2 && stopped.result.why === 'Sol completion could not be established' && stopJobs.length === 1 && stopped.eventJobs.length === 1
  && stopJobs[0].prompt.includes(STOP_COMMAND) && stopJobs[0].prompt.includes('stopped at verify (round 2): Sol completion could not be established') && !('stopRecord' in stopped.result),
  JSON.stringify({ result: canonical(stopped.result), at: stopped.result.stoppedAt, round: stopped.result.round, why: stopped.result.why, jobs: stopJobs.length, record: stopped.result.stopRecord, prompt: stopJobs[0]?.prompt.slice(-700) }))

const reported = await runBody(body, { approved: true }, { verdicts: [BLOCKING] })
const reportJobs = reported.eventJobs.filter((j) => /records the report/.test(j.label))
check("S2 a run that reaches its report in round 1 (round 0 blocked, fix 1, verify 1 matches) ends with one job whose one command writes logs/report-r1.md and runs lane_state.py «reported report-r1.md»",
  reportJobs.length === 1 && reported.eventJobs.length === 1 && reported.result.fixRounds === 1 && !('reportRecord' in reported.result)
  && reportJobs[0].prompt.includes(`cat > "X:/work/L7/logs/report-r1.md" <<'KIT-EVENT-TEXT-END' && python "${pipe}/lane_state.py" "X:/work/L7" reported report-r1.md; echo "exit=$?"`),
  JSON.stringify({ jobs: reportJobs.length, fixRounds: reported.result.fixRounds, record: reported.result.reportRecord, prompt: reportJobs[0]?.prompt.slice(-500) }))

// S3: the stop's file is chosen by the shell, never by the agent — the job's own command, run for real in a scratch logs folder that
// already holds stop-r2-1.md (lane_state.py stood in by an echo), writes stop-r2-2.md with the text and leaves stop-r2-1.md as it was
const command = (stopJobs[0]?.prompt.match(/\nCOMMAND-BEGIN\n([\s\S]*)\nCOMMAND-END/) || [])[1] ?? ''
const scratchLane = mkdtempSync(join(tmpdir(), 'l955-s3-')).replaceAll('\\', '/')
mkdirSync(`${scratchLane}/logs`, { recursive: true })
writeFileSync(`${scratchLane}/logs/stop-r2-1.md`, 'an earlier stop\n')
const ran = spawnSync('bash', ['-c', command.replaceAll('X:/work/L7', scratchLane).replace(/python "[^"]*lane_state\.py" "[^"]*" stopped (\S+) (\S+) "([^"]+)"/, 'echo "state: stopped $1 $2 $3"')], { encoding: 'utf8' })
const second = existsSync(`${scratchLane}/logs/stop-r2-2.md`) ? readFileSync(`${scratchLane}/logs/stop-r2-2.md`, 'utf8') : null
check("S3 the stop job's one command picks stop-r<round>-<k>.md with <k> the next number no file of the logs folder holds: run with stop-r2-1.md there, it writes stop-r2-2.md with the stop's text, keeps stop-r2-1.md and ends «exit=0»",
  command.length > 0 && /^exit=0$/m.test(ran.stdout) && /state: stopped verify 2 stop-r2-2\.md/.test(ran.stdout) && readFileSync(`${scratchLane}/logs/stop-r2-1.md`, 'utf8') === 'an earlier stop\n'
  && second !== null && second.startsWith('stopped at verify (round 2): Sol completion could not be established\n') && !second.includes('KIT-EVENT-TEXT-END'),
  JSON.stringify({ out: ran.stdout, err: ran.stderr?.slice(0, 300), second }))
rmSync(scratchLane, { recursive: true, force: true })

// S4: the job's answer is read — a command that did not end «exit=0», or no «state: stopped» line, is said in the value as stopRecord
const unrecorded = await runBody(body, { approved: true }, { cut: 'cut_lane.sh ended badly', eventAnswer: 'state: stopped\nexit=1' })
const noAnswer = await runBody(body, { approved: true }, { cut: 'cut_lane.sh ended badly', eventAnswer: 'done' })
check("S4 a stop job whose command ended other than exit=0, or whose answer holds no «state: stopped» line, is said in the value as stopRecord; the rest of the value is the stop's own",
  unrecorded.result.stoppedAt === 'private-git' && /not recorded in the lane's state/.test(unrecorded.result.stopRecord || '') && /not recorded in the lane's state/.test(noAnswer.result.stopRecord || '')
  && unrecorded.result.why === 'cut_lane.sh did not end with exit=0',
  JSON.stringify({ a: unrecorded.result.stopRecord, b: noAnswer.result.stopRecord }))

// ---- LB17: only a blocking item stands — the three brief sentences that said «does not match» say «blocking» now, and
// the fix brief tells the fixer to leave the minor and note items.
const LEAVE_MINORS = "Leave every minor and note item of the verifier, and every item the refute refuted, as it is: no fix round fixes it, and the run's report hands it to the gate."
const lb17small = await runBody(body, { approved: true, verify: 'sonnet', small: true }, {})
const lb17verify = verifyPrompt(lb17small)
const holdsStanding = (verifyP, refuteP, fixP) => !!verifyP && !!refuteP && !!fixP
  && once(verifyP, 'Set «standing» to true when a discrepancy is blocking, whatever your verdict, else to false.')
  && once(refuteP, 'Set «standing» to true when at least one item of source «verify» has refuted false, or at least one hunt finding has refuted false and inScope true, else to false.')
  && once(fixP, "the verifier's blocking discrepancies that the refute left standing — items of source «verify» with refuted false in X:/work/L7/logs/refute-r0.json, each by its index in X:/work/L7/logs/verify-r0.json") && !squash(fixP).includes('every discrepancy when its verdict is does-not-match')
  && once(fixP, LEAVE_MINORS)
check('LB17a K1\'s three sentences, as a work item left them: the verifier\'s «standing» is true when a discrepancy is blocking whatever the verdict; the refute brief\'s standing counts a verifier item left standing and an in-scope hunt finding; the fix brief asks for the verifier items the refute left standing and leaves the minor, note and refuted items — each once',
  holdsStanding(lb17verify, refutePrompt(fixed), fixPrompt(fixed)), `${squash(lb17verify).slice(-300)} || ${squash(fixPrompt(fixed)).slice(0, 1200)}`)
const k1Verdict = { lane: 7, claimsChecked: 1, missingFromReport: [], verdict: 'does-not-match', discrepancies: [{ claim: 'c', found: 'f', severity: 'minor' }, { claim: 'c2', found: 'f2', severity: 'note' }] }
const lb17mutant = mutant('blocking().length > 0', "verdict?.verdict === 'does-not-match' || blocking().length > 0")
// a work item: a round with no refute (a small run) is where the verdict alone decides, so the mutant is run small, by the Sonnet verifier,
// whose «standing» the case gives (a Sol verdict's standing is its blocking count)
const lb17run = lb17mutant ? await runBody(lb17mutant, { approved: true, small: true, verify: 'sonnet' }, { verdicts: [k1Verdict], standing: { verify: true } }) : null
check('LB17b fail-first: with the old does-not-match condition put back in the run\'s standing rule, a small run\'s verdict of does-not-match with only minor and note items fixes (fixRounds >= 1), which the case K1a of lane-run-verify.check.mjs refuses',
  !!lb17run && !lb17run.result.threw && lb17run.result.fixRounds >= 1, lb17run ? JSON.stringify(lb17run.result.fixRounds) : 'the standing rule LB17b changes is not in lane-run.js')

// ---- LB18 / LB19: the coder proves once after its last edit and reports in one table; the fixer the same, and a delta
const TEST_FIRST = "Write each test the COVERAGE table names before the code it checks, with its Assert cell's expression as its assertion, and take every fail-first run the spec asks for before that code exists; a test of behaviour the change keeps passes at the baseline and needs none."
const CLOSING_FIRST = "After your last edit, run every proof of the spec once more — each row of the «### Proof» table under DONE WHEN when SPEC.md holds the line «<!-- spec-template: 3 -->», else each slice's Checkpoint and each test command your report names — from the worktree's root, each into the log the spec or this brief names for it under "
const CLOSING_PROOF_FILLED = `${CLOSING_FIRST}X:/work/L7/logs/ with exit=<decimal exit code> as its last line, and edit no file after that run; a checkpoint whose log was written after your last edit is already its closing run and is not run again. Take every <file>:<line> your report gives from the files as they are after that run — a test's by a grep of its name and its assertion — never from memory.`
const REPORT_TABLE = "Your report gives its runs in one table «| Run | Command | Log | Written (UTC) | Exit | Summary line (<log>:<line>) |», one row per command of that closing run, the summary line copied from its log with the line it stands on, under one line «last edit: <the UTC time of your last source edit>»; each «<test> — <file>:<line>» line ends «— passed <log>:<line>», and any count you write elsewhere names the <log>:<line> it was copied from."
const FIX_DELTA = "Your report opens with one table «| Item | Root cause | Change (<file>:<line>) | Proof (<test>, <log>) |», one row per item that stood — a blocking discrepancy by its number in the verify JSON, from 1, or a surviving finding by its title — and retells nothing of the earlier reports beyond the lines this brief asks for."
const holdsCodeProof = (code) => !!codePrompt(code) && [TEST_FIRST, CLOSING_PROOF_FILLED, REPORT_TABLE].every((s) => once(codePrompt(code), s))
  && rightAfter(codePrompt(code), BASELINE_SENTENCE(code), TEST_FIRST) && rightAfter(codePrompt(code), TEST_FIRST, CLOSING_PROOF_FILLED)
  && rightAfter(codePrompt(code), CLOSING_PROOF_FILLED, REPORT_TABLE) && rightAfter(codePrompt(code), REPORT_TABLE, 'the lead approved this plan.')
check('LB18a the code brief gives TEST_FIRST, the closing proof and the report table, each once, in that order, right after the baseline sentence and right before «the lead approved this plan.»',
  holdsCodeProof(lb2), squash(codePrompt(lb2)).slice(0, 2600))
const noClosing = mutant(CLOSING_FIRST)
const lb18run = noClosing ? await runBody(noClosing, { approved: true }, {}) : null
check('LB18b fail-first: with the closing-proof sentence cut out of the template, LB18a\'s assertion fails while TEST_FIRST is still in the code brief',
  !!lb18run && !lb18run.result.threw && !holdsCodeProof(lb18run) && once(codePrompt(lb18run), TEST_FIRST), lb18run ? squash(codePrompt(lb18run)).slice(0, 900) : 'the sentence LB18b cuts is not in lane-run.js')
const holdsFixProof = (fix) => !!fixPrompt(fix) && [LEAVE_MINORS, CLOSING_PROOF_FILLED, REPORT_TABLE, FIX_DELTA].every((s) => once(fixPrompt(fix), s))
  && rightAfter(fixPrompt(fix), LEAVE_MINORS, CLOSING_PROOF_FILLED) && rightAfter(fixPrompt(fix), CLOSING_PROOF_FILLED, REPORT_TABLE) && rightAfter(fixPrompt(fix), REPORT_TABLE, FIX_DELTA)
  && !squash(fixPrompt(fix)).includes(squash(TEST_FIRST)) && !squash(fixPrompt(fix)).includes('baseline_proof.sh')
check('LB19a the fix brief gives the minor-and-note sentence, the closing proof, the report table and the delta table, each once, in that order, no TEST_FIRST and no baseline_proof.sh',
  holdsFixProof(fixed), squash(fixPrompt(fixed)).slice(0, 2600))
const noDelta = mutant(FIX_DELTA)
const lb19run = noDelta ? await runBody(noDelta, { approved: true }, { verdicts: [BLOCKING] }) : null
check('LB19b fail-first: with the delta-table sentence cut out of the template, LB19a\'s assertion fails while the report-table sentence is still in the fix brief',
  !!lb19run && !lb19run.result.threw && !holdsFixProof(lb19run) && once(fixPrompt(lb19run), REPORT_TABLE), lb19run ? squash(fixPrompt(lb19run)).slice(0, 900) : 'the sentence LB19b cuts is not in lane-run.js')

done()
