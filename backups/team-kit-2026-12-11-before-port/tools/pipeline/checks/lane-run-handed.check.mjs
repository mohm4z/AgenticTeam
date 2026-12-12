// The kit's check of what tools/pipeline/lane-run.js takes from outside itself:
// node lane-run-handed.check.mjs <path to lane-run.js>
// H-cases, the stub harness (no model is called, no script is run): args.cut — the printed log of cut_lane.sh, when the main session
// ran it itself — stands in for the private-git job; args.port — the printed log of port_locked.sh — for the merge-in-gate's.
// P-cases: the lane's state — where a run started again goes on, and what it asks. D-cases: the same on disk, the state being
// tools/pipeline/lane_state.py itself on a scratch lane folder under $PIPELINE_WORK/checks-work/lane-run-state/ — a run cut off
// after code and started again goes on at verify. T9 and T12 (Lane 362, a work item): the branch behind origin/main at check-status,
// the wait every later stage's first agent starts with, HOLD TIMEOUT, and — on disk — a lane paused in that wait and then synced.
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { dirname, resolve } from 'node:path'
import { load, run as runBody, runOnDisk, checker, FRESH, MATCHES, BLOCKING, STANDING_FINDING, AT_VERIFY0, AT_VERIFY1 } from './lane_run_harness.mjs'

const body = load(process.argv[2])
const run = (args, texts) => runBody(body, args, texts)
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

const CUT = 'head abc1234  baseline 0123456789abcdef0123456789abcdef01234567  changed paths 12\nexit=0'
const PORT = 'base aaa  ours bbb  theirs ccc\npaths 3, conflicts 0\nconflict-marker files: 0\nexit=0'
const CHAT = 'Lanes status: Lane 219 is waiting for the private Git.'
const SEAT = 'SEAT hunt answered=2 asked=2 :: glm=answered(120s) ; qwen=answered(200s)'
const cutJobs = (r) => r.asked(/makes the private Git/)
const portJobs = (r) => r.asked(/runs merge-in-gate/)
const coder = (r) => r.agents.find((a) => a.phase === 'code')
const stages = (r) => r.agents.slice(1).map((a) => a.phase)
const brief = (r) => JSON.stringify({ agents: r.agents.map((a) => a.label), result: { ...r.result, port: String(r.result.port).slice(0, 50), cut: String(r.result.cut).slice(0, 30) }, phases: r.phases }).slice(0, 1300)

const h1 = await run({ approved: true, cut: CUT })
check('H1 args.cut holds a log with exit=0: no private-git job is asked, the result\'s cut is that log, the phase is still announced, the coder is asked, and the lane merges',
  cutJobs(h1).length === 0 && h1.result.cut === CUT && h1.phases[0] === 'check-status' && h1.phases[1] === 'private-git' && !!coder(h1) && portJobs(h1).length === 1, brief(h1))

const h2 = await run({ approved: true, cut: CHAT })
check('H2 args.cut holds a text with no exit=0: no private-git job is asked, the run stops — stoppedAt private-git, the text as its answer — and no coder is asked',
  cutJobs(h2).length === 0 && h2.result.stoppedAt === 'private-git' && h2.result.answer === CHAT && !coder(h2), brief(h2))

const h3 = await run({ approved: true, port: PORT })
check('H3 args.port holds a log with exit=0: the private-git job is asked as always, no merge-in-gate job is asked, the result\'s port is that log',
  cutJobs(h3).length === 1 && portJobs(h3).length === 0 && h3.result.port === PORT, brief(h3))

const h4 = await run({ approved: true })
check('H4 neither given: one private-git job and one merge-in-gate job, each naming its script, the gate and the lane, each through run_wait.sh into the stage\'s own log with the stage\'s admission marker named, a marker a dead run left removed first',
  cutJobs(h4).length === 1 && portJobs(h4).length === 1
  && cutJobs(h4)[0]?.prompt.includes('rm -f "X:/work/L7/logs/private-git-r0.md.running"; PIPELINE_WORK="X:/work" KIT_LANES="X:/lanes" MAIN_SYNC_ADMITTED="X:/work/L7/logs/private-git-r0.stage.running" bash "/run_wait.sh" start "X:/work/L7/logs/private-git-r0.md" "/cut_lane.sh" GATE9 7 ')
  && portJobs(h4)[0]?.prompt.includes('MAIN_SYNC_ADMITTED="X:/work/L7/logs/merge-in-gate-r0.stage.running" bash "/run_wait.sh" start "X:/work/L7/logs/merge-in-gate-r0.md" "/port_locked.sh" GATE9 7 $(cat "X:/work/L7/merged.tree" 2>/dev/null) '), brief(h4))

check('H4b the private-git job writes its state line only when the script printed exit=0, and the line holds the worktree\'s and the work folder\'s full paths — the pair the retention deletes together',
  !!cutJobs(h4)[0]?.prompt.includes(`grep -q '^exit=0' "X:/work/L7/logs/private-git-r0.md" && python "/lane_state.py" "X:/work/L7" done private-git 0 '{"worktree":"X:/lanes/L7","work":"X:/work/L7"}';`), cutJobs(h4)[0]?.prompt.match(/the second: [^—]*/)?.[0])

const h5 = await run({ approved: true, port: PORT }, { verdict: BLOCKING })
check('H5 args.port given and something still stands after the third fix: the result\'s port says «merge-in-gate skipped», the handed log is not reported as a merge',
  portJobs(h5).length === 0 && String(h5.result.port).startsWith('merge-in-gate skipped') && h5.result.port !== PORT && h5.result.standing === true, brief(h5))

const h6 = await run({ approved: true, small: true, cut: CUT, port: PORT })
check('H6 small, both given: neither job is asked, the result holds both logs, skipped is [hunt, refute]',
  cutJobs(h6).length === 0 && portJobs(h6).length === 0 && h6.result.cut === CUT && h6.result.port === PORT && same(h6.result.skipped, ['hunt', 'refute']), brief(h6))

const h7 = [await run({ approved: true, cut: '', port: '' }), await run({ approved: true, cut: true, port: 7 }), await run({ approved: true, cut: '   ', port: '\n' })]
check('H7 a cut or a port that is not a text, or holds white space only: both jobs are asked as always (three runs)', h7.every((r) => cutJobs(r).length === 1 && portJobs(r).length === 1), h7.map(brief).join(' '))

const h8 = await run({ approved: true, port: 'paths 2, conflicts 1\nexit=1\nscript-exit=0' })
check('H8 args.port holds a log of a merge that failed (exit=1): the run ends { stoppedAt: merge-in-gate } and reports no merge', h8.result.stoppedAt === 'merge-in-gate' && !('port' in h8.result), brief(h8))

// ---- the lane's state: where a run started again goes on
const DONE = { 'private-git': { round: 0, data: { worktree: 'X:/lanes/L7', work: 'X:/work/L7' } }, code: { round: 0, data: null } }
const at = (next, round, fixRounds, last) => ({ next, round, fixRounds, last: { ...DONE, ...last }, missing: [], main: 'MAIN OK' })
const checks = (round, verdict, triage) => ({ verify: { round, data: verdict }, hunt: { round, data: { seat: SEAT } }, refute: { round, data: triage } })

const p1 = await run({ approved: true }, { state: at('verify', 0, 0, {}) })
check('P1 a state whose next is verify: no private-git job and no coder is asked, the run goes on at verify and merges, resumedFrom is verify',
  cutJobs(p1).length === 0 && !coder(p1) && same(stages(p1), ['verify', 'hunt', 'hunt', 'refute', 'merge-in-gate']) && p1.result.resumedFrom === 'verify' && p1.result.report === null && same(p1.phases, ['check-status', 'verify', 'hunt', 'refute', 'merge-in-gate', 'report']), brief(p1))

const p2 = await run({ approved: true }, { state: at('merge-in-gate', 0, 0, checks(0, MATCHES, { items: [], standing: false })) })
check('P2 after a clean refute in round 0 (next merge-in-gate): the merge-in-gate job alone is asked, in round 0; the result takes the verdict and the hunt seat\'s line from the state; standing false, no fix',
  same(stages(p2), ['merge-in-gate']) && !!portJobs(p2)[0]?.prompt.includes('done merge-in-gate 0 ') && p2.result.seats?.hunt === SEAT && p2.result.verdict?.verdict === 'matches' && p2.result.standing === false && p2.result.fixRounds === 0 && p2.result.resumedFrom === 'merge-in-gate', brief(p2))

const p3 = await run({ approved: true }, { state: at('fix', 1, 0, checks(0, MATCHES, { ...STANDING_FINDING, standing: true })) })
check('P3 after a standing refute (next fix, round 1): the coder is asked for fix round 1 first, told the files of round 0, then verify, hunt and refute of round 1 and the merge — no private-git, no code; fixRounds 1, the standing finding in `fixed`',
  same(stages(p3), ['fix', 'verify', 'hunt', 'hunt', 'refute', 'merge-in-gate']) && !!p3.agents[1]?.prompt.includes('done fix 1') && p3.agents[1].prompt.includes('X:/work/L7/logs/refute-r0.json')
  && !!p3.agents[2]?.prompt.includes('done verify 1') && p3.result.fixRounds === 1 && same(p3.result.fixed, ['a finding that holds']) && p3.result.standing === false, brief(p3))

const p4 = await run({ approved: true, verify: 'sonnet' }, { state: at('verify', 1, 1, { ...checks(0, BLOCKING, { items: [], standing: true }), fix: { round: 1, data: null } }) })
check('P4 after fix 1 (next verify, round 1): the verify of round 1 is asked — «re-verifies fix 1», told to read logs/fix-r1.md — with no private-git, no code and no fix again; round 0\'s blocking verdict does not stand for round 1; fixRounds 1',
  same(stages(p4), ['verify', 'hunt', 'hunt', 'refute', 'merge-in-gate']) && p4.agents[1]?.label === 'Lane 7 Sonnet re-verifies fix 1' && p4.agents[1].prompt.includes('done verify 1') && p4.agents[1].prompt.includes('X:/work/L7/logs/fix-r1.md')
  && p4.result.fixRounds === 1 && p4.result.standing === false, brief(p4))

const p5 = await run({ approved: true, small: true }, { state: at('merge-in-gate', 0, 0, { verify: { round: 0, data: { ...MATCHES, standing: false } } }) })
check('P5 a small run after its clean verify (next merge-in-gate): the merge-in-gate job alone is asked', same(stages(p5), ['merge-in-gate']) && p5.result.standing === false && same(p5.result.skipped, ['hunt', 'refute']), brief(p5))

const VI = (index, refuted = false, title = 'c') => ({ source: 'verify', index, title, verdict: { refuted, severity: refuted ? 'note' : 'high', inScope: true, reason: 'r' } })   // a work item: a verifier item of the refute
const p6 = await run({ approved: true }, { state: at('report', 2, 2, { ...checks(2, BLOCKING, { items: [VI(1)], standing: true }), fix: { round: 2, data: null } }) })
check('P6 after standing checks behind fix 2, the last: no agent but the state job, no merge — the port says skipped after 2 fix rounds, standing true, fixRounds 2',
  p6.agents.length === 1 && p6.result.port === 'merge-in-gate skipped: something still stands after 2 fix round(s)' && p6.result.standing === true && p6.result.fixRounds === 2 && same(p6.phases, ['check-status', 'report']), brief(p6))

const p7 = await run({ approved: true }, { state: at('report', 0, 0, { ...checks(0, MATCHES, { items: [], standing: false }), 'merge-in-gate': { round: 0, data: { gate: 'GATE9' } } }) })
check('P7 after a merge-in-gate line (next report): no agent but the state job; the port names the earlier merge\'s log; standing false',
  p7.agents.length === 1 && String(p7.result.port).includes('X:/work/L7/logs/merge-in-gate-r0.md') && p7.result.standing === false && p7.result.resumedFrom === 'report', brief(p7))

const p8 = await run({ approved: true }, { state: { ...FRESH, next: 'code', last: { 'private-git': DONE['private-git'] } } })
const p8fix = p3.agents[1]?.prompt || ''
check('P8 a stage that was cut off in the middle is run again: with private-git done and code not, no private-git job is asked and the coder is asked once, told the worktree may hold part of an earlier attempt — read git status and the spec, keep what is right, finish the rest, report the whole; a fix is told the same',
  cutJobs(p8).length === 0 && p8.agents.filter((a) => a.phase === 'code').length === 1 && /may hold part of an earlier attempt at this same task .*git status.*keep what is right, finish the rest; your report covers the whole task/.test(coder(p8)?.prompt || '')
  && /may hold part of an earlier attempt at this same fix/.test(p8fix) && p8.result.resumedFrom === 'code', brief(p8))

const p9 = await run({ approved: true }, { state: at('merge-in-gate', 0, 0, checks(0, BLOCKING, { items: [VI(1)], standing: true })) })
const p9b = await run({ approved: true }, { state: at('fix', 1, 0, checks(0, MATCHES, { items: [], standing: false })) })
check('P9 a state the run itself would not have written is refused, and no stage is asked: one that goes on at merge-in-gate while the round\'s verdict holds a blocking item, and one that goes on at fix while nothing stands',
  /merge-in-gate while something stands/.test(p9.result.refused || '') && p9.agents.length === 1 && /fix while nothing stands/.test(p9b.result.refused || '') && p9b.agents.length === 1, brief(p9) + ' ' + brief(p9b))
// P9k: a lane re-filled after K1, whose last refute stood under the old rule — a does-not-match verdict with only a minor item
// a work item: a refute's «standing» is its items' own, so the old rule's stood refute is written as its items give it
const p9k = await run({ approved: true }, { state: at('fix', 1, 0, checks(0, { ...MATCHES, verdict: 'does-not-match', discrepancies: [{ severity: 'minor' }] }, { items: [], standing: false })) })
check('P9k a state that goes on at fix after a does-not-match verdict with only a minor item (a refute that stood under the old rule) is refused «the state goes on at fix while nothing stands in round 0», and only the status agent is asked',
  /the state goes on at fix while nothing stands in round 0/.test(p9k.result.refused || '') && p9k.agents.length === 1, brief(p9k))

const p10 = await run({ approved: true }, { state: at('hunt', 1, 1, { verify: { round: 1, data: MATCHES }, hunt: { round: 0, data: { seat: 'SEAT hunt answered=0 asked=0 :: old' } }, refute: { round: 0, data: { ...STANDING_FINDING, standing: true } }, fix: { round: 1, data: null } }) })
check('P10 a check of an earlier round never stands for the current one: going on at hunt in round 1, round 0\'s standing refute and its seat\'s line are not taken — the hunt and the refute of round 1 are asked, and the lane merges',
  same(stages(p10), ['hunt', 'hunt', 'refute', 'merge-in-gate']) && p10.result.seats?.hunt !== 'SEAT hunt answered=0 asked=0 :: old' && same(p10.result.findings, []) && p10.result.standing === false, brief(p10))

// ---- on disk: the state is lane_state.py itself
const scratch = `${(process.env.PIPELINE_WORK || '').replaceAll('\\', '/')}/checks-work/lane-run-state`
if (!process.env.PIPELINE_WORK) { console.log('FAIL D0 — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
rmSync(scratch, { recursive: true, force: true })
const disk = (name) => { mkdirSync(`${scratch}/${name}/L7`, { recursive: true }); return `${scratch}/${name}` }
const lines = (work) => (existsSync(`${work}/L7/STATE.jsonl`) ? readFileSync(`${work}/L7/STATE.jsonl`, 'utf8').trim().split('\n').map((l) => JSON.parse(l)) : [])
const wrote = (work) => lines(work).map((l) => `${l.stage} r${l.round}`)
// a lane's STATE.jsonl written the way the stages write it: the log first, the line second, through lane_state.py
const seedLines = (name, before) => {
  const work = disk(name), lane = `${work}/L7`
  // the seed's done lines ask Project.Boards for the lane's item: the kit's stand-in answers, even when the check is run directly
  // and run_checks.sh has not set KIT_BOARDS (hunt r4 of lane 909)
  const env = { ...process.env, KIT_BOARDS: `bash '${resolve(dirname(process.argv[2]), 'checks', 'stub-boards.sh').replaceAll('\\', '/')}'` }
  const py = (...rest) => spawnSync('python', ['-I', `${dirname(process.argv[2])}/lane_state.py`, lane, ...rest], { encoding: 'utf8', env })
  mkdirSync(`${lane}/logs`, { recursive: true })
  for (const [stage, round, data] of before) {
    if (stage === 'synced') { py('synced', 'sync-1'); continue }
    writeFileSync(`${lane}/logs/${stage}-r${round}.md`, 'x\n'); py('done', stage, String(round), JSON.stringify(data))
  }
  return { work, py }
}

const w1 = disk('cut-off')
const d1 = await runOnDisk(process.argv[2], w1, { approved: true }, { cutOff: ['verify'] })
const after1 = wrote(w1)
const d1b = await runOnDisk(process.argv[2], w1, { approved: true })
const after2 = wrote(w1)
const d1c = await runOnDisk(process.argv[2], w1, { approved: true })
check('D1 a run cut off after code — private-git and code written, verify not — and started again: it goes on at verify (resumedFrom), asks no private-git job and no coder, writes verify, hunt, refute and merge-in-gate in round 0 and merges; a third start asks no stage and reports the earlier merge',
  d1.result.stoppedAt === 'verify' && same(after1, ['private-git r0', 'code r0']) && d1b.result.resumedFrom === 'verify' && cutJobs(d1b).length === 0 && !coder(d1b)
  && same(after2, ['private-git r0', 'code r0', 'verify r0', 'hunt r0', 'refute r0', 'merge-in-gate r0']) && d1b.result.standing === false && /^exit=0$/m.test(String(d1b.result.port))
  && d1c.agents.length === 1 && d1c.result.resumedFrom === 'report' && same(wrote(w1), after2), JSON.stringify({ first: d1.result.stoppedAt, after1, second: d1b.result.resumedFrom, after2, third: d1c.agents.length, threw: d1.result.threw || d1b.result.threw }))
check('D1b the private-git line on disk holds the worktree\'s and the work folder\'s full paths', same(lines(w1)[0]?.data, { worktree: 'X:/lanes/L7', work: `${w1}/L7` }), JSON.stringify(lines(w1)[0]))

const w2 = disk('fix-loop')
const d2 = await runOnDisk(process.argv[2], w2, { approved: true }, { verdicts: [BLOCKING], cutOff: ['fix'] })
const d2b = await runOnDisk(process.argv[2], w2, { approved: true })
check('D2 a run cut off inside fix 1 (round 0\'s checks written, the refute standing) and started again: it goes on at fix in round 1, then the checks of round 1 and the merge — fixRounds 1 — with no stage of round 0 asked twice',
  d2.result.stoppedAt === 'fix' && d2b.result.resumedFrom === 'fix' && same(stages(d2b), ['fix', 'verify', 'hunt', 'hunt', 'refute', 'merge-in-gate']) && d2b.result.fixRounds === 1
  && same(wrote(w2), ['private-git r0', 'code r0', 'verify r0', 'hunt r0', 'refute r0', 'fix r1', 'verify r1', 'hunt r1', 'refute r1', 'merge-in-gate r1']), JSON.stringify({ first: d2.result.stoppedAt, second: d2b.result.resumedFrom, wrote: wrote(w2), threw: d2.result.threw || d2b.result.threw }))

const w3 = disk('merge-unproved')
const d3 = await runOnDisk(process.argv[2], w3, { approved: true }, { verifyPort: 'L7.patch: a.cs: 1/3 added lines missing, 0/0 removed lines still present\nsummary: added lines missing 1/3, removed lines still present 0/0' })
const before3 = wrote(w3)
const d3b = await runOnDisk(process.argv[2], w3, { approved: true })
check('D3 a merge whose verify_port.py names a missing line: lane_state.py refuses the line, the run ends { stoppedAt: merge-in-gate }, the state holds no merge-in-gate line; a start after it asks the merge-in-gate job again, alone, and with a clean check the line is written',
  d3.result.stoppedAt === 'merge-in-gate' && !before3.includes('merge-in-gate r0') && String(d3.result.answer).includes('nothing written') && same(stages(d3b), ['merge-in-gate']) && wrote(w3).at(-1) === 'merge-in-gate r0' && d3b.result.standing === false,
  JSON.stringify({ first: d3.result.stoppedAt, why: d3.result.why, before3, second: stages(d3b), wrote: wrote(w3), threw: d3.result.threw || d3b.result.threw }))

// ---- a work item (lane 362, T9): the branch behind origin/main, and the wait every later stage's first agent starts with
const WAIT = (stage, round) => `main_sync.sh" wait L7 ${stage} ${round} `
const firstOf = (r) => r.agents.slice(1).filter((a, i, all) => all.findIndex((b) => b.phase === a.phase) === i)
// the wait is the first words after the opening every sub-agent gets (SUB) or every job gets (JOB)
const waitsFirst = (a, round = 0) => a.prompt.includes(WAIT(a.phase, round)) && /(after the whole task is done\.|and report its output\):) First of all, before reading any file, run /.test(a.prompt)
const t9 = await run({ approved: true }, { state: { ...FRESH, main: 'MAIN BEHIND 2' } })
const t9u = await run({ approved: true }, { state: { ...FRESH, main: 'MAIN UNKNOWN the fetch ran past 60 s' } })
check('T9a the status job runs main_sync.sh check after lane_state.py read, in the same brief; MAIN BEHIND 2 ends the run at check-status — no private-git job, no other agent — saying the main session syncs; MAIN UNKNOWN goes on and merges',
  h4.agents[0].prompt.includes('lane_state.py" "X:/work/L7" read') && h4.agents[0].prompt.indexOf('lane_state.py" "X:/work/L7" read') < h4.agents[0].prompt.indexOf('bash "/main_sync.sh" check L7')
  && t9.result.stoppedAt === 'check-status' && t9.agents.length === 1 && /2 commit\(s\) behind origin\/main: the main session runs main_sync.sh run/.test(t9.result.why || '')
  && cutJobs(t9u).length === 1 && portJobs(t9u).length === 1, brief(t9) + ' ' + brief(t9u))
const sol = await runBody(load(process.argv[2], 'X:/work', '', 'postponed'), { approved: true }, { hunt: 'SEAT hunt answered=1 asked=1 :: sol=answered(30s)\nscript-exit=0\nRUN DONE' })
const t9firsts = [...firstOf(h4), ...firstOf(sol).filter((a) => a.phase === 'hunt'), p3.agents[1]]
check('T9b each later stage\'s own first agent starts with main_sync.sh wait L7 <stage> <round> — private-git, code, verify, hunt (the excerpt; with the free models postponed, Sol\'s job), refute, merge-in-gate, and fix in round 1 — and the private-git and merge-in-gate scripts run as the admitted stage',
  same(firstOf(h4).map((a) => a.phase), ['private-git', 'code', 'verify', 'hunt', 'refute', 'merge-in-gate']) && t9firsts.every((a) => waitsFirst(a, a.phase === 'fix' ? 1 : 0))
  && !h4.agents.filter((a) => a.phase === 'hunt')[1]?.prompt.includes('main_sync.sh" wait'),
  JSON.stringify(t9firsts.map((a) => (a ? [a.phase, a.label, waitsFirst(a, a.phase === 'fix' ? 1 : 0)] : 'no agent'))))
const t9w = disk('t9-timeout'); mkdirSync(`${t9w}/L7/logs`, { recursive: true })
for (const stage of ['private-git', 'code']) { writeFileSync(`${t9w}/L7/logs/${stage}-r0.md`, 'x\n'); spawnSync('python', ['-I', `${dirname(process.argv[2])}/lane_state.py`, `${t9w}/L7`, 'done', stage, '0', '{}'], { encoding: 'utf8' }) }
const t9t = await runOnDisk(process.argv[2], t9w, { approved: true }, { instead: (prompt, opts) => (opts.phase === 'verify' ? { asIs: { ...MATCHES, state: 'HOLD TIMEOUT' } } : undefined) })
check('T9c a stage whose wait ran past 180 minutes (HOLD TIMEOUT, no state line) ends the run there: stoppedAt verify, «held past 180 minutes by the main branch sync», no later stage',
  t9t.result.stoppedAt === 'verify' && t9t.result.why === 'held past 180 minutes by the main branch sync' && same(stages(t9t), ['verify']), brief(t9t))
// A35: the wait can end on a line that is none of the three — «the lane's state was not read» when read --brief exits 3 (exit 1): every
// first agent is told that any line but GO ends its task, and one that relays it ends the run at its stage with no later stage asked
const ANY_OTHER = 'or, when the command failed, another line, such as «the lane\'s state was not read». On GO, do the task below. On any other last line do nothing else at all — no file, no command, no state line — and '
const t9n = disk('t9-not-read'); mkdirSync(`${t9n}/L7/logs`, { recursive: true })
for (const stage of ['private-git', 'code']) { writeFileSync(`${t9n}/L7/logs/${stage}-r0.md`, 'x\n'); spawnSync('python', ['-I', `${dirname(process.argv[2])}/lane_state.py`, `${t9n}/L7`, 'done', stage, '0', '{}'], { encoding: 'utf8' }) }
const t9r = await runOnDisk(process.argv[2], t9n, { approved: true }, { instead: (prompt, opts) => (opts.phase === 'verify' ? { asIs: { ...MATCHES, state: 'the lane\'s state was not read' } } : undefined) })
check('T9d every later stage\'s first agent is told that a last line other than GO, REPLAN and HOLD TIMEOUT (the wait\'s «the lane\'s state was not read») ends its task as REPLAN and HOLD TIMEOUT do; a verify agent that relays that line ends the run at verify, no later stage asked',
  t9firsts.every((a) => a?.prompt.split(ANY_OTHER).length === 2) && t9r.result.stoppedAt === 'verify' && same(stages(t9r), ['verify']),
  JSON.stringify({ briefs: t9firsts.map((a) => (a ? [a.phase, a.prompt.split(ANY_OTHER).length - 1] : 'no agent')), stopped: t9r.result.stoppedAt, why: t9r.result.why, stages: stages(t9r) }))

// ---- T12, on disk: a coded lane paused in wait before hunt, before refute and before merge-in-gate, then synced and released
const paused = async (name, pausedAt, before) => {
  const { work } = seedLines(name, before)
  let held = false
  const instead = (prompt, opts, tool) => {
    if (held || opts.phase !== pausedAt || !prompt.includes(WAIT(pausedAt, before.at(-1)[1]))) return undefined
    held = true; tool('synced', 'sync-1')   // the main session synced the lane while the stage waited, then removed the hold
    const line = `REPLAN ${tool('read').stdout.trim()}`
    return { asIs: opts.schema ? { lane: 0, claimsChecked: 0, discrepancies: [], missingFromReport: [], verdict: 'matches', items: [], state: line } : `RESUMED\n${line}` }
  }
  const r = await runOnDisk(process.argv[2], work, { approved: true }, { instead })
  return { r, wrote: wrote(work), held }
}
const PG = ['private-git', 0, { worktree: 'X:/lanes/L7', work: 'X:/work/L7' }], CODE = ['code', 0, null], V = (n) => ['verify', n, MATCHES], H = (n) => ['hunt', n, { seat: SEAT }], RF = (n) => ['refute', n, { items: [], standing: false }]
const t12 = [await paused('t12-hunt', 'hunt', [PG, CODE, V(0)]), await paused('t12-refute', 'refute', [PG, CODE, V(0), H(0)]), await paused('t12-merge', 'merge-in-gate', [PG, CODE, V(0), H(0), RF(0)])]
const tail12 = ['synced r0', 'verify r0', 'hunt r0', 'refute r0', 'merge-in-gate r0']
check('T12a (A3) paused in wait before hunt, before refute and before merge-in-gate, each in its own lane, then synced: each answers REPLAN, writes no line for the abandoned choice, runs verify in its round, then hunt and refute, and only then merge-in-gate; no fix is counted',
  t12.every(({ r, wrote: w, held }, i) => held && same(w.slice(3 + i), tail12) && same(w.slice(0, 3 + i), ['private-git r0', 'code r0', 'verify r0', 'hunt r0', 'refute r0'].slice(0, 3 + i)) && r.result.fixRounds === 0 && r.result.standing === false && /^exit=0$/m.test(String(r.result.port))
    && same(r.agents.slice(1).map((a) => a.phase), [i === 0 ? 'hunt' : i === 1 ? 'refute' : 'merge-in-gate', 'verify', 'hunt', 'hunt', 'refute', 'merge-in-gate'])),
  JSON.stringify(t12.map(({ r, wrote: w, held }) => ({ held, wrote: w, stopped: r.result.stoppedAt, why: r.result.why, refused: r.result.refused, threw: r.result.threw, phases: r.agents.map((a) => a.phase) }))))
const t12f = await paused('t12-fix', 'merge-in-gate', [PG, CODE, V(0), H(0), ['refute', 0, { ...STANDING_FINDING, standing: true }], ['fix', 1, null], V(1), H(1), RF(1)])
check('T12b the same after a fix round: paused before merge-in-gate in round 1, then synced — verify, hunt and refute of round 1 again, then merge-in-gate in round 1; the fix-round count stays 1',
  t12f.held && same(t12f.wrote.slice(9), ['synced r0', 'verify r1', 'hunt r1', 'refute r1', 'merge-in-gate r1']) && t12f.r.result.fixRounds === 1 && !t12f.r.agents.some((a) => a.phase === 'fix'),
  JSON.stringify({ wrote: t12f.wrote, result: { stoppedAt: t12f.r.result.stoppedAt, why: t12f.r.result.why, refused: t12f.r.result.refused, fixRounds: t12f.r.result.fixRounds } }))

// ---- a work item, on disk: the state is the line lane_state.py printed — never a job's retelling of it
const NOT_READ = 'the lane\'s state was not read'
const STANDING_R0 = ['refute', 0, { ...STANDING_FINDING, standing: true }]
const upToVerify1 = [PG, CODE, V(0), H(0), STANDING_R0, ['fix', 1, null], V(1)]
// the status job's retelling of a state it did not read right — the row's lane 411, which began at «report»
const retold = JSON.stringify({ next: 'report', round: 1, fixRounds: 1, last: {}, missing: [] })
const statusAnswer = (reply) => (prompt, opts, tool) => (/checks the status/.test(opts.label || '') ? { asIs: reply(tool) } : undefined)

const w4a = seedLines('retold', upToVerify1)
const d4a = await runOnDisk(process.argv[2], w4a.work, { approved: true }, { instead: statusAnswer((tool) => `${retold}\nlane-state=${tool('read').stdout.trim()}\nspec=exit=0\nmain=MAIN OK`) })
check('D4a on disk, STATE.jsonl up to verify r1 and a status answer that holds the job\'s retelling (JSON, next: report) then lane_state.py\'s own «lane-state=» line: the run takes the printed line — it goes on at hunt in round 1 (resumedFrom hunt), asks hunt, hunt, refute and merge-in-gate, and writes hunt r1, refute r1 and merge-in-gate r1',
  d4a.result.resumedFrom === 'hunt' && same(stages(d4a), ['hunt', 'hunt', 'refute', 'merge-in-gate']) && same(wrote(w4a.work).slice(-3), ['hunt r1', 'refute r1', 'merge-in-gate r1']), JSON.stringify({ resumed: d4a.result.resumedFrom, stages: stages(d4a), wrote: wrote(w4a.work), refused: d4a.result.refused, threw: d4a.result.threw }))

const w4b = seedLines('retold-only', upToVerify1)
const before4b = wrote(w4b.work)
const d4b = await runOnDisk(process.argv[2], w4b.work, { approved: true }, { instead: statusAnswer(() => retold) })
check('D4b the same lines and an answer that is the retold JSON alone, as text: refused «the lane\'s state was not read», no other agent asked, nothing written to STATE.jsonl',
  d4b.result.refused === NOT_READ && d4b.agents.length === 1 && same(wrote(w4b.work), before4b), JSON.stringify({ refused: d4b.result.refused, agents: d4b.agents.length, wrote: wrote(w4b.work) }))

// A21: lane 937's state as it is on disk — verify r1 does-not-match with two blocking items, hunt r1, refute r1 standing false — is never merged
// a work item: its refute r1 judged no verifier item, so it is no refute of the round — still never merged
const lane937 = [PG, CODE, ['synced', 0], V(0), H(0), STANDING_R0, ['fix', 1, null], ['verify', 1, { verdict: 'does-not-match', discrepancies: [{ severity: 'blocking' }, { severity: 'blocking' }] }], H(1), ['refute', 1, { standing: false, items: [] }]]
const w5 = seedLines('lane-937', lane937)
const before5 = JSON.stringify(lines(w5.work))
const d5 = await runOnDisk(process.argv[2], w5.work, { approved: true })
check('D5 lane 937\'s state on disk — verify r1 does-not-match with two blocking items, hunt r1, refute r1 standing false with no verifier item, ten lines: the run stops with the «no refute of round 1» refusal, no merge-in-gate agent is asked and STATE.jsonl is unchanged, line by line',
  /^the state goes on at merge-in-gate with no refute of round 1 /.test(d5.result.refused || '') && portJobs(d5).length === 0 && d5.agents.length === 1 && lines(w5.work).length === 10 && JSON.stringify(lines(w5.work)) === before5,
  JSON.stringify({ refused: d5.result.refused, agents: d5.agents.length, wrote: wrote(w5.work) }))

// A20: a lane at fix r1 with a verify of 17 discrepancies and a refute of 8 items is relayed brief and the run goes on at fix —
// TB1's lines (lane-state.check.py `wide` and `items8`): one blocking discrepancy among minor ones (lane 2570: a severity none of the three is
// a verify the run cannot read, A14), refuted and inScope varied, one 250-character title
const long = (n, ch = 'x') => ch.repeat(n)
const wide = ['verify', 0, { lane: 7, claimsChecked: 17, verdict: 'does-not-match', missingFromReport: [long(700, 'm')], discrepancies: Array.from({ length: 17 }, (_, n) => ({ claim: long(100, 'c'), found: long(400, 'f'), severity: n === 0 ? 'blocking' : 'minor' })) }]
const items = Array.from({ length: 8 }, (_, n) => ({ source: 'glm', title: long(n === 0 ? 250 : 150, 't'), verdict: { refuted: n !== 0, severity: 'high', inScope: n % 3 !== 0, reason: long(300, 'r') } }))
items.unshift(VI(1))   // a work item: the refute also judged the verifier's one blocking item, left standing
const w6 = seedLines('wide-state', [PG, CODE, wide, H(0), ['refute', 0, { items, standing: true }]])
const d6 = await runOnDisk(process.argv[2], w6.work, { approved: true })
check('D6 on disk, a lane at fix r1 whose verify r0 holds 17 discrepancies and whose refute r0 holds 8 hunt items (each with its long texts) and the verifier\'s item: the status answer is the brief state, the run goes on at fix (resumedFrom fix) and the fix agent is asked',
  d6.result.resumedFrom === 'fix' && d6.agents[0].prompt.includes('read --brief') && d6.agents.some((a) => a.phase === 'fix') && !d6.result.refused, JSON.stringify({ resumed: d6.result.resumedFrom, refused: d6.result.refused, stages: stages(d6) }))

// A31, A35: a brief over 6,000 bytes is never given to the job cut: read --brief exits 3 and the command prints «lane-state=none»
const hugeItems = Array.from({ length: 40 }, (_, n) => ({ source: 'glm', title: String(n).padEnd(200, 't'), verdict: { refuted: false, severity: 'high', inScope: true, reason: 'r' } }))
const w7 = seedLines('huge-state', [PG, CODE, V(0), H(0), ['refute', 0, { items: hugeItems, standing: true }]])
const before7 = wrote(w7.work)
const d7 = await runOnDisk(process.argv[2], w7.work, { approved: true })
check('D7 on disk, a refute r0 of 40 items with 200-character titles (a brief over 6,000 bytes): read --brief exits 3, the status job relays «lane-state=none», the run is refused «the lane\'s state was not read», only the check-status agent is asked and nothing is written',
  hugeItems.every((i) => i.title.length === 200) && d7.result.refused === NOT_READ && String(d7.result.state).split('\n')[0] === 'lane-state=none' && d7.agents.length === 1 && same(wrote(w7.work), before7),
  JSON.stringify({ titles: [...new Set(hugeItems.map((i) => i.title.length))], refused: d7.result.refused, relayed: String(d7.result.state).split('\n')[0], agents: d7.agents.length }))

// A40 (verify r2 of lane 909): the states lane-run-verify.check.mjs hands the run are what lane_state.py read --brief prints for
// their own lines, written on disk — so no case of that file stands on a state a real lane cannot have
const printedFor = (name, state) => {
  const { py } = seedLines(name, Object.entries(state.last).map(([stage, entry]) => [stage, entry.round, entry.data]))
  const read = py('read', '--brief')
  return read.status === 0 ? JSON.parse(read.stdout) : read.stderr.trim()
}
const d8 = [printedFor('fixture-verify0', AT_VERIFY0), printedFor('fixture-verify1', AT_VERIFY1)]
check('D8 the states the verify check hands the run — a coded lane at verify r0, and verify r1 after a blocking round 0 and fix r1 — are each exactly what lane_state.py read --brief prints for their lines',
  same(d8[0], AT_VERIFY0) && same(d8[1], AT_VERIFY1), JSON.stringify(d8))

// A35 (verify r2 of lane 909): the hunt's excerpt agent writes no state line, so a wait that ended on its failure line must end the
// run itself — the hunt job after it would run the free hunters without the main-branch sync's GO
const w9e = seedLines('t9-hunt-not-read', [PG, CODE, V(0)])
const before9e = wrote(w9e.work)
const t9e = await runOnDisk(process.argv[2], w9e.work, { approved: true }, { instead: (prompt, opts) => (/chooses the hunt excerpt/.test(opts.label || '') ? { asIs: NOT_READ } : undefined) })
check('T9e a hunt whose excerpt agent relays the wait\'s «the lane\'s state was not read» ends the run at the hunt: no hunt job, no later stage, no state line, and the wait\'s line in why',
  t9e.result.stoppedAt === 'hunt' && t9e.result.why === `main_sync.sh wait ended without GO: ${NOT_READ}` && same(stages(t9e), ['hunt'])
  && t9e.asked(/\(Haiku runs (them|it)\)/).length === 0 && same(wrote(w9e.work), before9e),
  JSON.stringify({ stopped: t9e.result.stoppedAt, why: t9e.result.why, stages: stages(t9e), wrote: wrote(w9e.work) }))

done()
