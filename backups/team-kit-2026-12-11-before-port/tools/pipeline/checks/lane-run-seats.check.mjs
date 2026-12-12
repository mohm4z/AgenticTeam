// The kit's check of the hunt seat in tools/pipeline/lane-run.js (Lane 202's check, TSK-27, rewritten by Lane 225 for TSK-29 — the
// argue seat left the run): node lane-run-seats.check.mjs <path to lane-run.js>
// The stub harness (lane_run_harness.mjs): no model is called. The free hunt's agent answers with the SEAT line each case gives; the
// check counts the Sonnet last-resort agents and reads the results. Prints one line per case, PASS or FAIL, and exits 1 when any fails.
// J4–J12 run the workflow filled with FREE_SEATS 'on' (the harness's default); J13–J17, R7h, R7l and R7m with 'postponed' (Lane 278);
// J18 and J19 (Lane 2555, a work item) the hunt job's schema and its two relayed fields, in both.
import { readFileSync } from 'node:fs'
import { dirname } from 'node:path'
import { load, run as runBody, checker, BLOCKING } from './lane_run_harness.mjs'

const body = load(process.argv[2])
const run = (args, texts) => runBody(body, args, texts)
const { check, done } = checker()

const HUNT = (a, k) => `SEAT hunt answered=${a} asked=${k} :: glm=silent(x) ; qwen=silent(y)\nscript-exit=0\nRUN DONE`
const seatOf = (text) => (text.match(/SEAT [^\n]*/) || [null])[0]
const all = []
const brief = (r) => JSON.stringify({ sonnetHunt: r.sonnet('hunt').map((a) => a.label), refutes: r.agents.filter((a) => a.phase === 'refute').length, seats: r.result.seats, hunt: r.result.hunt && r.result.hunt.sonnetHunt, stoppedAt: r.result.stoppedAt, threw: r.result.threw })
const merges = (r) => r.asked(/runs merge-in-gate/).length

const j4 = await run({ approved: true }, { hunt: HUNT(0, 2) }); all.push(j4)
const lr = j4.lastResort('hunt')[0]
check('J4 free hunt answered=0 asked=2: exactly one more agent — sonnet, phase hunt — on the worktree; its findings are in the result, marked, no Sonnet refutes them (no refute agent at all), and the lane still merges',
  j4.sonnet('hunt').length === 2 && j4.lastResort('hunt').length === 1 && lr?.label === 'Lane 7 Sonnet hunts the real files, the last resort'
  && lr.prompt.includes('X:/lanes/L7') && lr.prompt.includes('X:/work/L7/hunt/PROMPT_HUNT.md') && lr.prompt.includes('X:/work/L7/hunt/HUNT-sonnet.md') && lr.prompt.includes('X:/work/L7/SPEC.md') && lr.prompt.includes(seatOf(HUNT(0, 2)))
  && typeof j4.result.hunt?.sonnetHunt === 'string' && j4.result.hunt.sonnetHunt.startsWith('source: sonnet (last resort)') && j4.result.hunt.sonnetHunt.includes('SONNET-ANSWER-hunt')
  && j4.agents.filter((a) => a.phase === 'refute').length === 0 && !j4.phases.includes('refute') && JSON.stringify(j4.result.findings) === '[]' && JSON.stringify(j4.result.fixed) === '[]' && merges(j4) === 1, brief(j4))

const free4 = j4.asked(/hunt \(Haiku runs them\)/)[0]
check('J4b the round\'s state line is then the last resort\'s, not the free hunt\'s job\'s: the job writes none when every hunter asked was silent (its command says so), and the last resort writes the seat\'s line, lastResort and standing false',
  /grep -qE '\^SEAT hunt answered=0 asked=\[1-9\]' "X:\/work\/L7\/logs\/hunt-r0\.md" && echo "[^"]*" \|\| python "\/lane_state\.py" "X:\/work\/L7" done hunt 0 > \/dev\/null 2>&1; rc=\$\?;/.test(free4?.prompt || '')
  && (lr?.prompt || '').includes(`done hunt 0 '${JSON.stringify({ seat: seatOf(HUNT(0, 2)), lastResort: true, standing: false })}'`), JSON.stringify({ free: free4?.prompt.match(/grep -qE[^—]*/)?.[0], lastResort: lr?.prompt.match(/done hunt 0[^—]*/)?.[0] }))

const j4b = await run({ approved: true }, { hunt: HUNT(0, 2), verdicts: [BLOCKING] }); all.push(j4b)
check('J4c the last resort hunted and the verifier\'s verdict stands: its state line says standing true, and the lane goes to the fix with no refute between',
  (j4b.lastResort('hunt')[0]?.prompt || '').includes('"lastResort":true,"standing":true}') && j4b.asked(/Opus fixes/).length === 1 && j4b.agents.findIndex((a) => /Opus fixes/.test(a.label)) === j4b.agents.findIndex((a) => /last resort/.test(a.label)) + 1, brief(j4b))

const j5 = await run({ approved: true }, { hunt: HUNT(1, 2) }); all.push(j5)
check('J5 free hunt answered=1: no Sonnet hunt (only the excerpt chooser is a Sonnet agent of the hunt), the refute runs, sonnetHunt null',
  j5.sonnet('hunt').length === 1 && j5.lastResort('hunt').length === 0 && j5.agents.filter((a) => a.phase === 'refute').length === 1 && j5.result.hunt?.sonnetHunt === null, brief(j5))

const j6 = await run({ approved: true, small: true }, { hunt: HUNT(0, 2) }); all.push(j6)
check('J6 small: no last resort, no agent in hunt or refute, seats.hunt null',
  !j6.agents.some((a) => ['hunt', 'refute'].includes(a.phase)) && j6.result.seats?.hunt === null, brief(j6))

check('J7 the result\'s seats.hunt equals the SEAT line given, and seats holds no other seat',
  j4.result.seats?.hunt === seatOf(HUNT(0, 2)) && j5.result.seats?.hunt === seatOf(HUNT(1, 2)) && JSON.stringify(Object.keys(j5.result.seats || {})) === '["hunt"]', brief(j4) + ' ' + brief(j5))

const j9 = await run({ approved: true }, { hunt: 'SEAT hunt answered=0 asked=0 :: glm=not-asked(no excerpt) ; qwen=not-asked(no excerpt)\nno excerpt — free hunt skipped\nRUN DONE' }); all.push(j9)
const j9b = await run({ approved: true }, { hunt: 'SEAT hunt answered=0 asked=1 :: glm=not-asked(the boundary refused the spec) ; qwen=silent(no answer in 600 s)\nRUN DONE' }); all.push(j9b)
const j9c = await run({ approved: true }, { hunt: 'the script failed\nRUN DONE' }); all.push(j9c)
check('J9 the hunt: answered=0 asked=0 (skipped) → no Sonnet hunt; answered=0 asked=1 with one not-asked → exactly one; no SEAT line → none, seats.hunt null — and each run goes on to merge-in-gate',
  j9.lastResort('hunt').length === 0 && j9b.lastResort('hunt').length === 1 && j9c.lastResort('hunt').length === 0 && j9c.result.seats?.hunt === null && [j9, j9b, j9c].every((r) => merges(r) === 1), brief(j9) + ' ' + brief(j9b) + ' ' + brief(j9c))

const freeHunt = j5.asked(/hunt \(Haiku runs them\)/)[0]
check('J11 what the hunt\'s runner does: free_hunt.sh on the lane and its worktree through run_wait.sh, its log logs/hunt-r0.md, its printed log and seat line read back, up to 12 minutes, label «GLM and Qwen hunt»',
  !!freeHunt && freeHunt.prompt.includes('/run_wait.sh" start "X:/work/L7/logs/hunt-r0.md" "/free_hunt.sh" L7 "X:/lanes/L7"')
  && freeHunt.prompt.includes('up to 12 minutes') && freeHunt.label === 'Lane 7 GLM and Qwen hunt (Haiku runs them)' && freeHunt.model === 'haiku', JSON.stringify({ hunt: freeHunt?.prompt.match(/HUNT-[\w-]+\.md/g), label: freeHunt?.label }))

const j12 = await run({ approved: true }, { verdicts: [BLOCKING], hunt: HUNT(1, 2) }); all.push(j12)
check('J12 after a fix the hunt runs again on the fixed tree, in its own round: a second excerpt, a second free hunt whose log is logs/hunt-r1.md, a second refute told to read it',
  j12.asked(/hunt \(Haiku runs them\)/).length === 2 && !!j12.asked(/hunt \(Haiku runs them\)/)[1]?.prompt.includes('X:/work/L7/logs/hunt-r1.md') && j12.asked(/free-hunt finding/)[1]?.prompt.includes('X:/work/L7/logs/hunt-r1.md') && !!j12.asked(/chooses the hunt excerpt/)[1]?.prompt.includes('fix-r1.md'), brief(j12))

// ---- Lane 278: the free models postponed — the workflow filled with FREE_SEATS 'postponed'; Codex Sol 6.2 hunts the real files
const bodySol = load(process.argv[2], 'X:/work', '', 'postponed')
const runSol = (args, texts) => runBody(bodySol, args, texts)
const POSTPONED = 'not-asked(postponed by the lead, 2026-11-02)'
const SOL = (a, k, sol) => `SEAT hunt answered=${a} asked=${k} :: sol=${sol} ; glm=${POSTPONED} ; qwen=${POSTPONED}\nscript-exit=0\nRUN DONE`
const solJobs = (r) => r.asked(/Sol hunts the real files \(Haiku runs it\)/)
// R7h: the ambient environment says on; the filled constant decides
process.env.FREE_SEATS = 'on'
const j13 = await runSol({ approved: true }, { hunt: SOL(1, 1, 'answered(300s)') }); all.push(j13)
delete process.env.FREE_SEATS
const sol13 = solJobs(j13)[0]
check('J13 postponed: no excerpt agent (excerpt null); one Haiku job, «Lane 7 Sol hunts the real files (Haiku runs it)», runs hunt-sol.sh on the lane and its worktree through run_wait.sh with its log logs/hunt-r0.md, up to 12 minutes, and prints its seat line; free_hunt.sh is not named',
  j13.asked(/chooses the hunt excerpt/).length === 0 && j13.result.hunt?.excerpt === null && solJobs(j13).length === 1 && sol13.model === 'haiku' && sol13.label === 'Lane 7 Sol hunts the real files (Haiku runs it)'
  && sol13.prompt.includes('/run_wait.sh" start "X:/work/L7/logs/hunt-r0.md" "/hunt-sol.sh" L7 "X:/lanes/L7"') && sol13.prompt.includes('up to 12 minutes')
  && !sol13.prompt.includes('free_hunt.sh') && j13.asked(/GLM and Qwen hunt/).length === 0, brief(j13) + ' ' + JSON.stringify({ label: sol13?.label, prompt: sol13?.prompt.slice(0, 600) }))

const free5 = j5.asked(/hunt \(Haiku runs them\)/)[0]
check('R7h the filled constant decides the hunt\'s mode, never the ambient environment: filled postponed under an ambient FREE_SEATS=on, hunt-sol.sh is launched with FREE_SEATS=postponed; filled on with the variable unset, free_hunt.sh with FREE_SEATS=on',
  /FREE_SEATS=postponed bash "\/run_wait\.sh" start "X:\/work\/L7\/logs\/hunt-r0\.md" "\/hunt-sol\.sh"/.test(sol13?.prompt || '') && /FREE_SEATS=on bash "\/run_wait\.sh" start "X:\/work\/L7\/logs\/hunt-r0\.md" "\/free_hunt\.sh"/.test(free5?.prompt || ''),
  JSON.stringify({ sol: sol13?.prompt.match(/rm -f[^—]*/)?.[0], free: free5?.prompt.match(/rm -f[^—]*/)?.[0] }))

check('J13b postponed: the Sol job writes no state line while no hunter answered (answered=0 with any asked: the last resort writes it, or the run stops at the hunt), and the state line otherwise',
  /grep -qE '\^SEAT hunt answered=0 asked=' "X:\/work\/L7\/logs\/hunt-r0\.md" && echo "[^"]*" \|\| python "\/lane_state\.py" "X:\/work\/L7" done hunt 0 > \/dev\/null 2>&1; rc=\$\?;/.test(sol13?.prompt || ''), sol13?.prompt.match(/grep -qE[^—]*/)?.[0])

const j14 = await runSol({ approved: true }, { hunt: SOL(0, 1, 'silent(exit 3)') }); all.push(j14)
check('J14 postponed, Sol silent (answered=0 asked=1): exactly one Sonnet last-resort agent on the real files, with today\'s state line; no refute; the lane merges',
  j14.lastResort('hunt').length === 1 && j14.sonnet('hunt').length === 1 && j14.agents.filter((a) => a.phase === 'refute').length === 0
  && (j14.lastResort('hunt')[0]?.prompt || '').includes(`done hunt 0 '${JSON.stringify({ seat: seatOf(SOL(0, 1, 'silent(exit 3)')), lastResort: true, standing: false })}'`) && merges(j14) === 1, brief(j14))

const j15 = await runSol({ approved: true }, { hunt: SOL(1, 1, 'answered(300s)') }); all.push(j15)
const refute15 = j15.agents.filter((a) => a.phase === 'refute')
check('J15 postponed, Sol answered (answered=1 asked=1): no last resort; one Sonnet refute, «Lane 7 Sonnet checks each Sol hunt finding», told Sol hunted the real files and to read HUNT-sol.md and the printed log, with the same refute rule',
  j15.lastResort('hunt').length === 0 && refute15.length === 1 && refute15[0].model === 'sonnet' && refute15[0].label === 'Lane 7 Sonnet checks each Sol hunt finding'
  && refute15[0].prompt.includes('X:/work/L7/hunt/HUNT-sol.md') && refute15[0].prompt.includes('X:/work/L7/logs/hunt-r0.md') && refute15[0].prompt.includes('real files')
  && refute15[0].prompt.includes('default to refuted when unsure') && !refute15[0].prompt.includes('HUNT-glm.md') && j15.result.seats?.hunt === seatOf(SOL(1, 1, 'answered(300s)')) && merges(j15) === 1, brief(j15))

const j16 = await runBody(load(process.argv[2], 'X:/work', '', 'bogus'), { approved: true }, {})
const j16e = await runBody(load(process.argv[2], 'X:/work', '', ''), { approved: true }, {})
check('J16 a workflow whose FREE_SEATS is neither on nor postponed (bogus, or left empty) is refused before any agent, the check-status job included',
  typeof j16.result.refused === 'string' && j16.result.refused.includes('bogus') && j16.agents.length === 0 && typeof j16e.result.refused === 'string' && j16e.agents.length === 0, JSON.stringify({ bogus: j16.result, empty: j16e.result, agents: j16.agents.length + j16e.agents.length }))

const j17 = await runSol({ approved: true }, { verdicts: [BLOCKING], hunt: SOL(1, 1, 'answered(300s)') }); all.push(j17)
check('J17 postponed, after a fix the Sol hunt runs again on the fixed tree, in its own round: a second Sol job whose log is logs/hunt-r1.md, a second refute told to read it, and still no excerpt agent',
  solJobs(j17).length === 2 && solJobs(j17)[1].prompt.includes('X:/work/L7/logs/hunt-r1.md') && !!j17.asked(/Sol hunt finding/)[1]?.prompt.includes('X:/work/L7/logs/hunt-r1.md') && j17.asked(/chooses the hunt excerpt/).length === 0, brief(j17))

const r7l = await runSol({ approved: true }, { hunt: SOL(0, 0, 'not-asked(codex.exe not found)') }); all.push(r7l)
check('R7l postponed, no hunter asked (answered=0 asked=0 — codex.exe not found): the run stops at the hunt, naming the seat line, and asks no last resort, no refute, no fix and no merge-in-gate',
  r7l.result.stoppedAt === 'hunt' && String(r7l.result.why).includes('no hunter was asked') && String(r7l.result.why).includes(seatOf(SOL(0, 0, 'not-asked(codex.exe not found)')))
  && r7l.lastResort('hunt').length === 0 && r7l.agents.filter((a) => a.phase === 'refute').length === 0 && r7l.asked(/Opus fixes/).length === 0 && merges(r7l) === 0, brief(r7l) + ' ' + JSON.stringify(r7l.result.why))

// R7m: a refusal detail is Codex's own log text, so the counts are read from the head of the SEAT line only
const R7M = SOL(0, 1, 'silent(12 refused: ERROR: insufficient balance, answered=0 asked=0 is all it says)')
const r7m = await runSol({ approved: true }, { hunt: R7M }); all.push(r7m)
check('R7m postponed, Sol silent (answered=0 asked=1) with «answered=0 asked=0» inside its refusal detail: no stop at the hunt — the Sonnet last resort hunts once and the lane merges',
  r7m.result.stoppedAt === undefined && r7m.lastResort('hunt').length === 1 && r7m.result.seats?.hunt === seatOf(R7M) && merges(r7m) === 1, brief(r7m) + ' ' + JSON.stringify(r7m.result.why))

const opus = all.flatMap((r) => r.agents).filter((a) => ['hunt', 'refute'].includes(a.phase) && a.model === 'opus')
check('J8 no agent of phase hunt or refute is an Opus agent, in any of the runs above', opus.length === 0 && all.every((r) => r.agents.length > 3), JSON.stringify(opus.map((a) => a.label)))

// ---- Lane 2555: the hunt job relays its seat and state-exit lines in «seat» and «proof», so a job that folds «state» never stops the hunt
const PROOF_LINE = readFileSync(process.argv[2], 'utf8').match(/const PROOF_LINE = '([^']*)'/)[1].replaceAll('\\\\', '\\')
const README_ROW = readFileSync(`${dirname(process.argv[2])}/README.md`, 'utf8').split('\n').find((l) => l.startsWith('| `lane-run.js` |')) ?? ''
const solHunt = solJobs(j15)[0], freeHuntJob = j5.asked(/GLM and Qwen hunt \(Haiku runs them\)/)[0]
const huntSchema = solHunt?.schema ?? {}, seatPattern = new RegExp(huntSchema.properties?.seat?.pattern ?? '(?!)')
const SEAT1 = 'SEAT hunt answered=1 asked=1 :: sol=answered(228s)'
const seatSamples = { accepted: ['hunt-seat=none', `hunt-seat=${SEAT1}`, 'hunt-seat='], rejected: [`the hunt ran: ${SEAT1} hunt-seat=${SEAT1} state-exit=0`, 'hunt-seat=x\ny'] }
check('J18 the hunt job\'s schema, the same in the Sol and the free-model branch: state, seat and proof required, nothing else allowed, proof the verify job\'s PROOF_LINE, seat one line with its prefix; both briefs ask for the two fields, the Sol hold for the schema\'s keys, and README.md\'s lane-run.js row names «seat» and «proof»',
  !!solHunt && !!freeHuntJob && JSON.stringify(huntSchema) === JSON.stringify(freeHuntJob.schema) && JSON.stringify(huntSchema.required) === JSON.stringify(['state', 'seat', 'proof']) && huntSchema.additionalProperties === false
  && huntSchema.properties?.proof?.pattern === PROOF_LINE && seatSamples.accepted.every((s) => seatPattern.test(s)) && seatSamples.rejected.every((s) => !seatPattern.test(s))
  && [solHunt, freeHuntJob].every((a) => a.prompt.includes('in «seat» the one line') && a.prompt.includes('in «proof» the one line')) && solHunt.prompt.includes('return the schema\'s keys with «state» set to that last line')
  && README_ROW.includes('«seat»') && README_ROW.includes('«proof»'), JSON.stringify({ schema: huntSchema, free: freeHuntJob?.schema, proof: PROOF_LINE }))

// one run whose hunt job answers `given`: what the stub returned at the agent() boundary, and the primary hunt's state-line writes (the
// last resort's write, which carries lastResort, not counted), and the fixture's serialization taken before the run, so a stub that
// repairs the fixture in place is caught; `throws` makes that job's agent() fail after the stub was asked
const huntCase = async (sol, given, throws = null) => {
  const captured = [], writes = [], before = JSON.stringify(given)
  const base = sol ? bodySol : body
  const wrapped = (args, agent, phase) => base(args, async (prompt, opts) => {
    const got = await agent(prompt, opts)
    if (!/\(Haiku runs (them|it)\)/.test(opts?.label || '')) return got
    if (throws) throw throws
    captured.push(got)
    return got
  }, phase)
  const r = await runBody(wrapped, { approved: true }, { hunt: given, onWrite: (c) => writes.push(c) })
  return { r, captured, before, huntWrites: writes.filter((c) => c.stage === 'hunt' && !c.data?.lastResort).length }
}
const FOLDED = `the hunt ran: ${SEAT1} script-exit=0 RUN DONE hunt-seat=${SEAT1} state-exit=0`
const UNFOLDED = `${SEAT1}\nscript-exit=0\nRUN DONE\nhunt-seat=${SEAT1}\nstate-exit=0`
const RECORDED = `${SEAT1}\nscript-exit=0\nRUN DONE\nstate: hunt r0 done\nhunt-seat=${SEAT1}\nstate-exit=0`
const SEAT_FIELD = `hunt-seat=${SEAT1}`, SILENT1 = 'SEAT hunt answered=0 asked=1 :: sol=silent(exit 3)', NOT_ASKED = 'SEAT hunt answered=0 asked=0 :: sol=not-asked(codex.exe not found)'
const A = { state: FOLDED, seat: SEAT_FIELD, proof: 'state-exit=0' }
const refutes = (r) => r.agents.filter((a) => a.phase === 'refute').length
const huntStop = (r, why) => r.result.stoppedAt === 'hunt' && r.result.why === why && refutes(r) === 0
const unchanged = (c) => c.captured.length === 1 && c.captured[0] === c.given && JSON.stringify(c.captured[0]) === c.before
const goesOn = (c, seat) => c.r.result.stoppedAt === undefined && refutes(c.r) === 1 && c.r.lastResort('hunt').length === 0 && c.r.result.seats?.hunt === seat
const THROWN = new Error(`subagent completed without calling StructuredOutput${' x'.repeat(150)}`)
const cases = [
  ['(a) Sol, folded state, whole fields', true, A, (c) => goesOn(c, SEAT1) && unchanged(c) && c.captured[0].state === FOLDED],
  ['(b) folded state, no fields: today\'s stop', true, { state: FOLDED }, (c) => huntStop(c.r, 'the state line was not written') && c.captured[0]?.state === FOLDED && !('seat' in c.captured[0]) && !('proof' in c.captured[0])],
  ['(b2) folded state, proof only', true, { state: FOLDED, proof: 'state-exit=0' }, (c) => goesOn(c, null)],
  ['(c) a blank seat field', true, { state: UNFOLDED, seat: 'hunt-seat=', proof: 'state-exit=0' }, (c) => goesOn(c, SEAT1) && unchanged(c)],
  ['(c) a two-line seat field', true, { state: UNFOLDED, seat: 'hunt-seat=SEAT hunt answered=0 asked=1 :: sol=silent\ny', proof: 'state-exit=0' }, (c) => goesOn(c, SEAT1) && unchanged(c)],
  ['(c) a reworded proof field', true, { state: UNFOLDED, seat: SEAT_FIELD, proof: 'state-exit=0 (see above)' }, (c) => goesOn(c, SEAT1) && unchanged(c)],
  ['(d) proof 1 beside a recorded state ending 0', true, { state: RECORDED, seat: SEAT_FIELD, proof: 'state-exit=1' }, (c) => huntStop(c.r, 'the state line was not written')],
  ['(d2) the recorded state, proof omitted', true, { state: RECORDED, seat: SEAT_FIELD }, (c) => refutes(c.r) === 1 && c.r.result.stoppedAt === undefined],
  ['(d3) only the record\'s line, proof omitted', true, { state: 'state: hunt r0 done', seat: SEAT_FIELD }, (c) => refutes(c.r) === 1 && c.r.result.stoppedAt === undefined],
  ['(d4) the record\'s line then state-exit=1, proof omitted', true, { state: 'state: hunt r0 done\nstate-exit=1', seat: SEAT_FIELD }, (c) => refutes(c.r) === 1 && c.r.result.stoppedAt === undefined],
  ['(d5) the record\'s line then state-exit=1, a reworded proof', true, { state: 'state: hunt r0 done\nstate-exit=1', seat: SEAT_FIELD, proof: 'state-exit=0 (see above)' }, (c) => refutes(c.r) === 1 && c.r.result.stoppedAt === undefined],
  ['(e) Sol silent, the seat only in the field', true, { state: `no hunter answered: ${SILENT1} script-exit=0 RUN DONE hunt-seat=${SILENT1} state-exit=0`, seat: `hunt-seat=${SILENT1}`, proof: 'state-exit=0' }, (c) => c.r.lastResort('hunt').length === 1 && c.huntWrites === 0],
  ['(e2) a silent raw line in state, the field answered', true, { state: 'SEAT hunt answered=0 asked=1 :: sol=silent', seat: SEAT_FIELD, proof: 'state-exit=0' }, (c) => c.huntWrites === 0 && goesOn(c, SEAT1)],
  ['(f) nothing asked, the seat only in the field', true, { state: `the hunt asked no model: ${NOT_ASKED} script-exit=0 RUN DONE hunt-seat=${NOT_ASKED} state-exit=0`, seat: `hunt-seat=${NOT_ASKED}`, proof: 'state-exit=0' }, (c) => String(c.r.result.why).startsWith('no hunter was asked: SEAT hunt answered=0 asked=0') && c.huntWrites === 0 && refutes(c.r) === 0],
  ['(g) a hold line with blank fields', true, { state: 'HOLD TIMEOUT after 180 minutes', seat: 'hunt-seat=', proof: 'state-exit=' }, (c) => c.r.result.why === 'held past 180 minutes by the main branch sync'],
  ['(g2) a wait failure with blank fields', true, { state: 'the lane\'s state was not read', seat: 'hunt-seat=', proof: 'state-exit=' }, (c) => c.r.result.why === 'main_sync.sh wait ended without GO: the lane\'s state was not read'],
  ['(g3) a hold line with whole fields', true, { state: 'HOLD TIMEOUT after 180 minutes', seat: SEAT_FIELD, proof: 'state-exit=0' }, (c) => c.r.result.why === 'held past 180 minutes by the main branch sync' && c.r.lastResort('hunt').length === 0 && refutes(c.r) === 0],
  ['(c4) folded state, whole seat, a reworded proof', true, { state: FOLDED, seat: SEAT_FIELD, proof: 'state-exit=0 (see above)' }, (c) => huntStop(c.r, 'the state line was not written') && c.captured[0]?.proof === 'state-exit=0 (see above)'],
  ['(c5) proof omitted, a reworded state-exit line', true, { state: `hunt-seat=${SEAT1}\nstate-exit=0 (see above)`, seat: SEAT_FIELD }, (c) => huntStop(c.r, 'the state line was not written')],
  ['(c6) the whole seat field wins over the state\'s', true, { state: 'hunt-seat=SEAT hunt answered=1 asked=1 :: sol=answered(999s)\nstate-exit=0', seat: SEAT_FIELD, proof: 'state-exit=0 (see above)' }, (c) => goesOn(c, SEAT1)],
  ['(c7) a two-line silent seat field beside an answered state', true, { state: `${SEAT1}\nhunt-seat=${SEAT1}\nstate-exit=0`, seat: 'hunt-seat=SEAT hunt answered=0 asked=1 :: sol=silent\nextra' }, (c) => unchanged(c) && c.huntWrites === 1 && goesOn(c, SEAT1)],
  ['(c8) a state seat line holding a CR', true, { state: 'hunt-seat=SEAT hunt answered=0 asked=1 :: sol=silent\rextra\nstate-exit=0', proof: 'state-exit=0' }, (c) => goesOn(c, null)],
  ['(c9) a state seat line ending CRLF', true, { state: `hunt-seat=${SEAT1}\r\nstate-exit=0`, proof: 'state-exit=0' }, (c) => goesOn(c, SEAT1)],
  ['(c10) a silent seat text after a bare CR is no line of its own for grep', true, { state: 'prose\rSEAT hunt answered=0 asked=1 :: sol=silent', proof: 'state-exit=0' }, (c) => unchanged(c) && c.huntWrites === 1 && goesOn(c, null)],
  ['(j) a stale earlier state-exit=0, proof omitted', true, { state: 'state-exit=0\nstate-exit=1', seat: SEAT_FIELD }, (c) => huntStop(c.r, 'the state line was not written')],
  ['(i) the free-model branch, case (a)\'s answer', false, A, (c) => goesOn(c, SEAT1)],
]
const wrong19 = []
for (const [what, sol, given, holds] of cases) {
  const c = { ...(await huntCase(sol, given)), given }
  if (!holds(c)) wrong19.push(`${what}: ${brief(c.r)} why ${JSON.stringify(c.r.result.why)} writes ${c.huntWrites}`)
}
const stopsCleanly = (r, error) => huntStop(r, 'the hunt job did not return its relay') && r.result.answer === error.message.slice(0, 200) && r.result.answer.length <= 200
  && r.asked(/fixes/).length === 0 && merges(r) === 0 && r.result.threw === undefined && r.result.round === 0
for (const [what, error] of [['(h) a reply the schema rejected', THROWN], ['(h2) a cancelled job', new Error('cancelled')]]) {
  const c = await huntCase(true, A, error)
  if (!stopsCleanly(c.r, error)) wrong19.push(`${what}: ${brief(c.r)} why ${JSON.stringify(c.r.result.why)} answer ${JSON.stringify(c.r.result.answer)}`)
}
check('J19 the hunt job\'s two fields: a whole field decides, a missing or malformed one falls back to the last «state» line by the same test, a hold line still stops the run, the stub returns an object answer unchanged, and a job that throws stops the run cleanly at the hunt',
  wrong19.length === 0, wrong19.join(' | '))

done()
