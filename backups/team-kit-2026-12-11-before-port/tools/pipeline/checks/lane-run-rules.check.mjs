// The kit's check of the rules option of tools/pipeline/lane-run.js (Lane 703, a work item — T15 of the token plan):
// node lane-run-rules.check.mjs <path to lane-run.js>
// A run started with { rules: 'lean' } starts its Haiku jobs as the agent type project-lane-job and every other agent as
// project-lane-worker (.claude/agents/, both with omitClaudeMd), after one preflight call that starts no agent; a run without the option
// is the run it was. The stub harness (lane_run_harness.mjs) runs the template with stubbed agents: no model is called, no script is run.
// R1: the job definition. R1b: the main session's command job definition. R1c: DEV-SETUP names the dev-pc manifest's
// lane agents and counts them. R2/A7/A8: the worker definition, block by block against the repository's CLAUDE.md, with five mutants.
// R3: the worker body's size. L1: absent and 'full' — every call general-purpose, nothing else different; an unknown value refused.
// L2: lean — the preflight, then job for every Haiku call and worker for every other, all other options unchanged. L3: the preflight's
// four outcomes, each stop with no state line and no other agent. L4: the result's `rules`. R8: README's two additions.
// The repository is the one the checked lane-run.js sits in (tools/pipeline/lane-run.js → two folders up).
// Prints one line per case, PASS or FAIL, and exits 1 when any fails.
import { existsSync, mkdirSync, readFileSync, rmSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { load, run, runOnDisk, checker, BLOCKING, PREFLIGHT } from './lane_run_harness.mjs'

const file = process.argv[2]
if (!file) { console.log('FAIL R0 — usage: node lane-run-rules.check.mjs <path to lane-run.js>'); process.exit(1) }
if (!process.env.PIPELINE_WORK) { console.log('FAIL R0 — PIPELINE_WORK is not set: the checks keep their scratch folders under it'); process.exit(1) }
const scratch = `${process.env.PIPELINE_WORK.replaceAll('\\', '/')}/checks-work/lane-run-rules`
rmSync(scratch, { recursive: true, force: true })
mkdirSync(scratch, { recursive: true })
const { check, done } = checker()
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b)
const root = resolve(dirname(resolve(file)), '../..')
const read = (path) => (existsSync(`${root}/${path}`) ? readFileSync(`${root}/${path}`, 'utf8').replace(/\r\n/g, '\n') : '')

// ---- the two definitions ----------------------------------------------------------------------------------------------------------
const split = (text) => {
  const m = text.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/)
  return m ? { front: m[1], body: m[2] } : { front: '', body: '' }
}
const job = split(read('.claude/agents/project-lane-job.md'))
const worker = split(read('.claude/agents/project-lane-worker.md'))
const cmd = split(read('.claude/agents/project-cmd.md'))
const keys = (front) => front.split('\n').map((l) => l.split(':')[0])

const JOB_SENTENCES = [
  'It runs the commands its brief names and returns what the brief asks.',
  'It never opens, prints or edits appsettings*.json, *.lic, tools/postman/postman.settings.json or any credential.',
  'It creates, edits or deletes no source file.',
  'It never pushes, commits, force-pushes, runs git add -A, a hard reset or a clean.',
  'It stops a process only by the port or command line its brief names.',
]
const JOB_MAX = 1500
const jobProblems = ({ front, body }) => {
  const problems = [], lines = front.split('\n')
  if (!same(keys(front), ['name', 'description', 'omitClaudeMd'])) problems.push(`front matter keys ${keys(front)}`)
  if (lines[0] !== 'name: project-lane-job') problems.push('name')
  if (!/^description: [^\n]+$/.test(lines[1] || '') || !lines[1].includes('tools/pipeline/lane-run.js') || !/command jobs/.test(lines[1])) problems.push('description')
  if (lines[2] !== 'omitClaudeMd: true') problems.push('omitClaudeMd')
  if (body.length > JOB_MAX) problems.push(`body ${body.length} characters`)
  let at = -1
  for (const sentence of JOB_SENTENCES) {
    const next = body.indexOf(sentence)
    if (next <= at) problems.push(`sentence out of place or missing: ${sentence.slice(0, 40)}`)
    at = Math.max(at, next)
  }
  return problems
}
const jobFound = jobProblems(job)
const jobSentenceMutants = [
  ...JOB_SENTENCES.map((s, i) => ({ name: `without sentence ${i + 1}`, body: job.body.replace(s, '') })),
  ...JOB_SENTENCES.slice(0, -1).map((s, i) => ({ name: `sentences ${i + 1} and ${i + 2} swapped`, body: job.body.replace(s, '\u0000').replace(JOB_SENTENCES[i + 1], s).replace('\u0000', JOB_SENTENCES[i + 1]) })),
]
check('R1 the job definition: name, description, omitClaudeMd true, no model, tools or disallowedTools, body at most 1,500 characters, the five sentences verbatim in order',
  jobFound.length === 0, jobFound.join(' | ') || 'no definition found')
for (const m of jobSentenceMutants) {
  const problems = jobProblems({ front: job.front, body: m.body })
  check(`R1 mutant ${m.name} fails`, jobFound.length === 0 && problems.length > 0, 'the mutant passed')
}

// a work item: the main session's Haiku command jobs — Bash and Read only, no CLAUDE.md. The body is exactly the six sentences, in order.
const CMD_SENTENCES = [
  'It runs the commands its message names, in the foreground, and returns what the message asks, as far as these rules allow.',
  'It never opens, prints or edits appsettings*.json, *.lic, tools/postman/postman.settings.json or any credential.',
  'It creates, edits or deletes no source file; a kit script its message names may.',
  'It commits or pushes only through the kit script or the `git push` its message names, and never force-pushes, runs git add -A, a hard reset or a clean.',
  'It stops a process only by the port or command line its message names.',
  'When a command fails, it reports the failure, returns only output these rules allow, and stops without deciding what comes next.',
]
const CMD_MAX = 1000
const cmdProblems = ({ front, body }) => {
  const problems = [], lines = front.split('\n')
  if (!same(keys(front), ['name', 'description', 'omitClaudeMd', 'tools'])) problems.push(`front matter keys ${keys(front)}`)
  if (lines[0] !== 'name: project-cmd') problems.push('name')
  if (!/^description: [^\n]+$/.test(lines[1] || '') || !lines[1].includes('a work item') || !lines[1].includes('Bash and Read only')) problems.push('description')
  // a «: » inside a plain YAML scalar is an error in strict YAML: the description stays one plain scalar the loader reads as text
  if (/^description: .*: /.test(lines[1] || '')) problems.push('description holds «: »')
  if (lines[2] !== 'omitClaudeMd: true') problems.push('omitClaudeMd')
  if (lines[3] !== 'tools: Bash, Read') problems.push('tools')
  if (body.length > CMD_MAX) problems.push(`body ${body.length} characters`)
  if (body.trim() !== CMD_SENTENCES.join('\n')) problems.push('the body is not the six sentences, in order, and nothing more')
  return problems
}
const cmdFound = cmdProblems(cmd)
const cmdMutants = [
  { name: 'without tools:', front: cmd.front.replace('\ntools: Bash, Read', ''), body: cmd.body },
  { name: 'tools: Bash, Read, Edit', front: cmd.front.replace('tools: Bash, Read', 'tools: Bash, Read, Edit'), body: cmd.body },
  { name: 'without omitClaudeMd: true', front: cmd.front.replace('\nomitClaudeMd: true', ''), body: cmd.body },
  { name: 'without the fourth sentence', front: cmd.front, body: cmd.body.replace(`${CMD_SENTENCES[3]}\n`, '') },
  { name: 'a «: » in the description', front: cmd.front.replace(' — ', ': '), body: cmd.body },
  { name: 'a seventh line', front: cmd.front, body: `${cmd.body.trimEnd()}\nIt may also edit files.\n` },
  { name: 'the old first sentence restored', front: cmd.front, body: cmd.body.replace(CMD_SENTENCES[0], 'It runs the commands its message names, in the foreground, and returns what the message asks.') },
  { name: 'the old sixth sentence restored', front: cmd.front, body: cmd.body.replace(CMD_SENTENCES[5], 'When a command fails, it returns the output and stops; it decides nothing.') },
]
check('R1b the main session\'s command job: keys name, description, omitClaudeMd, tools in that order; name project-cmd; the description naming a work item and «Bash and Read only»; omitClaudeMd true; tools: Bash, Read; a body of at most 1,000 characters that is the six sentences in order and nothing more',
  cmdFound.length === 0, cmdFound.join(' | ') || 'no definition found')
for (const m of cmdMutants) {
  const problems = cmdProblems({ front: m.front, body: m.body })
  check(`R1b mutant ${m.name} fails`, cmdFound.length === 0 && problems.length > 0, 'the mutant passed')
}
// R1c: the dev-pc manifest's laneAgents (Setup-DevPc.ps1 checks each file) and DEV-SETUP's sentence on them: every name named, and
// the script's check counted as the manifest counts them.
const COUNTED = ['', 'the one file is', 'both files are', 'the three files are', 'the four files are']
const agentsProblems = (manifest, setup) => {
  const listed = manifest.match(/"laneAgents": (\[[^\]]*\])/), names = listed ? JSON.parse(listed[1]) : []
  const at = setup.indexOf('the lane agent definitions'), end = setup.indexOf(' there.', at)
  if (names.length === 0 || at < 0 || end < 0) return ['the manifest\'s laneAgents or DEV-SETUP\'s sentence on the lane agent definitions is missing']
  const text = setup.slice(at, end + ' there.'.length).replace(/\s+/g, ' ')
  return [...names.filter((name) => !text.includes(`\`${name}\``)).map((name) => `${name} is not named`),
    ...(text.endsWith(`script checks ${COUNTED[names.length]} there.`) ? [] : [`the script's check is not «${COUNTED[names.length]} there» (${names.length} names)`])]
}
const manifestText = read('tools/dev-pc/dev-pc.manifest.json'), setupText = read('docs/DEV-SETUP.md')
const agentsFound = agentsProblems(manifestText, setupText)
check('R1c DEV-SETUP names every lane agent of the dev-pc manifest\'s laneAgents and says the script checks that many files',
  agentsFound.length === 0, agentsFound.join(' | '))
for (const [name, setup] of [['project-cmd unnamed', setupText.replace('`project-cmd`', 'the command job')], ['the count of two', setupText.replace('script checks the three files are there.', 'script checks both files are there.')]]) {
  const problems = agentsProblems(manifestText, setup)
  check(`R1c mutant ${name} fails`, agentsFound.length === 0 && setup !== setupText && problems.length > 0, problems.join(' | ') || 'the mutant passed')
}

// CLAUDE.md as blocks: split at every «## » line, «**The map.**» and the seven group lines; a «---» line is no text of a block.
const GROUPS = ['Design and reuse', 'Authority and logic', 'Data', 'The contract', 'Runtime', 'Outside systems', 'Environments and delivery']
const isHead = (l) => l.startsWith('## ') || l.startsWith('**The map.**') || GROUPS.some((g) => l.startsWith(`**${g}** — `))
const blocksOf = (text) => {
  const blocks = []
  for (const l of text.replace(/\r\n/g, '\n').split('\n').map((x) => x.replace(/\s+$/, ''))) {
    if (isHead(l)) blocks.push({ head: l, lines: [l] })
    else if (blocks.length) blocks[blocks.length - 1].lines.push(l)
  }
  return blocks.map((b) => ({ head: b.head, text: b.lines.filter((l) => l !== '---').join('\n').trim() }))
}
const AFTER_KEPT = ['## When rules conflict', "## No enhancement without the lead's approval", '## Every task is registered first']
const LEFT_OUT = ['## Repository hygiene', '## Delivery', '## Running locally', '## The master rules']
// the kept headings of CLAUDE.md in its order: from «**The map.**» through «## Built once», then the three named
const keptOf = (claude) => {
  const out = []
  let on = false, past = false
  for (const b of claude) {
    if (b.head.startsWith('**The map.**')) on = true
    if (on && !past) out.push(b)
    if (b.head.startsWith('## Built once')) past = true
    else if (past && AFTER_KEPT.some((p) => b.head.startsWith(p))) out.push(b)
  }
  return out
}
const OPENING_MAX = 600
// what the worker body must be: an opening paragraph, then CLAUDE.md's kept blocks, each equal to CLAUDE.md's own text
const copyProblems = (claudeText, body) => {
  const claude = blocksOf(claudeText), expected = keptOf(claude), problems = []
  const firstAt = body.indexOf('**The map.**')
  const opening = firstAt < 0 ? body : body.slice(0, firstAt).trim()
  if (opening.length === 0 || opening.length > OPENING_MAX || opening.includes('\n') || !opening.includes('lane-run-rules.check.mjs')) problems.push(`opening paragraph: ${opening.length} characters`)
  const got = blocksOf(firstAt < 0 ? '' : body.slice(firstAt))
  for (const b of got) if (LEFT_OUT.some((p) => b.head.startsWith(p))) problems.push(`a left-out section: ${b.head.slice(0, 40)}`)
  if (!same(got.map((b) => b.head), expected.map((b) => b.head))) problems.push(`the headings differ from CLAUDE.md's kept headings (${got.length} found, ${expected.length} expected)`)
  const byHead = new Map(claude.map((b) => [b.head, b.text]))
  for (const b of got) if (byHead.has(b.head) && byHead.get(b.head) !== b.text) problems.push(`not byte-equal to CLAUDE.md: ${b.head.slice(0, 50)}`)
  return problems
}
const claudeText = read('CLAUDE.md')
const workerFound = copyProblems(claudeText, worker.body)
const workerFrontOk = same(keys(worker.front), ['name', 'description', 'omitClaudeMd']) && worker.front.split('\n')[0] === 'name: project-lane-worker'
  && /^description: [^\n]+$/m.test(worker.front) && worker.front.includes('tools/pipeline/lane-run.js') && worker.front.includes('coder, fixer, verifier, hunters and refuter')
  && worker.front.split('\n')[2] === 'omitClaudeMd: true'
check('R2/A7/A8 the worker definition: name, description, omitClaudeMd true, no model, tools or disallowedTools, an opening paragraph of at most 600 characters, every kept block byte-equal to CLAUDE.md\'s, kept headings in CLAUDE.md\'s order including the two of A7, no left-out heading',
  workerFrontOk && workerFound.length === 0, `${workerFrontOk ? '' : 'front matter | '}${workerFound.join(' | ') || 'no definition found'}`)
const firstSection = worker.body.indexOf('The code rules come in seven groups')
const sectionAt = worker.body.indexOf('## Where a file lives')
const mutants = [
  ['a word changed in the copy', () => [claudeText, worker.body.replace('## Where a file lives\n', '## Where a file lives\n- Fives server projects, ')]],
  ['a section deleted', () => [claudeText, worker.body.slice(0, sectionAt) + worker.body.slice(worker.body.indexOf('## One type per file'))]],
  ['two sections swapped', () => {
    const a = worker.body.indexOf('## Where a file lives'), b = worker.body.indexOf('## One type per file'), c = worker.body.indexOf('## Nothing left unused')
    return [claudeText, worker.body.slice(0, a) + worker.body.slice(b, c) + worker.body.slice(a, b) + worker.body.slice(c)]
  }],
  ['a left-out section added', () => [claudeText, `${worker.body}\n## Repository hygiene\n- Only application code is committed.\n`]],
  ['a word changed in CLAUDE.md only', () => [claudeText.replace('## Where a file lives\n', '## Where a file lives\n- Fives server projects, '), worker.body]],
]
for (const [name, make] of mutants) {
  const [claude, body] = make()
  const problems = copyProblems(claude, body)
  check(`R2/A8 mutant ${name} fails`, workerFound.length === 0 && firstSection > 0 && sectionAt > 0 && claude !== claudeText + 'x' && problems.length > 0, 'the mutant passed')
}
check('R3 the worker body is 55,000 to 78,000 characters', worker.body.length >= 55000 && worker.body.length <= 78000, `${worker.body.length} characters`)

// ---- the run ------------------------------------------------------------------------------------------------------------------------
const CODE_FIX_REPORT = { verdicts: [BLOCKING] }
const go = (args, texts = CODE_FIX_REPORT, freeSeats = 'on') => run(load(file, 'X:/work', '', freeSeats), { approved: true, ...args }, texts)
const SOL_HUNT = { verdicts: [BLOCKING], hunt: 'SEAT hunt answered=1 asked=1 :: sol=answered(300s)\nscript-exit=0\nRUN DONE' }
const view = (r) => r.agents.filter((a) => a.agentType !== 'project-lane-none').map((a) => [a.label, a.phase, a.model, a.prompt, a.disallowedTools, a.schema])
const types = (r) => r.agents.filter((a) => a.agentType !== 'project-lane-none')
const brief = (r) => JSON.stringify({ agents: r.agents.map((a) => [a.phase, a.model, a.agentType]), result: Object.keys(r.result), stopped: r.result.stopped, refused: r.result.refused })

const absent = await go({}), full = await go({ rules: 'full' }), lean = await go({ rules: 'lean' })
check('L1 absent and full: every call general-purpose, no preflight, prompts and options equal',
  absent.agents.length > 0 && [absent, full].every((r) => r.agents.every((a) => a.agentType === 'general-purpose')) && same(view(absent), view(full)), `${brief(absent)} | ${brief(full)}`)
const invalid = [await go({ rules: 'x' }), await go({ rules: 'Lean' }), await go({ rules: '' }), await go({ rules: null })]
check('L1 an unknown value is refused: exactly { refused }, no rules key, no agent asked',
  invalid.every((r) => same(r.result, { refused: 'rules must be full or lean' }) && r.agents.length === 0), invalid.map(brief).join(' | '))

const first = lean.agents[0], rest = types(lean)
check('L2 lean: exactly one preflight, first, with the type that never exists; every other call is job for a Haiku call and worker for any other; prompts and every other option equal those of the full run',
  lean.agents.filter((a) => a.agentType === 'project-lane-none').length === 1 && first?.agentType === 'project-lane-none' && first.model === 'haiku' && first.prompt === 'preflight' && first.label === 'Lane 7 lean preflight' && first.phase === 'check-status'
  && rest.length > 0 && rest.every((a) => a.agentType === (a.model === 'haiku' ? 'project-lane-job' : 'project-lane-worker'))
  && rest.some((a) => a.model === 'haiku') && rest.some((a) => a.model === 'sonnet') && rest.some((a) => a.model === 'opus')
  && same(view(lean), view(full)), brief(lean))
const leanSol = await go({ rules: 'lean' }, SOL_HUNT, 'postponed'), fullSol = await go({}, SOL_HUNT, 'postponed')
check('L2 lean with the free models postponed (the Sol job, the Sonnet agents): the same typing, the same other options',
  types(leanSol).length > 0 && types(leanSol).every((a) => a.agentType === (a.model === 'haiku' ? 'project-lane-job' : 'project-lane-worker')) && same(view(leanSol), view(fullSol)), brief(leanSol))

// L3: the preflight's four outcomes; the lane's real state file stays empty when the run stops
const STOPPED = 'lean agents not loaded: start this run from a session started after a work item was merged'
const onDisk = async (name, preflight) => {
  const work = `${scratch}/${name}`
  mkdirSync(`${work}/L7`, { recursive: true })
  const r = await runOnDisk(file, work, { approved: true, rules: 'lean' }, { preflight })
  return { ...r, state: existsSync(`${work}/L7/STATE.jsonl`) ? readFileSync(`${work}/L7/STATE.jsonl`, 'utf8') : '' }
}
const both = await go({ rules: 'lean' }, { ...CODE_FIX_REPORT, preflight: PREFLIGHT })
const onlyJob = await onDisk('only-job', "agent type 'project-lane-none' not found. Available agents: general-purpose, Explore, project-lane-job")
const onlyWorker = await onDisk('only-worker', "agent type 'project-lane-none' not found. Available agents: project-lane-worker")
const none = await onDisk('none', "agent type 'project-lane-none' not found. Available agents: general-purpose, Explore")
const returned = await onDisk('returned', 'returns')
const unrelated = await onDisk('unrelated', 'ENOENT: file not found')
const long = await onDisk('long', `agent type 'x' not found ${'y'.repeat(400)}`)
const stoppedNoState = (r) => r.agents.length === 1 && r.agents[0].agentType === 'project-lane-none' && r.state === '' && r.result.rules === 'lean'
check('L3 both listed: the run goes on past the preflight', both.agents.length > 5 && both.agents.filter((a) => a.agentType === 'project-lane-none').length === 1 && !('stopped' in both.result), brief(both))
check('L3 one or both missing: { stopped: not loaded, rules: lean }, one call asked (the preflight), no state line',
  [onlyJob, onlyWorker, none].every((r) => r.result.stopped === STOPPED && stoppedNoState(r)), [onlyJob, onlyWorker, none].map((r) => brief(r) + r.state).join(' | '))
check('L3 a call that returns, or an unrelated message («ENOENT: file not found»): stopped could not be checked, with the message cut at 200 characters, no state line, no other agent',
  returned.result.stopped === 'lean agents could not be checked: the preflight call returned instead of throwing' && stoppedNoState(returned)
  && unrelated.result.stopped === 'lean agents could not be checked: ENOENT: file not found' && stoppedNoState(unrelated)
  && long.result.stopped === `lean agents could not be checked: ${`agent type 'x' not found ${'y'.repeat(400)}`.slice(0, 200)}` && stoppedNoState(long),
  [returned, unrelated, long].map((r) => brief(r)).join(' | '))
check('L3 full and absent make no preflight call', [absent, full].every((r) => r.agents.every((a) => a.agentType !== 'project-lane-none')), brief(full))

// L4: the result's `rules`
check('L4 absent and full give rules full; lean gives rules lean; a lean stop carries it too; an invalid value gives exactly the refusal',
  absent.result.rules === 'full' && full.result.rules === 'full' && lean.result.rules === 'lean' && onlyJob.result.rules === 'lean' && !('rules' in invalid[0].result)
  && (await go({ rules: 'lean' }, { state: null })).result.rules === 'lean',
  [absent, full, lean].map((r) => r.result.rules).join(' '))

// R8: README, and run_checks.sh
const readme = read('tools/pipeline/README.md')
const rowOf = (text) => text.split('\n').find((l) => l.startsWith('| `lane-run.js` |')) || ''
const readmeProblems = (text) => {
  const problems = [], row = rowOf(text)
  if (!row.includes('args.rules')) problems.push('the lane-run.js row lacks args.rules')
  if (!row.includes('a work item')) problems.push('the lane-run.js row lacks a work item')
  if (!text.includes('lane-run-rules.check.mjs')) problems.push('no mention of lane-run-rules.check.mjs')
  return problems
}
const readmeFound = readmeProblems(readme)
check('R8 README: the lane-run.js row names args.rules and a work item, and the kit\'s checks name lane-run-rules.check.mjs', readmeFound.length === 0, readmeFound.join(' | '))
for (const [name, text] of [['args.rules removed', readme.replace(rowOf(readme), rowOf(readme).replaceAll('args.rules', 'args.r'))], ['a work item removed', readme.replace(rowOf(readme), rowOf(readme).replaceAll('a work item', 'Azure'))], ['the checks row removed', readme.replaceAll('lane-run-rules.check.mjs', 'x')]]) {
  check(`R8 mutant ${name} fails`, readmeFound.length === 0 && readmeProblems(text).length > 0, 'the mutant passed')
}
const runChecks = read('tools/pipeline/checks/run_checks.sh')
check('R8 run_checks.sh runs lane-run-rules: in its default list and in its node case', /lane-run-verify lane-run-rules[ )]/.test(runChecks) && /lane-run-verify\|lane-run-rules\) node/.test(runChecks), 'not found')

done()
