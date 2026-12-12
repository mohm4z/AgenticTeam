// lane_run_harness.mjs — imported by the checks of tools/pipeline/lane-run.js (l199-lane-run, lane-run-seats, lane-run-failed,
// lane-run-handed, lane-run-verify …); runs nothing on its own. The template runs as a function with a stubbed agent and phase — no model is
// called. In run() no script is run either: the lane is 7, the work folder X:/work, the lanes folder X:/lanes, the gate GATE9, and
// each stubbed agent answers the way the real one ends — with the state line its prompt tells it to write. In runOnDisk() the lane's
// folder is a real scratch folder and the state is tools/pipeline/lane_state.py itself: the stub writes the stage's log, runs the
// state command of its prompt, and answers with what the command printed.
import { readFileSync, mkdirSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { dirname } from 'node:path'
import { EOL } from 'node:os'

const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor
const set = (src, name, value) => src.replace(new RegExp(`^const ${name} = '' `, 'm'), `const ${name} = '${value}' `)

// load(<path to lane-run.js>, <work folder>, <tools/pipeline folder>, <FREE_SEATS, seats.sh's switch: on by default, so every check
// written before Lane 278 runs the seats as they were>): the template's body as an async function of (args, agent, phase)
export function load(path, work = 'X:/work', pipe = '', freeSeats = 'on') {
  let src = readFileSync(path, 'utf8').replace(/^export const meta\s*=/m, 'const meta =').replace(/^const N = 0 /m, 'const N = 7 ')
  src = set(set(set(set(set(src, 'WORK', work), 'LANES', 'X:/lanes'), 'GATE_NAME', 'GATE9'), 'PIPE', pipe), 'FREE_SEATS', freeSeats)
  return new AsyncFunction('args', 'agent', 'phase', 'globalThis.__meta = () => meta;\n' + src)
}

// A lane with no line in its state, a verdict that matches, and the two verdicts something stands with. The state job's answer
// carries the spec checker's last line as the real one does: a start with no stage line is admitted by «exit=0» alone.
const SPEC_OK = 'exit=0'
export const FRESH = { next: 'private-git', round: 0, fixRounds: 0, last: {}, missing: [], spec: SPEC_OK, main: 'MAIN OK' }
// a work item: what the status job's three commands print for a case's state object — its five keys as «lane-state=<JSON>», then
// «spec=» and «main=» for the two keys the case gives (a case that leaves one out prints no such line)
export const statusPrinted = (s) => {
  const { spec, main, ...five } = s
  return [`lane-state=${JSON.stringify(five)}`, ...(spec === undefined ? [] : [`spec=${spec}`]), ...(main === undefined ? [] : [`main=${main}`])].join('\n')
}
export const MATCHES = { lane: 7, claimsChecked: 1, discrepancies: [], missingFromReport: [], verdict: 'matches' }
export const BLOCKING = { lane: 7, claimsChecked: 1, discrepancies: [{ claim: 'c', found: 'f', severity: 'blocking' }], missingFromReport: [], verdict: 'matches' }
export const STANDING_FINDING = { items: [{ source: 'glm', title: 'a finding that holds', verdict: { refuted: false, severity: 'high', inScope: true, reason: 'r' } }] }
// A40: two states lane_state.py read --brief prints, as lane-run-verify.check.mjs hands them to the run — a coded lane at verify r0,
// and one at verify r1 after a blocking round 0 and its fix: a fix is counted only from its own line, and «last» keeps each stage's
// latest line (lane-run-handed.check.mjs's D8 writes the lines of each and compares what lane_state.py prints)
const CODED_LAST = { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null } }
export const AT_VERIFY0 = { next: 'verify', round: 0, fixRounds: 0, last: CODED_LAST, missing: [] }
export const AT_VERIFY1 = {
  next: 'verify', round: 1, fixRounds: 1,
  last: { ...CODED_LAST, verify: { round: 0, data: { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }] } }, hunt: { round: 0, data: null }, refute: { round: 0, data: { standing: true, items: [] } }, fix: { round: 1, data: null } },
  missing: []
}
const CUT ='head abc  baseline def  changed paths 0\nexit=0\nscript-exit=0\nRUN DONE'
const PORT = 'base aaa  ours bbb  theirs ccc\npaths 3, conflicts 0\nconflict-marker files: 0\nexit=0\nscript-exit=0\nRUN DONE'
const HUNT = 'SEAT hunt answered=2 asked=2 :: glm=answered(120s) ; qwen=answered(200s)\nscript-exit=0\nRUN DONE'
const VERIFY_PORT = 'summary: added lines missing 0/3, removed lines still present 0/0'
const verdictStands = (v) => v.discrepancies.some((d) => d.severity === 'blocking')
// a work item: the Sol verify job's printed log — the VERDICT line, the SEAT line, run_wait.sh's ended line — and its default answer
export const SOL_ANSWERED = 'SEAT verify answered=1 asked=1 :: sol=answered(300s)'
export const solPrinted = (seat, verdictLine = 'VERDICT matches discrepancies=0 blocking=0', exit = 0) =>
  ['round: Codex Sol 6.2 verifies the report', verdictLine, seat, exit === null ? null : `script-exit=${exit}`, 'RUN DONE'].filter((l) => l).join('\n')
// a work item: the line the job's second command prints from the log on disk after the script ended
export const proofLine = (stateExit, ended, verdictLine, seat) =>
  `state-exit=${stateExit} ended=${ended === null ? 'none' : `script-exit=${ended}`} verdict=${verdictLine || 'none'} seat=${seat || 'none'}`
// the printed log and the proof line the command prints for that log: the last VERDICT line (valid or none), the last verify SEAT line;
// valid is the second command's own grep, counters of one to four digits (lane 2570 fix r4: RL1e holds the two equal)
const VALID_VERDICT = /^VERDICT (matches|matches-with-minor-gaps|does-not-match) discrepancies=[0-9]{1,4} blocking=[0-9]{1,4}$/
// Lane 958: the line `lane_state.py keys verify <round>` prints for a verdict file's content, by the same rule (lane-run-relay's RL1d holds
// the two equal): verify-keys=none for no JSON object; {} for a missingFromReport that is not a list of texts; else the compact JSON of
// lane, claimsChecked, verdict, standing (each when the file holds it), the discrepancies' severities and the missing count — or
// «over <n> bytes» when the line with print's line end would pass KEYS_BYTES
const KEYS_BYTES = 2800
const SEVERITIES = ['blocking', 'minor', 'note']
const isObject = (v) => !!v && typeof v === 'object' && !Array.isArray(v)
const isTexts = (missing) => Array.isArray(missing) && missing.every((m) => typeof m === 'string')
// Lane 2570 fix r1: a number as Python's json.dumps writes what json.loads read from JSON.stringify's text — an integer's digits as
// they are; a float in exponent form under 1e-4 and from 1e16 up, its exponent of two digits at least («1e-07», «1e-06», «1e+21»);
// any other float the same text — so a fixture's line, and its size against the cap, are the CLI's for every number
const pythonNumber = (n) => {
  const text = JSON.stringify(n)
  if (!/[.e]/.test(text)) return text
  const [digits, exponent] = n.toExponential().split('e'), e = Number(exponent)
  return e >= -4 && e < 16 ? text : `${digits}e${e < 0 ? '-' : '+'}${String(Math.abs(e)).padStart(2, '0')}`
}
// json.dumps(value, ensure_ascii=False, separators=(",", ":")) of a value json.loads gives (asWritten's)
const pythonJson = (v) => typeof v === 'number' ? pythonNumber(v)
  : Array.isArray(v) ? `[${v.map(pythonJson).join(',')}]`
  : isObject(v) ? `{${Object.entries(v).map(([k, x]) => `${JSON.stringify(k)}:${pythonJson(x)}`).join(',')}}`
  : JSON.stringify(v)
// Lane 2570 fix r2: the file's content as the CLI reads it — written by JSON.stringify (a hole of a sparse array as null, an undefined
// member left out) and read back — so every check below sees what json.loads gives, never a hole that every() and map() skip.
// Fix r3: the type the CLI tests is the written JSON's, not the given value's — a Date is written as a string, a toJSON may give null or
// a list, and a value JSON.stringify leaves unwritten (undefined) is no JSON object either; each is the CLI's none
const asWritten = (file) => { const text = JSON.stringify(file); return text === undefined ? undefined : JSON.parse(text) }
// the line, or «over <n> bytes» when it would pass KEYS_BYTES with print's line end; lane, claimsChecked, verdict and standing first
const capped = (file, rest) => {
  const keys = {}
  for (const key of ['lane', 'claimsChecked', 'verdict', 'standing']) if (key in file) keys[key] = file[key]
  const text = `verify-keys=${pythonJson({ ...keys, ...rest, missingFromReport: file.missingFromReport.length })}`, size = Buffer.byteLength(text) + EOL.length
  return size <= KEYS_BYTES ? text : `verify-keys=over ${size} bytes`
}
export const keysLine = (given) => {
  const file = asWritten(given)
  if (!isObject(file)) return 'verify-keys=none'
  if (!isTexts(file.missingFromReport)) return 'verify-keys={}'
  return capped(file, Array.isArray(file.discrepancies) ? { discrepancies: file.discrepancies.filter((d) => isObject(d) && 'severity' in d).map((d) => ({ severity: d.severity })) } : {})
}
// a work item and 2569 (lane 2570): the line `lane_state.py keys verify <round> --counts` prints for a verdict file's content, by the same
// rule (lane-run-relay's RL9c holds the two equal): the severities counted in «severities» in place of the list; {} besides for
// discrepancies that are no list or an item that is no object or whose severity is none of the three
export const keysCountsLine = (given) => {
  const file = asWritten(given)
  if (!isObject(file)) return 'verify-keys=none'
  const list = file.discrepancies
  if (!isTexts(file.missingFromReport) || !Array.isArray(list) || !list.every((d) => isObject(d) && SEVERITIES.includes(d.severity))) return 'verify-keys={}'
  return capped(file, { severities: Object.fromEntries(SEVERITIES.map((s) => [s, list.filter((d) => d.severity === s).length])) })
}
// the discrepancies a counts form stands for, as lane-run.js's listOf lays them out: blocking first, then minor, then note
const countsListed = (severities) => SEVERITIES.flatMap((s) => Array.from({ length: Number(severities[s]) || 0 }, () => ({ severity: s })))
// a verdict as a stub verifier answers it, written as Sol's verdict file holds it: lane 7, one claim checked, nothing missing unless it
// says so, and in a small run the «standing» it was given or the one its verdict implies
const solFile = (v, small = false) => ({ lane: 7, claimsChecked: 1, missingFromReport: [], ...v, ...(small ? { standing: v.standing ?? verdictStands(v) } : {}) })
// the keys line a printed VERDICT line implies: as many discrepancies as it counts, `blocking` of them blocking
const keysOfVerdictLine = (verdictLine) => {
  const m = String(verdictLine || '').match(/^VERDICT (\S+) discrepancies=(\d+) blocking=(\d+)$/)
  return m ? keysCountsLine(solFile({ verdict: m[1], discrepancies: Array.from({ length: Number(m[2]) }, (_, i) => ({ severity: i < Number(m[3]) ? 'blocking' : 'minor' })) })) : 'verify-keys=none'
}
// solLog(seat, verdictLine, exit, keys): the Sol job's printed answer — run_wait.sh's log, then the second command's output: the keys line
// (by default the counts line the VERDICT line implies; a text of the case's own replaces it, null prints none) and the proof line
export const solLog = (seat, verdictLine, exit = 0, keys = undefined) => {
  const printed = solPrinted(seat, verdictLine, exit).split('\n')
  const verdict = printed.filter((l) => l.startsWith('VERDICT ')).pop()
  const lastSeat = printed.filter((l) => l.startsWith('SEAT verify ')).pop() ?? null
  const answered = /^SEAT verify answered=1 asked=1 :: sol=answered\(/.test(lastSeat || '') && exit === 0
  const given = keys === undefined ? keysOfVerdictLine(verdict && VALID_VERDICT.test(verdict) ? verdict : null) : keys
  return `${printed.join('\n')}\n${given === null ? '' : `${given}\n`}${proofLine(answered ? 0 : 1, exit, verdict && VALID_VERDICT.test(verdict) ? verdict : null, lastSeat)}`
}
// the verdict file's content as the stub writes it for the state line: the printed keys line's object (the missing count as that many items,
// and counted severities as that many discrepancies, as a verdict file holds them)
const keysObject = (text) => {
  const line = String(text ?? '').split('\n').filter((l) => l.startsWith('verify-keys=')).pop()
  try {
    const { severities, ...k } = JSON.parse(line.slice('verify-keys='.length))
    const listed = isObject(severities) ? { discrepancies: countsListed(severities) } : {}
    return { ...k, ...listed, missingFromReport: Array.from({ length: Number(k.missingFromReport) || 0 }, () => 'm') }
  } catch { return null }
}
// a work item: the fields a compliant Sol job fills beside «state» — the last lines of its printed text that start with «state-exit=» and
// «verify-keys=» (an absent line leaves its key out)
const lastLineOf = (text, prefix) => String(text ?? '').split('\n').map((l) => l.replace(/\r$/, '')).filter((l) => l.startsWith(prefix)).pop()
export const solRelayed = (state) => {
  const proof = lastLineOf(state, 'state-exit='), keys = lastLineOf(state, 'verify-keys=')
  return { state, ...(proof === undefined ? {} : { proof }), ...(keys === undefined ? {} : { keys }) }
}
// a work item: the fields a compliant hunt job fills beside «state» — the last lines of its printed text that start with «hunt-seat=» and
// «state-exit=» (an absent line leaves its key out)
export const huntRelayed = (state) => {
  const seat = lastLineOf(state, 'hunt-seat='), proof = lastLineOf(state, 'state-exit=')
  return { state, ...(seat === undefined ? {} : { seat }), ...(proof === undefined ? {} : { proof }) }
}
// lane-run.js's seat test (WHOLE_SEAT), repeated exactly: a «seat» field the run would take
const WHOLE_SEAT = /^hunt-seat=(?:none|SEAT hunt [^\r\n]+)$/
// lane-run.js's PROOF and its candidate rule (relayedLine), repeated exactly: the stand-in reads the proof the run reads — the «proof»
// field when it is one line with the prefix (one trailing LF or CRLF removed) and whole, else the last «state» line with the prefix
const PROOF = /^state-exit=(\d+) ended=(?:script-exit=(\d{1,3})|none) verdict=(VERDICT (?:matches|matches-with-minor-gaps|does-not-match) discrepancies=\d{1,4} blocking=\d{1,4}|none) seat=(.+)$/
const fieldLine = (answer, field, prefix) => {
  const own = typeof answer?.[field] === 'string' ? answer[field].replace(/\r?\n$/, '') : undefined
  return own !== undefined && own.startsWith(prefix) && !/[\r\n]/.test(own) ? own : undefined
}
export const PREFLIGHT = "agent type 'project-lane-none' not found. Available agents: general-purpose, Explore, project-lane-job, project-lane-worker"
// What Sol answers when the case names no answer of its own: the round's verdict of texts.verdicts (else texts.verdict, else a match),
// as the job prints it — so a case written for «the verifier blocks round 0» holds whoever the verifier is
const solFrom = (v, small) => solRelayed(solLog(SOL_ANSWERED, `VERDICT ${v.verdict} discrepancies=${v.discrepancies.length} blocking=${v.discrepancies.filter((d) => d.severity === 'blocking').length}`, 0, keysCountsLine(solFile(v, small))))

// The state line a prompt tells its agent to write: { stage, round, data } — data the JSON given on the command, or undefined.
function stateCommand(prompt) {
  const m = prompt.match(/lane_state\.py" "[^"]*" done ([a-z-]+) (\d)(?: '((?:[^']|'\\'')*)')?/)
  return m ? { stage: m[1], round: Number(m[2]), data: m[3] === undefined ? undefined : JSON.parse(m[3].replaceAll(`'\\''`, `'`)) } : null
}

// What each agent returns before its state line: a text, or the answer of a schema. `texts` may give state (the state job's
// answer), cut, port (or ports, one per merge-in-gate call, then port), hunt (the printed logs), verdict (every verify) or verdicts (one per verify, in order, then a match),
// triage or triages the same way, and standing — { verify: …, refute: … } — in place of the value the prompt asks for.
// a work item (R12): a stubbed triage with no item of source «verify» gets one per blocking discrepancy of the round's verdict, in their
// order, standing — { source: 'verify', index: <1-based position>, title: <claim> }; a triage that holds items of source «verify» is used
// as written, after a clean verdict too (a case whose later round verifies clean gives that round its own triage); rawRefuteRounds (a list
// of rounds) turns the filling off.
// a work item: solVerify or solVerifies (one per round) — the Sol verify job's answer, or a function of its prompt (null, given as
// solVerify, is no answer). By default Sol answered, in every run but a `verify: 'sonnet'` one, with the verdict and verdicts that
// the Sonnet verifier gives in those runs.
function answers(texts) {
  let verifies = 0, refutes = 0, solJobs = 0, haikus = 0, ports = 0
  // a work item: the verdict the run took last, for the refute stub — the verdict a verify branch below gave (its claims and positions), else
  // what saw() read from an agent's answer: the last «verify-keys=» line (the counts form, blocking first, as listOf lays it out), a verdict object, or the
  // verify data of the last «REPLAN {…}» or «lane-state={…}» line (a state the run adopts). A beside verifier's answer is never read.
  let lastVerdict = null, decided = false
  const listed = (data) => (Array.isArray(data.discrepancies) ? data : isObject(data.severities) ? { discrepancies: countsListed(data.severities) } : null)
  const saw = (value, opts = {}) => {
    if (decided) { decided = false; return }
    if (/beside/.test(opts.label || '')) return
    const text = typeof value === 'string' ? value : isObject(value) ? [value.state, value.keys].filter((t) => typeof t === 'string').join('\n') : ''
    const keys = keysObject(text)
    if (keys) { lastVerdict = keys; return }
    if (isObject(value) && typeof value.verdict === 'string' && Array.isArray(value.discrepancies)) { lastVerdict = value; return }
    const line = text.split('\n').map((l) => l.replace(/\r$/, '')).filter((l) => /^(REPLAN |lane-state=)\{/.test(l)).pop()
    if (!line) return
    try {
      const data = JSON.parse(line.replace(/^(REPLAN |lane-state=)/, ''))?.last?.verify?.data
      if (isObject(data)) lastVerdict = listed(data) ?? lastVerdict
    } catch { /* no state: nothing read */ }
  }
  const answer = (prompt, opts) => {
    const label = opts.label || ''
    // a work item: the lean run's preflight asks for an agent type that never exists; the session's answer is an error listing its agent types (texts.preflight: that message, or 'returns' for a call that does not throw)
    if (opts.agentType === 'project-lane-none') {
      const given = 'preflight' in texts ? texts.preflight : PREFLIGHT
      if (given === 'returns') return 'an agent answered'
      throw new Error(given)
    }
    // a work item (lane 955): the job that records the stop or the report answers with what its one command printed — lane_state.py's
    // «state:» line and the command's «exit=» line (texts.eventAnswer: another answer, a failed command's)
    if (/records the (stop|report)\b/.test(label)) return texts.eventAnswer ?? `state: ${/the stop/.test(label) ? 'stopped' : 'reported'}\nexit=0`
    if (/checks the status/.test(label)) {
      const given = 'state' in texts ? texts.state : FRESH
      return given && typeof given === 'object' && !('asIs' in given) ? statusPrinted(given) : given
    }
    if (/makes the private Git/.test(label)) return texts.cut ?? CUT
    if (/runs merge-in-gate/.test(label)) return texts.ports?.[ports++] ?? texts.port ?? PORT
    if (/Sol verifies the report/.test(label)) {
      const round = solJobs++
      const own = texts.solVerifies?.[round] ?? ('solVerify' in texts ? texts.solVerify : undefined)
      const v = texts.verdicts?.[round] ?? texts.verdict ?? MATCHES
      const given = own !== undefined ? own : solFrom(v, /" \d+ small —/.test(prompt))
      if (own === undefined) { lastVerdict = v; decided = true }
      return typeof given === 'function' ? given(prompt) : given
    }
    // a work item: the Haiku verifier beside the deciding Sonnet one (texts.haiku or texts.haikus, as beside and besides are for Sol's)
    if (/Haiku verifies beside Sonnet/.test(label)) {
      const given = texts.haikus?.[haikus++] ?? ('haiku' in texts ? texts.haiku : (p) => ({ ...MATCHES, state: (p.match(/echo "(wrote [^"]+)"/) || [])[1] }))
      if (given === 'throw') throw new Error('the Haiku beside agent failed')
      return typeof given === 'function' ? given(prompt) : given
    }
    if (/\(Haiku runs (them|it)\)/.test(label)) return texts.hunt ?? HUNT
    if (/verif/.test(label)) {
      const verdict = { ...(texts.verdicts?.[verifies++] ?? texts.verdict ?? MATCHES) }
      if (/Set «standing»/.test(prompt)) verdict.standing = texts.standing?.verify ?? verdictStands(verdict)
      lastVerdict = verdict; decided = true
      return verdict
    }
    if (/(free-hunt|Sol hunt) finding/.test(label)) {
      const triage = { ...(texts.triages?.[refutes++] ?? texts.triage ?? { items: [] }) }
      const round = stateCommand(prompt)?.round
      const items = Array.isArray(triage.items) ? triage.items : []
      const raw = (texts.rawRefuteRounds || []).includes(round)
      // R12: a triage that holds items of source «verify» is used as written (fix r1: in a clean round too)
      if (!raw && !items.some((f) => isObject(f) && f.source === 'verify')) {
        const v = lastVerdict
        const filled = (v?.discrepancies || []).flatMap((d, i) => (d.severity === 'blocking' ? [{ source: 'verify', index: i + 1, title: d.claim ?? `blocking ${i + 1}`, verdict: { refuted: false, severity: 'high', inScope: true, reason: 'r' } }] : []))
        triage.items = [...filled, ...items]
      }
      // fix r2: «items» that is no list (a raw triage's own) stands for nothing here; the run judges it as it was given
      const judged = Array.isArray(triage.items) ? triage.items : []
      triage.standing = texts.standing?.refute ?? (/Set «standing» to true: /.test(prompt) || judged.some((f) => isObject(f) && isObject(f.verdict) && !f.verdict.refuted && (f.source === 'verify' || f.verdict.inScope)))
      return triage
    }
    if (/last resort/.test(label)) return `SONNET-ANSWER-${opts.phase}`
    return /codes/.test(label) ? 'CODER-REPORT' : /fixes/.test(label) ? 'FIX-REPORT' : 'EXCERPT-LINES'
  }
  answer.saw = saw
  return answer
}

async function drive(body, args, answer, written) {
  const agents = [], phases = [], eventJobs = []
  const agent = async (prompt, opts = {}) => {
    // a work item (lane 955): the two jobs that record a stop and the report in the lane's state come after the run has ended; they are kept
    // apart, so the cases that read the order of the run's own agents read what they always read, and the new cases read these
    if (/records the (stop|report)\b/.test(opts.label || '')) {
      eventJobs.push({ label: opts.label, phase: opts.phase, model: opts.model, agentType: opts.agentType, prompt, disallowedTools: opts.disallowedTools })
      return answer(prompt, opts)
    }
    const entry = { label: opts.label, phase: opts.phase, model: opts.model, effort: opts.effort, agentType: opts.agentType, prompt, disallowedTools: opts.disallowedTools, schema: opts.schema }
    agents.push(entry)
    const got = answer(prompt, opts), command = stateCommand(prompt)
    answer.saw?.(got && typeof got === 'object' && 'asIs' in got ? got.asIs : got, opts)
    if (got && typeof got === 'object' && 'asIs' in got) return got.asIs   // an answer given as it is (texts.instead): no state line
    if (!command || /checks the status/.test(opts.label || '')) return got
    // the Sol verify job writes its line only when its second command's record ran: the proof the run reads (the «proof» field when it is
    // whole, else the last «state-exit=» line of «state» — a work item), the line R1 prints, says 0 — as it does only for a log whose last
    // verify SEAT line says Codex answered and whose last line is script-exit=0;
    // an answer it writes no line for reaches the run as it was given (an empty or missing state is a case of its own)
    if (/Sol verifies the report/.test(opts.label || '')) {
      // what the run is given is kept as the agent's «returned» (W5c). A string answer is read as { state: <the string> } (the the change request
      // audit's finding on lane 2543): the same proof selection and record check, and a string back
      const relay = (answer) => (entry.returned = answer)
      const asText = typeof got === 'string', given = asText ? { state: got } : got
      if (!given || typeof given !== 'object') return relay(got)
      const lines = String(given.state ?? '').split('\n'), at = lines.findLastIndex((l) => l.startsWith('state-exit='))
      const fromState = at < 0 ? undefined : lines[at].replace(/\r$/, ''), field = fieldLine(given, 'proof', 'state-exit=')
      const byField = PROOF.test(field ?? ''), proof = byField ? field : PROOF.test(fromState ?? '') ? fromState : null
      if (proof === null || Number(proof.match(PROOF)[1]) !== 0) return relay(got)
      // the record's own output is not relayed (lane 958): the proof's state-exit alone says it wrote the line
      if (written(command, keysObject(fieldLine(given, 'keys', 'verify-keys=')) ?? keysObject(given.state) ?? given, opts)) return relay(got)
      // a record that wrote no line (texts.unrecorded, texts.cutOff) exits non-zero, and the second command's proof prints that exit:
      // the stand-in says so as bash would, since the run takes the proof's state-exit as the record's own (GATE250's G1) — in the copy
      // the run reads, and in the «state» line too when the field relayed that same line; every line end kept
      const failed = (line) => line.replace(/^state-exit=\d+/, 'state-exit=1')
      const rewritten = byField ? { ...given, proof: failed(given.proof) } : { ...given }
      if (!byField || fromState === field) { lines[at] = failed(lines[at]); rewritten.state = lines.join('\n') }
      return relay(asText ? rewritten.state : rewritten)
    }
    // the hunt's job writes no line when the seat line matches its command's grep (every hunter asked was silent: the last resort's
    // agent writes it; with the free models postponed, no hunter answered at all): the stub reads the pattern from the prompt itself
    const hunting = /\(Haiku runs (them|it)\)/.test(opts.label || '')
    const grep = hunting && prompt.match(/grep -qE '\^(SEAT hunt [^']*)'/)
    // grep's lines end at LF alone: each line is tested on its own, never with the m flag, which also starts a line after a bare CR,
    // U+2028 or U+2029
    const silentIn = (text) => !!grep && String(text).split('\n').some((l) => new RegExp(`^${grep[1]}`).test(l))
    if (hunting && typeof got !== 'string') {
      // a work item: an object answer reaches the run exactly as given; the record's write is a side effect only, skipped when the given
      // «state», or a «seat» field the run would take (its prefix removed), matches the command's grep
      const seat = fieldLine(got, 'seat', 'hunt-seat=')
      if (!silentIn(String(got?.state ?? '')) && !(WHOLE_SEAT.test(seat ?? '') && silentIn(seat.slice('hunt-seat='.length)))) written(command, got, opts)
      return got
    }
    const silent = silentIn(got)
    const line = silent ? '' : written(command, got, opts)
    // lane 958 (A7): the hunt job prints the seat's line cut by lane_state.py and its state-exit, never the record's own output; a compliant
    // job relays those two lines in «seat» and «proof» too
    if (hunting) return huntRelayed(`${got}\nhunt-seat=${String(got).split('\n').filter((l) => l.startsWith('SEAT hunt ')).pop() ?? 'none'}\nstate-exit=${silent || line ? 0 : 1}`)
    return typeof got === 'string' ? `${got}\n${line}` : { ...got, state: line }
  }
  // a template that throws (an older one calls what this harness no longer gives) is a result the cases can read, not a crash
  const result = await body(args, agent, (p) => phases.push(p)).catch((error) => ({ threw: String(error) }))
  const sonnet = (phase) => agents.filter((a) => a.phase === phase && a.model === 'sonnet')
  return { agents, eventJobs, phases, result: result || {}, meta: globalThis.__meta(), sonnet, lastResort: (phase) => sonnet(phase).filter((a) => /last resort/.test(a.label || '')), asked: (label) => agents.filter((a) => label.test(a.label || '')) }
}

// run(body, args, texts): one run with no script and no file. texts.unrecorded names the stages whose agent comes back without
// its state line (a failed stage; «verify@1» is that stage in round 1 only); texts.onWrite(command), when given, is told of each state line
// the stub writes. Gives the agents asked (label, phase, model, prompt), the phases announced, the result, the
// template's meta, and three filters.
export const run = (body, args, texts = {}) => drive(body, args, answers(texts), (command) => {
  texts.onWrite?.(command)
  return (texts.unrecorded || []).some((u) => u === command.stage || u === `${command.stage}@${command.round}`) ? '' : `state: ${command.stage} r${command.round} done`
})

// runOnDisk(<path to lane-run.js>, <scratch work folder>, args, texts): one run whose state is lane_state.py on <work>/L7. An agent
// of a stage in texts.cutOff ends as a stage the PC cut off: no log, no state line. texts.instead(prompt, opts, tool), when it gives
// { asIs: <answer> }, answers that agent with it and writes nothing; tool runs lane_state.py.
export function runOnDisk(path, work, args, texts = {}) {
  const pipe = dirname(path).replaceAll('\\', '/'), lane = `${work}/L7`
  const tool = (...rest) => spawnSync('python', ['-I', `${pipe}/lane_state.py`, lane, ...rest], { encoding: 'utf8' })
  const put = (name, text) => { mkdirSync(`${lane}/logs`, { recursive: true }); writeFileSync(`${lane}/logs/${name}`, text) }
  const written = ({ stage, round, data }, got) => {
    if ((texts.cutOff || []).includes(stage)) return ''
    if (typeof got === 'string') put(`${stage}-r${round}.md`, got)
    else { put(`${stage}-r${round}.md`, 'what was found\n'); put(`${stage}-r${round}.json`, JSON.stringify(got)) }
    if (stage === 'merge-in-gate') put(`verify-port-r${round}.log`, `${texts.verifyPort ?? VERIFY_PORT}\n`)
    const done = tool('done', stage, String(round), ...(data === undefined ? [] : [JSON.stringify(data)]))
    return `${done.stdout}${done.stderr}`.trim()
  }
  const answer = answers(texts)
  // the status job answers with the lines its commands print: lane_state.py's own, with its prefix, the spec checker's last line
  // and main_sync.sh check's; read --brief with --counts when the job's prompt asks for it
  const status = (prompt) => {
    const read = tool('read', '--brief', ...(/ read --brief --counts\)/.test(prompt) ? ['--counts'] : []))   // the job's command prints «lane-state=none» when read --brief fails (a state over 3,600 bytes)
    return `lane-state=${read.status === 0 ? read.stdout.trim() : 'none'}\nspec=${texts.spec ?? SPEC_OK}\nmain=${texts.main ?? 'MAIN OK'}`
  }
  const read = (prompt, opts) => texts.instead?.(prompt, opts, tool) ?? (/checks the status/.test(opts.label || '') ? status(prompt) : answer(prompt, opts))
  read.saw = answer.saw
  return drive(load(path, work, pipe), args, read, written)
}

// checker(): check(name, ok, detail) prints one PASS or FAIL line; done() prints the summary and exits 1 when any failed
export function checker() {
  let failed = 0
  return {
    check: (name, ok, detail) => { console.log(`${ok ? 'PASS' : 'FAIL'} ${name}${ok ? '' : ' — ' + detail}`); if (!ok) failed++ },
    done: () => { console.log(failed ? `${failed} check(s) failed` : 'all checks passed'); process.exit(failed ? 1 : 0) },
  }
}
