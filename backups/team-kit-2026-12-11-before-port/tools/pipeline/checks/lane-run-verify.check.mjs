// The kit's check of the verify stage of tools/pipeline/lane-run.js with args.verify:
// node lane-run-verify.check.mjs <path to lane-run.js> [<path to the lane-run.js before a work item>]
// The stub harness (lane_run_harness.mjs): no model is called, no script is run, except in W4's and W6's on-disk cases, whose state is
// tools/pipeline/lane_state.py on a scratch lane folder under $PIPELINE_WORK/checks-work/lane-run-verify/.
// W1 — an unknown verify value is refused before any agent; absent and 'sol' ask the Sol job first (W1b); 'sonnet' asks the Sonnet
// verifier alone, naming PROMPT_VERIFY.md in place of the checklist paragraph, which lives in that file (W1s, W1c); with the second path,
// every agent's prompt equals the earlier template's with that one paragraph swapped (DONE WHEN 4); the refute is the Sonnet agent's in
// every mode (W1r). W2 — 'sol': the Haiku job runs verify-sol.sh and the state command; a job whose verdict differs from the script's
// VERDICT line stops the run. W3 — Sol silent or not asked, and an answer the run cannot take: the Sonnet last resort once, with its
// reason; Sol refused for its account's balance or quota (W3r): the same, and no later round of the run asks Sol (W3t, W3h, W3p, W3v), a
// new run does (W3u), an ordinary silence does not stop Sol (W3n), a round entered again is logged once (W3w); a worktree change or a job that cannot show the script ended: a stop,
// no Sonnet — the change read from the seat's own state, never from words inside a refusal's detail (W3c). W4 — no Sonnet verifier beside Sol; result.verify.beside is empty. W6 — args.verify 'haiku-trial': a Haiku
// verifier after the deciding Sonnet one each round, its own files, never deciding.
// W5 — tools/pipeline/verify-verdict.schema.json equals lane-run.js's VERDICT.
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { dirname } from 'node:path'
import { isDeepStrictEqual } from 'node:util'
import { load, run as runBody, runOnDisk, checker, solLog, solRelayed, solPrinted, proofLine, keysLine, SOL_ANSWERED, MATCHES, BLOCKING, AT_VERIFY0, AT_VERIFY1 } from './lane_run_harness.mjs'

const path = process.argv[2], reference = process.argv[3]
const PIPE = 'X:/repo/tools/pipeline', VERIFY_PROMPT = 'X:/repo/.claude/skills/pipeline-manual/PROMPT_VERIFY.md'
const body = load(path, 'X:/work', PIPE)
const run = (args, texts) => runBody(body, args, texts)
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
const text = (file) => readFileSync(file, 'utf8').replaceAll('\r\n', '\n')
const brief = (r) => JSON.stringify({ stoppedAt: r.result.stoppedAt, why: r.result.why, refused: r.result.refused, threw: r.result.threw, verify: r.result.verify, agents: r.agents.map((a) => `${a.phase}:${a.model}:${a.label}`) })
const verifiers = (r) => r.agents.filter((a) => a.phase === 'verify')
const job = (r) => r.asked(/Sol verifies the report/)
const beside = (r) => r.asked(/verifies beside Sol/)
const silentSonnet = (r) => r.asked(/Sonnet verifies \(Sol silent\)/)
const refusedSonnet = (r) => r.asked(/Sonnet verifies \(Sol refused\)/)
const merges = (r) => r.asked(/runs merge-in-gate/).length
const fixes = (r) => r.agents.filter((a) => a.phase === 'fix').length
const OLD_PARAGRAPH = /Check every checkable claim against the spec and its amendments: .*? are blocking discrepancies\./
// a work item (R2): the paragraph PROMPT_VERIFY.md holds since — the earlier template's own paragraph is no longer in it
const CHECKLIST = /Check every checkable claim against the spec and its amendments: .*? as is a before count of another filter\./
const READ_IT = `Read ${VERIFY_PROMPT} and check exactly what it says.`
// The Sol job's first command, whole: verify-sol.sh started through run_wait.sh for the round's log, with the lane, worktree and round
const solRun = (round, small = false) => `rm -f "X:/work/L7/logs/verify-sol-r${round}.log.running"; PIPELINE_WORK="X:/work" KIT_LANES="X:/lanes" bash "${PIPE}/run_wait.sh" start "X:/work/L7/logs/verify-sol-r${round}.log" "${PIPE}/verify-sol.sh" L7 "X:/lanes/L7" ${round}${small ? ' small' : ''} — `
// The VERDICT schema as tools/pipeline/verify-verdict.schema.json holds it (W5 proves it is lane-run.js's), and a small run's, with «standing»
const schemaFile = `${dirname(path)}/verify-verdict.schema.json`
const inFile = existsSync(schemaFile) ? JSON.parse(text(schemaFile)) : null
const withStanding = (s) => s && { ...s, properties: { ...s.properties, standing: { type: 'boolean' } }, required: [...s.required, 'standing'] }
// Lane 958, a work item: the Sol job's answer is its printed lines in «state», and the proof and keys lines its second command printed in «proof»
// and «keys», each one line with its prefix
const RELAYED = { type: 'object', properties: { state: { type: 'string' }, proof: { type: 'string', pattern: '^state-exit=[^\\r\\n]*$' }, keys: { type: 'string', pattern: '^verify-keys=[^\\r\\n]*$' } }, required: ['state', 'proof', 'keys'], additionalProperties: false }

// ---- W1: absent, 'sonnet', anything else
const w1a = await run({ approved: true, verify: 'codex' })
const w1b = await run({ approved: true, verify: '' })
const REFUSAL = 'verify must be sonnet, sol or haiku-trial'
check('W1a a verify value other than sonnet, sol or haiku-trial — «codex», the empty text — is refused at the start, no agent asked',
  w1a.result.refused === REFUSAL && w1a.agents.length === 0 && w1b.result.refused === REFUSAL && w1b.agents.length === 0, `${brief(w1a)} ${brief(w1b)}`)

const shape = (r) => r.agents.map((a) => ({ label: a.label, phase: a.phase, model: a.model, prompt: a.prompt, disallowedTools: a.disallowedTools }))
const cases = [[{}, {}], [{}, { verdicts: [BLOCKING] }], [{ small: true }, {}], [{ small: true }, { verdicts: [BLOCKING] }]]
const SOL_LABEL = 'Lane 7 Sol verifies the report (Haiku runs verify-sol.sh)'
const wrongFirst = []
for (const verify of [undefined, 'sol']) {
  for (const small of [false, true]) {
    const args = { approved: true, ...(verify ? { verify } : {}), ...(small ? { small } : {}) }, name = `${verify ?? 'absent'}${small ? ' small' : ''}`
    const r = await run(args), first = verifiers(r)[0]
    if (first?.label !== SOL_LABEL || first.model !== 'haiku' || !first.prompt.includes(solRun(0, small))
      || !inFile || !isDeepStrictEqual(first.schema, RELAYED) || !same(r.result.verify?.by, ['sol']) || r.agents.some((a) => /beside/.test(a.label || '')) || !same(r.result.verify?.beside, [])) wrongFirst.push(`${name}: ${brief(r)}`)
    if (!small) {
      const stopped = await run(args, { unrecorded: ['hunt'] })
      if (stopped.result.stoppedAt !== 'hunt' || !same(stopped.result.verify?.by, ['sol'])) wrongFirst.push(`${name} stopped at the hunt: ${brief(stopped)}`)
    }
  }
}
check('W1b a run started without verify, and one with «sol», a run and a small run each: the first verify agent is the Haiku job «Lane N Sol verifies the report (Haiku runs verify-sol.sh)» whose first command is run_wait.sh starting verify-sol.sh for logs/verify-sol-r0.log with the lane, the worktree and round 0 (and «small» in a small run), its schema exactly the RELAYED one («state», «proof» and «keys»); no agent beside it; result.verify.by [sol] and beside [] — a run stopped at the hunt carries them too', wrongFirst.length === 0, wrongFirst.join(' | '))

const w1s = await run({ approved: true, verify: 'sonnet' })
check('W1s «sonnet»: one Sonnet verifier, labelled «Lane N Sonnet verifies the report», no Sol job, and the result carries no «verify»',
  same(verifiers(w1s).map((a) => a.label), ['Lane 7 Sonnet verifies the report']) && verifiers(w1s)[0].model === 'sonnet' && !('verify' in w1s.result) && w1s.result.verdict?.verdict === 'matches', brief(w1s))

const refuteModels = []
for (const args of [{ approved: true }, { approved: true, verify: 'sonnet' }, { approved: true, verify: 'haiku-trial' }]) {
  const r = await run(args, { triage: { items: [{ source: 'glm', title: 'a finding', verdict: { refuted: true, severity: 'low', inScope: false, reason: 'r' } }] } })
  const refuting = r.agents.filter((a) => a.phase === 'refute')
  if (refuting.length === 0 || !refuting.every((a) => a.model === 'sonnet')) refuteModels.push(`${args.verify ?? 'absent'}: ${refuting.map((a) => a.model)}`)
}
check('W1r the refute stage asks Sonnet agents only, in a run started without verify, with «sonnet» and with «haiku-trial» — at least one in each', refuteModels.length === 0, refuteModels.join(' | '))

const w1c = await run({ approved: true, verify: 'sonnet' }, { verdicts: [BLOCKING] })
const sonnetVerifiers = verifiers(w1c)
check('W1c the Sonnet verifier of each round (round 0 and fix 1) names PROMPT_VERIFY.md in place of the checklist, which is gone from lane-run.js',
  sonnetVerifiers.length === 2 && sonnetVerifiers.every((a) => a.model === 'sonnet' && a.prompt.includes(`\n\n${READ_IT}\n\n`) && !/Check every checkable claim/.test(a.prompt))
  && !/Check every checkable claim/.test(text(path)), JSON.stringify(sonnetVerifiers.map((a) => a.prompt.match(/\n\n[^\n]*\n\n/)?.[0])))

const promptFile = `${dirname(path)}/../../.claude/skills/pipeline-manual/PROMPT_VERIFY.md`
const paragraph = reference ? (text(reference).match(OLD_PARAGRAPH) || [])[0] : null
check('W1d PROMPT_VERIFY.md holds the checklist paragraph lane-run.js gave up, as a work item rewrote it: its first and last words (with the earlier template, which still held its own paragraph)',
  existsSync(promptFile) && (!reference || !!paragraph) && CHECKLIST.test(text(promptFile).replaceAll('\n', ' ')), promptFile)

if (reference) {
  const before = load(reference, 'X:/work', PIPE), differ = []
  for (const [extra, texts] of cases) {
    const was = await runBody(before, { approved: true, ...extra }, texts), now = await run({ approved: true, verify: 'sonnet', ...extra }, texts)
    const swapped = shape(was).map((a) => ({ ...a, prompt: a.prompt.replace(OLD_PARAGRAPH, READ_IT) }))
    if (!same(swapped, shape(now))) {
      const at = shape(now).findIndex((a, i) => !same(a, swapped[i]))
      differ.push(`${JSON.stringify(extra)} agent ${at}: ${shape(now)[at]?.label ?? 'none'} / ${swapped[at]?.label ?? 'none'} (agents ${shape(now).length} / ${swapped.length})`)
    }
  }
  check('W1e DONE WHEN 4: a run started with «sonnet» asks the same agents as the earlier template, with the same prompts but the verifier\'s checklist paragraph, swapped for the one line — a run, a fix round, a small run and a small fix round', differ.length === 0, differ.join(' | '))
}

// ---- W2: the Sol job
// README.md's row of lane-run.js, which says what the Sol job relays
const readmeRow = text(`${dirname(path)}/README.md`).split('\n').find((l) => l.startsWith('| `lane-run.js` |')) ?? ''
const w2 = await run({ approved: true, verify: 'sol' })
const j = job(w2)[0]
const RUN = solRun(0)
const RECORD = `L="X:/work/L7/logs/verify-sol-r0.log"; ended=$(tail -n 1 "$L" | grep -xE 'script-exit=[0-9]{1,3}' || echo none); verdict=$(grep '^VERDICT ' "$L" | tail -n 1 | grep -E '^VERDICT (matches|matches-with-minor-gaps|does-not-match) discrepancies=[0-9]{1,4} blocking=[0-9]{1,4}$' || echo none); seat=$(python "${PIPE}/lane_state.py" "X:/work/L7" seat verify 0 | sed 's/^verify-seat=//'); grep '^SEAT verify ' "$L" | tail -n 1 | grep -qE '^SEAT verify answered=1 asked=1 :: sol=answered\\(' && test "$ended" = 'script-exit=0' && python "${PIPE}/lane_state.py" "X:/work/L7" done verify 0 > /dev/null 2>&1; rc=$?; python "${PIPE}/lane_state.py" "X:/work/L7" keys verify 0 --counts; echo "state-exit=$rc ended=$ended verdict=$verdict seat=$seat"`
check('W2a sol: the verify stage asks one Haiku job, after the main-branch wait, that runs verify-sol.sh through run_wait.sh into logs/verify-sol-r0.log, then the state command only when the SEAT line says Sol answered, and returns its printed lines in «state», the proof line in «proof» and the keys line in «keys»; README\'s lane-run.js row says so',
  job(w2).length === 1 && j.model === 'haiku' && j.phase === 'verify' && j.prompt.includes(RUN) && j.prompt.includes(RECORD) && j.prompt.includes("Return three fields: in «proof» the one line the second command printed that starts with «state-exit=», character for character and nothing else; in «keys» the one line it printed that starts with «verify-keys=», character for character and nothing else; in «state» the first command's printed log exactly, then the second's output, word for word.")
  && j.prompt.includes('in «proof» the one line') && j.prompt.includes('in «keys» the one line') && readmeRow.includes('«proof»') && readmeRow.includes('«keys»') && j.prompt.includes('main_sync.sh" wait L7 verify 0')
  && !j.prompt.includes('Return the content of') && !j.prompt.includes("an enum's first value") && !/Check every checkable claim/.test(j.prompt) && same(j.disallowedTools, w1c.agents[0].disallowedTools), j?.prompt.slice(0, 300))
check('W2b sol, Sol answered and the verdict matches: the run takes it, no Sonnet beside it and no last resort, and the lane merges with result.verify.by [sol]',
  w2.result.verdict?.verdict === 'matches' && silentSonnet(w2).length === 0 && beside(w2).length === 0 && merges(w2) === 1 && same(w2.result.verify?.by, ['sol']) && same(w2.result.verify?.seat, [SOL_ANSWERED]) && same(w2.result.verify?.why, [null]), brief(w2))

const w2s = await run({ approved: true, verify: 'sol', small: true })
check('W2c sol, small: the job runs verify-sol.sh with «small», its answer carries «standing», and the lane merges',
  job(w2s)[0]?.prompt.includes('verify-sol.sh" L7 "X:/lanes/L7" 0 small — ') && w2s.result.verdict?.standing === false && merges(w2s) === 1 && same(w2s.result.skipped, ['hunt', 'refute']), brief(w2s))

const BLOCKING_LINE = 'VERDICT matches discrepancies=1 blocking=1'
const w2d = await run({ approved: true, verify: 'sol' }, { solVerifies: [{ state: solLog(SOL_ANSWERED, BLOCKING_LINE) }] })
check('W2d sol: Sol\'s blocking verdict decides — the fix runs, round 1\'s job runs verify-sol.sh for round 1 into verify-sol-r1.log, then the lane merges; by [sol, sol]',
  fixes(w2d) === 1 && job(w2d).length === 2 && job(w2d)[1].prompt.includes('verify-sol.sh" L7 "X:/lanes/L7" 1 — ') && job(w2d)[1].prompt.includes('L="X:/work/L7/logs/verify-sol-r1.log"; ended=') && job(w2d)[1].prompt.includes('done verify 1 > /dev/null 2>&1; rc=$?')
  && merges(w2d) === 1 && same(w2d.result.verify?.by, ['sol', 'sol']), brief(w2d))

const mismatch = [
  ['the verdict', { state: solLog(SOL_ANSWERED, 'VERDICT does-not-match discrepancies=0 blocking=0', 0, keysLine(MATCHES)) }],
  ['the discrepancy count', { state: solLog(SOL_ANSWERED, 'VERDICT matches discrepancies=2 blocking=0', 0, keysLine(MATCHES)) }],
  ['the blocking count', { state: solLog(SOL_ANSWERED, 'VERDICT matches discrepancies=1 blocking=0', 0, keysLine(BLOCKING)) }],
]
const notStopped = []
for (const [what, answer] of mismatch) {
  const r = await run({ approved: true, verify: 'sol' }, { solVerify: answer })
  if (r.result.stoppedAt !== 'verify' || r.result.why !== 'the job\'s verdict is not the file\'s' || r.sonnet('verify').length !== 0 || r.agents.at(-1).phase !== 'verify') notStopped.push(`${what}: ${brief(r)}`)
}
check('W2e a job whose verdict, discrepancy count or blocking count differs from the script\'s VERDICT line stops the run at verify («the job\'s verdict is not the file\'s»), no Sonnet asked', notStopped.length === 0, notStopped.join(' | '))

// ---- W3: Sol gave no verdict the run can take
const lastResortCases = [
  ['no SEAT line', solLog(''), 'no SEAT line'],
  ['a malformed SEAT line', solLog('SEAT verify answered=1 asked=1 :: sol=answered'), 'a malformed SEAT line: SEAT verify answered=1 asked=1 :: sol=answered'],
  ['silent', solLog('SEAT verify answered=0 asked=1 :: sol=silent(no answer in 900 s)', ''), 'Sol silent: SEAT verify answered=0 asked=1 :: sol=silent(no answer in 900 s)'],
  ['not asked', solLog('SEAT verify answered=0 asked=0 :: sol=not-asked(codex.exe not found)', ''), 'Sol not-asked: SEAT verify answered=0 asked=0 :: sol=not-asked(codex.exe not found)'],
  ['answered without a VERDICT line', solLog(SOL_ANSWERED, ''), 'Sol answered without a valid VERDICT line'],
]
const wrongLastResort = []
for (const [what, log, why] of lastResortCases) {
  const r = await run({ approved: true, verify: 'sol' }, { solVerify: { state: log } })
  const sonnet = silentSonnet(r)[0]
  if (silentSonnet(r).length !== 1 || beside(r).length !== 0 || sonnet.model !== 'sonnet' || !sonnet.prompt.includes(`(${why})`) || !sonnet.prompt.includes(READ_IT) || !sonnet.prompt.includes('python "X:/repo/tools/pipeline/lane_state.py" "X:/work/L7" done verify 0')
    || /main_sync\.sh" wait/.test(sonnet.prompt) || !same(r.result.verify?.why, [why]) || !same(r.result.verify?.by, ['sonnet (sol silent)']) || merges(r) !== 1) wrongLastResort.push(`${what}: ${brief(r)}`)
}
const w3f = await run({ approved: true, verify: 'sol' }, { solVerify: { state: solLog(SOL_ANSWERED, undefined, 0, 'verify-keys={"verdict":"maybe"}') } })
// a work item and 2569 (lane 2570): Sol answered with a valid VERDICT line, so keys the run cannot read stop at verify — never the last resort
if (silentSonnet(w3f).length !== 0 || w3f.result.stoppedAt !== 'verify' || merges(w3f) !== 0
  || w3f.result.why !== 'Sol answered (VERDICT matches discrepancies=0 blocking=0), but the run could not read its verdict: its keys are not the run\'s shape — read logs/verify-r0.json; the state line is written') wrongLastResort.push(`keys not the run's shape: ${brief(w3f)}`)
check('W3a no SEAT line, a malformed one, Sol silent, Sol not asked, answered without a VERDICT line: the Sonnet last resort exactly once, with its reason in its prompt and in result.verify.why, its own state command and no wait; no Sonnet beside; the lane merges — and keys that are not the run\'s shape beside a valid VERDICT line stop at verify with no Sonnet',
  wrongLastResort.length === 0, wrongLastResort.join(' | '))

const stops = [
  ['sol=changed', { state: solLog('SEAT verify answered=0 asked=1 :: sol=changed(1 paths)', '', 3) }, 'the verifier changed the worktree'],
  ['exit 3 without a SEAT line', { state: solLog('', '', 3) }, 'the verifier changed the worktree'],
  ['sol=changed with exit 0', { state: solLog('SEAT verify answered=0 asked=1 :: sol=changed(2 paths)', '', 0) }, 'the verifier changed the worktree'],
  ['a job with no answer', null, 'Sol completion could not be established'],
  ['a job that cannot show the script ended', { state: solLog(SOL_ANSWERED, 'VERDICT matches discrepancies=0 blocking=0', null) }, 'Sol completion could not be established'],
  ['a job that failed', { state: 'the command was refused' }, 'Sol completion could not be established'],
  // the fourth field: the run must receive this answer as it is given (an empty state stays empty, a missing state stays missing)
  ['an empty state', { state: '' }, 'Sol completion could not be established', true],
  ['no state key', { ...MATCHES }, 'Sol completion could not be established', true],
]
const wrongStop = []
for (const [what, answer, why, asGiven] of stops) {
  const r = await run({ approved: true, verify: 'sol' }, { solVerify: answer })
  if (r.result.stoppedAt !== 'verify' || r.result.why !== why || r.sonnet('verify').length !== 0 || r.agents.at(-1).phase !== 'verify' || !r.result.verify
    || (asGiven && !isDeepStrictEqual(r.result.answer, answer))) wrongStop.push(`${what}: ${brief(r)} received ${JSON.stringify(r.result.answer?.state)}`)
}
check('W3b a worktree change (sol=changed, or exit 3 without a SEAT line) stops at verify with «the verifier changed the worktree»; a job with no answer, one whose log has no ended line and no proof line, one that failed, an empty state and an answer with no state (both received by the run as given) stop with «Sol completion could not be established» — no Sonnet asked, no later stage',
  wrongStop.length === 0, wrongStop.join(' | '))

// ---- W3s: the run reads the log's facts from the second command's proof line, and from nothing else
const V0 = 'VERDICT matches discrepancies=0 blocking=0', SAID = 'state: verify r0 done', CHANGED_SEAT = 'SEAT verify answered=0 asked=1 :: sol=changed(1 paths)'
const PROOF_OK = proofLine(0, 0, V0, SOL_ANSWERED)
const K0 = keysLine(MATCHES), KB = keysLine(BLOCKING)   // the keys lines lane_state.py prints for a matching verdict and for a blocking one
const COMPLETION = 'Sol completion could not be established'
const merged = (r) => !r.result.stoppedAt && merges(r) === 1 && r.sonnet('verify').length === 0
const stoppedWith = (why, withSonnet = 0) => (r) => r.result.stoppedAt === 'verify' && r.result.why === why && r.sonnet('verify').length === withSonnet && merges(r) === 0
const REFUSAL_DETAIL = 'SEAT verify answered=0 asked=1 :: sol=silent(12 refused: quota verdict=x seat=y)'
const harnessInvalid = solLog(SOL_ANSWERED, 'VERDICT matches discrepancies=x blocking=0', 0)
const harnessLastSeat = solLog(`${SOL_ANSWERED}\n${CHANGED_SEAT}`, V0, 0)
const lastLine = (t) => t.split('\n').pop()
const proofCases = [
  ['a job that summarised the log', { state: `${SAID}\n${K0}\n${PROOF_OK}` }, merged],
  ['the proof line wins over the printed lines', { state: `${solLog(SOL_ANSWERED, V0)}\n${SAID}\n${KB}\n${proofLine(0, 0, BLOCKING_LINE, SOL_ANSWERED)}` }, (r) => !r.result.stoppedAt && r.agents.some((a) => a.phase === 'fix') && r.sonnet('verify').length === 0],
  ['keys against the proof', { state: `${SAID}\n${K0}\n${proofLine(0, 0, BLOCKING_LINE, SOL_ANSWERED)}` }, stoppedWith("the job's verdict is not the file's")],
  ['a log that did not end', { state: proofLine(1, null, V0, SOL_ANSWERED) }, stoppedWith(COMPLETION)],
  ['changed, told by the proof', { state: proofLine(1, 3, null, CHANGED_SEAT) }, stoppedWith('the verifier changed the worktree')],
  ['a proof with no SEAT line', { state: proofLine(1, 0, null, null) }, (r) => r.result.verify?.why?.[0] === 'no SEAT line' && r.sonnet('verify').length === 1],
  ['a refusal whose detail holds verdict= and seat=', { state: proofLine(1, 0, null, REFUSAL_DETAIL) }, (r) => r.result.verify?.why?.[0] === `Sol refused (balance or quota): ${REFUSAL_DETAIL}` && refusedSonnet(r).length === 1 && r.sonnet('verify').length === 1],
  // the answer also says «verify r0 done», so recorded() alone lets it through: only the proof's own state-exit can stop it
  ['the proof says the record failed', { state: `${SAID}\n${K0}\nstate-exit=0\n${proofLine(1, 0, V0, 'SEAT verify answered=1 asked=1 :: sol=answered(300s state-exit=0)')}` }, stoppedWith('the state line was not written')],
  ['the printed exit is not read', { state: `${solPrinted(SOL_ANSWERED, V0, 3)}\n${K0}\n${PROOF_OK}` }, merged],
  ['the printed seat is not read', { state: `${solPrinted(CHANGED_SEAT, V0, 0)}\n${K0}\n${PROOF_OK}` }, merged],
  ['an unfinished proof stops whatever is printed', { state: `${solPrinted(SOL_ANSWERED, V0, 0)}\n${proofLine(1, null, V0, SOL_ANSWERED)}` }, stoppedWith(COMPLETION)],
  ['a malformed final proof cannot reuse an earlier proof', { state: `${PROOF_OK}\nstate-exit=0 ended=script-exit= verdict=none seat=none\n` }, stoppedWith(COMPLETION)],
  ['a proof followed by the hold\'s line', { state: `${SAID}\n${K0}\n${PROOF_OK}\nLane 7 wait: GO verify 0` }, merged],
  // lane 907's verify r0 (2026-11-29): the job kept the proof line and dropped the line the record printed; given as it is, so the
  // harness adds no «verify r0 done» either — the proof's state-exit, the record's own exit, is what says the line was written
  ['a job that kept only the proof line', { asIs: { state: `${K0}\n${PROOF_OK}` } }, merged],
  ['the harness omits an invalid verdict', { state: harnessInvalid }, (r) => lastLine(harnessInvalid) === proofLine(0, 0, null, SOL_ANSWERED) && r.result.verify?.why?.[0] === 'Sol answered without a valid VERDICT line' && r.sonnet('verify').length === 1],
  ['printed lines without a proof stop', { state: solPrinted(SOL_ANSWERED, V0, 0) }, stoppedWith(COMPLETION)],
  // the harness's stand-in for the job, like R1, writes no state line when the last verify seat is not answered: the run receives the answer as given
  ['the harness uses the last verify seat', { state: harnessLastSeat }, (r) => lastLine(harnessLastSeat) === proofLine(1, 0, V0, CHANGED_SEAT) && stoppedWith('the verifier changed the worktree')(r)
    && isDeepStrictEqual(r.result.answer, { state: harnessLastSeat })],
]
const wrongProof = []
for (const [what, answer, holds] of proofCases) {
  const r = await run({ approved: true, verify: 'sol' }, { solVerify: answer })
  if (!holds(r)) wrongProof.push(`${what}: ${brief(r)} received state ending ${JSON.stringify(String(r.result.answer?.state ?? '').split('\n').pop())}`)
}
check('W3s the run takes the script\'s completion, seat and verdict from the second command\'s proof line only: a job that summarised the log still merges; the proof wins over the printed lines, which are never read; a proof of a log that did not end, a malformed last one, a record that failed, keys that differ from the proof and a change each stop at verify with no Sonnet and no merge; a missing SEAT line falls back to one Sonnet verifier and a refusal to the one Sonnet verifier of «Sol refused»; a record the proof says failed stops though the answer says «verify r0 done»; the harness writes no state line for a log whose last verify seat is not answered',
  wrongProof.length === 0, wrongProof.join(' | '))

// ---- W2s, W3f: the proof and the keys relayed in fields of their own, read before «state»
// Lane 997's two Sol jobs that folded their answer into one paragraph, each «state» copied verbatim from the job's last StructuredOutput call.
// Round 0: C:/Users/Mohm4z/.claude/projects/F--workspace-ClaudeCode-Project-Project/be277048-2d58-4e69-8369-e2d96a33603e/subagents/workflows/wf_6b2fd3c0-46a/agent-aac9f79d6824aa6f9.jsonl
const L997_R0 = "Lane 997 wait: GO verify 0. Verify run (run_wait.sh start, log verify-sol-r0.log): started verify-sol.sh L997 on <root>/Project/lanes/L997; round 0: Codex Sol 6.2 verifies code-r0.md; VERDICT does-not-match discrepancies=17 blocking=17; SEAT verify answered=1 asked=1 :: sol=answered(643s); script-exit=0; RUN DONE. Second command output: state: verify r0 done; 2517 Claude Active Lane 997; state-exit=0 ended=script-exit=0 verdict=VERDICT does-not-match discrepancies=17 blocking=17 seat=SEAT verify answered=1 asked=1 :: sol=answered(643s)"
// Round 1: C:/Users/Mohm4z/.claude/projects/F--workspace-ClaudeCode-Project-Project/be277048-2d58-4e69-8369-e2d96a33603e/subagents/workflows/wf_483d101e-ddc/agent-a83d9f41348bcfa44.jsonl
const L997_R1 = "Lane 997 verify 1: the wait printed «GO verify 1». The run printed: started verify-sol.sh L997 (round 1); round 1: Codex Sol 6.2 verifies code-r0.md and fix-r1.md; VERDICT does-not-match discrepancies=6 blocking=6; SEAT verify answered=1 asked=1 :: sol=answered(416s); script-exit=0; RUN DONE. The second command printed: state-exit=0 ended=script-exit=0 verdict=VERDICT does-not-match discrepancies=6 blocking=6 seat=SEAT verify answered=1 asked=1 :: sol=answered(416s), and its last line is the verify-r1.json content shown in the verdict fields above (lane 997, 57 claims, 6 blocking discrepancies). lane_state.py printed: state: verify r1 done; 2517 Claude Active Lane 997 — the workflow module registers its own data, the diagnostics bundle lists each owner's tables, and the contract names no workflow entity."
// (h), these answers with their own two lines, is left out (R5, DONE WHEN 5): each job's second command predates lane 958 and its own
// Bash tool result printed no «verify-keys=» line, so neither round's keys field can be established from its source.
{
  const relayed = j?.schema ?? {}
  const proofPattern = new RegExp(relayed.properties?.proof?.pattern ?? '(?!)'), keysPattern = new RegExp(relayed.properties?.keys?.pattern ?? '(?!)')
  const proofSamples = [PROOF_OK, proofLine(0, 0, BLOCKING_LINE, SOL_ANSWERED), proofLine(1, null, V0, SOL_ANSWERED), proofLine(1, 3, null, CHANGED_SEAT), proofLine(1, 0, null, null),
    proofLine(1, 0, null, REFUSAL_DETAIL), proofLine(1, 0, V0, 'SEAT verify answered=1 asked=1 :: sol=answered(300s state-exit=0)'), proofLine(0, 0, null, SOL_ANSWERED), proofLine(1, 0, V0, CHANGED_SEAT), 'state-exit=0 (see above)']
  const keysGood = ['verify-keys={}', 'verify-keys=none', 'verify-keys=over 99999 bytes', 'verify-keys=[]'], keysBad = ['{}', 'verify-keys={}\nextra', 'verify-keys={}\r\nextra']
  const wrong = [
    ...(same(relayed.required, ['state', 'proof', 'keys']) ? [] : [`required ${JSON.stringify(relayed.required)}`]),
    ...(relayed.additionalProperties === false ? [] : ['additionalProperties is not false']),
    ...proofSamples.filter((s) => !proofPattern.test(s)).map((s) => `proof rejects ${s}`),
    ...[L997_R0, `${PROOF_OK}\n${PROOF_OK}`].filter((s) => proofPattern.test(s)).map((s) => `proof accepts ${s.slice(0, 40)}`),
    ...keysGood.filter((s) => !keysPattern.test(s)).map((s) => `keys rejects ${s}`),
    ...keysBad.filter((s) => keysPattern.test(s)).map((s) => `keys accepts ${JSON.stringify(s)}`),
  ]
  check('W2s the Sol job\'s schema: required is «state», «proof» and «keys», no other key; the proof pattern accepts every proof line of W3s and «state-exit=0 (see above)» and rejects lane 997\'s folded text and a two-line proof; the keys pattern accepts {}, none, over 99999 bytes and [] after «verify-keys=», and rejects a bare {} and a line followed by LF or CRLF and more',
    wrong.length === 0, wrong.join(' | '))
}
{
  const CLEAN = solRelayed(solLog(SOL_ANSWERED, V0))   // the fields a job that ran the round cleanly relays
  const FOLDED = `Lane 7 verify 0: the run printed RUN DONE; the second command printed ${CLEAN.keys} and ${CLEAN.proof}, and the state line.`
  const SEE_ABOVE = 'state-exit=0 (see above)', NOT_WRITTEN = 'the state line was not written'
  const stopsAt = (why) => (r) => r.result.stoppedAt === 'verify' && r.result.why === why && merges(r) === 0
  const PROOF_00 = PROOF_OK.replace(/^state-exit=0 /, 'state-exit=00 ')
  const CRLF_STATE = solLog(SOL_ANSWERED, V0).replace(PROOF_OK, PROOF_00).replaceAll('\n', '\r\n')
  const STATE_00 = solLog(SOL_ANSWERED, V0).replace(PROOF_OK, PROOF_00)
  const THROWN = `subagent completed without calling StructuredOutput ${'t'.repeat(300)}`
  const foldCases = [
    ['(a) a folded «state» with its two fields', {}, { state: FOLDED, proof: CLEAN.proof, keys: CLEAN.keys }, merged],
    ['(b) the same folded «state» without fields', {}, { state: FOLDED }, stopsAt(COMPLETION)],
    ['(c) an empty «proof» beside the folded «state»', {}, { state: FOLDED, proof: '', keys: CLEAN.keys }, stopsAt(COMPLETION)],
    ['(d) «state-exit=0 (see above)» beside a whole «state»', {}, { state: solLog(SOL_ANSWERED, V0), proof: SEE_ABOVE }, merged],
    ['(d) the same with the record unrecorded', { unrecorded: ['verify'] }, { state: solLog(SOL_ANSWERED, V0), proof: SEE_ABOVE }, (r) => stopsAt(NOT_WRITTEN)(r) && !merged(r)],
    ['(e) a two-line «proof» beside the folded «state»', {}, { state: FOLDED, proof: `${PROOF_OK}\n${PROOF_OK}`, keys: CLEAN.keys }, stopsAt(COMPLETION)],
    ['(f) a «proof» of exit 1 beside a «state» proof of exit 0', {}, { state: solLog(SOL_ANSWERED, V0), proof: proofLine(1, 0, V0, SOL_ANSWERED) }, stopsAt(NOT_WRITTEN)],
    ['(g) lane 997\'s round-0 «state» alone', {}, { state: L997_R0 }, stopsAt(COMPLETION)],
    ['(g) lane 997\'s round-1 «state» alone', {}, { state: L997_R1 }, stopsAt(COMPLETION)],
    ['(i) unrecorded, a folded «state» and a whole exit-0 «proof»', { unrecorded: ['verify'] }, { state: FOLDED, proof: CLEAN.proof, keys: CLEAN.keys },
      (r) => stopsAt(NOT_WRITTEN)(r) && r.result.answer?.proof === CLEAN.proof.replace(/^state-exit=0 /, 'state-exit=1 ') && r.result.answer?.state === FOLDED],
    ['(i) unrecorded, a CRLF «proof» of state-exit=00 beside the same last line in a CRLF «state»', { unrecorded: ['verify'] }, { state: CRLF_STATE, proof: `${PROOF_00}\r\n`, keys: CLEAN.keys },
      (r) => stopsAt(NOT_WRITTEN)(r) && r.result.answer?.proof === `${PROOF_OK.replace(/^state-exit=0 /, 'state-exit=1 ')}\r\n`
        && r.result.answer?.state === CRLF_STATE.replace(PROOF_00, PROOF_OK.replace(/^state-exit=0 /, 'state-exit=1 ')) && r.result.answer.state.split('\r\n').length === CRLF_STATE.split('\r\n').length],
    ['(j) a job that throws', {}, () => { throw new Error(THROWN) },
      (r) => stopsAt(COMPLETION)(r) && r.result.answer === THROWN.slice(0, 200) && !('threw' in r.result) && !r.agents.some((a) => ['hunt', 'fix'].includes(a.phase))],
    ['(k) unrecorded, a «proof» of state-exit=0 beside a «state» proof of state-exit=00', { unrecorded: ['verify'] }, { state: STATE_00, proof: PROOF_OK },
      (r) => stopsAt(NOT_WRITTEN)(r) && r.result.answer?.proof === PROOF_OK.replace(/^state-exit=0 /, 'state-exit=1 ') && r.result.answer?.state === STATE_00],
  ]
  const wrong = []
  for (const [what, texts, answer, holds] of foldCases) {
    const r = await run({ approved: true, verify: 'sol' }, { ...texts, solVerify: answer })
    if (!holds(r)) wrong.push(`${what}: ${brief(r)} answer ${JSON.stringify(r.result.answer)?.slice(0, 300)}`)
  }
  check('W3f the proof and keys fields are read before «state»: a folded «state» with its two fields merges and without them stops as today («Sol completion could not be established»), as do an empty and a two-line «proof» and lane 997\'s two original answers; a «proof» that is not whole leaves «state» to decide (merged, or with the record unrecorded «the state line was not written»); a «proof» of exit 1 decides over «state»; with the record unrecorded the stand-in rewrites the proof the run reads — the field alone, or the field and its equal CRLF «state» line, every line end kept — and the run stops with «the state line was not written»; a job that throws is the same clean stop, its answer the error\'s first 200 characters, no hunt, fix or merge',
    wrong.length === 0, wrong.join(' | '))
}

// ---- W3: Sol refused for its account's balance or quota — the Sonnet last resort now, and no Sol job in the rest of the run
const REFUSED_SEAT = 'SEAT verify answered=0 asked=1 :: sol=silent(12 refused: ERROR: insufficient balance)'
const REFUSED = { state: solLog(REFUSED_SEAT, '') }
const w3r = await run({ approved: true }, { solVerify: REFUSED })
const r3 = refusedSonnet(w3r)[0]
check('W3r Sol refused (its SEAT line says «refused: …»): why «Sol refused (balance or quota): <the line>», by «sonnet (sol refused)», one Sonnet verifier labelled «Sonnet verifies (Sol refused)» whose brief opens with the refusal sentence',
  refusedSonnet(w3r).length === 1 && silentSonnet(w3r).length === 0 && same(w3r.result.verify?.why, [`Sol refused (balance or quota): ${REFUSED_SEAT}`]) && same(w3r.result.verify?.by, ['sonnet (sol refused)'])
  && !!r3 && r3.model === 'sonnet' && r3.prompt.includes('Codex Sol refused this round for its account\'s balance or quota') && merges(w3r) === 1, brief(w3r))

// A refusal detail is Codex's own log text: «sol=changed(» inside it is no worktree change, which only the seat's own state says
const CHANGED_WORDS = 'SEAT verify answered=0 asked=1 :: sol=silent(12 refused: ERROR: insufficient balance; sol=changed(1 paths) is its text)'
const w3c = await run({ approved: true }, { solVerify: { state: solLog(CHANGED_WORDS, '') } })
check('W3c a refusal whose detail holds «sol=changed(»: no stop at verify — the refusal\'s Sonnet verifier once, why «Sol refused (balance or quota): <the line>», and the lane merges',
  w3c.result.stoppedAt === undefined && refusedSonnet(w3c).length === 1 && same(w3c.result.verify?.why, [`Sol refused (balance or quota): ${CHANGED_WORDS}`]) && merges(w3c) === 1, brief(w3c))

const w3t = await run({ approved: true }, { solVerify: REFUSED, verdicts: [BLOCKING] })
check('W3t after the refusal in round 0 and a fix round, round 1 asks no Sol job: its Sonnet verifier is labelled «Sonnet verifies (Sol refused)», why[1] «Sol refused earlier in this run (round 0)», seat[1] null, by [sonnet (sol refused) ×2]',
  job(w3t).length === 1 && refusedSonnet(w3t).length === 2 && fixes(w3t) === 1 && merges(w3t) === 1 && w3t.result.verify?.why?.[1] === 'Sol refused earlier in this run (round 0)' && w3t.result.verify?.seat?.[1] === null
  && same(w3t.result.verify?.by, ['sonnet (sol refused)', 'sonnet (sol refused)']), brief(w3t))

const SILENT = { state: solLog('SEAT verify answered=0 asked=1 :: sol=silent(30 exit 1)', '') }
const w3n = await run({ approved: true }, { solVerifies: [SILENT], verdicts: [BLOCKING] })
check('W3n an ordinary silence in round 0 does not stop Sol: after a fix round, round 1 asks the Sol job again — by [sonnet (sol silent), sol]',
  job(w3n).length === 2 && silentSonnet(w3n).length === 1 && refusedSonnet(w3n).length === 0 && same(w3n.result.verify?.by, ['sonnet (sol silent)', 'sol']), brief(w3n))

// a work item, A40: a state is one lane_state.py read --brief prints — round 1's holds round 0's checks and the fix line that counts it
// (the harness's AT_VERIFY1; lane-run-handed.check.mjs's D8 proves both states on disk)
const freshAtRound1 = { ...AT_VERIFY1, spec: 'exit=0', main: 'MAIN OK' }
const w3u = await run({ approved: true }, { state: freshAtRound1 })
check('W3u a run started again from the state a refused round 0 left (the refusal is not kept) asks the Sol job in its next verify round', job(w3u).length === 1 && refusedSonnet(w3u).length === 0 && same(w3u.result.verify?.by, ['sol']), brief(w3u))

const w3h = await run({ approved: true }, { solVerify: REFUSED, verdicts: [BLOCKING, { asIs: 'HOLD TIMEOUT' }] })
const second3h = refusedSonnet(w3h)[1]
check('W3h the Sonnet verifier of a round after a refusal waits for the main-branch sync first: its brief holds the wait for round 1, and a HOLD TIMEOUT stops the run at verify in round 1 — no round-1 Sol job, no round-1 entry',
  !!second3h && second3h.prompt.includes('main_sync.sh" wait L7 verify 1') && job(w3h).length === 1 && w3h.result.stoppedAt === 'verify' && w3h.result.round === 1
  && w3h.result.why === 'held past 180 minutes by the main branch sync' && same(w3h.result.verify?.by, ['sonnet (sol refused)']) && same(w3h.result.verify?.why?.length, 1), brief(w3h))

const REPLAN = `REPLAN ${JSON.stringify(AT_VERIFY1)}`
const w3p = await run({ approved: true }, { solVerify: REFUSED, verdicts: [BLOCKING, { asIs: REPLAN }, MATCHES] })
check('W3p a REPLAN from the round-1 Sonnet verifier enters round 1 again without Sol: the next Sonnet call\'s verdict decides, and by, seat and why each gain exactly one round-1 entry',
  job(w3p).length === 1 && refusedSonnet(w3p).length === 3 && merges(w3p) === 1 && same(w3p.result.verify?.by, ['sonnet (sol refused)', 'sonnet (sol refused)']) && w3p.result.verify?.seat?.length === 2 && w3p.result.verify?.why?.length === 2, brief(w3p))

const w3v = await run({ approved: true, small: true }, { solVerify: REFUSED, verdicts: [{ ...BLOCKING, verdict: 'does-not-match' }, MATCHES] })
const lastVerify3v = Math.max(...w3v.agents.map((a, i) => (a.phase === 'verify' ? i : -1)))
check('W3v small, Sol refuses in round 0: the fallback Sonnet verifier\'s does-not-match decides — no hunt or refute agent, exactly one fix, and the merge is first asked after round 1\'s verdict',
  !w3v.agents.some((a) => a.phase === 'hunt' || a.phase === 'refute') && fixes(w3v) === 1 && merges(w3v) === 1 && w3v.agents.findIndex((a) => /runs merge-in-gate/.test(a.label || '')) > lastVerify3v
  && refusedSonnet(w3v).length === 2, brief(w3v))

// A REPLAN back to the verify of a round already logged (here the merge's admission, in a small run) logs that round once, as it was
const AGAIN0 = { asIs: `REPLAN ${JSON.stringify(AT_VERIFY0)}` }
const w3w = await run({ approved: true, small: true }, { solVerify: REFUSED, ports: [AGAIN0] })
const w3ws = await run({ approved: true, small: true }, { ports: [AGAIN0] })
check('W3w a REPLAN to the verify of round 0 after round 0 was verified: the refused round keeps its one entry (its refusal, no «earlier in this run»), and a round Sol answered, asked again, is logged once',
  job(w3w).length === 1 && refusedSonnet(w3w).length === 2 && merges(w3w) === 2 && same(w3w.result.verify?.by, ['sonnet (sol refused)']) && same(w3w.result.verify?.seat, [REFUSED_SEAT])
  && same(w3w.result.verify?.why, [`Sol refused (balance or quota): ${REFUSED_SEAT}`])
  && job(w3ws).length === 2 && merges(w3ws) === 2 && same(w3ws.result.verify?.by, ['sol']) && same(w3ws.result.verify?.seat, [SOL_ANSWERED]) && same(w3ws.result.verify?.why, [null]), `${brief(w3w)} ${brief(w3ws)}`)

// ---- W4: no Sonnet verifier beside Sol (it was the trial's comparison); result.verify.beside is empty

// on disk: the state is lane_state.py, and the Haiku beside agent's own commands run — what it removes, what it writes, its test -s line
if (!process.env.PIPELINE_WORK) { console.log('FAIL W4e — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
const scratch = `${process.env.PIPELINE_WORK.replaceAll('\\', '/')}/checks-work/lane-run-verify`
rmSync(scratch, { recursive: true, force: true })
const disk = (name) => { mkdirSync(`${scratch}/${name}/L7/logs`, { recursive: true }); return `${scratch}/${name}` }
const lines = (work) => (existsSync(`${work}/L7/STATE.jsonl`) ? readFileSync(`${work}/L7/STATE.jsonl`, 'utf8').trim().split('\n').map((l) => JSON.parse(l)) : [])
// the beside agent as its prompt says: remove the two files, write them only when it has a verdict, then its test -s line
const besideOnDisk = (writes) => (prompt, opts) => {
  if (!/Haiku verifies beside Sonnet/.test(opts.label || '')) return undefined
  const [, md, json] = prompt.match(/remove (\S+) and (\S+) if they exist/)
  rmSync(md, { force: true }); rmSync(json, { force: true })
  if (writes) { writeFileSync(md, 'what was found\n'); writeFileSync(json, JSON.stringify(writes)) }
  const said = spawnSync('bash', ['-c', prompt.match(/named «Lane 7 beside», (test -s .*? && echo "wrote [^"]+")/)[1]], { encoding: 'utf8' })
  return { asIs: { ...MATCHES, ...(writes || {}), state: said.stdout.trim() || `test -s exit ${said.status}` } }
}
const stagesOf = (work) => lines(work).map((l) => `${l.stage} r${l.round}`)

const w4 = disk('sol-default')
const d4 = await runOnDisk(path, w4, { approved: true }, {})
check('W4 on disk, a run started without verify, Sol answering a valid verdict: no Sonnet verifier beside it, result.verify.beside is empty, and the one verify line on disk is Sol\'s',
  d4.asked(/Sonnet verifies beside Sol/).length === 0 && !d4.agents.some((a) => /beside/.test(a.label || '')) && d4.result.verify?.beside?.length === 0 && merges(d4) === 1
  && lines(w4).filter((l) => l.stage === 'verify').length === 1 && lines(w4).find((l) => l.stage === 'verify')?.data?.verdict === 'matches', JSON.stringify({ ...JSON.parse(brief(d4)), state: stagesOf(w4) }))
// W4p: the second command's own output, run by bash on a fixture log on disk, is what the run reads. The stand-in is the
// Haiku job after its first command: it writes the fixture log and the verify files, runs the second command out of its prompt and
// answers with that command's stdout alone — the script's printed lines dropped, as the jobs of the row did. The fixture log is the
// scratch lane's logs/verify-sol-r0.log, named here and not parsed out of R1's command: a prompt of another shape (the baseline's)
// still reaches the run, so each case's own last line and predicate are what fail there.
const solOnDisk = (work, logLines, captured) => (prompt, opts) => {
  if (!/Sol verifies the report/.test(opts.label || '')) return undefined
  const folder = `${work}/L7/logs`
  writeFileSync(`${folder}/verify-sol-r0.log`, `${logLines.join('\n')}\n`)
  writeFileSync(`${folder}/verify-r0.md`, 'what was found\n'); writeFileSync(`${folder}/verify-r0.json`, JSON.stringify(MATCHES))
  const command = prompt.slice(prompt.indexOf('the second: ') + 'the second: '.length, prompt.indexOf(' — Return'))
  // the state is the stdout as bash printed it, nothing trimmed: a space the command printed stays in its last line, which is compared
  captured.stdout = spawnSync('bash', ['-c', command], { encoding: 'utf8' }).stdout
  captured.last = captured.stdout.replace(/\n$/, '').split('\n').pop()
  captured.answer = { state: captured.stdout }
  return { asIs: captured.answer }
}
const V_OK = 'VERDICT matches discrepancies=0 blocking=0', V_BAD = 'VERDICT matches discrepancies=x blocking=0'
const CHANGED_ONE = 'SEAT verify answered=0 asked=1 :: sol=changed(1 paths)'
const verifyLines = (work) => lines(work).filter((l) => l.stage === 'verify')
const onDiskCases = [
  ['a', [V_OK, SOL_ANSWERED, 'script-exit=0'], proofLine(0, 0, V_OK, SOL_ANSWERED),
    (d, w) => verifyLines(w).length === 1 && verifyLines(w)[0].round === 0 && merges(d) === 1 && d.sonnet('verify').length === 0 && d.asked(/Sonnet verifies/).length === 0],
  ['b', [CHANGED_ONE, 'script-exit=3'], proofLine(1, 3, null, CHANGED_ONE),
    (d, w) => verifyLines(w).length === 0 && d.result.stoppedAt === 'verify' && d.result.why === 'the verifier changed the worktree' && d.sonnet('verify').length === 0 && merges(d) === 0],
  ['c', [V_OK, SOL_ANSWERED], proofLine(1, null, V_OK, SOL_ANSWERED),
    (d, w) => verifyLines(w).length === 0 && d.result.stoppedAt === 'verify' && d.result.why === 'Sol completion could not be established' && d.sonnet('verify').length === 0 && merges(d) === 0],
  ['d', [V_OK, SOL_ANSWERED, CHANGED_ONE, 'script-exit=0'], proofLine(1, 0, V_OK, CHANGED_ONE),
    (d, w) => verifyLines(w).length === 0 && d.result.stoppedAt === 'verify' && d.result.why === 'the verifier changed the worktree' && d.sonnet('verify').length === 0],
  ['a malformed final verdict does not reuse an earlier verdict', [V_OK, V_BAD, SOL_ANSWERED, 'script-exit=0'], proofLine(0, 0, null, SOL_ANSWERED),
    // R1 writes Sol's line (its seat answered, its log ended 0) whatever the verdict; the Sonnet verifier then writes its own and the lane merges
    (d, w) => d.result.verify?.why?.[0] === 'Sol answered without a valid VERDICT line' && d.sonnet('verify').length === 1 && d.asked(/Sonnet verifies \(Sol silent\)/).length === 1
      && verifyLines(w).length === 2 && !d.result.stoppedAt && merges(d) === 1],
  ['an answered seat with exit 3 is not recorded', [V_OK, SOL_ANSWERED, 'script-exit=3'], proofLine(1, 3, V_OK, SOL_ANSWERED),
    (d, w) => verifyLines(w).length === 0 && d.result.stoppedAt === 'verify' && d.result.why === 'the verifier changed the worktree' && d.sonnet('verify').length === 0 && merges(d) === 0],
]
const wrongOnDisk = []
for (const [name, logLines, expectedLast, holds] of onDiskCases) {
  const work = disk(`sol-proof-${name.replaceAll(' ', '-')}`), captured = {}
  const d = await runOnDisk(path, work, { approved: true }, { instead: solOnDisk(work, logLines, captured) })
  const held = holds(d, work)
  // the state the run received is bash's stdout as it printed it — nothing trimmed, echo's last newline kept; a stopped run holds it as result.answer
  const asPrinted = captured.answer?.state === captured.stdout && /\n$/.test(captured.stdout ?? '') && (!d.result.stoppedAt || d.result.answer === captured.answer)
  if (captured.last !== expectedLast || !held || !asPrinted) wrongOnDisk.push(`${name}: last=${captured.last} holds=${held} asPrinted=${asPrinted} ${JSON.stringify({ ...JSON.parse(brief(d)), state: stagesOf(work) })}`)
}
check('W4p on disk, the second command run by bash on a fixture log, the job dropping the script\'s printed lines and answering the command\'s stdout as printed (nothing trimmed): its last line is the proof of the log (answered, changed, not ended, a changed seat after an answered one, a malformed last verdict, an answered seat with exit 3); the answered log merges with Sol\'s one verify line and no Sonnet; the malformed last verdict keeps Sol\'s line, falls back to one Sonnet verifier, which writes its own, and merges; the changed, not-ended, changed-after-answered and exit-3 logs write no verify line and stop at verify with no merge',
  wrongOnDisk.length === 0, wrongOnDisk.join(' | '))
// ---- W6: the Haiku verifier beside the Sonnet one
const haikus = (r) => r.asked(/Haiku verifies beside Sonnet/)
const wrote = (p) => (p.match(/echo "(wrote [^"]+)"/) || [])[1]
const w6 = await run({ approved: true, verify: 'haiku-trial' })
const h6 = haikus(w6)[0]
const w6f = await run({ approved: true, verify: 'haiku-trial' }, { verdicts: [BLOCKING] })
const w6lean = await run({ approved: true, verify: 'haiku-trial', rules: 'lean' })
const afterDecider = (r) => haikus(r).every((h) => { const i = r.agents.indexOf(h); return r.agents[i - 1].phase === 'verify' && /Sonnet (re-)?verifies/.test(r.agents[i - 1].label) })
check('W6a haiku-trial: one Haiku agent per round, right after the deciding Sonnet verifier, of agent type general-purpose (project-lane-worker under lean rules, never the command-job type); it removes logs/verify-haiku-r0.md and .json first, writes them, runs no state command and no wait, and the lane merges',
  haikus(w6).length === 1 && h6.model === 'haiku' && h6.phase === 'verify' && h6.agentType === 'general-purpose' && afterDecider(w6) && merges(w6) === 1
  && /remove X:\/work\/L7\/logs\/verify-haiku-r0\.md and X:\/work\/L7\/logs\/verify-haiku-r0\.json if they exist/.test(h6.prompt) && h6.prompt.includes('to X:/work/L7/logs/verify-haiku-r0.json; run no state command')
  && !/lane_state\.py/.test(h6.prompt) && !/main_sync\.sh/.test(h6.prompt) && !/Set «standing»/.test(h6.prompt) && !/Codex Sol/.test(h6.prompt) && h6.prompt.includes('a Sonnet verifier') && h6.prompt.includes(READ_IT)
  && haikus(w6f).length === 2 && afterDecider(w6f) && haikus(w6f)[1].prompt.includes('verify-haiku-r1.json') && haikus(w6lean).length === 1 && haikus(w6lean)[0].agentType === 'project-lane-worker',
  JSON.stringify({ haikus: haikus(w6).length, type: h6?.agentType, fix: haikus(w6f).length, lean: haikus(w6lean).map((a) => a.agentType), tail: h6?.prompt.slice(-300) }))

const SONNET_LIST = [{ claim: 'c1', found: 'f1', file: 'a.cs', severity: 'minor' }, { claim: 'c2', found: 'f2', severity: 'note' }]
const HAIKU_LIST = [{ claim: 'h1', found: 'g1', file: 'b.cs', severity: 'blocking' }, { claim: 'h2', found: 'g2', file: 'a.cs', severity: 'minor' }, { claim: 'h3', found: 'g3', severity: 'note' }]
const w6b = await run({ approved: true, verify: 'haiku-trial' }, { verdict: { ...MATCHES, verdict: 'matches-with-minor-gaps', discrepancies: SONNET_LIST }, haiku: (p) => ({ ...MATCHES, verdict: 'does-not-match', discrepancies: HAIKU_LIST, state: wrote(p) }) })
const e6b = w6b.result.verify?.beside?.[0]
check('W6b result.verify.beside holds both verdicts, both counts and both complete discrepancy lists per round, every field and the order kept: { round 0, sonnet: 2 discrepancies, 0 blocking, haiku: 3, 1 }, the lists deep equal to the inputs',
  w6b.result.verify?.beside?.length === 1 && e6b.round === 0 && e6b.sonnet.verdict === 'matches-with-minor-gaps' && e6b.sonnet.discrepancies === 2 && e6b.sonnet.blocking === 0 && isDeepStrictEqual(e6b.sonnet.discrepancyList, SONNET_LIST)
  && e6b.haiku.verdict === 'does-not-match' && e6b.haiku.discrepancies === 3 && e6b.haiku.blocking === 1 && isDeepStrictEqual(e6b.haiku.discrepancyList, HAIKU_LIST), JSON.stringify(e6b))

const w6c = await run({ approved: true, verify: 'haiku-trial' }, { haiku: (p) => ({ ...BLOCKING, verdict: 'does-not-match', state: wrote(p) }) })
check('W6c the Haiku verifier never decides: Sonnet matches, Haiku does not match with a blocking item — no fix, the lane merges, the entry shows does-not-match 1 1 beside matches',
  fixes(w6c) === 0 && merges(w6c) === 1 && w6c.result.verdict?.verdict === 'matches'
  && same(w6c.result.verify?.beside?.[0]?.haiku, { verdict: 'does-not-match', discrepancies: 1, blocking: 1, discrepancyList: BLOCKING.discrepancies }) && w6c.result.verify?.beside?.[0]?.sonnet?.verdict === 'matches', brief(w6c))

const failing6 = [
  ['an agent that failed', 'throw', /^the agent failed: /],
  ['no answer', null, /^no answer$/],
  ['no JSON file written by this invocation', { ...MATCHES, state: 'the file could not be written' }, /^no X:\/work\/L7\/logs\/verify-haiku-r0\.json of this invocation: /],
  ['an answer not of the VERDICT shape', { verdict: 'matches', state: 'wrote X:/work/L7/logs/verify-haiku-r0.json' }, /^its answer is not the VERDICT shape$/],
]
const notFailed6 = []
for (const [what, answer, why] of failing6) {
  const r = await run({ approved: true, verify: 'haiku-trial' }, { haiku: answer })
  if (!why.test(r.result.verify?.beside?.[0]?.haiku?.failed ?? '') || r.result.verify?.beside?.[0]?.sonnet?.verdict !== 'matches' || merges(r) !== 1 || r.result.stoppedAt || r.result.threw) notFailed6.push(`${what}: ${brief(r)}`)
}
check('W6d a Haiku verifier that failed, gave no answer, wrote no JSON of its own or answered off the VERDICT shape is haiku.failed with the reason, the Sonnet counts stay, and the run reaches merge-in-gate', notFailed6.length === 0, notFailed6.join(' | '))

const seedHaiku = (work) => writeFileSync(`${work}/L7/logs/verify-haiku-r0.json`, JSON.stringify({ ...BLOCKING, verdict: 'does-not-match' }))
const w6e = disk('haiku-seeded-none-written')
seedHaiku(w6e)
const d6e = await runOnDisk(path, w6e, { approved: true, verify: 'haiku-trial' }, { instead: besideOnDisk(null) })
const w6g = disk('haiku-seeded-written')
seedHaiku(w6g)
const d6g = await runOnDisk(path, w6g, { approved: true, verify: 'haiku-trial' }, { instead: besideOnDisk(MATCHES) })
check('W6e on disk: a seeded verify-haiku-r0.json is removed first — this invocation writes none: haiku.failed «of this invocation», nothing compared from the seeded file, the run reaches merge-in-gate with only the Sonnet verify line; the control that writes its own is compared as matches 0 0',
  /of this invocation/.test(d6e.result.verify?.beside?.[0]?.haiku?.failed ?? '') && !existsSync(`${w6e}/L7/logs/verify-haiku-r0.json`) && merges(d6e) === 1
  && same(stagesOf(w6e), ['private-git r0', 'code r0', 'verify r0', 'hunt r0', 'refute r0', 'merge-in-gate r0'])
  && same(d6g.result.verify?.beside?.[0]?.haiku, { verdict: 'matches', discrepancies: 0, blocking: 0, discrepancyList: [] }) && merges(d6g) === 1 && lines(w6g).filter((l) => l.stage === 'verify').length === 1,
  JSON.stringify({ ...JSON.parse(brief(d6e)), state: stagesOf(w6e) }))

const deciders = (r) => r.agents.filter((a) => a.phase === 'verify' && a.model === 'sonnet').map((a) => a.prompt)
const notSame6 = []
for (const [extra, texts] of cases) {
  const plain = await run({ approved: true, verify: 'sonnet', ...extra }, texts), trial = await run({ approved: true, verify: 'haiku-trial', ...extra }, texts)
  if (deciders(plain).length === 0 || !same(deciders(plain), deciders(trial))) notSame6.push(`prompts ${JSON.stringify(extra)}`)
  if (haikus(trial).length !== deciders(trial).length) notSame6.push(`haiku count ${JSON.stringify(extra)}`)
  if (extra.small && !haikus(trial).every((h) => !/Set «standing»/.test(h.prompt) && !h.schema?.required?.includes('standing'))) notSame6.push(`small haiku ${JSON.stringify(extra)}`)
}
check('W6f the deciding Sonnet prompt of a trial run equals the «sonnet» run\'s byte for byte — a run, a fix round, a small run and a small fix round — one Haiku agent per Sonnet one, and in a small run the Haiku one has plain VERDICT and no «standing» sentence', notSame6.length === 0, notSame6.join(' | '))

rmSync(scratch, { recursive: true, force: true })

// ---- W5: the schema file is lane-run.js's VERDICT
const verdictOf = (source) => {
  const m = source.match(/^const VERDICT = (\{.*\})$/m)
  return m ? new Function(`return ${m[1]}`)() : null
}
const inCode = verdictOf(text(path))
const drifted = inCode && JSON.parse(JSON.stringify(inCode).replace('"note"', '"remark"'))
check('W5 verify-verdict.schema.json holds the same keys, types, enums and required lists as lane-run.js\'s VERDICT — and an enum changed in one of them is told apart',
  !!inCode && !!inFile && isDeepStrictEqual(inCode, inFile) && !isDeepStrictEqual(drifted, inFile), JSON.stringify({ inCode, inFile }))

// ---- K1 / K3 / K2: only a blocking item or a surviving in-scope finding starts a fix round, whatever the verdict
const prompts = (r) => r.agents.map((a) => a.prompt)
const reportText = (r) => r.eventJobs.find((e) => /the report/.test(e.label))?.prompt ?? ''
const sev = (severity, n) => Array.from({ length: n }, (_, i) => ({ claim: `c${severity}${i}`, found: 'f', severity }))
const MINOR_NOTE = { ...MATCHES, verdict: 'does-not-match', discrepancies: [{ claim: 'c', found: 'f', severity: 'minor' }, { claim: 'c2', found: 'f2', severity: 'note' }] }
const k1a = await run({ approved: true }, { verdicts: [MINOR_NOTE] })
check('K1a a verdict of does-not-match with only a minor and a note item starts no fix round: no fix agent, the lane merged, fixRounds 0, standing false',
  k1a.result.fixRounds === 0 && k1a.result.standing === false && !prompts(k1a).some((p) => /fix round 1 of at most/.test(p)) && !/^merge-in-gate skipped/.test(String(k1a.result.port)) && merges(k1a) === 1, brief(k1a))
const k1b = await run({ approved: true }, { verdicts: [BLOCKING] })
check('K1b a blocking item with a verdict of matches still starts a fix round', k1b.result.fixRounds >= 1 && prompts(k1b).some((p) => /fix round 1 of at most/.test(p)), brief(k1b))
const k1c = await run({ approved: true, small: true }, { verdicts: [{ ...MATCHES, verdict: 'does-not-match', discrepancies: [{ claim: 'c', found: 'f', severity: 'minor' }] }] })
check('K1c a small run, does-not-match with one minor item: the verifier\'s «standing» (false) equals the run\'s — no stop, no fix', !k1c.result.stoppedAt && k1c.result.fixRounds === 0 && k1c.result.standing === false, brief(k1c))
const k1dVerdict = { ...MATCHES, verdict: 'matches-with-minor-gaps', discrepancies: [...sev('minor', 28), ...sev('note', 12)] }
const k1d = await run({ approved: true }, { verdicts: [k1dVerdict] }), k1dMatches = await run({ approved: true }, { verdicts: [MATCHES] })
check('K1d forty minor and note items of round 0: minorsLeft is [{ round 0, minor 28, note 12, log }], counted from the severities, the report names them; a matching run has none and the report says so',
  isDeepStrictEqual(k1d.result.minorsLeft, [{ round: 0, minor: 28, note: 12, log: 'logs/verify-r0.json' }]) && reportText(k1d).includes('r0 minor=28 note=12 (logs/verify-r0.json)')
  && isDeepStrictEqual(k1dMatches.result.minorsLeft, []) && /for the gate \(rounds accounted for\): none$/m.test(reportText(k1dMatches)), `${JSON.stringify(k1d.result.minorsLeft)} ${reportText(k1d)}`)
const atMerge1 = (data) => ({ ...AT_VERIFY1, spec: 'exit=0', main: 'MAIN OK', next: 'merge-in-gate', last: { ...AT_VERIFY1.last, verify: { round: 1, data }, hunt: { round: 1, data: null }, refute: { round: 1, data: { standing: false, items: [] } }, fix: { round: 1, data: null } } })
const k1e = await run({ approved: true }, { state: atMerge1({ verdict: 'matches-with-minor-gaps', discrepancies: [{ severity: 'minor' }, { severity: 'minor' }, { severity: 'note' }] }) })
check('K1e a run started again at merge-in-gate after round 1: round 1 is counted from the state\'s severities and round 0 is named by its log, never counted',
  !prompts(k1e).some((p) => /You verify a coder's report/.test(p)) && isDeepStrictEqual(k1e.result.minorsLeft, [{ round: 1, minor: 2, note: 1, log: 'logs/verify-r1.json' }])
  && reportText(k1e).includes('r1 minor=2 note=1 (logs/verify-r1.json); round r0 is not counted here: read logs/verify-r0.json'), `${JSON.stringify(k1e.result.minorsLeft)} ${reportText(k1e)}`)
const k1f = await run({ approved: true }, { state: atMerge1({ verdict: 'matches', discrepancies: [] }) })
check('K1f the same state with a round 1 that had no minor or note item: minorsLeft is empty and the report still says round 0 is not counted here',
  isDeepStrictEqual(k1f.result.minorsLeft, []) && /for the gate \(rounds accounted for\): none; round r0 is not counted here: read logs\/verify-r0\.json$/m.test(reportText(k1f)), reportText(k1f))

const squashed = (s) => s.replace(/\s+/g, ' ')
const verifyPrompt = squashed(text(`${dirname(path)}/../../.claude/skills/pipeline-manual/PROMPT_VERIFY.md`))
const onceIn = (hay, needle) => hay.split(needle).length === 2
// a work item (R1): the three blocking kinds; the paper items are notes
const R6_BLOCKING = squashed("`blocking` — the lane must not merge with it. Only these three are blocking: (1) a requirement R<k> of the spec (its amendments win) that the code in the worktree does not meet; (2) a test the COVERAGE table names that does not exist, fails when it is run, does not assert what its Assert cell requires inside the body of the named test, or passes on the lane's baseline where the spec asks for a fail-first run (its `baseline_proof.sh` log names the lane's `baseline.tree` id and the command the spec names, carries only test, check or the spec's fixture files in its `with` list, shows the named test ran, and ends `exit=0`); (3) wrong behaviour — the code does what the spec forbids, or a defect the files show: a crash, a wrong value, data lost, a check skipped. Each is its own blocking discrepancy. Only blocking discrepancies send the lane to a fix round, whatever the verdict. Everything about the report and its proof papers is a `note`, never blocking: a log missing or older than the last source edit, a count or summary line that differs from its log, a `<file>:<line>` the report cites wrongly or not at all, a command written otherwise than the spec writes it, a checkpoint or `baseline_proof.sh` log missing, a fail-first log that names another baseline or command or carries any other file in its `with` list — whatever its exit, a before count of another filter, an UNVERIFIED line with no reason — the gate runs the tests again and reads the notes once. `minor` — a gap that changes nothing a requirement asks for; `note` — a paper item above, or a risk the gate must know of. A minor or a note is never fixed by a fix round: the run's report hands it to the gate.")
const R6_CONFIRMATION = squashed('A claim you checked and found true is counted in `claimsChecked` and never listed: every discrepancy names what is false, missing or at risk. A confirmation, a «verified» line or a remark that asks nothing of the lane or of the gate is not a discrepancy.')
check('K3a PROMPT_VERIFY.md gives K1\'s severities and says a confirmation is never a discrepancy — each once — and no longer calls a note «worth knowing, nothing to fix»',
  onceIn(verifyPrompt, R6_BLOCKING) && onceIn(verifyPrompt, R6_CONFIRMATION) && !verifyPrompt.includes('worth knowing, nothing to fix'), verifyPrompt.slice(0, 400))
const R11_PARAGRAPH = squashed('**A later round.** When the message that sent you here gives the parts «previous blocking items» and «the fix\'s changed lines», check only these: each previous blocking item — fixed, or listed again as a blocking discrepancy; the changed lines — a requirement they break, judged by the spec, and any claim of `code-r0.md` that relies on a changed line (a test whose helper changed), checked again; and the fix report — its claims, and its closing proof run: every log written after its last edit, with the exit and the summary line the report gives. Any other claim of `code-r0.md` is not checked again, and `claimsChecked` counts what you checked. Without those parts, check everything above.')
const k2r = await run({ approved: true, verify: 'sonnet' }, { verdicts: [BLOCKING] })
const k2aRound1 = verifiers(k2r).find((a) => /round 1|re-verifies fix 1/.test(a.label))
check('K2r PROMPT_VERIFY.md holds the later-round paragraph once; the Sonnet verifier\'s brief at round 1 gives no previous-blocking or changed-lines part, so it checks everything',
  onceIn(verifyPrompt, R11_PARAGRAPH) && !!k2aRound1 && !/previous blocking items/.test(k2aRound1.prompt), `${verifiers(k2r).map((a) => a.label)}`)
// A stopped run's result carries no minorsLeft, so the order is pinned in the source: R5 counts a round only once the run took it
const sourceLines = text(path).split('\n').map((l) => l.trim())
const accountedAt = sourceLines.indexOf('accountFor(round, verdict)')
check('K1g a round\'s minor and note items are counted only after the run took its verdict: right after the «standing» consistency check, once (R5)',
  sourceLines.filter((l) => l === 'accountFor(round, verdict)').length === 1 && /^if \(SMALL \? verdict\.standing !== verifyStands\(\)/.test(sourceLines[accountedAt - 1] ?? ''),
  `line ${accountedAt + 1}, the line before it: «${(sourceLines[accountedAt - 1] ?? '').slice(0, 80)}»`)

// ---- W5a, W5b, W5c: Sol's verdict relayed as three counts, and an answered Sol verdict never handed to
// the Sonnet last resort when the run cannot read its keys
const countsKeys = (severities, verdict = 'does-not-match', extra = {}) => `verify-keys=${JSON.stringify({ lane: 7, claimsChecked: 1, verdict, severities, missingFromReport: 0, ...extra })}`
const unreadable = (reason, verdictLine, written = 'written') => `Sol answered (${verdictLine}), but the run could not read its verdict: ${reason} — read logs/verify-r0.json; the state line is ${written}`
const NOT_SHAPE = 'its keys are not the run\'s shape', NOT_FILE = 'the job\'s verdict is not the file\'s'
const solWith = (verdictLine, keys) => ({ state: solLog(SOL_ANSWERED, verdictLine, 0, keys) })
const blockingIn = (v) => (v?.discrepancies ?? []).filter((d) => d.severity === 'blocking').length
const stoppedNoSonnet = (why) => (r) => r.result.stoppedAt === 'verify' && r.result.why === why && r.sonnet('verify').length === 0 && merges(r) === 0 && fixes(r) === 0
const reachedFix = (blockingCount, minor) => (r) => !r.result.stoppedAt && fixes(r) >= 1 && blockingIn(r.result.verdict) === blockingCount && r.sonnet('verify').length === 0
  && isDeepStrictEqual(r.result.minorsLeft?.[0] ?? null, minor ? { round: 0, minor, note: 0, log: 'logs/verify-r0.json' } : null) && (r.result.verify?.by ?? []).every((b) => b === 'sol')
{
  const LINE = 'VERDICT does-not-match discrepancies=3 blocking=2', LINE_9999 = 'VERDICT does-not-match discrepancies=9999 blocking=9999'
  const TWO_ONE = { blocking: 2, minor: 1, note: 0 }
  const LIST = `verify-keys=${JSON.stringify({ lane: 7, claimsChecked: 1, verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }, { severity: 'minor' }, { severity: 'blocking' }], missingFromReport: 0 })}`
  const cases = [
    ['the counts form', solWith(LINE, countsKeys(TWO_ONE)), reachedFix(2, 1)],
    ['the list form', solWith(LINE, LIST), reachedFix(2, 1)],
    ['both forms in one object', solWith(LINE, countsKeys(TWO_ONE, 'does-not-match', { discrepancies: [{ severity: 'blocking' }, { severity: 'minor' }, { severity: 'blocking' }] })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE))],
    ['a count of -1', solWith(LINE, countsKeys({ blocking: -1, minor: 0, note: 0 })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE))],
    ['a count of 1.5', solWith(LINE, countsKeys({ blocking: 1.5, minor: 0, note: 0 })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE))],
    ['a count of 10,001', solWith(LINE, countsKeys({ blocking: 10001, minor: 0, note: 0 })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE))],
    ['9,999 blocking', solWith(LINE_9999, countsKeys({ blocking: 9999, minor: 0, note: 0 })), reachedFix(9999, 0)],
    ['10,000 blocking', solWith(LINE_9999, countsKeys({ blocking: 10000, minor: 0, note: 0 })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE_9999))],
    ['9,999 blocking and 1 minor', solWith(LINE_9999, countsKeys({ blocking: 9999, minor: 1, note: 0 })), stoppedNoSonnet(unreadable(NOT_SHAPE, LINE_9999))],
  ]
  const wrong = []
  for (const [what, answer, holds] of cases) {
    const r = await run({ approved: true }, { solVerify: answer })
    if (!holds(r)) wrong.push(`${what}: ${JSON.stringify({ s: r.result.stoppedAt, w: r.result.why, fixes: fixes(r), blocking: blockingIn(r.result.verdict), minors: r.result.minorsLeft, by: r.result.verify?.by, sonnet: r.sonnet('verify').length })}`)
  }
  const r = await run({ approved: true }, { state: { ...AT_VERIFY0, spec: 'exit=0', main: 'MAIN OK' } })
  if (!(job(r)[0]?.prompt ?? '').includes('"X:/work/L7" keys verify 0 --counts;')) wrong.push('the Sol job does not print keys verify 0 --counts')
  if (!(r.asked(/checks the status/)[0]?.prompt ?? '').includes('"X:/work/L7" read --brief --counts)')) wrong.push('the status job does not run read --brief --counts')
  const readme = text(`${dirname(path)}/README.md`).split('\n')
  for (const row of ['| `lane_state.py` |', '| `lane-run.js` |']) if (!readme.some((l) => l.startsWith(row) && l.includes('--counts'))) wrong.push(`README's row ${row} does not name --counts`)
  check('W5a Sol\'s keys in the counts form (2 blocking, 1 minor) and in the list form each reach fix with 2 blocking and minorsLeft minor 1; both forms in one object and counts of -1, 1.5 and 10,001 stop at verify with no Sonnet; 9,999 blocking counts reach fix with 9,999 blocking, 10,000 and 9,999 + 1 stop with «its keys are not the run\'s shape»; the Sol job prints keys verify 0 --counts, the status job runs read --brief --counts, and README\'s two rows name --counts',
    wrong.length === 0, wrong.join(' | '))
}
{
  const L12 = 'VERDICT does-not-match discrepancies=12 blocking=12', MATCHES_LINE = 'VERDICT matches discrepancies=0 blocking=0'
  const NO_KEYS = solLog(SOL_ANSWERED, L12, 0, null)
  const MISMATCHED = countsKeys({ blocking: 3, minor: 1, note: 0 })
  const cases = [
    ['verify-keys=none', {}, solWith(L12, 'verify-keys=none'), stoppedNoSonnet(unreadable('its verdict file is not there', L12))],
    ['verify-keys=over 3127 bytes', {}, solWith(L12, 'verify-keys=over 3127 bytes'), stoppedNoSonnet(unreadable('its keys are over the relay\'s cap', L12))],
    ['verify-keys={}', {}, solWith(L12, 'verify-keys={}'), stoppedNoSonnet(unreadable(NOT_SHAPE, L12))],
    ['no keys line in either field or «state»', {}, { state: NO_KEYS }, stoppedNoSonnet(unreadable(NOT_SHAPE, L12))],
    ['verify-keys={"lane":1, with no usable «state» copy', {}, { state: NO_KEYS, keys: 'verify-keys={"lane":1,' }, stoppedNoSonnet(unreadable(NOT_SHAPE, L12))],
    ['verify-keys={} with state-exit=1', { unrecorded: ['verify'] }, solWith(L12, 'verify-keys={}'), stoppedNoSonnet(unreadable(NOT_SHAPE, L12, 'not written'))],
    ['verify-keys={} with a matching VERDICT line', {}, solWith(MATCHES_LINE, 'verify-keys={}'), stoppedNoSonnet(unreadable(NOT_SHAPE, MATCHES_LINE))],
    ['the verdict differs', {}, solWith('VERDICT matches-with-minor-gaps discrepancies=4 blocking=3', MISMATCHED), stoppedNoSonnet(NOT_FILE)],
    ['the total differs', {}, solWith('VERDICT does-not-match discrepancies=5 blocking=3', MISMATCHED), stoppedNoSonnet(NOT_FILE)],
    ['the blocking count differs', {}, solWith('VERDICT does-not-match discrepancies=4 blocking=2', MISMATCHED), stoppedNoSonnet(NOT_FILE)],
  ]
  const wrong = []
  for (const [what, texts, answer, holds] of cases) {
    const r = await run({ approved: true }, { ...texts, solVerify: answer })
    if (!holds(r)) wrong.push(`${what}: ${JSON.stringify({ s: r.result.stoppedAt, w: r.result.why, sonnet: r.sonnet('verify').length, merges: merges(r) })}`)
  }
  for (const [what, log] of [...lastResortCases.map(([w, l]) => [w, l]), ['refused', REFUSED.state]]) {
    const r = await run({ approved: true }, { solVerify: { state: log } })
    if (r.sonnet('verify').length !== 1 || r.result.stoppedAt) wrong.push(`W3a's ${what}: ${JSON.stringify({ s: r.result.stoppedAt, w: r.result.why, sonnet: r.sonnet('verify').length })}`)
  }
  check('W5b an answered Sol with a valid VERDICT line whose keys the run cannot read — none, over the cap, {}, no keys line, a broken one — stops at verify with «Sol answered (<the VERDICT line>), but the run could not read its verdict: <reason> — read logs/verify-r0.json; the state line is written|not written» as its state-exit says, no Sonnet asked; each one-field mismatch of counts against the VERDICT line stops with «the job\'s verdict is not the file\'s»; W3a\'s silent, refused, not-asked, missing-SEAT, malformed-SEAT and no-valid-VERDICT answers each ask the Sonnet verifier exactly once',
    wrong.length === 0, wrong.join(' | '))
}
{
  const EARLIER = proofLine(0, 0, V0, 'SEAT verify answered=1 asked=1 :: sol=answered(100s)')
  const reply = (selected) => `round: Codex Sol 6.2 verifies the report\r\n${V0}\n${SOL_ANSWERED}\r\nscript-exit=0\nRUN DONE\r\n${EARLIER}\r\n${K0}\n${selected}\r\n`
  const ZERO = reply(PROOF_OK), ONE = reply(proofLine(1, 0, V0, SOL_ANSWERED))
  const at = ZERO.lastIndexOf('state-exit=0') + 'state-exit='.length
  const flipped = `${ZERO.slice(0, at)}1${ZERO.slice(at + 1)}`
  const returned = async (answer, texts = {}) => {
    let writes = 0
    const r = await run({ approved: true }, { ...texts, solVerify: answer, onWrite: (command) => { if (command.stage === 'verify') writes++ } })
    return { r, writes, given: job(r)[0]?.returned }
  }
  const wrong = []
  const asString = await returned(ZERO, { unrecorded: ['verify'] }), asObject = await returned({ state: ZERO }, { unrecorded: ['verify'] })
  const kept = await returned(ZERO), nonzero = await returned(ONE)
  const differing = typeof asString.given === 'string' && asString.given.length === ZERO.length ? [...ZERO].map((c, i) => (c === asString.given[i] ? -1 : i)).filter((i) => i >= 0) : null
  if (asString.writes !== 1 || asString.given !== flipped || !same(differing, [at]) || !stoppedNoSonnet('the state line was not written')(asString.r)) wrong.push(`the string, unrecorded: ${JSON.stringify({ writes: asString.writes, differing, s: asString.r.result.stoppedAt, w: asString.r.result.why })}`)
  if (asObject.writes !== 1 || asObject.given?.state !== flipped || !stoppedNoSonnet('the state line was not written')(asObject.r)) wrong.push(`the object, unrecorded: ${JSON.stringify({ writes: asObject.writes, s: asObject.r.result.stoppedAt, w: asObject.r.result.why })}`)
  if (kept.writes !== 1 || kept.given !== ZERO) wrong.push(`the string, recorded: ${JSON.stringify({ writes: kept.writes, same: kept.given === ZERO })}`)
  if (nonzero.writes !== 0 || nonzero.given !== ONE) wrong.push(`the string whose selected proof says state-exit=1: ${JSON.stringify({ writes: nonzero.writes, same: nonzero.given === ONE })}`)
  check('W5c the stub\'s Sol-verify branch reads a string answer as { state }: with the record unrecorded, the string and the object each call the record once, relay state-exit=1 in the selected (last) proof — the string differing from its input at that digit alone, LF and CRLF ends kept — and stop with «the state line was not written»; recorded, the string is returned byte for byte; a string whose selected proof already says state-exit=1 makes no record call and is returned byte for byte',
    wrong.length === 0, wrong.join(' | '))
}

// ---- K2a–K2h: the refute judges the verifier's blocking items too — a verifier item it refutes starts no fix and
// reaches the gate in `findings`; one it leaves standing goes to the fixer whatever its inScope; a triage that misses one stops the run at
// refute; a small run and a hunt by the last resort keep every blocking item standing, unrefuted
const count = (r, label) => r.asked(label).length
const eq = isDeepStrictEqual
const refuteBrief = (r) => r.agents.find((a) => a.phase === 'refute')?.prompt || ''
const fixBrief = (r) => r.agents.find((a) => a.phase === 'fix')?.prompt || ''
const verifyItem = (index, refuted, severity, inScope = true, title = 'c') => ({ source: 'verify', index, title, verdict: { refuted, severity, inScope, reason: 'r' } })
const TWO_BLOCKING = { lane: 7, claimsChecked: 2, discrepancies: [{ claim: 'c1', found: 'f', severity: 'blocking' }, { claim: 'c2', found: 'f', severity: 'blocking' }], missingFromReport: [], verdict: 'does-not-match' }
const ALL_SILENT = 'SEAT hunt answered=0 asked=2 :: glm=silent(no answer) ; qwen=silent(no answer)\nscript-exit=0\nRUN DONE'

const k2a = await run({ approved: true }, { verdicts: [BLOCKING], triage: { items: [verifyItem(1, true, 'note')] } })
check('K2a one blocking item that the refute refutes (a paper item, severity note): no fix agent, the merge-in-gate job asked, fixRounds 0, standing false, and the refuted item in the result\'s findings for the gate',
  count(k2a, /Opus fixes/) === 0 && count(k2a, /runs merge-in-gate/) === 1 && k2a.result.fixRounds === 0 && k2a.result.standing === false && k2a.result.findings.some((f) => f.source === 'verify' && f.index === 1 && f.verdict.refuted === true),
  brief(k2a))

const k2b = await run({ approved: true }, { verdicts: [BLOCKING], rawRefuteRounds: [0], triages: [{ items: [verifyItem(1, false, 'high', false)] }, { items: [] }] })
check('K2b one blocking item the refute leaves standing with inScope false: a fix of round 1 starts before any merge-in-gate job, and its brief names the refute file of round 0 and the item\'s index',
  k2b.result.fixRounds >= 1 && k2b.phases.indexOf('fix') < k2b.phases.indexOf('merge-in-gate') && prompts(k2b).some((p) => /fix round 1 of at most \d/.test(p) && p.includes('X:/work/L7/logs/refute-r0.json') && p.includes('index')),
  brief(k2b))

const k2c = await run({ approved: true }, { verdicts: [BLOCKING], rawRefuteRounds: [0], triage: { items: [{ source: 'glm', title: 'f', verdict: { refuted: true, severity: 'low', inScope: true, reason: 'r' } }] } })
const k2cNoLine = await run({ approved: true }, { verdicts: [BLOCKING], rawRefuteRounds: [0], unrecorded: ['refute'], triage: { items: [{ source: 'glm', title: 'f', verdict: { refuted: true, severity: 'low', inScope: true, reason: 'r' } }] } })
check('K2c a refute that judges only a hunt finding beside one blocking item — once with its state line, once without — stops the run at refute for the item it did not judge, naming expected and got; no fix and no merge-in-gate',
  k2c.result.stoppedAt === 'refute' && /did not judge every blocking item of the verifier/.test(k2c.result.why) && k2cNoLine.result.stoppedAt === 'refute' && /expected .* got/.test(k2cNoLine.result.why) && count(k2c, /Opus fixes/) === 0 && count(k2c, /runs merge-in-gate/) === 0,
  `${brief(k2c)} ${brief(k2cNoLine)}`)

const k2dBlocking = await run({ approved: true }, { verdicts: [BLOCKING] })
const k2dClean = await run({ approved: true }, {})
{
  const pb = refuteBrief(k2dBlocking), pc = refuteBrief(k2dClean)
  check('K2d the refute brief of a round with a blocking item names the verify file and says a verifier item stands when unsure, and that a passing run does not rebut a wrong-assertion or baseline claim; the brief of a round with none holds neither',
    pb.includes('when you are unsure, refuted=false') && pb.includes('X:/work/L7/logs/verify-r0.json') && pb.includes('it does not rebut a claim that the test asserts the wrong thing, passes on the lane') && !pc.includes('when you are unsure, refuted=false') && !pc.includes('X:/work/L7/logs/verify-r0.json'),
    `${pb.slice(0, 900)} || ${pc.slice(0, 300)}`)
}

const k2e = await run({ approved: true, small: true }, { verdicts: [BLOCKING] })
check('K2e a small run with one blocking item: fix round 1 and no refute agent — the item stands unrefuted',
  k2e.result.fixRounds === 1 && count(k2e, /checks each/) === 0, brief(k2e))

const k2f = await run({ approved: true }, { verdicts: [BLOCKING], hunt: ALL_SILENT })
{
  const pf = fixBrief(k2f)
  check('K2f every free hunter silent (the last resort hunts) with one blocking item: no refute agent and fix round 1, whose brief asks for every blocking discrepancy of the verify file and reads no refute file of that round',
    k2f.result.fixRounds === 1 && count(k2f, /checks each/) === 0 && pf.includes('every blocking discrepancy of that file') && pf.includes('do not read a refute file of that round'),
    `${brief(k2f)} ${pf.slice(0, 600)}`)
}

const k2g = await run({ approved: true }, { verdicts: [TWO_BLOCKING], rawRefuteRounds: [0], triages: [{ items: [verifyItem(1, true, 'note', true, 'c1'), verifyItem(2, false, 'high', true, 'c2')] }, { items: [] }] })
check('K2g round 0 refutes index 1 and leaves index 2 standing, round 1 verifies clean: one fix, one merge, and verifyRefuted holds round 0\'s index 1 with its claim',
  count(k2g, /Opus fixes/) === 1 && count(k2g, /runs merge-in-gate/) === 1 && eq(k2g.result.verifyRefuted, [{ round: 0, index: 1, title: 'c1' }]),
  `${brief(k2g)} ${JSON.stringify(k2g.result.verifyRefuted)}`)

const k2h = await run({ approved: true }, { verdicts: [BLOCKING], rawRefuteRounds: [0], triage: { items: [{ source: 'verify', index: 1, title: 'c', verdict: { refuted: false, severity: 'note', inScope: true, reason: 'r' } }] } })
check('K2h a verifier item left standing with severity note is no decision: the run stops at refute, no fix and no merge-in-gate',
  k2h.result.stoppedAt === 'refute' && count(k2h, /Opus fixes/) === 0 && count(k2h, /runs merge-in-gate/) === 0, brief(k2h))

// ---- K2i–K2l: Sol's verdict reaches the run as three counts, which carry no position, so the live check takes a
// refute's verifier indexes by count and shape — whole, distinct, within the verdict's total, as many as its blocking items — and the
// exact positions are `lane_state.py done refute`'s (K2n on disk, lane-state's R3238b); a refute whose «items» is no list is no decision;
// the stub uses a triage's verifier items as written; a REPLAN back to a round's verify forgets what the run refuted in that round
const NOTE_THEN_BLOCK = { lane: 7, claimsChecked: 2, discrepancies: [{ claim: 'n', found: 'f', severity: 'note' }, { claim: 'b', found: 'f', severity: 'blocking' }], missingFromReport: [], verdict: 'does-not-match' }
const COUNT_RANGE = /did not judge every blocking item of the verifier: expected 1 whole, distinct index\(es\) from 1 to 2 got /
{
  const wrong = []
  const stoppedAtRefute = (r, why) => r.result.stoppedAt === 'refute' && why.test(r.result.why || '') && fixes(r) === 0 && merges(r) === 0
  for (const [what, indexes] of [['two indexes for one blocking item', [1, 2]], ['an index of 1.5', [1.5]], ['an index past the total', [3]], ['an index of 0', [0]], ['an index given as text', ['2']]]) {
    const r = await run({ approved: true }, { verdicts: [NOTE_THEN_BLOCK], rawRefuteRounds: [0], triage: { items: indexes.map((i) => verifyItem(i, false, 'high')) } })
    if (!stoppedAtRefute(r, COUNT_RANGE)) wrong.push(`${what}: ${brief(r)}`)
  }
  const twice = await run({ approved: true }, { verdicts: [TWO_BLOCKING], rawRefuteRounds: [0], triage: { items: [verifyItem(2, false, 'high'), verifyItem(2, false, 'high')] } })
  if (!stoppedAtRefute(twice, /did not judge every blocking item of the verifier: expected 2 whole, distinct index\(es\) from 1 to 2 got \[2,2\]/)) wrong.push(`the same index twice: ${brief(twice)}`)
  const k2iRight = await run({ approved: true }, { verdicts: [NOTE_THEN_BLOCK], rawRefuteRounds: [0], triages: [{ items: [verifyItem(2, false, 'high')] }, { items: [] }] })
  if (k2iRight.result.stoppedAt || k2iRight.result.threw || count(k2iRight, /Opus fixes/) !== 1) wrong.push(`one whole index within the total: ${brief(k2iRight)}`)
  check('K2i Sol\'s verdict relayed as counts (a note and one blocking item): a refute giving two indexes, an index of 1.5, past the total, of 0 or given as text — and, beside two blocking items, the same index twice — stops the run at refute naming the count and the range expected, no fix and no merge; one whole index within the total reaches fix round 1',
    wrong.length === 0, wrong.join(' | '))
}

const NOTE_ONLY = { lane: 7, claimsChecked: 1, discrepancies: [{ claim: 'n', found: 'f', severity: 'note' }], missingFromReport: [], verdict: 'matches' }
const k2j = await run({ approved: true }, { verdicts: [NOTE_ONLY], rawRefuteRounds: [0], standing: { refute: false }, triage: { items: {} } })
check('K2j a verdict with no blocking item and a refute whose «items» is an object, not a list: the run stops at refute (no throw), no fix and no merge',
  !k2j.result.threw && k2j.result.stoppedAt === 'refute' && count(k2j, /Opus fixes/) === 0 && count(k2j, /runs merge-in-gate/) === 0, brief(k2j))

const k2k = await run({ approved: true }, { triage: { items: [verifyItem(1, true, 'note')] } })
check('K2k a clean verdict and a stubbed triage holding a verifier item (no rawRefuteRounds): the stub hands it as written and the run stops at refute, no merge',
  k2k.result.stoppedAt === 'refute' && /did not judge every blocking item of the verifier/.test(k2k.result.why) && count(k2k, /runs merge-in-gate/) === 0, brief(k2k))

const k2l = await run({ approved: true }, { verdicts: [BLOCKING, BLOCKING], ports: [{ asIs: `REPLAN ${JSON.stringify(AT_VERIFY0)}` }], triages: [{ items: [verifyItem(1, true, 'note', true, 'old')] }, { items: [verifyItem(1, true, 'note', true, 'new')] }] })
check('K2l round 0 refutes the verifier\'s item as «old», the merge job answers REPLAN back to verify r0, and the second refute refutes it as «new»: verifyRefuted holds round 0\'s index 1 once, titled «new»',
  !k2l.result.stoppedAt && count(k2l, /runs merge-in-gate/) === 2 && eq(k2l.result.verifyRefuted, [{ round: 0, index: 1, title: 'new' }]), `${brief(k2l)} ${JSON.stringify(k2l.result.verifyRefuted)}`)

// ---- K2m, K2n, K2p: a list-form verdict (the Sonnet verifier's) gives the blocking positions, so the run holds a
// refute's indexes to them exactly and names both when they differ; with the counts form, the refuter's own state write holds them: on
// disk, a refute that judges index 1 of a verify file whose blocker stands at 2 passes the run's count check, `lane_state.py done refute`
// refuses it (exit 2, no line) and the run stops at refute for the line it did not get — the same refute judging index 2 is written and
// reaches fix; a start at refute whose state holds the counts form is judged by count; a triage whose «items» is no list is answered as
// it is, never a throw of the stub
const k2m = await run({ approved: true, verify: 'sonnet' }, { verdicts: [NOTE_THEN_BLOCK], rawRefuteRounds: [0], triage: { items: [verifyItem(1, false, 'high')] } })
check('K2m the Sonnet verifier\'s list with a note at position 1 and the blocker at 2, a refute judging index 1: the run stops at refute naming the expected positions [2] and got [1], no fix and no merge',
  k2m.result.stoppedAt === 'refute' && (k2m.result.why || '').includes('expected [2] got [1]') && count(k2m, /Opus fixes/) === 0 && count(k2m, /runs merge-in-gate/) === 0, brief(k2m))

{
  // the verify file Sol wrote holds the note first and the blocker second; its counts line gives the run one note and one blocking item
  const onDisk = async (name, index) => {
    const work = disk(name)
    const r = await runOnDisk(path, work, { approved: true }, {
      verdicts: [NOTE_THEN_BLOCK], rawRefuteRounds: [0], triages: [{ items: [verifyItem(index, false, 'high')] }, { items: [] }],
      instead: (prompt, opts) => { if (/checks each/.test(opts.label || '')) writeFileSync(`${work}/L7/logs/verify-r0.json`, JSON.stringify(NOTE_THEN_BLOCK)) },
    })
    return { r, refuteLines: lines(work).filter((l) => l.stage === 'refute').length }
  }
  const wrongAt = await onDisk('k2n-wrong-position', 1), rightAt = await onDisk('k2n-right-position', 2)
  const said = String(wrongAt.r.result.answer?.state ?? '')
  check('K2n on disk, Sol\'s counts with the blocker at position 2 of its verify file: a refute judging index 1 passes the run\'s count check, lane_state.py done refute refuses it («expected [2] got [1]: nothing written», no refute line) and the run stops at refute for the missing line, no fix and no merge; judging index 2, the line is written and fix round 1 starts',
    wrongAt.r.result.stoppedAt === 'refute' && wrongAt.r.result.why === 'the refuter did not end with its state line' && said.includes('expected [2] got [1]: nothing written') && wrongAt.refuteLines === 0
    && fixes(wrongAt.r) === 0 && merges(wrongAt.r) === 0 && rightAt.refuteLines >= 1 && !rightAt.r.result.stoppedAt && fixes(rightAt.r) === 1,
    `${brief(wrongAt.r)} «${said.slice(0, 300)}» ${brief(rightAt.r)}`)
}

const NOTE_BLOCK_COUNTS = { verdict: 'does-not-match', severities: { blocking: 1, minor: 0, note: 1 } }
const atRefute = (data) => ({ state: { next: 'refute', round: 0, fixRounds: 0, last: { ...AT_VERIFY0.last, verify: { round: 0, data }, hunt: { round: 0, data: {} } }, missing: [], spec: 'exit=0', main: 'MAIN OK' } })
const k2p = await run({ approved: true }, atRefute(NOTE_BLOCK_COUNTS))
check('K2p a start at refute r0 whose state holds the counts form (one note, one blocking item): the stub\'s refute fills one verifier item, the run accepts it by count — the refute agent asked once and fix round 1 reached with no stop',
  !k2p.result.stoppedAt && !k2p.result.refused && !k2p.result.threw && count(k2p, /checks each/) >= 1 && count(k2p, /Opus fixes/) === 1, brief(k2p))

const k2o = await run({ approved: true }, { verdicts: [BLOCKING], rawRefuteRounds: [0], triage: { items: {} } })
check('K2o a blocking verdict and a raw triage whose «items» is an object, with no «standing» given: the stub answers it (no throw) and the run stops at refute for the item it did not judge, no fix and no merge',
  !k2o.result.threw && k2o.result.stoppedAt === 'refute' && /did not judge every blocking item of the verifier/.test(k2o.result.why || '') && count(k2o, /Opus fixes/) === 0 && count(k2o, /runs merge-in-gate/) === 0, brief(k2o))

done()
