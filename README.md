# Agent Skills and Cards

Portable control primitives for repeatable AI work: task skills, role cards, bounded execution,
local memory, scheduled-work contracts, and an AI-maintainable repository.

Most agent demos concentrate on the prompt. This repository makes the surrounding engineering
inspectable: who may do what, which jobs may run together, which writes must serialize, how retries
end, what evidence reviewers receive, where failures are recorded, and when data may leave the
machine.

The result is a small reference kit that a person can understand and an AI maintainer can safely
extend.

## What it demonstrates

- **Bounded multi-agent execution.** `BoundedRunner` caps parallel workers, preserves input-order
  results, serializes tasks sharing a named resource, validates retry contracts, and records each
  failed attempt as JSONL.
- **Role and context separation.** Planner, builder, reviewer, cold-reader, maintainer, and
  scheduler cards keep planning, authoring, approval, blind comprehension, repository evolution,
  and timed operations distinct.
- **Evidence-constrained job material.** A reusable skill maps every visible employer-facing claim
  to exact support, runs evidence-aware and blind reviews, and stops before any external
  application action.
- **Local-first memory and explicit egress.** SQLite FTS5 stores searchable text with source and
  timestamp metadata. Remote vectors stay disabled unless an HTTPS endpoint and explicit
  data-egress consent are both present.
- **Failure-driven harness evolution.** A maintenance skill routes recurring failures to the
  earliest effective layer—skill, card, code, test, hook, or repository instruction—and requires a
  mechanical regression signal.
- **Verifiable scheduled work.** A scheduling skill defines time zone, timeout, overlap, state,
  logging, writes, and approval boundaries before a host-native scheduler invokes an idempotent
  command.
- **AI-operable maintenance.** One command checks skill/card contracts, formatting, lint, tests,
  privacy, and the synthetic demo. [`docs/AI-MAINTENANCE.md`](docs/AI-MAINTENANCE.md) tells another
  AI how to start, change, verify, schedule, and iterate on the repository.

For the conceptual map behind those pieces, see
[`Rules, Skills, Memory, Agent Cards, and Hooks`](docs/CONTROL-LAYERS.md).

## Quick start

Requirements: Python 3.11 or newer. The runtime uses only the Python standard library; development
checks install Pytest and Ruff. No model API, vector service, database server, or scheduler is
required for the demo.

```bash
git clone https://github.com/qilinxiaoxiang/agent-skills-and-cards.git
cd agent-skills-and-cards
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/agent-skills-demo --workdir /tmp/agent-skills-demo
.venv/bin/agent-skills-check
```

The demo runs independent text jobs with two workers, serializes two jobs that share one output
resource, retries one synthetic transient error, writes durable failure events, and retrieves a
local memory record.

`agent-skills-check --json` returns machine-readable results for AI maintainers and scheduled
health jobs.

## Minimal handoff contract

- **Artifact:** this repository's `main` branch; install it editable from the repository root.
- **Required runtime values:** Python 3.11+ and one writable demo directory. No credential,
  endpoint, model, scheduler, or environment variable is required.
- **Defaults:** the synthetic demo uses two workers, one named shared resource, two attempts for the
  transient task, a JSONL failure log, and a local SQLite FTS5 database.
- **Run:** execute `agent-skills-demo --workdir <writable-directory>`, then
  `agent-skills-check --json`.
- **Success signal:** every health entry reports `"status": "passed"`; demo output contains the
  recovered task value `RECOVERED` and a memory record whose source is `synthetic-demo`.

Model APIs, tool handlers, remote vectors, and scheduler adapters are optional integrations. Add
only the integration selected for the adopter's workflow; they are not hidden prerequisites for the
repository demo.

## Skills included

- [`build-evidence-grounded-job-pack`](skills/build-evidence-grounded-job-pack/SKILL.md) — screens a
  role, selects source-backed evidence, creates claim mappings, runs an adversarial reviewer and a
  context-blind reader, and produces a reviewed local material pack.
- [`improve-agent-harness`](skills/improve-agent-harness/SKILL.md) — turns a repeated failure into
  the smallest tested upstream guardrail, then re-runs the original path.
- [`schedule-bounded-agent-work`](skills/schedule-bounded-agent-work/SKILL.md) — maps a recurring
  workflow to a native scheduler with explicit execution and human-approval boundaries.
- [`lecture-pdf`](skills/lecture-pdf/SKILL.md) — converts a public-domain or synthetic lecture into
  page-linked learning material.
- [`youtube-report`](skills/youtube-report/SKILL.md) — converts a public-domain or synthetic
  transcript into a timestamped decision brief.

Each skill is a portable operating contract, not a claim that a model or tool is bundled. Copy a
skill directory into a compatible agent's skill location, or let another harness load `SKILL.md`
and bind its own tools.

## Agent cards included

- [`planner`](cards/planner.md) — builds the evidence, dependency, boundary, and verification plan.
- [`builder`](cards/builder.md) — creates one artifact and never approves its own work.
- [`reviewer`](cards/reviewer.md) — tries to disprove that the artifact passes its hard gates.
- [`cold-reader`](cards/cold-reader.md) — judges the final artifact without private context.
- [`maintainer`](cards/maintainer.md) — repairs the earliest upstream layer and proves the fix.
- [`scheduler`](cards/scheduler.md) — turns one idempotent command into an observable timed job.

Cards are model-agnostic Markdown. A host can use them as system prompts, delegated-agent briefs,
or review contracts. The Python runner supplies execution safety; cards do not pretend prose alone
can enforce concurrency or state.

## How the pieces work together

1. A person supplies the outcome, evidence, and irreversible decision boundary.
2. A skill defines the task procedure and hard gates.
3. A planner assigns independent tasks and names shared resources.
4. The runner executes within worker, lock, and retry bounds.
5. Builders return artifacts and source metadata; reviewers receive only the context their role
   requires.
6. Local memory preserves reusable records without sending document text away.
7. Failures enter a durable ledger; the maintainer converts recurring failures into code, tests,
   cards, or skills that can prevent recurrence.
8. When the workflow is genuinely recurring, the scheduler card maps one verified command to the
   host's native scheduler.

This is the operating model described in
[Software Is Switching Operators](https://shawnxiang.com/articles/agentic-life-os/): people direct
and judge, agents operate through explicit contracts, deterministic code protects state, and
interfaces support review.

## Job-hunting application

The job-pack skill demonstrates several production-relevant controls in one familiar workflow:

- job and source fingerprinting for deduplication;
- explicit fit and eligibility checks;
- `SELECT` / `SUPPORT` / `OMIT` decisions over candidate evidence;
- one source mapping for every substantive visible claim;
- an evidence-aware adversarial reviewer;
- a cold reader that cannot use hidden profile context to excuse unclear writing;
- a terminal boundary at `reviewed_material_pack`, before account access, contact, or submission.

For a runnable synthetic implementation of that complete pipeline, see
[`agentic-job-hunting`](https://github.com/qilinxiaoxiang/agentic-job-hunting). This repository keeps
the reusable skill and role contracts; the companion repository owns the domain implementation.

## Privacy and portability

The repository is content-sanitized and reusable, but it is not anonymous: the public repository
owner and portfolio article intentionally identify the author.

What is already portable:

- all examples use synthetic or public-domain inputs;
- no personal memory, real applications, company instructions, credentials, or private data are
  included;
- the repository health gate rejects personal absolute paths and common credential formats;
- the demo needs no external service and the package has no runtime dependency;
- local FTS5 is the default retrieval path;
- remote vector use is opt-in and validates both consent and an HTTPS endpoint.

What an adopter must localize:

- bind real model, browser, document, or API tools to task handlers;
- provide their own evidence schemas, acceptance checks, and organizational policies;
- choose where durable logs and local memory live;
- select a scheduler adapter for their platform if recurring work is needed;
- configure a remote vector endpoint only if their data policy allows text egress;
- replace example cards where local approval or compliance responsibilities differ.

Run the built-in privacy scan on every change. Before publishing a fork, also install
[`gitleaks`](https://github.com/gitleaks/gitleaks) and scan Git history:

```bash
.venv/bin/python scripts/privacy_check.py
gitleaks dir . --no-banner --redact
gitleaks detect --source . --no-banner --redact
```

The directory scan covers the current tree and untracked files; the detect scan covers Git history.

## Repository map

- `src/agent_skills_and_cards/runner.py` — bounded execution, resource locks, retries, results, and
  JSONL failure history.
- `src/agent_skills_and_cards/memory.py` — local SQLite FTS5 memory with provenance.
- `src/agent_skills_and_cards/vector_policy.py` — explicit remote-data policy.
- `src/agent_skills_and_cards/contracts.py` — structural validation for skills and cards.
- `src/agent_skills_and_cards/health.py` — one AI- and scheduler-friendly health command.
- `skills/` — installable task procedures with synthetic/public boundaries.
- `cards/` — inspectable agent responsibilities and context boundaries.
- `docs/AI-MAINTENANCE.md` — start, change, verification, scheduling, and iteration contract for AI.

## Engineering signals

For an employer or collaborator, the code is evidence of more than prompt writing:

- concurrency safety and shared-resource coordination;
- bounded retry semantics and observable failure history;
- separation of planning, execution, review, and blind evaluation;
- provenance-aware local retrieval and explicit data-egress control;
- evidence-constrained generation with human authority over external actions;
- AI-maintainable operations backed by deterministic checks;
- portable scheduling contracts that expose deployment-specific adaptation instead of hiding it.

## License

MIT
