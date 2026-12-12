// The kit's check of the models of the code and fix agents in tools/pipeline/lane-run.js (Lane 745, a work item: Opus fixes — the lead,
// 2026-11-19; it replaces Lane 700's T2 trial, a work item, whose CODER came from LANE_CODER. the lead, 2026-12-02: Opus codes every lane
// at medium effort, in place of a work item's Sonnet):
// node lane-run-coder.check.mjs <path to lane-run.js>
// The stub harness (lane_run_harness.mjs) fills the template as lane-run-seats.check.mjs does — FREE_SEATS on, its default — and
// runs it with stubbed agents: no model is called, no script is run. Four scenarios, each with the same stubbed answers:
// «code-fix-report» — the verifier blocks round 0, so the run asks a coder and a fixer, then merges and reports — «stopped-run» —
// the same, but the fixer comes back without its state line, so the run returns through stop() before any fix round is counted —
// «stopped-after-fix» — a fix round ran and the next verify comes back without its state line, so stop() is entered with fixRounds > 0 —
// and «no-fix» — nothing stands, so no fixer is asked.
// The template runs from this check's own copy under $PIPELINE_WORK/checks-work/lane-run-coder/, which counts each entry to stop()
// and each execution of phase('report') — the shared harness counts nothing (A5).
// C1 (R9; 2026-12-02): every code agent is an Opus agent at medium effort and every fix agent an Opus agent. C2: every other agent's (phase, model), in order, is
// the list the unmodified template gave. C4 (R4): the result's `coder` is opus on both return paths, and `fixer` is opus exactly when
// a fix round ran (fixRounds > 0) and absent otherwise. C5 (A9, R3): every code agent's label is «Lane <n> codes (opus) <rows>».
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { load, run, checker, BLOCKING } from './lane_run_harness.mjs'

const file = process.argv[2]
if (!file) { console.log('FAIL C0 — usage: node lane-run-coder.check.mjs <path to lane-run.js>'); process.exit(1) }
if (!process.env.PIPELINE_WORK) { console.log('FAIL C0 — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
const scratch = `${process.env.PIPELINE_WORK.replaceAll('\\', '/')}/checks-work/lane-run-coder`
rmSync(scratch, { recursive: true, force: true })
mkdirSync(scratch, { recursive: true })
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

// The counted copy: the template with one counter at the entry of stop() and one before phase('report'); each anchor must be there
// exactly once, or the counts would say nothing (C4 then fails).
const COUNTS = '__laneRunCoderCounts'
const STOP = 'const stop = (stage, why, answer) => ({'
const REPORT = "phase('report')"
const source = readFileSync(file, 'utf8')
const counted = source.split(STOP).length === 2 && source.split(REPORT).length === 2
const copy = `${scratch}/lane-run-counted.js`
writeFileSync(copy, source.replace(STOP, `const stop = (stage, why, answer) => (globalThis.${COUNTS}.stops++, {`).replace(REPORT, `globalThis.${COUNTS}.reports++; ${REPORT}`))

const SCENARIOS = {
  'code-fix-report': { verdicts: [BLOCKING] },
  'stopped-run': { verdicts: [BLOCKING], unrecorded: ['fix'] },
  'stopped-after-fix': { verdicts: [BLOCKING, BLOCKING], unrecorded: ['verify@1'] },
  'no-fix': {},
}
const go = async (scenario) => {
  globalThis[COUNTS] = { stops: 0, reports: 0 }
  const r = await run(load(copy, 'X:/work', '', 'on'), { approved: true }, SCENARIOS[scenario])
  return { ...r, counts: { ...globalThis[COUNTS] } }
}
const CODING = ['code', 'fix']
const coding = (r) => r.agents.filter((a) => CODING.includes(a.phase))
const others = (r) => r.agents.filter((a) => !CODING.includes(a.phase)).map((a) => [a.phase, a.model])
const brief = (r) => JSON.stringify({ agents: r.agents.map((a) => [a.phase, a.model, a.label]), stoppedAt: r.result.stoppedAt, refused: r.result.refused, coder: r.result.coder, fixer: r.result.fixer, fixRounds: r.result.fixRounds, counts: r.counts, threw: r.result.threw })
// A4: the (phase, model) of every agent outside code and fix, in order, that the unmodified template (GATE130's lane-run.js, before
// Lane 700) gave through «code-fix-report» — logs/a4-baseline.log of that lane — but for the verify agent.
// a work item: the verify agent of a run started without verify is Codex Sol's Haiku job, so its model is haiku.
const UNMODIFIED_OTHERS = [['check-status', 'haiku'], ['private-git', 'haiku'], ['verify', 'haiku'], ['hunt', 'sonnet'], ['hunt', 'haiku'], ['refute', 'sonnet'], ['verify', 'haiku'], ['hunt', 'sonnet'], ['hunt', 'haiku'], ['refute', 'sonnet'], ['merge-in-gate', 'haiku']]

const reported = await go('code-fix-report')
const stopped = await go('stopped-run')
const stoppedAfterFix = await go('stopped-after-fix')
const clean = await go('no-fix')
check('C1 through code-fix-report: at least one code and one fix agent, every code agent an Opus agent at medium effort and every fix agent an Opus agent',
  reported.agents.some((a) => a.phase === 'code') && reported.agents.some((a) => a.phase === 'fix')
  && reported.agents.filter((a) => a.phase === 'code').every((a) => a.model === 'opus' && a.effort === 'medium') && reported.agents.filter((a) => a.phase === 'fix').every((a) => a.model === 'opus'), brief(reported))

check('C2 through code-fix-report: every other agent\'s (phase, model), in order, is the list the unmodified template gave',
  same(others(reported), UNMODIFIED_OTHERS), brief(reported))

const NAMED = 'Lane 7 codes (opus) '
check('C5 through code-fix-report: at least one code agent, every one labelled «Lane <n> codes (opus) <rows>» (lane 7, no rows in the harness)',
  coding(reported).some((a) => a.phase === 'code') && coding(reported).filter((a) => a.phase === 'code').every((a) => a.label === NAMED), brief(reported))

check('C4 the result names its coder on both return paths, and its fixer only when a fix round ran: through code-fix-report the report phase runs once, stop() 0 times, coder is opus and fixer is opus with fixRounds above 0; through stopped-run stop() runs once, the report phase 0 times, stoppedAt is there, coder is opus and there is no fixer key (no fix round was counted); through no-fix, fixRounds is 0, coder is opus and there is no fixer key',
  counted
  && reported.counts.reports === 1 && reported.counts.stops === 0 && !('stoppedAt' in reported.result) && reported.result.coder === 'opus' && reported.result.fixRounds > 0 && reported.result.fixer === 'opus'
  && stopped.counts.stops === 1 && stopped.counts.reports === 0 && 'stoppedAt' in stopped.result && stopped.result.coder === 'opus' && !('fixer' in stopped.result)
  && stoppedAfterFix.counts.stops === 1 && stoppedAfterFix.counts.reports === 0 && 'stoppedAt' in stoppedAfterFix.result && stoppedAfterFix.result.fixRounds > 0 && stoppedAfterFix.result.fixer === 'opus'
  && clean.counts.reports === 1 && clean.result.fixRounds === 0 && clean.result.coder === 'opus' && !('fixer' in clean.result),
  `counted copy: ${counted} | report ${brief(reported)} | stopped ${brief(stopped)} | stopped-after-fix ${brief(stoppedAfterFix)} | no-fix ${brief(clean)}`)

done()
