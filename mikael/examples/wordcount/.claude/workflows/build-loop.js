// Adapted from theOffice .claude/workflows/build-loop.js (MIT, Copyright (c) 2026 Gustavo Mendes). Changes: Mikael
// role names, tickets in 04-tickets instead of iteration files, `done` replaces `shipped`; models come from each
// role's Claude Code binding (rendered by mikael_roles.py).
export const meta = {
  name: 'build-loop',
  description: 'Mikael step 05: 00-lead picks a ticket, 42-implementation builds it, 60-review audits it, 00-lead folds the audit; repeats until done or a decision is needed',
  whenToUse: 'Inside step 05, after the owner approved 04-tickets. Not for discovery or design: those need the owner.',
  phases: [{ title: 'Plan' }, { title: 'Build' }, { title: 'Audit' }],
}

// A workflow agent otherwise inherits the session model.
const LEAD = { agentType: '00-lead', model: 'opus', effort: 'high' }
const IMPLEMENTATION = { agentType: '42-implementation', model: 'sonnet', effort: 'medium' }
const REVIEW = { agentType: '60-review', model: 'sonnet', effort: 'medium' }

const PLAN = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['ready', 'blocked', 'pre-ship', 'done'],
      description: 'ready: a ticket is chosen and can be built. blocked: an owner decision or a failed readiness/ethics gate. pre-ship: every ticket is built and folded, next is 15-design\'s pre-ship pass. done: every ticket is built and the last audit has no P0 or P1; 05 is set to review.' },
    ticket: { type: 'string', description: 'The ticket id chosen (ready) or folded, e.g. s01-t02.' },
    decisions: { type: 'array', items: { type: 'string' }, description: 'Questions only the owner can answer. Empty unless blocked.' },
    summary: { type: 'string', description: 'One or two sentences.' },
  },
  required: ['status', 'ticket', 'decisions', 'summary'],
}
const BUILD = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['built', 'stopped'] },
    stops: { type: 'array', items: { type: 'string' }, description: 'Each spec gap or conflict that stopped the build. Empty when built.' },
    summary: { type: 'string', description: 'What now works, and every unrequested choice made.' },
  },
  required: ['status', 'stops', 'summary'],
}
const AUDIT = {
  type: 'object',
  properties: {
    p0: { type: 'integer' }, p1: { type: 'integer' }, p2: { type: 'integer' }, p3: { type: 'integer' },
    summary: { type: 'string', description: 'The top findings, one line each.' },
  },
  required: ['p0', 'p1', 'p2', 'p3', 'summary'],
}

const rounds = (args && args.rounds) || 4
let task = (args && args.task) || 'Build loop, step 05: run `mikael next`, then pick the next unbuilt ticket in 04-tickets, or fold the newest unfolded audit in 06-review.'
const log_ = []

for (let r = 1; r <= rounds; r++) {
  phase('Plan')
  const plan = await agent(task, { ...LEAD, schema: PLAN, label: `plan ${r}` })
  if (!plan) return { stopped: '00-lead failed', rounds: log_ }
  log_.push({ plan })
  if (plan.status !== 'ready') {
    const next = { blocked: 'Put these decisions to the owner', 'pre-ship': '15-design: pre-ship pass', done: 'Owner: review 05, then run 60-review for the sprint' }[plan.status]
    return { status: plan.status, decisions: plan.decisions, next, rounds: log_ }
  }
  const t = plan.ticket
  log(`Ticket ${t}: ${plan.summary}`)

  phase('Build')
  const build = await agent(`Build ticket ${t}.`, { ...IMPLEMENTATION, schema: BUILD, label: `build ${t}` })
  if (!build) return { stopped: '42-implementation failed', rounds: log_ }
  log_.push({ build })
  if (build.status === 'stopped') return { status: 'blocked', decisions: build.stops, next: '00-lead: close the gaps 42-implementation stopped on', rounds: log_ }

  phase('Audit')
  const audit = await agent(`Audit ticket ${t}.`, { ...REVIEW, schema: AUDIT, label: `audit ${t}` })
  if (!audit) return { stopped: '60-review failed', rounds: log_ }
  log_.push({ audit })
  log(`Audit ${t}: P0 ${audit.p0}, P1 ${audit.p1}, P2 ${audit.p2}, P3 ${audit.p3}`)

  task = `Fold the audit of ticket ${t} in 06-review, then pick the next ticket.`
}
log(`Stopped after ${rounds} rounds.`)
return { status: 'unfinished', next: '00-lead: fold the last audit (raise args.rounds to continue)', rounds: log_ }
