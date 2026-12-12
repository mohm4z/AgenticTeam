// Lane 958: what a job relays to the run fits under the PostToolUse hook's cut (context-mode 2.2.1, hook.mjs:2: any
// printed output over 4,096 bytes is replaced by a notice), and the run reads its keys from the lines the commands printed:
// node lane-run-relay.check.mjs <path to lane-run.js>
// The real printing commands run with bash on fixtures larger than the cut — the second command of the Sol verify job and of the hunt job,
// the status job's main= command, run_wait.sh and lane_state.py — and what they print is the job's answer to the run, in the stub harness
// (lane_run_harness.mjs). RL1 the Sol job end to end, with a decoy keys line before the printed one (RL1b: the cap on the second command's
// output; RL1c: counters and exit codes of 5,000 digits; RL1e: the harness's proof keeps the counters the command keeps); RL2 keys none, over, malformed; RL3 keys against the VERDICT line, RL3b a model's
// own «matches» beside a does-not-match file; RL4 a REPLAN of 3,600 bytes from the Sol job; RL5 the briefs; RL6 run_checks.sh and the
// README; RL7 the status job's main= line; RL8 the hunt job's seat (RL8s: a silent one whose detail holds « ; »); RL0 the relay's cap,
// one number in lane_state.py and run_wait.sh. A mutant copy of lane-run.js without «keys verify» fails RL1, one
// without FOREGROUND in the fixer's brief fails RL5. Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { dirname, resolve } from 'node:path'
import { load, run as runBody, runOnDisk, checker, solLog, keysLine, huntRelayed, SOL_ANSWERED, BLOCKING, AT_VERIFY0, AT_VERIFY1 } from './lane_run_harness.mjs'
import * as harness from './lane_run_harness.mjs'

const path = resolve(process.argv[2]).replaceAll('\\', '/'), kit = dirname(path)
const work = process.env.PIPELINE_WORK
if (!work) { console.log('PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
const scratch = `${work.replaceAll('\\', '/')}/checks-work/lane-run-relay`
rmSync(scratch, { recursive: true, force: true }); mkdirSync(scratch, { recursive: true })
// the seed's and the record's done lines ask Project.Boards for the lane's item: the kit's stand-in answers
process.env.KIT_BOARDS = `bash '${kit}/checks/stub-boards.sh'`
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
// The caps are the kit's own constants, read from its files, never a literal of this check (fix r3, verify r2): RELAY_BYTES — what one
// printed output of a relaying job may hold — is lane_state.py's and run_wait.sh's, and RL0 holds the two equal and under the hook's cut.
const HOOK_CUT = 4096
const constant = (file, pattern) => Number(readFileSync(`${kit}/${file}`, 'utf8').match(pattern)?.[1] ?? Number.NaN)
const CAP = constant('lane_state.py', /^RELAY_BYTES = (\d+)/m)
const WAIT_CAP = constant('run_wait.sh', /^RELAY_BYTES=(\d+)/m)
check('RL0 the relay\'s cap is one number: lane_state.py\'s RELAY_BYTES equals run_wait.sh\'s, and is under the hook\'s cut of 4,096 bytes',
  Number.isInteger(CAP) && CAP === WAIT_CAP && CAP < HOOK_CUT, `lane_state.py ${CAP}, run_wait.sh ${WAIT_CAP}`)
const bytes = (text) => Buffer.byteLength(text)
// Lane 2570 fix r4 (verify r3): a harness helper that throws for one file is that file's mismatch, never the end of the check —
// RL1d and RL9c then record their FAIL and every later case still runs
const lineOr = (helper, file) => { try { return helper(file) } catch (e) { return `threw ${e?.name}: ${e?.message}` } }
const bash =(command) => spawnSync('bash', ['-c', command], { encoding: 'utf8', env: process.env })
const lines = (text) => text.split('\n').map((l) => l.replace(/\r$/, '')).filter((l) => l !== '')
// every line an output prints, an empty one included: the count A1 asks of the second command (fix r4, verify r3)
const printedLines = (text) => text.replace(/\n$/, '').split('\n').map((l) => l.replace(/\r$/, ''))
// a work item and 2569 (lane 2570): Sol answered with a valid VERDICT line, so keys the run cannot read stop at verify with this sentence —
// never the Sonnet last resort
const UNREADABLE = (reason, verdictLine = 'VERDICT matches discrepancies=0 blocking=0', round = 0) => `Sol answered (${verdictLine}), but the run could not read its verdict: ${reason} — read logs/verify-r${round}.json; the state line is written`
const NOT_SHAPE = 'its keys are not the run\'s shape'
const COMPLETION = 'Sol completion could not be established'

// ---- the lanes on disk
const lane = (dir) => `${dir}/L7`
const py = (dir, ...rest) => spawnSync('python', ['-I', `${kit}/lane_state.py`, lane(dir), ...rest], { encoding: 'utf8', env: process.env })
const put = (dir, name, text) => { mkdirSync(`${lane(dir)}/logs`, { recursive: true }); writeFileSync(`${lane(dir)}/logs/${name}`, text) }
// private-git and code written the way the stages write them: the log first, the line second; more stages by `more` ([stage, round,
// data]); a lane not `coded` has no code line, so read gives next «code» whatever else its state holds
const seed = (name, more = [], coded = true) => {
  const dir = `${scratch}/${name}`
  for (const [stage, round, data] of [['private-git', 0, { worktree: 'X:/lanes/L7', work: 'X:/work/L7' }], ...(coded ? [['code', 0, null]] : []), ...more]) {
    put(dir, `${stage}-r${round}.md`, 'x\n'); py(dir, 'done', stage, String(round), JSON.stringify(data))
  }
  return dir
}
const states = (dir) => (existsSync(`${lane(dir)}/STATE.jsonl`) ? readFileSync(`${lane(dir)}/STATE.jsonl`, 'utf8').trim().split('\n').map((l) => JSON.parse(l)) : [])
const wrote = (dir, stage) => states(dir).some((l) => l.stage === stage)

// K1's fixture: a verdict file of over 17,000 bytes — 40 discrepancies with 300-character claims, 12 of them blocking
const BIG = { lane: 7, claimsChecked: 50, verdict: 'does-not-match', missingFromReport: ['a', 'b', 'c'], discrepancies: Array.from({ length: 40 }, (_, i) => ({ claim: 'c'.repeat(300), found: 'f'.repeat(100), file: 'x.cs', severity: i < 12 ? 'blocking' : 'minor' })) }
const BIG_LINE = 'VERDICT does-not-match discrepancies=40 blocking=12'
// the keys line lane_state.py prints for a verdict file: as printed (its line end included), and as the run reads it (without)
const printedKeys = (dir, verdict, round = 0) => { put(dir, `verify-r${round}.json`, JSON.stringify(verdict)); return py(dir, 'keys', 'verify', String(round)).stdout }
const keysOf = (dir, verdict, round = 0) => printedKeys(dir, verdict, round).replace(/\r?\n$/, '')
// Lane 2570 fix r3: JS objects whose JSON.stringify is no JSON object — the file holds a string, null or a list, which the CLI prints as none
const NOT_OBJECT_JSON = [
  ['a Date (a JSON string)', new Date(0)],
  ['an object whose toJSON gives null', { lane: 7, toJSON: () => null }],
  ['an object whose toJSON gives a list', { lane: 7, toJSON: () => [{ missingFromReport: [], discrepancies: [] }] }],
]
// a verdict file whose keys line prints exactly the cap, 2,800 bytes with its line end: the most blocking discrepancies that still print
// (one more adds 24 bytes), then the lane number and claimsChecked lengthened digit by digit to the last byte
const KEYS_CAP = constant('lane_state.py', /^KEYS_BYTES = (\d+)/m)
const widest = () => {
  const dir = `${scratch}/widest`
  const file = (n, lane = 7, claims = n) => ({ lane, claimsChecked: claims, verdict: 'does-not-match', missingFromReport: [], discrepancies: Array.from({ length: n }, () => ({ severity: 'blocking' })) })
  let n = 100
  while (printedKeys(dir, file(n + 1)).startsWith('verify-keys={')) n++
  const short = KEYS_CAP - bytes(printedKeys(dir, file(n))), claimsMore = Math.min(short, 12)
  const verdict = file(n, Number('7'.repeat(1 + short - claimsMore)), Number(`${n}${'1'.repeat(claimsMore)}`))
  const printed = printedKeys(dir, verdict)
  return { n, verdict, printed, line: printed.replace(/\r?\n$/, '') }
}
const WIDE = widest()

// the Sol job's log: filler over the cut, the VERDICT line, the SEAT line, run_wait.sh's ended line
const solLogFile = (dir, { seat = SOL_ANSWERED, verdict = BIG_LINE, last = 'script-exit=0', round = 0 } = {}) => {
  put(dir, `verify-sol-r${round}.log`, `${['round: Codex Sol 6.2 verifies the report', ...Array.from({ length: 30 }, (_, i) => `filler ${i} ${'f'.repeat(190)}`), verdict, seat, last].filter((l) => l !== null).join('\n')}\n`)
}
// the prompt of the Sol job of a lane on disk, from an in-memory run of the template with the lane's real folders
const promptOf = async (laneRun, dir, label, args = { approved: true }, texts = {}) => {
  const r = await runBody(load(laneRun, dir, dirname(laneRun)), args, texts)
  return r.asked(label)[0]?.prompt ?? ''
}
const secondOf = (prompt) => prompt.match(/When it says RUN DONE, the second: ([\s\S]*?) — Return three fields: /)?.[1] ?? ''
// What the Haiku job does: waits on the log through run_wait.sh (the first command has started it; the log is finished) and runs the
// second command with bash; its answer is the two printed outputs, one after the other. `record` replaces the record command, when given.
// The Bash tool shows a command's stdout and stderr together, and the hook cuts what it shows: each piece is both, measured whole, and
// `errors` holds the stderr the commands printed, which the Sol job's commands keep empty (fix r4, refute r3 and verify r3).
const RECORD = (laneRun, dir) => `python "${dirname(laneRun)}/lane_state.py" "${lane(dir)}" done verify 0`
const relay = (laneRun, dir, prompt, record) => {
  const second = secondOf(prompt), log = second.match(/^L="([^"]+)"/)?.[1]
  const waited = bash(`bash "${dirname(laneRun)}/run_wait.sh" wait "${log}"`)
  const command = record ? second.replace(RECORD(laneRun, dir), record) : second
  const ran = bash(command)
  return { pieces: [`${waited.stdout}${waited.stderr}`, `${ran.stdout}${ran.stderr}`], errors: [waited.stderr, ran.stderr], state: `${waited.stdout}${ran.stdout}`, command }
}
// one run on disk whose Sol job is answered by the real commands; `decoy` puts a model's own keys line before the printed outputs
// `record` takes the lane's folder and gives the command that replaces the record; `errors` is what the commands printed on stderr
const solRun = async (laneRun, name, { seat, verdict, keys = BIG, last, decoy, record } = {}) => {
  const dir = seed(name)
  keysOf(dir, keys); put(dir, 'verify-r0.md', 'x\n'); solLogFile(dir, { seat, verdict, last })
  const printed = [], errors = []
  const r = await runOnDisk(laneRun, dir, { approved: true }, {
    instead: (prompt, opts) => {
      if (!/Sol verifies the report/.test(opts.label || '') || printed.length) return undefined   // the first round's job only; a later round gets the harness's own answer
      const got = relay(laneRun, dir, prompt, record?.(dir))
      printed.push(...got.pieces); errors.push(...got.errors)
      return { asIs: { state: `${decoy ? `${decoy}\n` : ''}${got.state}` } }
    },
  })
  return { r, printed, errors, dir }
}
const after = (r, label) => { const at = r.agents.findIndex((a) => label.test(a.label || '')); return at < 0 ? null : r.agents[at + 1] }
const SOL_JOB = /Sol verifies the report/

// ---- RL1: a verdict file over the cut, end to end: the real second command, the real lane_state.py, the run goes on to the hunt
const rl1 = async (laneRun, label) => {
  const wrong = []
  for (const decoy of [undefined, `verify-keys=${JSON.stringify({ lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: 0 })}`]) {
    const { r, printed, errors } = await solRun(laneRun, `${label}${decoy ? '-decoy' : ''}`, { decoy })
    const next = after(r, SOL_JOB)
    if (r.result.verify?.by?.[0] !== 'sol' || next?.phase !== 'hunt' || !printed.every((p) => bytes(p) <= CAP) || printed.length !== 2 || errors.some((e) => e !== '')
      || !r.agents.some((a) => a.phase === 'fix')) wrong.push(`${decoy ? 'decoy' : 'plain'}: by ${JSON.stringify(r.result.verify?.by)} why ${JSON.stringify(r.result.verify?.why)} next ${next?.phase} sizes ${printed.map(bytes)} stderr ${errors.map(bytes)} stopped ${r.result.stoppedAt}`)
  }
  return wrong
}
const wrong1 = await rl1(path, 'rl1')
check('RL1 the Sol job of a verdict file over 17,000 bytes: its real second command, run with bash on the lane, prints the keys line and the proof line, every printed output (its stdout and stderr together) at most 3,800 bytes and nothing on stderr; the run proves Sol\'s verdict (by [sol]) and goes to the hunt — also when a model\'s own verify-keys= line comes before the printed one (the last line is taken)',
  wrong1.length === 0, wrong1.join(' | '))

// RL1b: the second command's output is bounded whatever the log holds — the keys line at its cap, a SEAT line of 5,000 bytes, a record that prints 4,097 bytes
const FILLER = 'é'.repeat(2400)
const SEATS = [
  ['accepted', `SEAT verify answered=1 asked=1 :: sol=answered(${FILLER})`, (v) => v.why[0] === null && v.by[0] === 'sol'],
  ['refused', `SEAT verify answered=0 asked=1 :: sol=silent(3 refused: ${'r'.repeat(4900)})`, (v) => v.why[0]?.startsWith('Sol refused (balance or quota): SEAT verify answered=0 asked=1 :: sol=silent(3 refused: ')],
  ['malformed', `SEAT verify answered=1 asked=1 :: sol=answered(${'m'.repeat(5000)}`, (v) => v.why[0]?.startsWith('a malformed SEAT line: ')],
  ['U+2028 inside a short line', 'SEAT verify answered=1 asked=1 :: sol=answered(ok\u2028x)', (v) => v.why[0]?.startsWith('a malformed SEAT line: SEAT verify malformed')],
  ['U+2029 past byte 600', `SEAT verify answered=1 asked=1 :: sol=answered(${'b'.repeat(700)}\u2029x)`, (v) => v.why[0]?.startsWith('a malformed SEAT line: SEAT verify malformed')],
  ['bare CR inside an LF line', 'SEAT verify answered=1 asked=1 :: sol=answered(ok)\rtail)', (v) => v.why[0]?.startsWith('a malformed SEAT line: SEAT verify malformed')],
  ['first 600 bytes valid, byte 601 an x', `SEAT verify answered=1 asked=1 :: sol=answered(${'b'.repeat(600 - 'SEAT verify answered=1 asked=1 :: sol=answered('.length - 1)})x`, (v) => v.why[0]?.startsWith('a malformed SEAT line: SEAT verify malformed')],
]
{
  const wrong = []
  const dir0 = seed('rl1b-direct')
  keysOf(dir0, WIDE.verdict)
  put(dir0, 'verify-r0.md', 'x\n'); solLogFile(dir0, { seat: SEATS[0][1], verdict: `VERDICT does-not-match discrepancies=${WIDE.n} blocking=${WIDE.n}` })
  const prompt = await promptOf(path, dir0, SOL_JOB)
  const got = relay(path, dir0, prompt, 'python -c "import sys; print(\'x\' * 4097); print(\'y\' * 4097, file=sys.stderr)"')
  const out = got.pieces[1], out2 = printedLines(out), keysPrinted = out.slice(0, out.indexOf('\n') + 1)
  if (bytes(WIDE.printed) !== KEYS_CAP || !WIDE.line.startsWith('verify-keys={')) wrong.push(`the widest keys line prints ${bytes(WIDE.printed)} bytes`)
  if (bytes(out) > CAP || out2.length !== 2 || !out2[0].startsWith('verify-keys={') || keysPrinted !== py(dir0, 'keys', 'verify', '0', '--counts').stdout || !out2[1].startsWith('state-exit=0 ') || /xxxx|yyyy/.test(out) || got.errors[1] !== '') wrong.push(`direct: ${bytes(out)} bytes (stderr ${bytes(got.errors[1])}), the keys line ${bytes(keysPrinted)} bytes, ${out2.length} lines, first ${out2[0]?.slice(0, 30)}`)
  for (const [what, seat, holds] of SEATS) {
    const { r, printed, errors } = await solRun(path, `rl1b-${what.split(' ')[0]}`, { seat, verdict: `VERDICT does-not-match discrepancies=${WIDE.n} blocking=${WIDE.n}`, keys: WIDE.verdict })
    const second = printedLines(printed[1] ?? '')
    if (!holds(r.result.verify ?? { why: [] }) || printed.some((p) => bytes(p) > CAP) || second.length !== 2 || errors.some((e) => e !== '')) wrong.push(`${what}: why ${JSON.stringify(r.result.verify?.why?.[0]?.slice(0, 70))} by ${JSON.stringify(r.result.verify?.by)} sizes ${printed.map(bytes)} stderr ${errors.map(bytes)} lines ${second.length}`)
  }
  check('RL1b the second command on the verdict file whose list-form keys line prints exactly 2,800 bytes (its line end included) — the job printing that file\'s counts line, keys verify 0 --counts —, a SEAT line of 5,000 bytes and a record that prints 4,097 bytes on stdout and 4,097 on stderr: at most 3,800 bytes with its stderr, nothing on stderr, exactly two lines (an empty one counted), one verify-keys= line and one state-exit=0 line, the record\'s output not relayed; with a 5,000-byte answered, refused, malformed SEAT line, one holding U+2028, one holding U+2029 past byte 600, one holding a bare CR and one whose first 600 bytes look answered, the run takes the accepted path, the refusal path and «a malformed SEAT line» (fix r5: JavaScript\'s «.» stops at those characters), each output two lines under the cap',
    wrong.length === 0, wrong.join(' | '))
}

// RL1c: a VERDICT counter or a script-exit of 5,000 digits never reaches the proof whole
{
  const wrong = []
  const digits = '9'.repeat(5000)
  const cases = [
    ['both counters of 5,000 digits', { verdict: `VERDICT matches discrepancies=${digits} blocking=${digits}` }, 'valid'],
    ['a counter padded with 4,996 leading zeros', { verdict: `VERDICT matches discrepancies=${'0'.repeat(4996)}0001 blocking=0` }, 'valid'],
    ['a script-exit of 5,000 digits', { last: `script-exit=${digits}` }, 'completion'],
  ]
  // the record's stand-in notes each call in the lane's record.calls, then runs the real record (fix r4, verify r3): the two valid cases,
  // whose log ended script-exit=0, call it once — the proof that the stand-in replaced the brief's record — and the third never calls it
  const calls = (dir) => `${lane(dir)}/record.calls`
  const callsOf = (dir) => existsSync(calls(dir)) ? printedLines(readFileSync(calls(dir), 'utf8')).length : 0
  const record = (dir) => `{ echo called >> "${calls(dir)}"; ${RECORD(path, dir)}; }`
  for (const [what, log, kind] of cases) {
    const { r, printed, dir } = await solRun(path, `rl1c-${what.split(' ')[1]}-${what.length}`, { ...log, keys: BIG, record })
    const second = printedLines(printed[1] ?? '')
    const ok = printed.every((p) => bytes(p) <= CAP) && second.length === 2
      && (kind === 'valid' ? r.result.verify?.why?.[0] === 'Sol answered without a valid VERDICT line' && callsOf(dir) === 1 : r.result.why === COMPLETION && callsOf(dir) === 0 && !wrote(dir, 'verify'))
    if (!ok) wrong.push(`${what}: why ${JSON.stringify(r.result.verify?.why?.[0] ?? r.result.why)} sizes ${printed.map(bytes)} lines ${second.length} record called ${callsOf(dir)} wrote verify ${wrote(dir, 'verify')}`)
  }
  check('RL1c a VERDICT counter of 5,000 digits and one padded with 4,996 zeros make «Sol answered without a valid VERDICT line», the record\'s stand-in called once in each; a script-exit of 5,000 digits «Sol completion could not be established» with the stand-in never called and no verify line; each output two lines under 3,800 bytes',
    wrong.length === 0, wrong.join(' | '))
}

// RL1e (lane 2570 fix r4, refute r3): the harness's solLog puts in its proof the VERDICT line the real second command keeps — counters of
// one to four digits — so a case's stand-in never proves a verdict the job's own command prints as none
{
  const wrong = []
  const verdictOf = (text) => printedLines(text).filter((l) => l.startsWith('state-exit=')).pop()?.match(/ verdict=(.*) seat=/)?.[1]
  for (const [counter, expected] of [['9999', 'VERDICT does-not-match discrepancies=9999 blocking=9999'], ['10000', 'none']]) {
    const verdict = `VERDICT does-not-match discrepancies=${counter} blocking=${counter}`
    const dir = seed(`rl1e-${counter}`)
    keysOf(dir, BIG); put(dir, 'verify-r0.md', 'x\n'); solLogFile(dir, { verdict })
    const real = verdictOf(relay(path, dir, await promptOf(path, dir, SOL_JOB), 'true').pieces[1]), stub = verdictOf(solLog(SOL_ANSWERED, verdict))
    if (real !== expected || stub !== real) wrong.push(`counters of ${counter.length} digits: the real command verdict=${real}, the harness verdict=${stub}`)
  }
  check('RL1e the harness\'s solLog proves the VERDICT line the real second command keeps: counters of 9,999 kept by both, counters of 10,000 printed as verdict=none by both',
    wrong.length === 0, wrong.join(' | '))
}

// RL1d (fix r1): the harness builds a Sol answer's keys line by the CLI's own rule — the cap with the line end, the missing list's check —
// so a case can never hand the run keys that lane_state.py would have printed as «over» or «{}»
{
  const wrong = []
  const files = [
    ['a verdict of 3 discrepancies', { lane: 7, claimsChecked: 4, verdict: 'matches-with-minor-gaps', missingFromReport: ['m'], discrepancies: [{ claim: 'c', found: 'f', severity: 'minor' }, { severity: 'note' }, { severity: 'blocking' }] }],
    ['130 blocking discrepancies (over the cap)', { lane: 7, claimsChecked: 130, verdict: 'does-not-match', missingFromReport: [], discrepancies: Array.from({ length: 130 }, () => ({ severity: 'blocking' })) }],
    ['a missingFromReport of «abc»', { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: 'abc' }],
    ['no missingFromReport', { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [] }],
    ['a missingFromReport holding a number', { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: ['a', 2] }],
    ['a small run\'s standing', { lane: 7, claimsChecked: 1, verdict: 'matches', standing: false, discrepancies: [], missingFromReport: [] }],
    // fix r2: a sparse array is written by JSON.stringify with null in each hole, and the CLI reads that null
    ['a standing of the sparse [, true]', { lane: 7, claimsChecked: 1, verdict: 'matches', standing: [, true], discrepancies: [], missingFromReport: [] }],
    ['discrepancies of the sparse [, {blocking}]', { lane: 7, claimsChecked: 1, verdict: 'does-not-match', discrepancies: [, { severity: 'blocking' }], missingFromReport: [] }],
    ['a missingFromReport of the sparse [, «m»]', { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: [, 'm'] }],
    // fix r3: an object whose JSON is no object — a Date (a JSON string), a toJSON giving null or a list — is a file the CLI reads as none
    ...NOT_OBJECT_JSON,
  ]
  for (const [what, file] of files) {
    const cli = keysOf(`${scratch}/rl1d`, file), built = lineOr(keysLine, file)
    if (cli !== built) wrong.push(`${what}: the CLI ${cli.slice(0, 60)}, the harness ${built.slice(0, 60)}`)
  }
  check('RL1d the harness\'s keysLine is the line lane_state.py keys verify prints, for a verdict file of 3 discrepancies, one over the cap, a missingFromReport of «abc», none, one holding a number, a small run\'s standing, a standing, discrepancies and missingFromReport that are sparse arrays, and a Date and objects whose toJSON gives null or a list',
    wrong.length === 0, wrong.join(' | '))
}

// ---- RL2, RL3, RL3b: the keys line the run reads, on in-memory runs
const body = load(path, 'X:/work', 'X:/repo/tools/pipeline')
const run = (args, texts) => runBody(body, args, texts)
const k6dir = `${scratch}/k6`
const K6_ABC = keysOf(k6dir, { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: 'abc' })
const lastResort = (r) => r.asked(/Sonnet verifies \(Sol silent\)/)
{
  const cases = [['verify-keys=none', UNREADABLE('its verdict file is not there')], ['verify-keys=over 3127 bytes', UNREADABLE('its keys are over the relay\'s cap')], ['verify-keys={"verdict":"maybe"}', UNREADABLE(NOT_SHAPE)], [K6_ABC, UNREADABLE(NOT_SHAPE)]]
  const wrong = []
  if (K6_ABC !== 'verify-keys={}') wrong.push(`K6's output ${K6_ABC}`)
  for (const [keys, why] of cases) {
    const r = await run({ approved: true }, { solVerify: { state: solLog(SOL_ANSWERED, undefined, 0, keys) } })
    if (r.result.stoppedAt !== 'verify' || r.result.why !== why || lastResort(r).length !== 0 || r.sonnet('verify').length !== 0) wrong.push(`${keys.slice(0, 40)}: ${JSON.stringify(r.result.verify)}`)
  }
  check('RL2 keys none, over the cap, no JSON of the run\'s shape, and the empty object lane_state.py prints for a missingFromReport of «abc», beside Sol\'s valid VERDICT line: each stops at verify with its own reason, no Sonnet asked', wrong.length === 0, wrong.join(' | '))
}
{
  // RL2f: the «keys» field the job relays is read before «state»; a field that is no keys line leaves «state» to decide
  const file = { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: [] }
  const K = keysLine(file), fileKeys = JSON.stringify(JSON.parse(K.slice('verify-keys='.length)))
  const NO_KEYS = solLog(SOL_ANSWERED, undefined, 0, null), WITH_KEYS = solLog(SOL_ANSWERED, undefined, 0, K)
  const mergedWithFile = (r) => !r.result.stoppedAt && r.result.verify?.by?.[0] === 'sol' && JSON.stringify(r.result.verdict) === fileKeys && r.asked(/runs merge-in-gate/).length === 1
  const stopsWith = (expected) => (r) => r.result.stoppedAt === 'verify' && r.result.why === expected && r.sonnet('verify').length === 0
  const cases = [
    ['the keys only in the field', { state: NO_KEYS, keys: K }, mergedWithFile],
    ['an over-cap field beside a valid «state» keys line', { state: WITH_KEYS, keys: 'verify-keys=over 99999 bytes' }, stopsWith(UNREADABLE('its keys are over the relay\'s cap'))],
    ['a bare JSON field', { state: NO_KEYS, keys: '{"verdict":"matches"}' }, stopsWith(UNREADABLE(NOT_SHAPE))],
    ['verify-keys=[] beside a valid «state» keys line', { state: WITH_KEYS, keys: 'verify-keys=[]' }, mergedWithFile],
    ['verify-keys={broken} beside a valid «state» keys line', { state: WITH_KEYS, keys: 'verify-keys={broken}' }, mergedWithFile],
    ['verify-keys=[] with no «state» keys line', { state: NO_KEYS, keys: 'verify-keys=[]' }, stopsWith(UNREADABLE(NOT_SHAPE))],
    ['verify-keys={broken} with no «state» keys line', { state: NO_KEYS, keys: 'verify-keys={broken}' }, stopsWith(UNREADABLE(NOT_SHAPE))],
    ['verify-keys=none beside a valid «state» keys line', { state: WITH_KEYS, keys: 'verify-keys=none' }, stopsWith(UNREADABLE('its verdict file is not there'))],
  ]
  const wrong = []
  for (const [what, answer, holds] of cases) {
    const r = await run({ approved: true }, { solVerify: answer })
    if (!holds(r)) wrong.push(`${what}: ${JSON.stringify({ s: r.result.stoppedAt, w: r.result.why, verify: r.result.verify, verdict: r.result.verdict })}`)
  }
  check('RL2f the «keys» field: keys only in the field are read and the lane merges with the file\'s keys; an over-cap field stops at verify with the over-cap reason; a bare JSON object without «verify-keys=» is not taken; verify-keys=[] and verify-keys={broken} leave a valid «state» keys line to decide (merged with exactly the file\'s keys) and with none stop with «its keys are not the run\'s shape»; a valid verify-keys=none field wins over «state» — no Sonnet asked in any',
    wrong.length === 0, wrong.join(' | '))
}
{
  const three = { verdict: 'matches', discrepancies: [{ severity: 'minor' }, { severity: 'minor' }, { severity: 'blocking' }] }
  const r = await run({ approved: true }, { solVerify: { state: solLog(SOL_ANSWERED, 'VERDICT matches discrepancies=4 blocking=1', 0, `verify-keys=${JSON.stringify({ lane: 7, claimsChecked: 1, ...three, missingFromReport: 0 })}`) } })
  check('RL3 keys with 3 discrepancies and a VERDICT line that says 4: the run stops at verify, «the job\'s verdict is not the file\'s»', r.result.stoppedAt === 'verify' && r.result.why === 'the job\'s verdict is not the file\'s', JSON.stringify({ s: r.result.stoppedAt, w: r.result.why }))
}
{
  // lane 900's verify r2: a run started again at verify round 2, whose logs/verify-r2.json is does-not-match — its keys printed by the
  // real «keys verify 2» — while the job's answer carries a model's own «matches» beside «state»
  const dir = `${scratch}/rl3b`
  const file = { lane: 7, claimsChecked: 12, verdict: 'does-not-match', missingFromReport: [], discrepancies: Array.from({ length: 12 }, (_, i) => ({ claim: 'c', found: 'f', severity: i < 10 ? 'blocking' : 'minor' })) }
  const printedKeys = keysOf(dir, file, 2)
  const LINE = 'VERDICT does-not-match discrepancies=12 blocking=10'
  const blocked = { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }] }
  const atVerify2 = { ...AT_VERIFY1, round: 2, fixRounds: 2, last: { ...AT_VERIFY1.last, verify: { round: 1, data: blocked }, hunt: { round: 1, data: null }, refute: { round: 1, data: { standing: true, items: [] } }, fix: { round: 2, data: null } }, spec: 'exit=0', main: 'MAIN OK' }
  const a = await run({ approved: true }, { state: atVerify2, solVerify: { verdict: 'matches', discrepancies: [], state: solLog(SOL_ANSWERED, LINE, 0, null) } })
  const b = await run({ approved: true }, { state: atVerify2, solVerify: { verdict: 'matches', discrepancies: [], state: solLog(SOL_ANSWERED, LINE, 0, printedKeys) } })
  const blocking = (b.result.verdict?.discrepancies ?? []).filter((d) => d.severity === 'blocking').length
  const asksRound2 = (r) => (r.asked(SOL_JOB)[0]?.prompt ?? '').includes('"X:/work/L7" keys verify 2 --counts;')
  check('RL3b at verify round 2, a model\'s own «matches» beside a does-not-match logs/verify-r2.json: the Sol job\'s command prints «keys verify 2 --counts»; with no printed keys line the keys are «not the run\'s shape» and the run stops at verify, no Sonnet asked; with the line keys verify 2 printed the round is does-not-match with 10 blocking, never matches',
    printedKeys.startsWith('verify-keys={') && asksRound2(a) && asksRound2(b)
    && a.result.stoppedAt === 'verify' && a.result.why === UNREADABLE(NOT_SHAPE, LINE, 2) && lastResort(a).length === 0 && a.sonnet('verify').length === 0
    && b.result.verify?.by?.[0] === 'sol' && b.result.verdict?.verdict === 'does-not-match' && blocking === 10 && lastResort(b).length === 0,
    JSON.stringify({ a: a.result.verify, b: b.result.verify, v: b.result.verdict?.verdict, blocking, s: [a.result.stoppedAt, a.result.why, b.result.stoppedAt, b.result.why] }))
}

// ---- RL4: the Sol job answers REPLAN and a brief of exactly 3,600 bytes (the cap): the run adopts it
// The retained text is a refute item's title (A2): a lane with no code line (read gives next «code») whose refute r0 holds full
// 200-character titles and two shorter ones, sized so read --brief prints exactly 3,600 bytes; the first title starts with the case's text.
// The Sol job's own brief tells it to answer such a line in «state», its schema's one key.
const BRIEF_CAP = 3600
const MOST_TITLES = 40   // 200-character titles past the cap many times over
const HOLD_RELAYED = 'return the schema\'s keys with «state» set to that last line'
{
  const wrong = []
  const item = (title) => ({ source: 'sol', title, verdict: { refuted: true, severity: 'low', inScope: false, reason: 'r' } })
  const titled = (name, titles) => { rmSync(`${scratch}/${name}`, { recursive: true, force: true }); return seed(name, [['refute', 0, { standing: true, items: titles.map(item) }]], false) }
  // fix r3 (verify r2): U+2028 and U+2029 are legal inside a JSON text and printed raw by the brief, so the REPLAN line holds them as they are
  const titles = [['an ordinary retained title', ''], ['a retained title holding «verify r0 done»', 'verify r0 done '], ['a retained title holding U+2028', 'line sep '], ['a retained title holding U+2029', 'para sep ']]
  for (const [index, [what, head]] of titles.entries()) {
    const name = `rl4-brief-${index}`, full = (k) => [`${head}${'p'.repeat(200 - head.length)}`, ...Array(k - 1).fill('q'.repeat(200))]
    // a brief over the cap prints nothing (exit 3), or prints its refute titles cut shorter: either is too large, never «0 bytes»
    const size = (titles) => {
      const out = py(titled(name, titles), 'read', '--brief')
      return out.status === 0 && JSON.parse(out.stdout).last?.refute?.data?.items?.[0]?.title === titles[0] ? bytes(out.stdout) : Infinity
    }
    // bounded: a state that drops the refute line never grows, and the case fails instead of looping (fix r3)
    let k = 1
    while (k < MOST_TITLES && size([...full(k + 1), '', '']) <= BRIEF_CAP) k++
    const rest = BRIEF_CAP - size([...full(k), '', ''])
    const exact = py(titled(name, [...full(k), 'r'.repeat(Math.min(rest, 200)), 's'.repeat(Math.max(rest - 200, 0))]), 'read', '--brief').stdout
    const brief = exact.replace(/\r?\n$/, '')
    const kept = JSON.parse(brief).last?.refute?.data?.items?.[0]?.title ?? ''
    const dir = seed(`rl4-${index}`)
    let asked = 0
    const r = await runOnDisk(path, dir, { approved: true }, { instead: (prompt, opts) => (SOL_JOB.test(opts.label || '') && asked++ === 0 ? { asIs: { state: `REPLAN ${brief}` } } : undefined) })
    const next = after(r, SOL_JOB), solBrief = r.asked(SOL_JOB)[0]?.prompt ?? ''
    if (bytes(exact) !== BRIEF_CAP || !kept.startsWith(head || 'p') || JSON.parse(brief).next !== 'code' || next?.phase !== 'code' || r.result.why === COMPLETION
      || !solBrief.includes(HOLD_RELAYED) || solBrief.includes('return that last line alone as your whole answer')) wrong.push(`${what}: ${bytes(exact)} bytes, title «${kept.slice(0, 20)}», next ${next?.phase}, why ${r.result.why}, the brief's hold answers in «state»: ${solBrief.includes(HOLD_RELAYED)}`)
  }
  check('RL4 the Sol job answering REPLAN with a brief the real read --brief printed at exactly 3,600 bytes (next code) whose refute keeps an ordinary title, one whose title holds «verify r0 done», one holding U+2028 and one holding U+2029: the run adopts it, the next agent is the coder, never «Sol completion could not be established»; the Sol job\'s brief tells it to answer that line in «state», never as a bare line',
    wrong.length === 0, wrong.join(' | '))
}

// ---- RL5: the briefs
const FOREGROUND = 'Run every command in the foreground and never end your answer while one of yours still runs: this run ends with your answer, so a background command\'s notification never reaches you.'
const READ_IN_PARTS = 'Read a log or a report over 16,000 bytes in parts with the Read tool\'s offset and limit, never whole: a whole read of a larger file is refused and any output over 4,000 bytes comes back cut.'
const SILENT_HUNT = 'SEAT hunt answered=0 asked=1 :: sol=silent(no answer in 900 s)\nscript-exit=0\nRUN DONE'
const rl5 = async (laneRun) => {
  const wrong = [], b = load(laneRun, 'X:/work', 'X:/repo/tools/pipeline'), go = (args, texts) => runBody(b, args, texts)
  const a = await go({ approved: true }, { verdicts: [BLOCKING], hunt: SILENT_HUNT })
  const s = await go({ approved: true, verify: 'sonnet' }, { verdicts: [BLOCKING] })
  const t = await go({ approved: true }, { triage: { items: [{ source: 'sol', title: 'a finding', verdict: { refuted: true, severity: 'low', inScope: false, reason: 'r' } }] } })
  const all = [...a.agents, ...s.agents, ...t.agents]
  const brief = (r, test) => r.agents.find((x) => test(x))?.prompt ?? ''
  const sol = brief(a, (x) => SOL_JOB.test(x.label || '')), coder = brief(a, (x) => x.phase === 'code'), fixer = brief(a, (x) => x.phase === 'fix')
  const verifier = brief(s, (x) => x.phase === 'verify'), refuter = brief(t, (x) => x.phase === 'refute'), resort = brief(a, (x) => /last resort/.test(x.label || ''))
  const src = readFileSync(laneRun, 'utf8')
  const count = (text, part) => text.split(part).length - 1
  if (!sol.includes('keys verify 0')) wrong.push('the Sol brief lacks «keys verify 0»')
  const emptyKeys = all.filter((x) => x.prompt.includes("an enum's first value")).map((x) => x.label)
  if (emptyKeys.length) wrong.push(`a brief tells its agent to answer every key empty: ${emptyKeys.join(', ')}`)
  if (!sol.includes(HOLD_RELAYED)) wrong.push('the Sol brief\'s hold does not answer in «state»')
  const banned = all.filter((x) => /Return the content of|full text of/.test(x.prompt)).map((x) => x.label)
  if (banned.length) wrong.push(`a brief asks a job to relay a file: ${banned.join(', ')}`)
  for (const [who, text] of [['the coder', coder], ['the fixer', fixer]]) if (!text.includes(FOREGROUND)) wrong.push(`${who}'s brief lacks the foreground sentence`)
  for (const [who, text] of [['the Sonnet verifier', verifier], ['the fixer', fixer], ['the refuter', refuter], ['the hunt\'s last resort', resort]]) if (!text.includes(READ_IN_PARTS)) wrong.push(`${who}'s brief lacks the read-in-parts sentence`)
  if (!coder || !fixer || !verifier || !refuter || !resort) wrong.push(`a brief was not asked: coder ${!!coder} fixer ${!!fixer} verifier ${!!verifier} refuter ${!!refuter} last resort ${!!resort}`)
  if (count(src, FOREGROUND) !== 1 || count(src, READ_IN_PARTS) !== 1) wrong.push(`the sentences are written ${count(src, FOREGROUND)} and ${count(src, READ_IN_PARTS)} times in lane-run.js`)
  return wrong
}
const wrong5 = await rl5(path)
check('RL5 the briefs: the Sol job\'s names «keys verify 0» and its hold answers in «state»; no brief, of any agent, holds the empty-keys fallback («an enum\'s first value»); no brief asks a job to relay a file («Return the content of», «full text of»); the coder\'s and the fixer\'s carry the foreground sentence, the Sonnet verifier\'s, the fixer\'s, the refuter\'s and the hunt\'s last resort\'s the read-in-parts sentence; each sentence is written once in lane-run.js',
  wrong5.length === 0, wrong5.join(' | '))

// ---- the mutants: a lane-run.js without «keys verify» fails RL1, one without FOREGROUND in the fixer's brief fails RL5
const mutant = (name, change) => {
  const dir = `${scratch}/${name}`; mkdirSync(dir, { recursive: true })
  for (const f of ['lane_state.py', 'run_wait.sh']) copyFileSync(`${kit}/${f}`, `${dir}/${f}`)
  const src = readFileSync(path, 'utf8'), changed = change(src)
  writeFileSync(`${dir}/lane-run.js`, changed)
  return { file: `${dir}/lane-run.js`, differs: changed !== src }
}
{
  const keyless = mutant('mutant-keys', (s) => s.replace('python "${PIPE}/lane_state.py" "${LANE}" keys verify ${round} --counts; ', ''))
  const noForeground = mutant('mutant-foreground', (s) => s.replace('${AFFECTED_TESTS} ${FOREGROUND} ${READ_IN_PARTS} Logs under', '${AFFECTED_TESTS} ${READ_IN_PARTS} Logs under'))
  const m1 = keyless.differs ? await rl1(keyless.file, 'mut1') : ['the mutant is the original'], m5 = noForeground.differs ? await rl5(noForeground.file) : []
  check('RL1m a copy of lane-run.js without the «keys verify» command fails RL1; a copy without FOREGROUND in the fixer\'s brief fails RL5',
    keyless.differs && noForeground.differs && m1.length > 0 && m5.some((w) => w.includes('the fixer')), `${keyless.differs} ${noForeground.differs} ${m1.length} ${m5.join(' | ')}`)
}

// ---- RL6: the kit's list of checks and its README
{
  const runChecks = readFileSync(`${kit}/checks/run_checks.sh`, 'utf8'), readme = readFileSync(`${kit}/README.md`, 'utf8')
  // the default names are the words of the «names=(…)» list; the lane-run dispatch is the case branch that runs a check with lane-run.js
  const names = (runChecks.match(/\|\| names=\(([^)]*)\)/)?.[1] ?? '').split(/\s+/).filter((w) => w)
  const dispatch = lines(runChecks).find((l) => /^\s*[a-z0-9|-]+\) node "\$C\/\$n\.check\.mjs" "\$P\/lane-run\.js";;$/.test(l)) ?? ''
  // the count comment's number, in words («Forty-seven»), against the default names it counts
  const WORDS = { one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9, twenty: 20, thirty: 30, forty: 40, fifty: 50, sixty: 60 }
  const said = (runChecks.match(/^# ([A-Z][a-z]+(?:-[a-z]+)?) checks \(/m)?.[1] ?? '').toLowerCase().split('-').reduce((sum, w) => sum + (WORDS[w] ?? NaN), 0)
  check('RL6 run_checks.sh names lane-run-relay in its default names and in its lane-run dispatch, and its count comment says as many checks as the default names hold; the README names `keys verify <round>` and (`lane-run-relay`)',
    names.includes('lane-run-relay') && dispatch.split(')')[0].trim().split('|').includes('lane-run-relay') && said === names.length
    && readme.includes('(`lane-run-relay`)') && readme.includes('keys verify <round>'), `names ${names.includes('lane-run-relay')} dispatch «${dispatch.slice(0, 60)}» the comment says ${said}, the names are ${names.length}`)
}

// ---- RL7: the status job's main= command relays one short line, whatever the sync prints
{
  const wrong = []
  const fake = (name, script) => { const d = `${scratch}/${name}`; mkdirSync(d, { recursive: true }); writeFileSync(`${d}/main_sync.sh`, script); return d }
  const outs = []
  for (const [what, script] of [['normal', '#!/bin/bash\necho "MAIN OK"\n'], ['noisy', '#!/bin/bash\nfor i in $(seq 1 50); do echo "line $i"; done\necho "MAIN BEHIND 2"\nhead -c 4097 /dev/zero | tr "\\0" e >&2\n']]) {
    const pipe = fake(`rl7-${what}`, script)
    const r = await runBody(load(path, `${scratch}/rl7-work`, pipe), { approved: true }, {})
    const prompt = r.asked(/checks the status/)[0]?.prompt ?? ''
    const start = prompt.indexOf('echo "main=$('), end = prompt.indexOf('cut -b1-200)"', start)
    const command = start < 0 || end < 0 ? '' : prompt.slice(start, end + 'cut -b1-200)"'.length)
    const ran = bash(command)
    outs.push(ran.stdout)
    if (!command || ran.stderr.length > 0 || bytes(ran.stdout) > CAP) wrong.push(`${what}: ${bytes(ran.stdout)} bytes, stderr ${ran.stderr.length}`)
  }
  if (!same(lines(outs[0]), ['main=MAIN OK']) || !same(lines(outs[1]), ['main=MAIN BEHIND 2'])) wrong.push(`lines ${JSON.stringify(lines(outs.join('')))}`)
  check('RL7 the status job\'s main= command: a normal «MAIN OK», and 50 stdout lines ending «MAIN BEHIND 2» with 4,097 bytes on stderr, relay main=MAIN OK and main=MAIN BEHIND 2 — no stderr byte, at most 3,800 bytes', wrong.length === 0, wrong.join(' | '))
}

// A Project.Boards that prints 4,097 bytes on stderr: the hunt job's record must relay none of it (fix r5, verify r4 item 6)
const FLOOD = `export KIT_BOARDS='python -c "import sys; sys.stderr.write(chr(101) * 4097)"'; `
// ---- RL8: the hunt job prints the seat's line from the log, never the display tail; the run takes it from hunt-seat=
{
  const wrong = []
  for (const [what, seat] of [['a short answered seat', 'SEAT hunt answered=1 asked=1 :: sol=answered(300s)'], ['a 5,000-byte answered seat', `SEAT hunt answered=1 asked=1 :: sol=answered(${'é'.repeat(2500)})`]]) {
    const dir = seed(`rl8-${what.split(' ')[1]}`, [['verify', 0, { verdict: 'matches', discrepancies: [] }]])
    put(dir, 'hunt-r0.md', `${[seat, ...Array.from({ length: 40 }, (_, i) => `hunt line ${i} ${'h'.repeat(236)}`)].join('\n')}\nscript-exit=0\n`)
    const printed = [], errors = []
    const r = await runOnDisk(path, dir, { approved: true }, {
      instead: (prompt, opts) => {
        if (!/\(Haiku runs (them|it)\)/.test(opts.label || '')) return undefined
        const second = prompt.match(/the second: (S=\$\(python[\s\S]*?) — Return three fields/)?.[1] ?? ''
        const waited = bash(`bash "${kit}/run_wait.sh" wait "${lane(dir)}/logs/hunt-r0.md"`), ran = bash(`${FLOOD}${second}`)
        printed.push(`${waited.stdout}${waited.stderr}`, `${ran.stdout}${ran.stderr}`); errors.push(waited.stderr, ran.stderr)
        return { asIs: huntRelayed(`${waited.stdout}${ran.stdout}`) }
      },
    })
    const next = after(r, /\(Haiku runs (them|it)\)/)
    if (next?.phase !== 'refute' || printed.some((p) => bytes(p) > CAP) || errors.some((e) => e !== '') || !wrote(dir, 'hunt') || !lines(printed[1] ?? '').some((l) => l.startsWith('hunt-seat=SEAT hunt answered=1 asked=1 :: sol=answered(')) || r.result.stoppedAt) wrong.push(`${what}: next ${next?.phase} sizes ${printed.map(bytes)} stderr ${errors.map(bytes)} stopped ${r.result.stoppedAt} ${r.result.why}`)
  }
  check('RL8 the hunt job\'s second command on a log whose answered SEAT line is followed by 40 lines of 250 bytes, and on one with a 5,000-byte SEAT line: it prints the seat as «hunt-seat=», its output with its stderr at most 3,800 bytes and nothing on stderr while Project.Boards prints 4,097 bytes on stderr; the run goes to the refute both times', wrong.length === 0, wrong.join(' | '))
}

// ---- RL8s (fix r3, verify r2): a silent seat of over 700 bytes whose refusal holds « ; » — the job's grep calls it silent and writes no
// state line, and the run reads the same class from hunt-seat=: the last resort hunts, never the refute
{
  const seat = `SEAT hunt answered=0 asked=1 :: sol=silent(refused: quota ; ${'q'.repeat(161)} ; ${'z'.repeat(500)})`
  const dir = seed('rl8-silent', [['verify', 0, { verdict: 'matches', discrepancies: [] }]])
  put(dir, 'hunt-r0.md', `${seat}\nscript-exit=0\n`)
  const printed = [], errors = []
  let wroteByJob = null   // whether a hunt line stands in the state the moment the job's command ended, before the run reads its answer (fix r4)
  const r = await runOnDisk(path, dir, { approved: true }, {
    instead: (prompt, opts) => {
      if (!/\(Haiku runs (them|it)\)/.test(opts.label || '')) return undefined
      const second = prompt.match(/the second: (S=\$\(python[\s\S]*?) — Return three fields/)?.[1] ?? ''
      const waited = bash(`bash "${kit}/run_wait.sh" wait "${lane(dir)}/logs/hunt-r0.md"`), ran = bash(`${FLOOD}${second}`)
      wroteByJob = wrote(dir, 'hunt')
      printed.push(`${waited.stdout}${waited.stderr}`, `${ran.stdout}${ran.stderr}`); errors.push(waited.stderr, ran.stderr)
      return { asIs: huntRelayed(`${waited.stdout}${ran.stdout}`) }
    },
  })
  const next = after(r, /\(Haiku runs (them|it)\)/), relayed = lines(printed[1] ?? '')
  check('RL8s a 700-byte silent seat whose refusal holds « ; »: hunt-seat= keeps «answered=0 asked=1 :: sol=silent(refused: », the job prints its silence sentence and no hunt line stands in the state when its command ends, each output with its stderr under the cap and nothing on stderr while Project.Boards prints 4,097 bytes there, and the next agent is the hunt\'s last resort, never the refute',
    bytes(seat) > 700 && /last resort/.test(next?.label || '') && relayed.some((l) => l.startsWith('hunt-seat=SEAT hunt answered=0 asked=1 :: sol=silent(refused: quota ; '))
      && relayed.some((l) => /^(no hunter answered|every hunter asked was silent): /.test(l)) && printed.every((p) => bytes(p) <= CAP) && errors.every((e) => e === '') && wroteByJob === false,
    `next ${next?.label} ${next?.phase} wrote by the job ${wroteByJob} lines ${JSON.stringify(relayed.map((l) => l.slice(0, 70)))}`)
}

// ---- RL9 (fix r1): the private-git and merge-in-gate jobs' second commands, taken from the briefs the run gives and run with bash: a
// Project.Boards that prints 4,097 bytes on stdout and on stderr, an export that prints 4,097 bytes on stderr and a verify_port.py log
// whose last 4 lines are 1,000 bytes each relay the state line and its exit, every line of the port log cut, under the cap, no stderr byte
{
  const wrong = []
  const script = (name, text) => { const file = `${scratch}/${name}`; writeFileSync(file, text); return file }
  const loud = script('boards-loud.sh', '#!/bin/bash\nhead -c 4097 /dev/zero | tr "\\0" b\nhead -c 4097 /dev/zero | tr "\\0" c >&2\n')
  const exported = script('export-standin.sh', '#!/bin/bash\nhead -c 4097 /dev/zero | tr "\\0" e >&2\necho "L7: 1 files"\necho "exit=0"\n')
  const ported = script('verify-port-standin.sh', '#!/bin/bash\necho "summary: added lines missing 0/3, removed lines still present 0/0"\nfor i in 1 2 3 4; do printf "ok %0996d\\n" 0; done\n')
  const secondOfJob = (prompt) => prompt.match(/When it says RUN DONE, the second: ([\s\S]*?) — Return the first's printed log exactly/)?.[1] ?? ''
  const loudly = (command) => spawnSync('bash', ['-c', command], { encoding: 'utf8', env: { ...process.env, KIT_BOARDS: `bash '${loud}'` } })
  for (const [stage, label, change, said] of [
    ['private-git', /makes the private Git/, (c) => c, 'state: private-git r0 done'],
    ['merge-in-gate', /runs merge-in-gate/, (c) => c.replace(`bash "${kit}/export_hunt_patches.sh"`, `bash "${exported}"`).replace(`python "${kit}/verify_port.py"`, `bash "${ported}"`), 'state: merge-in-gate r0 done'],
  ]) {
    const dir = `${scratch}/rl9-${stage}`
    put(dir, `${stage}-r0.md`, 'exit=0\n')
    const second = secondOfJob(await promptOf(path, dir, label)), command = change(second)
    const ran = loudly(command), printed = `${ran.stdout}${ran.stderr}`, got = lines(ran.stdout)
    if (!second || command === second && stage !== 'private-git' || bytes(printed) > CAP || ran.stderr.length > 0 || !got.includes(said) || got[got.length - 1] !== 'state-exit=0' || got.some((l) => bytes(l) > 401))
      wrong.push(`${stage}: ${bytes(ran.stdout)} bytes out, ${bytes(ran.stderr)} err, lines ${JSON.stringify(got.map((l) => l.slice(0, 40)))}`)
  }
  check('RL9 the private-git and merge-in-gate jobs\' second commands with a Project.Boards of 4,097 bytes on stdout and stderr, an export of 4,097 bytes on stderr and a port log of four 1,000-byte lines: the state line, each port line at most 401 bytes, «state-exit=0» last, no stderr byte, at most 3,800 bytes',
    wrong.length === 0, wrong.join(' | '))
}

// ---- RL9c: the
// counts form of the keys line and of the brief state. The harness's keysCountsLine is the line lane_state.py keys verify --counts
// prints; a status brief whose verify data is the counts form resumes as the list form does, a REPLAN in the list form is adopted as
// before, and a current-round verify entry that neither form reads refuses the relay before any later stage is asked
{
  const wrong = []
  const dir = `${scratch}/rl9c`
  const files = [
    ['a verdict of 3 discrepancies', { lane: 7, claimsChecked: 4, verdict: 'matches-with-minor-gaps', missingFromReport: ['m'], discrepancies: [{ claim: 'c', found: 'f', severity: 'minor' }, { severity: 'note' }, { severity: 'blocking' }] }],
    ['130 blocking discrepancies', { lane: 7, claimsChecked: 130, verdict: 'does-not-match', missingFromReport: [], discrepancies: Array.from({ length: 130 }, () => ({ severity: 'blocking' })) }],
    ['a severity «major»', { lane: 7, claimsChecked: 1, verdict: 'does-not-match', missingFromReport: [], discrepancies: [{ severity: 'major' }] }],
    ['discrepancies that are no list', { lane: 7, claimsChecked: 1, verdict: 'matches', missingFromReport: [], discrepancies: 'x' }],
    ['a missingFromReport of «abc»', { lane: 7, claimsChecked: 1, verdict: 'matches', discrepancies: [], missingFromReport: 'abc' }],
    ['a small run\'s standing', { lane: 7, claimsChecked: 1, verdict: 'matches', standing: false, discrepancies: [], missingFromReport: [] }],
    ['no JSON object', []],
    // fix r1: numbers that Python's json.dumps writes otherwise than JSON.stringify («1e-07», «1e-06»), the same digits else
    ['a claimsChecked of 1e-7', { lane: 7, claimsChecked: 1e-7, verdict: 'matches', missingFromReport: [], discrepancies: [] }],
    ['a claimsChecked of 0.000001', { lane: 7, claimsChecked: 0.000001, verdict: 'matches', missingFromReport: [], discrepancies: [] }],
    ['a lane of 1e21 and a claimsChecked of -2.5e-8', { lane: 1e21, claimsChecked: -2.5e-8, verdict: 'matches', missingFromReport: [], discrepancies: [] }],
    ['a lane of 12.75 and a claimsChecked of 0.0001', { lane: 12.75, claimsChecked: 0.0001, verdict: 'matches', missingFromReport: [], discrepancies: [] }],
    ['a standing of 600 numbers 1e-7 (over the cap)', { lane: 7, claimsChecked: 1, verdict: 'matches', standing: Array.from({ length: 600 }, () => 1e-7), missingFromReport: [], discrepancies: [] }],
    // fix r2: a sparse array is written by JSON.stringify with null in each hole, and the CLI reads that null
    ['a standing of the sparse [, true]', { lane: 7, claimsChecked: 1, verdict: 'matches', standing: [, true], missingFromReport: [], discrepancies: [] }],
    ['discrepancies of the sparse [, {blocking}]', { lane: 7, claimsChecked: 1, verdict: 'does-not-match', missingFromReport: [], discrepancies: [, { severity: 'blocking' }] }],
    ['a missingFromReport of the sparse [, «m»]', { lane: 7, claimsChecked: 1, verdict: 'matches', missingFromReport: [, 'm'], discrepancies: [] }],
    // fix r3: an object whose JSON is no object is a file the CLI reads as none
    ...NOT_OBJECT_JSON,
  ]
  for (const [what, file] of files) {
    put(dir, 'verify-r0.json', JSON.stringify(file))
    const cli = py(dir, 'keys', 'verify', '0', '--counts').stdout.replace(/\r?\n$/, ''), built = harness.keysCountsLine ? lineOr(harness.keysCountsLine, file) : undefined
    if (cli !== built) wrong.push(`${what}: the CLI ${cli.slice(0, 80)}, the harness ${String(built).slice(0, 80)}`)
  }
  const atHunt = (data) => ({ next: 'hunt', round: 0, fixRounds: 0, last: { ...AT_VERIFY0.last, verify: { round: 0, data } }, missing: [] })
  const COUNTS = { verdict: 'does-not-match', severities: { blocking: 2, minor: 1, note: 0 } }
  const LIST = { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }, { severity: 'minor' }, { severity: 'blocking' }] }
  const MINOR_ONLY = { verdict: 'matches-with-minor-gaps', severities: { blocking: 0, minor: 1, note: 0 } }
  const fixes = (r) => r.agents.filter((a) => a.phase === 'fix').length
  const afterStatus = (r) => r.agents.find((a) => a.phase !== 'check-status')
  const minorOne = (r) => same(r.result.minorsLeft?.[0], { round: 0, minor: 1, note: 0, log: 'logs/verify-r0.json' })
  const atStatus = (data) => ({ state: { ...atHunt(data), spec: 'exit=0', main: 'MAIN OK' } })
  const byReplan = (data) => ({ solVerifies: [`REPLAN ${JSON.stringify(atHunt(data))}`] })   // round 0's job only; later rounds answer as Sol does
  // fix r1: the adopted verdict itself, seen where no later verify replaces it — the last round (2 since a work item), its fix done, goes on to the report with
  // the counts form expanded to two blocking items and one minor
  const atLastHunt = (data) => ({ next: 'hunt', round: 2, fixRounds: 2, last: { ...AT_VERIFY0.last, fix: { round: 2, data: null }, verify: { round: 2, data } }, missing: [] })
  const EXPANDED = { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }, { severity: 'blocking' }, { severity: 'minor' }] }
  const adoptedTwo = (r) => same(r.result.verdict, EXPANDED) && r.result.verdict.discrepancies.filter((d) => d.severity === 'blocking').length === 2 && fixes(r) === 0
    && same(r.result.minorsLeft?.[0], { round: 2, minor: 1, note: 0, log: 'logs/verify-r2.json' })
  const runs = [
    ['the counts form in the status brief at round 2', { state: { ...atLastHunt(COUNTS), spec: 'exit=0', main: 'MAIN OK' } }, (r) => afterStatus(r)?.phase === 'hunt' && adoptedTwo(r)],
    ['the counts form in a REPLAN at round 2', { solVerifies: [`REPLAN ${JSON.stringify(atLastHunt(COUNTS))}`] }, (r) => after(r, SOL_JOB)?.phase === 'hunt' && adoptedTwo(r)],
    ['the counts form in the status brief', atStatus(COUNTS), (r) => afterStatus(r)?.phase === 'hunt' && fixes(r) >= 1 && minorOne(r)],
    ['a minor-only counts form in the status brief', atStatus(MINOR_ONLY), (r) => afterStatus(r)?.phase === 'hunt' && fixes(r) === 0 && minorOne(r) && r.asked(/runs merge-in-gate/).length === 1],
    ['the list form in a REPLAN', byReplan(LIST), (r) => after(r, SOL_JOB)?.phase === 'hunt' && fixes(r) >= 1 && minorOne(r)],
    ['the counts form in a REPLAN', byReplan(COUNTS), (r) => after(r, SOL_JOB)?.phase === 'hunt' && fixes(r) >= 1 && minorOne(r)],
  ]
  for (const bad of [{ verdict: 'does-not-match', severities: { blocking: -1, minor: 0, note: 0 } }, { verdict: 'does-not-match', discrepancies: [null] }, { verdict: 'does-not-match', discrepancies: [{ severity: 'major' }] }]) {
    const refused = (r) => r.result.refused === 'the lane\'s state was not read' && same(r.result.state, atHunt(bad)) && !r.agents.some((a) => ['hunt', 'refute', 'fix', 'merge-in-gate'].includes(a.phase))
    runs.push([`${JSON.stringify(bad)} in the status brief`, atStatus(bad), (r) => refused(r) && r.agents.length === 1])
    runs.push([`${JSON.stringify(bad)} in a REPLAN`, byReplan(bad), (r) => refused(r) && SOL_JOB.test(r.agents.at(-1)?.label ?? '')])
  }
  for (const [what, texts, holds] of runs) {
    const r = await run({ approved: true }, texts)
    if (!holds(r)) wrong.push(`${what}: ${JSON.stringify({ refused: r.result.refused, threw: r.result.threw, s: r.result.stoppedAt, w: r.result.why, fixes: fixes(r), minors: r.result.minorsLeft, agents: r.agents.map((a) => a.phase) })}`)
  }
  check('RL9c the harness\'s keysCountsLine equals lane_state.py keys verify 0 --counts for each file, sparse arrays and objects whose JSON is no object included; a status brief whose verify r0 is the counts form (2 blocking, 1 minor) resumes at hunt, goes to fix and counts minor 1 (a minor-only one merges with no fix); a REPLAN in the list form, and one in the counts form, are adopted the same way; current-round verify data of severities -1, [null] and «major» — each through the status brief and through a REPLAN — refuse the relay with «the lane\'s state was not read» and the rejected state, no later stage asked',
    wrong.length === 0, wrong.join(' | '))
}

done()
