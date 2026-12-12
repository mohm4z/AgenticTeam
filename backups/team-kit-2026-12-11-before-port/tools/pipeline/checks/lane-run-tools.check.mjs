// The kit's check of the tools every lane agent starts without, in tools/pipeline/lane-run.js (Lane 701, a work item — T9 of the
// token plan): node lane-run-tools.check.mjs <path to lane-run.js> [<path to the lane-run.js before Lane 751>]
// The stub harness (lane_run_harness.mjs) fills the template as lane-run-coder.check.mjs does — FREE_SEATS on — and runs
// it with stubbed agents: no model is called, no script is run. The scenario is lane-run-coder's «code-fix-report», copied: the
// verifier blocks round 0, so the run asks a coder and a fixer, then merges and reports. The copies of the template it runs (the
// list stripped, one mutant) live under $PIPELINE_WORK/checks-work/lane-run-tools/.
// T1: every agent asked carries `disallowedTools` — JOB_OFF for the five Haiku command jobs (check-status, private-git, the
// Sol verify job, the hunt job, merge-in-gate), the 26 names of LEAN, in order, for every other agent — and the phases check-status,
// private-git, code, verify, fix and merge-in-gate each asked one; it runs the default scenario (Sol verifies, a work item), a
// `verify: 'sonnet'` one and a `verify: 'haiku-trial'` one. T2: LEAN and JOB_OFF keep every tool a lane agent uses, `mcp__*` is the only wildcard, and JOB_OFF is
// LEAN's 26 names then the 28 of a work item (it withholds none of Bash, Read, StructuredOutput, SubagentHandback). T3: the template
// with the last `disallowedTools` property of each of the 11 sites removed asks the same agents — every call in order, the lean
// preflight included, its prompt and its whole option object, captured by a wrapper around the stubbed agent — and returns the same
// result, in four scenarios (default, Sonnet verify, Haiku trial, free models postponed), each under the full and the lean rules; two
// copies prove the comparison finds an unrecorded option and a lean-only change. T3b, only when a second path is given (the gate's
// lane-run.js before Lane 751, from the lane's baseline tree): the changed source compared with it the same way, `disallowedTools`
// aside; without it the check prints an UNVERIFIED line, neither PASS nor FAIL, because once this lane is merged a later lane's change
// to a brief is no defect of it. T4: a mutant without the list on the code agent's call fails T1 (the check's own fail-first proof).
// T5: with the free models postponed, the Sol hunt's job carries JOB_OFF and the refute LEAN; swapping either fails and names it.
// T6: the source itself — each of the 11 agent() call sites has exactly one `disallowedTools`, its last property, its value as the
// site's kind says (JOB_OFF on five, LEAN on four, `off` in askVerify), and of askVerify's calls only the Sol one passes a sixth
// argument, `first.off`; then 10 mutants, each without it on one site, must each fail and name that site, and four askVerify mutants
// (the Sol call without first.off; another call passing [], JOB_OFF or LEAN) must each fail. T7: a mutant with merge-in-gate's JOB_OFF back to LEAN fails T1 and names merge-in-gate alone.
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { load, run, checker, BLOCKING } from './lane_run_harness.mjs'

const file = process.argv[2]
if (!file) { console.log('FAIL T0 — usage: node lane-run-tools.check.mjs <path to lane-run.js> [<path to the lane-run.js before Lane 751>]'); process.exit(1) }
if (!process.env.PIPELINE_WORK) { console.log('FAIL T0 — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
const scratch = `${process.env.PIPELINE_WORK.replaceAll('\\', '/')}/checks-work/lane-run-tools`
rmSync(scratch, { recursive: true, force: true })
mkdirSync(scratch, { recursive: true })
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)

// The lists R1 of the lanes' specs declare, in their order: what every agent must be given.
const LEAN = ['mcp__*', 'Agent', 'Artifact', 'ArtifactComments', 'ArtifactData', 'AskUserQuestion', 'Workflow', 'ScheduleWakeup', 'SearchPlugins', 'SuggestPluginInstall', 'SuggestSkills', 'SendUserFile', 'Skill', 'WebFetch', 'WebSearch', 'ListAgents', 'SendMessage', 'NotebookEdit', 'EnterWorktree', 'ExitWorktree', 'CronCreate', 'CronDelete', 'CronList', 'RemoteTrigger', 'PushNotification', 'ReportFindings']
const JOB_OFF = [...LEAN, 'PowerShell', 'Edit', 'Write', 'Glob', 'Grep', 'TaskStop', 'Monitor', 'ToolSearch', 'LSP', 'TodoWrite', 'EnterPlanMode', 'ExitPlanMode', 'TaskCreate', 'TaskUpdate', 'TaskList', 'TaskGet', 'TaskOutput', 'KillShell', 'BashOutput', 'ReadMcpResourceTool', 'ListMcpResourcesTool', 'ReadMcpResourceDirTool', 'DesignSync', 'SendToProject', 'SendToProjectContext', 'ListPlugins', 'ListSkills', 'SearchSkills']
// The tools lane agents used in the 3 days measured (2026-11-11 to 2026-11-13): never on LEAN.
const KEPT = ['Bash', 'PowerShell', 'Read', 'Edit', 'Write', 'Grep', 'Glob', 'ToolSearch', 'Monitor', 'TaskStop', 'LSP', 'StructuredOutput', 'SubagentHandback']
// What a Haiku command job keeps: JOB_OFF withholds none of these.
const COMMAND_KEPT = ['Bash', 'Read', 'StructuredOutput', 'SubagentHandback']
const OPTION = /, disallowedTools: (LEAN|JOB_OFF|off)(?= \}\))/g
const source = readFileSync(file, 'utf8')
const before = process.argv[3] ? readFileSync(process.argv[3], 'utf8') : null
const copyOf = (name, text) => { const path = `${scratch}/${name}`; writeFileSync(path, text); return path }

// «code-fix-report» of lane-run-coder.check.mjs, copied: the verifier — Sol, or the Sonnet one of a `verify: 'sonnet'` or a trial run — blocks round 0
const CODE_FIX_REPORT = { verdicts: [BLOCKING] }
const go = (path, freeSeats = 'on', texts = CODE_FIX_REPORT, args = { approved: true }) => run(load(path, 'X:/work', '', freeSeats), args, texts)
const PHASES = ['check-status', 'private-git', 'code', 'verify', 'fix', 'merge-in-gate']
// The five Haiku command jobs withhold JOB_OFF; every other agent, the Haiku trial verifier included, LEAN.
const isCommandJob = (a) => ['check-status', 'private-git', 'merge-in-gate'].includes(a.phase) || /Sol verifies the report|\(Haiku runs (it|them)\)/.test(a.label || '')
const wanted = (a) => (isCommandJob(a) ? JOB_OFF : LEAN)
const mismatches = (r) => r.agents.filter((a) => !same(a.disallowedTools, wanted(a)))
const carries = (r) => r.agents.length > 0 && mismatches(r).length === 0 && PHASES.every((p) => r.agents.some((a) => a.phase === p))
const brief = (r) => JSON.stringify({ agents: r.agents.map((a) => [a.phase, a.model, Array.isArray(a.disallowedTools) ? a.disallowedTools.length : String(a.disallowedTools)]), stoppedAt: r.result.stoppedAt, refused: r.result.refused, threw: r.result.threw })
const occurrences = (text) => (text.match(OPTION) || []).length
const stripped = (text) => text.replace(OPTION, '')

const SONNET_VERIFY = { approved: true, verify: 'sonnet' }, TRIAL_VERIFY = { approved: true, verify: 'haiku-trial' }
const real = await go(file)
const realSonnet = await go(file, 'on', CODE_FIX_REPORT, SONNET_VERIFY)
const realTrial = await go(file, 'on', CODE_FIX_REPORT, TRIAL_VERIFY)
const solAsked = real.agents.filter((a) => /Sol verifies the report/.test(a.label || ''))
const trialAsked = realTrial.agents.filter((a) => /Haiku verifies beside Sonnet/.test(a.label || ''))
check('T1 through code-fix-report the five Haiku command jobs (check-status, private-git, the Sol verify job, the hunt job, merge-in-gate) carry disallowedTools equal to JOB_OFF and every other agent LEAN — the default run (its Sol job JOB_OFF), a verify: sonnet run and a verify: haiku-trial run (its trial verifier LEAN) — and check-status, private-git, code, verify, fix and merge-in-gate each asked at least one',
  carries(real) && mismatches(realSonnet).length === 0 && carries(realSonnet) && solAsked.length > 0 && solAsked.every((a) => same(a.disallowedTools, JOB_OFF))
  && mismatches(realTrial).length === 0 && trialAsked.length > 0 && trialAsked.every((a) => same(a.disallowedTools, LEAN)),
  `${brief(real)} | sonnet ${mismatches(realSonnet).map((a) => a.label)} / ${solAsked.length} | trial ${mismatches(realTrial).map((a) => a.label)} / ${trialAsked.length}`)

const keeps = (list) => Array.isArray(list) && list.length > 0 && KEPT.every((tool) => !list.includes(tool)) && list.every((tool) => tool === 'mcp__*' || !/[*?[\]]/.test(tool))
const jobList = real.agents.find((a) => a.phase === 'check-status')?.disallowedTools
const leanList = real.agents.find((a) => a.phase === 'code')?.disallowedTools
check('T2 LEAN keeps every tool a lane agent uses (all of KEPT); JOB_OFF withholds none of Bash, Read, StructuredOutput, SubagentHandback and has every other name of KEPT; no entry of either is a wildcard but mcp__*; and JOB_OFF is LEAN\'s 26 names then the 28 names of a work item, in order',
  keeps(leanList) && same(leanList, LEAN) && Array.isArray(jobList) && same(jobList, JOB_OFF) && COMMAND_KEPT.every((tool) => !jobList.includes(tool))
  && KEPT.filter((tool) => !COMMAND_KEPT.includes(tool)).every((tool) => jobList.includes(tool)) && jobList.every((tool) => tool === 'mcp__*' || !/[*?[\]]/.test(tool)),
  JSON.stringify(jobList))

// Every agent call, in order, captured whole by a wrapper around the stubbed agent — its prompt and its whole option object, the
// preflight's included, disallowedTools left out: the harness itself records only a fixed set of fields.
const capture = async (path, seats, texts, args) => {
  const body = load(path, 'X:/work', '', seats), calls = []
  const wrapped = (a, agent, phase) => body(a, (prompt, opts = {}) => { const { disallowedTools, ...options } = opts; calls.push({ prompt, options, listed: disallowedTools !== undefined }); return agent(prompt, opts) }, phase)
  const r = await run(wrapped, args, texts)
  return { calls, result: r.result }
}
const POSTPONED_HUNT = 'SEAT hunt answered=1 asked=1 :: sol=answered(300s) ; glm=not-asked(postponed by the lead, 2026-11-02) ; qwen=not-asked(postponed by the lead, 2026-11-02)\nscript-exit=0\nRUN DONE'
// T1's default, Sol and Haiku-trial scenarios and T5's postponed one, each under the full rules and under the lean ones (the preflight).
const scenarios = [
  ['default', 'on', CODE_FIX_REPORT, { approved: true }],
  ['sonnet verify', 'on', CODE_FIX_REPORT, SONNET_VERIFY],
  ['haiku trial', 'on', CODE_FIX_REPORT, TRIAL_VERIFY],
  ['free models postponed', 'postponed', { hunt: POSTPONED_HUNT }, { approved: true }],
].flatMap(([name, seats, texts, args]) => [[name, seats, texts, args], [`lean ${name}`, seats, texts, { ...args, rules: 'lean' }]])
// The differences between two templates' runs, each naming the scenario, the call and the field; with `bare`, also every call of
// the second template that still carries a list.
const differences = async (path, against, bare = false) => {
  const out = []
  for (const [name, seats, texts, args] of scenarios) {
    const a = await capture(path, seats, texts, args), b = await capture(against, seats, texts, args)
    if (!same(a.result, b.result)) out.push(`${name}: the result differs`)
    if (a.calls.length === 0) out.push(`${name}: no call`)
    if (bare) b.calls.forEach((call, at) => { if (call.listed) out.push(`${name}: call ${at + 1} (${call.options.label}): still carries disallowedTools`) })
    if (a.calls.length !== b.calls.length) { out.push(`${name}: ${a.calls.length} calls against ${b.calls.length}`); continue }
    a.calls.forEach((call, at) => {
      const other = b.calls[at]
      if (call.prompt !== other.prompt) out.push(`${name}: call ${at + 1} (${call.options.label}): prompt differs`)
      for (const field of new Set([...Object.keys(call.options), ...Object.keys(other.options)])) if (!same(call.options[field], other.options[field])) out.push(`${name}: call ${at + 1} (${call.options.label}): ${field} differs`)
    })
  }
  return out
}
const diffs = await differences(file, copyOf('lane-run-stripped.js', stripped(source)), true)
check('T3 the template with the last disallowedTools of each of the 11 sites removed asks the same agents — every call in order, the lean preflight included, its prompt and its whole option object — and returns the same result, in the default, Sol-verify, Haiku-trial and postponed scenarios, each under the full and the lean rules: the list is the only difference',
  occurrences(source) === 11 && real.agents.length > 0 && realSonnet.agents.length > 0 && realTrial.agents.length > 0 && diffs.length === 0,
  `occurrences ${occurrences(source)} | ${diffs.join(' | ') || brief(real)}`)
// The comparison's own proof: an option the harness does not record, and a change only the lean rules reach, are each found.
const extraOption = await differences(file, copyOf('lane-run-extra-option.js', source.replace("phase: 'code',", "phase: 'code', background: true,")))
const preflightLabel = await differences(file, copyOf('lane-run-preflight-label.js', source.replace('`Lane ${N} lean preflight`', '`Lane ${N} lean preflight call`')))
check('T3 the comparison itself: against a copy whose code call gains an option the harness does not record, it names that call\'s field in every scenario; against a copy whose lean preflight\'s label differs, it names call 1\'s label in the four lean scenarios alone',
  extraOption.length === scenarios.length && extraOption.every((d) => /: call \d+ \(Lane 7 codes .*\): background differs$/.test(d))
  && preflightLabel.length === 4 && preflightLabel.every((d) => /^lean [^:]+: call 1 \(Lane 7 lean preflight\): label differs$/.test(d)),
  `${extraOption.join(' | ') || 'no difference found'} || ${preflightLabel.join(' | ') || 'no difference found'}`)
// A12: the changed source against the gate's lane-run.js before this lane — run when that file is given as the second path; the
// lane's own proof gives it (from its baseline tree): once this lane is merged, a later lane's change to a brief is no defect of it.
if (before === null) console.log('UNVERIFIED T3b — no lane-run.js before Lane 751 given as the second path — T3\'s comparison with the stripped template stands in')
else {
  const diffsBefore = await differences(file, copyOf('lane-run-before.js', before))
  check('T3b the changed source against the lane-run.js before Lane 751 (the second path): every call, the lean preflight included, its prompt and whole option object but for disallowedTools, and the result, the same in all eight scenarios',
    diffsBefore.length === 0, diffsBefore.join(' | '))
}

// The lines of the 11 agent() call sites, each named by what its option object asks — R2's ten phases, the hunt's three apart, and lane 955's job that records a stop or the report.
const SITES = [
  ['check-status', /phase: 'check-status'/],
  ['private-git', /phase: 'private-git'/],
  ['code', /phase: 'code'/],
  ['fix', /phase: 'fix'/],
  ['verify', /phase: 'verify'/],
  ['the hunt excerpt', /chooses the hunt excerpt/],
  ['the hunt job', /label: hunters\.label/],
  ['the last-resort hunt', /hunts the real files, the last resort/],
  ['refute', /phase: 'refute'/],
  ['merge-in-gate', /phase: 'merge-in-gate'/],
  ['the event job', /Haiku records \$\{what\}/],
]
// The value each site's list takes: JOB_OFF on the four command jobs outside verify, `off` in askVerify, LEAN on the rest.
const VALUE = { 'check-status': 'JOB_OFF', 'private-git': 'JOB_OFF', code: 'LEAN', fix: 'LEAN', verify: 'off', 'the hunt excerpt': 'LEAN', 'the hunt job': 'JOB_OFF', 'the last-resort hunt': 'LEAN', refute: 'LEAN', 'merge-in-gate': 'JOB_OFF', 'the event job': 'JOB_OFF' }
const lines = (text) => text.split('\n')
// an agent() call's option object: from the last «{ label:» of its line to the line's end — every call of the template is one line
const optionsOf = (line) => line.slice(line.lastIndexOf('{ label:')).trimEnd()
const callLines = (text) => lines(text).map((line, at) => ({ line, at })).filter(({ line }) => /\bagent\(/.test(line) && !/^\s*\/\//.test(line))
const siteOf = (text, pattern) => callLines(text).filter(({ line }) => line.includes('{ label:') && pattern.test(optionsOf(line)))
// The source check: the problems found, each naming its call site; none for a template that carries the list on all 11.
function sourceProblems(text) {
  const calls = callLines(text), problems = [], matched = new Set()
  if (calls.length !== SITES.length) problems.push(`${calls.length} agent() calls, not ${SITES.length}`)
  for (const [name, pattern] of SITES) {
    const at = siteOf(text, pattern)
    if (at.length !== 1) { problems.push(`${name}: ${at.length} call sites match`); continue }
    matched.add(at[0].at)
    const options = optionsOf(at[0].line)
    const count = options.split('disallowedTools').length - 1, value = VALUE[name]
    if (count !== 1 || !options.endsWith(`, disallowedTools: ${value} })`)) problems.push(`${name} (line ${at[0].at + 1}): ${count} disallowedTools, the option object ends «${options.slice(-40)}», not «${value}»`)
  }
  for (const { at } of calls) if (!matched.has(at)) problems.push(`line ${at + 1}: an agent() call no site names`)
  return problems
}
// The top-level arguments of the call whose «(» ends just before `from`, as written: strings, template literals and their ${…}, and
// nested brackets are stepped over. null when the call does not close.
function argumentsAt(text, from) {
  const args = [], stack = []
  let current = ''
  for (let i = from; i < text.length; i++) {
    const c = text[i], top = stack[stack.length - 1]
    if (top === '`' || top === "'" || top === '"') {
      current += c
      if (c === '\\') current += text[++i] ?? ''
      else if (c === top) stack.pop()
      else if (top === '`' && c === '$' && text[i + 1] === '{') { current += text[++i]; stack.push('${') }
      continue
    }
    if (c === ')' && stack.length === 0) { args.push(current.trim()); return args }
    if (c === ',' && stack.length === 0) { args.push(current.trim()); current = ''; continue }
    current += c
    if ('`\'"([{'.includes(c)) stack.push(c)
    else if (')]}'.includes(c)) stack.pop()
  }
  return null
}
// askVerify's sixth parameter: JOB_OFF from the Sol job alone, LEAN from every other call. Its own problems, apart from the sites'.
function verifyProblems(text) {
  const problems = []
  const calls = [...text.matchAll(/\baskVerify\(/g)].map((m) => argumentsAt(text, m.index + m[0].length))
  if (!/const askVerify = [^\n]*off = LEAN\)/.test(text)) problems.push('askVerify: its sixth parameter «off = LEAN» is missing')
  if (!/model: 'haiku', off: JOB_OFF \}[^\n]*\n[^\n]*model: 'sonnet', off: LEAN \}/.test(text)) problems.push('askVerify: off is not JOB_OFF on the Sol job and LEAN on the Sonnet one')
  if (calls.length === 0 || calls.some((args) => args === null)) problems.push('askVerify: a call that does not close')
  const sixth = calls.filter((args) => args && args.length > 5)
  if (sixth.length !== 1 || sixth[0].length !== 6 || sixth[0][4] !== 'undefined' || sixth[0][5] !== 'first.off') problems.push(`askVerify: only the Sol call passes a sixth argument, first.off; the others pass none (${sixth.map((args) => args.slice(5).join(', ')).join(' / ') || 'none passes one'})`)
  return problems
}
const withoutOn = (text, pattern) => {
  const all = lines(text), at = siteOf(text, pattern)[0]?.at
  if (at !== undefined) all[at] = all[at].replace(OPTION, '')
  return all.join('\n')
}

const mutant = await go(copyOf('lane-run-no-code-list.js', withoutOn(source, /phase: 'code'/)))
const coders = mutant.agents.filter((a) => a.phase === 'code')
check('T4 fail-first: a mutant without the disallowedTools option on the code agent\'s call alone fails T1 — its code agent carries no list, every other agent still does',
  occurrences(withoutOn(source, /phase: 'code'/)) === 10 && !carries(mutant) && coders.length > 0 && coders.every((a) => a.disallowedTools === undefined)
  && mutant.agents.filter((a) => a.phase !== 'code').every((a) => same(a.disallowedTools, wanted(a))), brief(mutant))

const sol = await go(file, 'postponed', { hunt: POSTPONED_HUNT })
const solJobs = sol.asked(/Sol hunts the real files \(Haiku runs it\)/), solRefutes = sol.asked(/Sol hunt finding/)
check('T5 with the free models postponed (FREE_SEATS postponed) both the Sol hunt\'s job and the refute are asked: the job carries JOB_OFF and the refute LEAN, as every other agent of the run does',
  solJobs.length > 0 && solRefutes.length > 0 && solJobs.every((a) => same(a.disallowedTools, JOB_OFF)) && solRefutes.every((a) => same(a.disallowedTools, LEAN)) && mismatches(sol).length === 0, brief(sol))
// Swap one list alone: the predicate refuses it and names the swapped job.
const swapped = (which) => ({ agents: sol.agents.map((a) => (which.includes(a) ? { ...a, disallowedTools: same(a.disallowedTools, LEAN) ? JOB_OFF : LEAN } : a)) })
const swapNames = (which) => mismatches(swapped(which)).map((a) => a.label)
check('T5 mutants: the Sol hunt\'s job with LEAN, and the refute with JOB_OFF, each alone is refused and names that job',
  swapNames(solJobs).length === solJobs.length && swapNames(solJobs).every((l) => /Sol hunts the real files/.test(l))
  && swapNames(solRefutes).length === solRefutes.length && swapNames(solRefutes).every((l) => !/Sol hunts the real files/.test(l)),
  `${swapNames(solJobs)} | ${swapNames(solRefutes)}`)

const found = sourceProblems(source).concat(verifyProblems(source))
check('T6 the source: each of the 11 agent() call sites has exactly one disallowedTools property, as its last property — JOB_OFF on check-status, private-git, the hunt job and merge-in-gate, `off` in askVerify (its Sol call passes JOB_OFF, every other call LEAN), LEAN on the other four',
  found.length === 0 && occurrences(source) === 11 && (source.match(/disallowedTools: JOB_OFF/g) || []).length === 5, found.join(' | '))
for (const [name, pattern] of SITES) {
  const text = withoutOn(source, pattern), problems = sourceProblems(text)
  check(`T6 mutant without the list on ${name}: the source check fails and names that call site`,
    occurrences(text) === 10 && problems.length > 0 && problems.every((p) => p.startsWith(`${name} (line `)), problems.join(' | ') || 'the mutant passed')
}
const askOff = verifyProblems(source.replace('first.model, asksSol ? RELAYED : schema, undefined, first.off)', 'first.model, asksSol ? RELAYED : schema)'))
check('T6 mutant: the Sol verify call without first.off fails the askVerify check', askOff.length > 0, askOff.join(' | ') || 'the mutant passed')
// Another call given a list of its own — an empty one, JOB_OFF, or LEAN written out — fails too (A2: it passes none and keeps LEAN).
for (const [name, from, to] of [
  ['the Sonnet last resort passing []', "'sonnet', schema)", "'sonnet', schema, undefined, [])"],
  ['the Sonnet last resort passing JOB_OFF', "'sonnet', schema)", "'sonnet', schema, undefined, JOB_OFF)"],
  ['the beside verifier passing LEAN', 'VERDICT, type)', 'VERDICT, type, LEAN)'],
]) {
  const text = source.replace(from, to), problems = verifyProblems(text)
  check(`T6 mutant: ${name} fails the askVerify check`, text !== source && verifyProblems(source).length === 0 && problems.length > 0, problems.join(' | ') || 'the mutant passed')
}

// T7: merge-in-gate's JOB_OFF back to LEAN — T1's predicate fails, naming merge-in-gate alone.
const mergeAt = siteOf(source, /phase: 'merge-in-gate'/)[0]?.at
const t7Text = lines(source).map((line, at) => (at === mergeAt ? line.replace(', disallowedTools: JOB_OFF })', ', disallowedTools: LEAN })') : line)).join('\n')
const t7 = await go(copyOf('lane-run-merge-lean.js', t7Text))
check('T7 a mutant with merge-in-gate\'s JOB_OFF back to LEAN fails T1 and names merge-in-gate alone; the changed source passes T1',
  carries(real) && mergeAt !== undefined && t7Text !== source && !carries(t7) && mismatches(t7).length > 0 && mismatches(t7).every((a) => a.phase === 'merge-in-gate'),
  mismatches(t7).map((a) => a.phase).join(', ') || 'the mutant passed')

done()
