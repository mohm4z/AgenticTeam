// The kit's check of what tools/pipeline/lane-run.js does when something fails:
// node lane-run-failed.check.mjs <path to lane-run.js>
// The stub harness (lane_run_harness.mjs): no model is called. F-cases — a seat script that stopped on a missing input is an
// error the result's `failed` names, and the run goes on. S-cases — «done» means the stage succeeded: a stage whose agent came
// back without its state line, a merge that failed or is not proved, a «standing» that is not the run's, a state that was not
// read or names a missing log, each end the run there, named, with no later stage asked.
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { load, run as runBody, checker, FRESH, MATCHES, BLOCKING } from './lane_run_harness.mjs'

const body = load(process.argv[2])
const run = (args, texts) => runBody(body, args, texts)
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

const ERR = (seat, labels, reason) => `SEAT ${seat} answered=0 asked=0 :: ${labels.map((l) => `${l}=not-asked(error: ${reason})`).join(' ; ')}`
const HUNT_ERR = ERR('hunt', ['glm', 'qwen'], 'no SPEC.md')
const HUNT_OK = 'SEAT hunt answered=2 asked=2 :: glm=answered(120s) ; qwen=answered(200s)'
const brief = (r) => JSON.stringify({ failed: r.result.failed, seats: r.result.seats, skipped: r.result.skipped, stoppedAt: r.result.stoppedAt, why: r.result.why, refused: r.result.refused, threw: r.result.threw, agents: r.agents.map((a) => a.phase) })
const merges = (r) => r.asked(/runs merge-in-gate/).length
const stageAgents = (r) => r.agents.slice(1).map((a) => a.phase)

const f3 = await run({ approved: true }, { hunt: `no SPEC.md in X:/work/L7\n${HUNT_ERR}\nscript-exit=1\nRUN DONE` })
check('F3 the free hunt stopped on a missing input: no Sonnet hunt, the result\'s failed is [hunt], seats.hunt is the line, the refute and merge-in-gate are still asked',
  f3.lastResort('hunt').length === 0 && same(f3.result.failed, ['hunt']) && f3.result.seats?.hunt === HUNT_ERR && merges(f3) === 1 && f3.result.hunt?.sonnetHunt === null, brief(f3))

const f4 = await run({ approved: true }, { hunt: `${HUNT_OK}\nRUN DONE` })
check('F4 both hunters answered: failed is []', same(f4.result.failed, []) && f4.result.seats?.hunt === HUNT_OK, brief(f4))

const f5 = await run({ approved: true, small: true }, { hunt: HUNT_ERR })
check('F5 small: failed is [], skipped is [hunt, refute], no seat is read', same(f5.result.failed, []) && same(f5.result.skipped, ['hunt', 'refute']) && f5.result.seats?.hunt === null, brief(f5))

const f6 = await run({ approved: true }, { hunt: 'the script died\nscript-exit=137\nRUN DONE' })
check('F6 no SEAT line at all (the script died): failed is [], seats.hunt null, no Sonnet hunt — the log is Claude\'s to read — and the run goes on',
  same(f6.result.failed, []) && f6.result.seats?.hunt === null && f6.lastResort('hunt').length === 0 && merges(f6) === 1, brief(f6))

// ---- a stage that did not succeed is not done: the run ends there
const ORDER = ['private-git', 'code', 'verify', 'hunt', 'refute', 'merge-in-gate']
const bad = []
for (const stage of ORDER) {
  const r = await run({ approved: true }, { unrecorded: [stage] })
  const last = stageAgents(r).at(-1)
  if (r.result.stoppedAt !== stage || !r.result.why || r.result.round !== 0 || last !== stage || 'port' in r.result || r.phases.includes('report')) bad.push(`${stage}: ${brief(r)}`)
}
check('S1 an agent of any stage — private-git, code, verify, hunt, refute, merge-in-gate — that comes back without its state line: the run ends there with { stoppedAt: that stage, round, why, answer }, asks no later stage and gives no report', bad.length === 0, bad.join(' | '))

const s2 = await run({ approved: true }, { verdicts: [BLOCKING], unrecorded: ['fix'] })
check('S2 the same for a fix: { stoppedAt: fix, round 1 }, and no verify after it', s2.result.stoppedAt === 'fix' && s2.result.round === 1 && stageAgents(s2).at(-1) === 'fix' && s2.asked(/verif/).length === 1, brief(s2))

const s3 = await run({ approved: true }, { port: 'paths 6, conflicts 2\n  markers: a.cs\nconflict-marker files: 1\nexit=1\nscript-exit=0\nRUN DONE', unrecorded: ['merge-in-gate'] }) // a failed merge writes no state line: only then does the stop stand on the log alone
check('S3 a merge command that fails — port_locked.sh printed exit=1, and run_wait.sh\'s «script-exit=0» is not read as its success: { stoppedAt: merge-in-gate } naming port_locked.sh, the log as the answer, no report',
  s3.result.stoppedAt === 'merge-in-gate' && /port_locked\.sh/.test(s3.result.why || '') && String(s3.result.answer).includes('conflicts 2') && !('port' in s3.result) && !('standing' in s3.result), brief(s3))

const s4 = await run({ approved: true }, { unrecorded: ['merge-in-gate'] })
const merge = s4.asked(/runs merge-in-gate/)[0]
check('S4 a merge whose script ended exit=0 and whose state line was not written (verify_port.py not clean): { stoppedAt: merge-in-gate }, why says the merge is not proved; the job\'s second command runs export_hunt_patches.sh, verify_port.py on the gate into logs/verify-port-r0.log, then the state command — in that order',
  s4.result.stoppedAt === 'merge-in-gate' && /not proved/.test(s4.result.why || '')
  && /bash "\/export_hunt_patches\.sh" 7; python "\/verify_port\.py" "X:\/lanes\/GATE9" "X:\/work\/L7\.patch" > "X:\/work\/L7\/logs\/verify-port-r0\.log" 2>&1; [^;]*; python "\/lane_state\.py" "X:\/work\/L7" done merge-in-gate 0 '\{"gate":"GATE9"\}'/.test(merge?.prompt || ''), brief(s4) + ' ' + (merge?.prompt.match(/the second: [^—]*/)?.[0] || ''))

const s5 = await run({ approved: true }, { standing: { refute: true } })
// the Sonnet verifier's «standing» (a run started with verify: 'sonnet'; Sol's job answers through the script's VERDICT line, which has none)
const s5b = await run({ approved: true, small: true, verify: 'sonnet' }, { standing: { verify: true } })
const s5c = await run({ approved: true, verify: 'sonnet' }, { verdict: { ...MATCHES, standing: false } })
check('S5 a «standing» that is not the run\'s own: the refuter\'s true with nothing standing, a small run\'s verifier\'s true on a clean verdict, a full run\'s verifier that stores one at all — each ends the run at that stage, named, with no merge',
  s5.result.stoppedAt === 'refute' && s5b.result.stoppedAt === 'verify' && s5c.result.stoppedAt === 'verify' && [s5, s5b, s5c].every((r) => /standing/.test(r.result.why || '') && merges(r) === 0), brief(s5) + ' ' + brief(s5b) + ' ' + brief(s5c))

const s6 = await run({ approved: true }, { state: { ...FRESH, next: 'code', last: { 'private-git': { round: 0, data: {} } }, missing: ['logs/private-git-r0.md'] } })
const s6b = [await run({ approved: true }, { state: null }), await run({ approved: true }, { state: { ...FRESH, next: 'argue' } }), await run({ approved: true }, { state: 'lanes status: nothing runs' })]
check('S6 a log of a finished stage that is gone: { refused: missing log <its path> } and no other agent is asked; a state that was not read (no object, a stage that is none, a text) is refused the same way',
  same(s6.result, { refused: 'missing log X:/work/L7/logs/private-git-r0.md', rules: 'full' }) && s6.agents.length === 1 && s6b.every((r) => r.result.refused === 'the lane\'s state was not read' && r.agents.length === 1 && same(r.phases, ['check-status'])), brief(s6) + ' ' + s6b.map(brief).join(' '))

const s7 = await run({ approved: true, small: true }, { state: { ...FRESH, next: 'hunt', last: { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null }, verify: { round: 0, data: MATCHES } } } })
check('S7 a small run started on a state that goes on at hunt is refused: a small run has no hunt', /small run/.test(s7.result.refused || '') && s7.agents.length === 1, brief(s7))

// ---- S8: the run takes the lane's state from the status job's printed «lane-state=» line, and from nothing else — an
// answer without a whole line, a state lane_state.py could not print, and a report no merge or spent fix rounds stand behind are refused
const NOT_READ = 'the lane\'s state was not read'
const base = { 'private-git': { round: 0, data: {} }, code: { round: 0, data: null } }
const stateOf = (next, round, fixRounds, last, missing = []) => ({ next, round, fixRounds, last, missing })
const raw = (state, tail = ['spec=exit=0', 'main=MAIN OK']) => [`lane-state=${JSON.stringify(state)}`, ...tail].join('\n')
const ask = (answer) => run({ approved: true }, { state: answer })
const unread = (r) => r.result.refused === NOT_READ && r.agents.length === 1
const five = (({ spec, main, ...rest }) => rest)(FRESH)
const detail = (rs) => rs.map(brief).join(' | ')
const allOf = async (answers, ok) => { const rs = []; for (const a of answers) rs.push(await ask(a)); return { rs, ok: rs.every(ok) } }
const refusedAs = (r, text) => r.result.refused === text && r.agents.length === 1
const logPath = (stage, r) => `X:/work/L7/logs/${stage}-r${r}.json`

const s8a = await allOf(['', 'state: read done\nspec=exit=0', { asIs: { ...FRESH, next: 'report' } }], unread)
check('S8a an answer that is an empty text, holds no «lane-state=» line, or is a JSON object reaching the run as it is: refused «the lane\'s state was not read», no other agent', s8a.ok, detail(s8a.rs))

const s8b = await allOf(['lane-state=\nspec=exit=0\nmain=MAIN OK', `${raw(five, [])}\nlane-state={"next":\nspec=exit=0\nmain=MAIN OK`], unread)
const restart = stateOf('verify', 0, 0, base)
const s8bPositive = await ask(`${raw(five, [])}\n${raw(restart, ['main=MAIN OK'])}`)
check('S8b a «lane-state=» line with nothing after it, and a whole line followed by a cut one (the earlier does not stand in), are refused; a whole line after another whole one is the one taken (a restart at verify asks no private-git job)',
  s8b.ok && s8bPositive.result.resumedFrom === 'verify' && !s8bPositive.agents.some((a) => a.phase === 'private-git') && !s8bPositive.result.refused, detail(s8b.rs) + ' ' + brief(s8bPositive))

const hunted = { ...base, verify: { round: 0, data: MATCHES }, hunt: { round: 0, data: {} } }
// A25: D4's state through verify r1 (lane-run-handed.check.mjs, upToVerify1: private-git r0, code r0, verify r0, hunt r0, refute r0
// standing, fix r1, verify r1) as read --brief prints it; only private-git's round is the case's own
const d4State = (pgRound) => stateOf('hunt', 1, 1, {
  'private-git': { round: pgRound, data: { worktree: 'X:/lanes/L7', work: 'X:/work/L7' } }, code: { round: 0, data: null },
  verify: { round: 1, data: { verdict: 'matches', discrepancies: [] } }, hunt: { round: 0, data: { seat: HUNT_OK } },
  refute: { round: 0, data: { standing: true, items: [{ title: 'a finding that holds', verdict: { refuted: false, inScope: true } }] } }, fix: { round: 1, data: null } })
const s8cD4 = await ask(raw(d4State(0)))
const s8c = await allOf([
  { ...five, main: 'MAIN OK' },                                                              // an extra key
  stateOf('fix', 5, 4, hunted),                                                              // a round above the ceiling
  { ...five, round: '0' },                                                                   // a round as text
  stateOf('verify', 0, 0, {}),                                                               // the earlier run's lost «last»
  stateOf('verify', 1, 0, base),                                                             // a round that does not follow the stage
  stateOf('verify', 0, 0, { ...base, code: { data: null } }),                                // an entry with no whole round
  stateOf('verify', 0, 0, { ...base, report: { round: 0, data: null } }),                    // an entry keyed by report
  { ...five, fixRounds: 1 },                                                                 // A2: fix rounds before any code
  stateOf('code', 0, 1, { 'private-git': { round: 0, data: {} } }),
  stateOf('verify', 0, 0, { 'private-git': { round: 0, data: {} }, code: { round: 1, data: null } }),
  stateOf('code', 0, 0, { 'private-git': { round: 0, data: {} } }, ['the code log is gone']),   // A9: a sentence in «missing»
  stateOf('verify', 0, 0, { code: { round: 0, data: null } }),                               // A25: no private-git line
  d4State(1),                                                                                // A25: D4's state, private-git in round 1
  stateOf('verify', 0, 0, { 'private-git': { round: 0, data: {} } }),                        // A33: no code line past code
  stateOf('code', 0, 0, base),                                                               // A33: a code line at code
].map((s) => raw(s)).concat([raw(stateOf('private-git', 0, 0, { 'private-git': { round: 0, data: {} } }), ['main=MAIN OK'])]), unread)   // A11: a private-git state with a line, and no «spec=» line
check('S8c a state lane_state.py could not print is refused «the lane\'s state was not read», no other agent: an extra key, a round above the ceiling or as text, a lost «last», a round that does not follow the stage, a bad or report-keyed entry, fix rounds before any code, a later entry round, a sentence in «missing», a private-git state with a line, a state with no private-git or code line, D4\'s state with private-git in round 1 (the same state with it in round 0 goes on at hunt), a code line at code',
  s8c.ok && !s8cD4.result.refused && s8cD4.result.resumedFrom === 'hunt', detail(s8c.rs) + ' | D4 r0: ' + brief(s8cD4))

// R4: a report goes on only after a merge or the last fix round
const sentence = (r) => `the state goes on at report with no merge in it while round ${r} leaves a merge or a fix (X:/work/L7/logs/verify-r${r}.json, X:/work/L7/logs/refute-r${r}.json)`
const VI = (index, refuted = false, title = 'c') => ({ source: 'verify', index, title, verdict: { refuted, severity: refuted ? 'note' : 'high', inScope: true, reason: 'r' } })   // a work item: a verifier item of the refute
// a work item: the last fix is the second
const spent = (extra = {}) => stateOf('report', 2, 2, { ...base, fix: { round: 2, data: null }, verify: { round: 2, data: BLOCKING }, refute: { round: 2, data: { standing: true, items: [VI(1)] } }, ...extra })
const lane411 = stateOf('report', 1, 1, { ...base, fix: { round: 1, data: null }, verify: { round: 1, data: MATCHES } })
const noFix = spent(); delete noFix.last.fix
const stillStands = { round: 2, data: { items: [{ title: 'still stands', verdict: { refuted: false, inScope: true } }] } }
const d = [
  await ask(raw(lane411)),
  await ask(raw({ ...lane411, last: { ...lane411.last, 'merge-in-gate': { round: 0, data: null } } })),
  await ask(raw(spent())),
  await ask(raw(noFix)),
  await ask(raw(spent({ fix: { round: 1, data: null } }))),
  await ask(raw(spent({ refute: stillStands, verify: undefined }))),
  await ask(raw(spent({ refute: stillStands, verify: { round: 2, data: null } }))),
  await ask(raw(spent({ refute: undefined }))),
  await ask(raw(spent({ refute: { round: 1, data: { items: [] } } }))),
  await ask(raw(spent({ refute: { round: 2, data: { items: null } } }))),
]
const noVerifyAtReport = `the state goes on at report with no verify of round 2 in it (${logPath('verify', 2)})`
const noRefuteAtReport = `the state goes on at report with no refute of round 2 in it (${logPath('refute', 2)})`
check('S8d a report with no merge behind it is refused with R4\'s sentence — lane 411\'s state, and the same after a merge of an earlier round — while one after the second fix, with its verify and refute of that round, is accepted and asks no stage; without fix r2, or with fix r1, R4\'s sentence for round 2; a missing or empty verify of round 2 the verify refusal naming report, a missing, earlier or listless refute the refute refusal',
  refusedAs(d[0], sentence(1)) && refusedAs(d[1], sentence(1))
  && !d[2].result.refused && !d[2].result.stoppedAt && d[2].result.resumedFrom === 'report' && d[2].agents.length === 1
  && refusedAs(d[3], sentence(2)) && refusedAs(d[4], sentence(2))
  && refusedAs(d[5], noVerifyAtReport) && refusedAs(d[6], noVerifyAtReport)
  && refusedAs(d[7], noRefuteAtReport) && refusedAs(d[8], noRefuteAtReport) && refusedAs(d[9], noRefuteAtReport),
  detail(d))

const dJudged = await ask(raw(spent({ refute: { round: 2, data: { standing: true, items: [VI(1)] } } })))
const dEmpty = await ask(raw(spent({ refute: { round: 2, data: { standing: true, items: [] } } })))
check('S8d2 a report after the second fix with a blocking verify r2 and a refute r2 that left the verifier\'s item standing is accepted: it goes on at report, asks no stage; a refute r2 with an empty list judged no verifier item and is refused for its missing refute',
  !dJudged.result.refused && !dJudged.result.stoppedAt && dJudged.result.resumedFrom === 'report' && dJudged.agents.length === 1 && refusedAs(dEmpty, noRefuteAtReport) && dEmpty.agents.length === 1, brief(dJudged) + ' ' + brief(dEmpty))

// S8d3: a kept refute whose verifier item says «refuted» as a text is no decision — refused on a start again
const count = (r, label) => r.asked(label).length
const s8d3 = await ask(raw(stateOf('merge-in-gate', 0, 0, { ...base, verify: { round: 0, data: BLOCKING }, hunt: { round: 0, data: {} }, refute: { round: 0, data: { standing: false, items: [{ ...VI(1), verdict: { ...VI(1).verdict, refuted: 'false' } }] } } })))
check('S8d3 a state at merge-in-gate whose kept refute gives the verifier\'s item «refuted» as the text «false»: refused, no fix and no merge-in-gate agent',
  !!s8d3.result.refused && count(s8d3, /Opus fixes/) === 0 && count(s8d3, /runs merge-in-gate/) === 0, brief(s8d3))

// S8d4: the restart relay's counts form carries no position, so a kept refute is judged by count and shape there —
// whole, distinct, within the total, as many as the blocking items; its exact positions were `lane_state.py done refute`'s when its line
// was written (lane-state's R3238b)
const COUNTS = { verdict: 'does-not-match', severities: { blocking: 1, minor: 0, note: 1 } }
const atMerge = (verify, items) => raw(stateOf('merge-in-gate', 0, 0, { ...base, verify: { round: 0, data: verify }, hunt: { round: 0, data: {} }, refute: { round: 0, data: { standing: false, items } } }))
const s8d4Right = await ask(atMerge(COUNTS, [VI(2, true)]))
const s8d4Wrong = []
for (const items of [[VI(3, true)], [VI(1, true), VI(2, true)], [VI(1.5, true)], []]) s8d4Wrong.push(await ask(atMerge(COUNTS, items)))
check('S8d4 a state at merge-in-gate whose verify r0 is the counts form (one note, one blocking item): a kept refute judging one whole index within the total merges once; one judging an index past the total, two indexes, an index of 1.5 or none is refused, no merge',
  !s8d4Right.result.refused && count(s8d4Right, /runs merge-in-gate/) === 1 && s8d4Wrong.every((r) => !!r.result.refused && count(r, /runs merge-in-gate/) === 0),
  `${brief(s8d4Right)} ${s8d4Wrong.map(brief).join(' ')}`)

// S8d5: a round hunted by the last resort owes no refute, so a refute line left in that round decides nothing
const s8d5 = await ask(raw(stateOf('merge-in-gate', 0, 0, { ...base, verify: { round: 0, data: MATCHES }, hunt: { round: 0, data: { lastResort: true, standing: false } }, refute: { round: 0, data: { standing: true, items: [{ source: 'glm', title: 'stale', verdict: { refuted: false, severity: 'high', inScope: true, reason: 'r' } }] } } })))
check('S8d5 a state at merge-in-gate after a last-resort hunt of round 0 with a clean verify and a stale refute r0 that leaves an in-scope finding standing: not refused, merge-in-gate asked once, no finding taken from the stale refute',
  !s8d5.result.refused && count(s8d5, /runs merge-in-gate/) === 1 && Array.isArray(s8d5.result.findings) && s8d5.result.findings.length === 0, brief(s8d5))

// A4: the last line of each prefix counts, with CRLF line ends; the spec stop and MAIN BEHIND read those lines
const crlf = (lines) => lines.join('\r\n')
const s8e = await ask(crlf([`lane-state=${JSON.stringify(five)}`, 'spec=exit=0', 'spec=exit=1', 'main=MAIN OK']))
const s8f = await ask(crlf([`lane-state=${JSON.stringify(five)}`, 'spec=exit=1', 'spec=exit=0', 'main=MAIN OK', 'main=MAIN BEHIND 2']))
check('S8e the last «spec=» line counts, CRLF ends and all: an earlier exit=0 after which exit=1 was printed stops the run at check-status',
  s8e.result.stoppedAt === 'check-status' && s8e.result.why === 'the spec does not pass spec_check.py' && s8e.agents.length === 1, brief(s8e))
check('S8f the last «main=» line counts: an earlier MAIN OK before MAIN BEHIND 2 stops the run, and an earlier spec=exit=1 before exit=0 does not',
  s8f.result.stoppedAt === 'check-status' && s8f.result.why === 'the branch is 2 commit(s) behind origin/main: the main session runs main_sync.sh run, then starts this lane again' && s8f.agents.length === 1, brief(s8f))

// A8, A12: main_sync.sh check always prints one line; none of its three shapes is no hold check
const NO_MAIN = 'main_sync.sh check did not print a status line'
const restartAtCode = stateOf('code', 0, 0, { 'private-git': { round: 0, data: {} } })
const s8g = await allOf([raw(five, ['spec=exit=0']), raw(five, ['spec=exit=0', 'main=']), raw(restartAtCode, []), raw(restartAtCode, ['main=']), raw(five, ['spec=exit=0', 'main=check failed'])],
  (r) => r.result.stoppedAt === 'check-status' && r.result.why === NO_MAIN && r.agents.length === 1)
check('S8g an answer with no «main=» line, a blank one, or one that is none of MAIN OK, MAIN BEHIND n and MAIN UNKNOWN stops the run at check-status — on a fresh start that passed its spec and on a restart', s8g.ok, detail(s8g.rs))

// A13: the spec gate admits exactly «exit=0»
const s8h = await allOf([raw(five, ['spec=exit=0 ', 'main=MAIN OK']), raw(five, ['spec=note\u2028exit=0', 'main=MAIN OK'])],
  (r) => r.result.stoppedAt === 'check-status' && r.result.why === 'the spec does not pass spec_check.py' && r.agents.length === 1)
check('S8h a spec line with a trailing space, or with a line separator the checker never prints before exit=0, admits nothing: the run stops at check-status', s8h.ok, detail(s8h.rs))

// A21, A24: a state that lacks the verify (or refute) of the round in hand is no ground for a merge, a fix or a report
const after1 = { ...base, fix: { round: 1, data: null }, hunt: { round: 1, data: {} } }
const merge1 = (last) => stateOf('merge-in-gate', 1, 1, last)
const noVerify = (stage, r) => `the state goes on at ${stage} with no verify of round ${r} in it (${logPath('verify', r)})`
const noRefute = (stage, r) => `the state goes on at ${stage} with no refute of round ${r} in it (${logPath('refute', r)})`
const clearRefute = { round: 1, data: { standing: false, items: [] } }
const stoodVerify = { round: 1, data: { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }, { severity: 'blocking' }] } }
const stoodRefute = { round: 1, data: { standing: true, items: [VI(1), VI(2)] } }   // a work item: the refute left both verifier items standing
const si = [
  await ask(raw(merge1({ ...after1, refute: clearRefute }))),
  await ask(raw(merge1({ ...after1, verify: { round: 1, data: MATCHES } }))),
  await ask(raw(stateOf('hunt', 0, 0, base))),
  await ask(raw(merge1({ ...after1, verify: stoodVerify, refute: stoodRefute }))),
]
check('S8i a state at merge-in-gate with no verify of its round, one with no refute, one at hunt with no verify, and the state of lane 937 (a verify that does not match, a refute that left both verifier items standing): the first three refused with the verify and refute sentences, the last with «while something stands in round 1»; one agent each',
  refusedAs(si[0], noVerify('merge-in-gate', 1)) && refusedAs(si[1], noRefute('merge-in-gate', 1)) && refusedAs(si[2], noVerify('hunt', 0))
  && refusedAs(si[3], `the state goes on at merge-in-gate while something stands in round 1 (${logPath('verify', 1)}, ${logPath('refute', 1)})`),
  detail(si))

const sj = [
  await ask(raw(merge1({ ...after1, verify: { round: 1, data: null }, refute: clearRefute }))),
  await ask(raw(merge1({ ...after1, verify: { round: 1, data: { discrepancies: [] } }, refute: clearRefute }))),
  await ask(raw(merge1({ ...after1, verify: { round: 1, data: { verdict: 'matches', discrepancies: [] } }, refute: clearRefute }))),
]
check('S8j a verify of the round whose data is null or holds no verdict is no verify (the refusal for merge-in-gate in round 1); one with a verdict of the schema\'s enum lets the merge-in-gate agent be asked',
  refusedAs(sj[0], noVerify('merge-in-gate', 1)) && refusedAs(sj[1], noVerify('merge-in-gate', 1)) && sj[2].result.resumedFrom === 'merge-in-gate' && sj[2].asked(/runs merge-in-gate/).length === 1, detail(sj))

const okVerify = { round: 1, data: { verdict: 'matches', discrepancies: [] } }
const sk = []
for (const data of [null, {}, { items: 'not an array' }, { items: [null] }, { items: [{ title: 'missing verdict' }] }]) sk.push(await ask(raw(merge1({ ...after1, verify: okVerify, refute: { round: 1, data } }))))
const skOk = await ask(raw(merge1({ ...after1, verify: okVerify, refute: clearRefute })))
check('S8k a refute of the round that is null, holds no list, or a list with an item that has no verdict is no refute: the refusal for merge-in-gate in round 1, one agent each; an empty list lets the merge-in-gate agent be asked',
  sk.every((r) => refusedAs(r, noRefute('merge-in-gate', 1))) && skOk.result.resumedFrom === 'merge-in-gate' && skOk.asked(/runs merge-in-gate/).length === 1, detail([...sk, skOk]))

// A21: only a hunt of the round whose «lastResort» is true (the Sonnet last resort's own line) spares its refute — a text «false» does not
const sl = [
  await ask(raw(merge1({ ...after1, hunt: { round: 1, data: { lastResort: 'false' } }, verify: okVerify }))),
  await ask(raw(merge1({ ...after1, hunt: { round: 1, data: { lastResort: true } }, verify: okVerify }))),
  await ask(raw(merge1({ ...after1, hunt: { round: 1, data: { lastResort: true } }, verify: stoodVerify }))),
]
check('S8l a full run at merge-in-gate with a matching verify and no refute: a hunt whose «lastResort» is the text «false» is refused for the missing refute, one agent; one whose «lastResort» is true lets the merge-in-gate agent be asked',
  refusedAs(sl[0], noRefute('merge-in-gate', 1)) && sl[1].result.resumedFrom === 'merge-in-gate' && sl[1].asked(/runs merge-in-gate/).length === 1
  // a work item: a hunt by the last resort has no refute, so the verifier's blocking items stand unrefuted and no merge is taken
  && refusedAs(sl[2], `the state goes on at merge-in-gate while something stands in round 1 (${logPath('verify', 1)}, ${logPath('refute', 1)})`), detail(sl))

// A34: read --brief keeps a refute item that is no object with an object verdict as null in its place; a start at report after a
// merge of its round checks no refute, so the result it builds reads those nulls and reports the merge
const mergedNulls = stateOf('report', 0, 0, { ...base, verify: { round: 0, data: { verdict: 'matches', discrepancies: [] } }, hunt: { round: 0, data: {} },
  refute: { round: 0, data: { standing: false, items: [null, null] } }, 'merge-in-gate': { round: 0, data: null } })
const sm = await ask(raw(mergedNulls))
check('S8m a start at report after a merge of its round whose refute items are nulls (read --brief\'s placeholders): the run reports the merge — no throw, no refusal, nothing left for the register, one agent',
  !sm.result.threw && !sm.result.refused && !sm.result.stoppedAt && sm.result.resumedFrom === 'report' && sm.result.port === `merged by an earlier start of the run (X:/work/L7/logs/merge-in-gate-r0.md)`
  && same(sm.result.leftForRegister, []) && sm.agents.length === 1, brief(sm) + ' ' + JSON.stringify(sm.result.port))

// a report after the second fix whose state still holds a merge of an earlier round: the round in hand merged nothing, and its port says so
const sn = await ask(raw(spent({ 'merge-in-gate': { round: 0, data: null } })))
check('S8n a report after the second fix with a merge-in-gate line of round 0 in its state: accepted, and its port says merge-in-gate was skipped after 2 fix rounds — never «merged by an earlier start»',
  !sn.result.refused && !sn.result.stoppedAt && sn.result.port === 'merge-in-gate skipped: something still stands after 2 fix round(s)' && sn.agents.length === 1, brief(sn) + ' ' + JSON.stringify(sn.result.port))

done()
