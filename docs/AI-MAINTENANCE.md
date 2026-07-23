# AI maintenance guide

This file is the operating contract for an AI agent asked to start, inspect, extend, repair, or
schedule maintenance for this repository. `README.md` is the human-facing product map;
`AGENTS.md` contains the non-negotiable boundaries.

## Start here

1. Read `README.md` and `AGENTS.md`.
2. Inspect the current diff before editing. Existing changes belong to the operator.
3. Install the development environment and run the health gate:

   ```bash
   python3 -m venv .venv
   .venv/bin/pip install -e '.[dev]'
   .venv/bin/agent-skills-check --json
   ```

4. Treat the failing check output as evidence. Do not claim the repository is healthy from an exit
   code or a prose review alone.

## Source-of-truth map

- `docs/CONTROL-LAYERS.md` — portable control-layer concepts and current
  host-specific mappings.
- `skills/*/SKILL.md` — task trigger, procedure, inputs, outputs, and task-specific hard gates.
- `skills/*/agents/openai.yaml` — optional UI metadata; it must stay consistent with the skill.
- `cards/*.md` — one role's goal, context, responsibilities, output, and stopping boundary.
- `src/agent_skills_and_cards/runner.py` — concurrency, resource serialization, retries, results,
  and durable failure events.
- `src/agent_skills_and_cards/memory.py` — local FTS5 retrieval and provenance metadata.
- `src/agent_skills_and_cards/vector_policy.py` — remote data-egress gate.
- `src/agent_skills_and_cards/contracts.py` — portable skill/card structural checks.
- `src/agent_skills_and_cards/health.py` — the single repository health command.
- `scripts/privacy_check.py` — content privacy patterns. Gitleaks remains the separate history and
  secret scanner used before publication.

## Change routing

- Add or change a repeated task procedure in a skill.
- Add or change role-specific context and separation of duties in a card.
- Put deterministic invariants in Python and cover them with tests.
- Put repository-wide contributor boundaries in `AGENTS.md`.
- Put human-facing capability and adoption claims in `README.md` only after the code or contract
  exists. Count files and tests from the repository; do not copy marketing numbers from memory.
- Keep platform adapters outside the core when they require credentials or machine-specific paths.

## Failure-to-improvement loop

1. Reproduce the failure or obtain a mechanical signal.
2. Locate the earliest loaded layer that can prevent recurrence.
3. Patch the smallest upstream mechanism and remove superseded text.
4. Add a regression test, contract check, or hook for deterministic behavior.
5. Re-run the original path and `agent-skills-check`.
6. Record the remaining boundary. A failure is not closed because a rule says to remember it.

Use `skills/improve-agent-harness/SKILL.md` and `cards/maintainer.md` for this loop.

## Adding a skill

1. Use a lowercase hyphenated directory and the same frontmatter `name`.
2. Write a description that states both capability and trigger.
3. Keep operational instructions in `SKILL.md`; do not add a skill-specific README.
4. Add only resources the workflow actually needs.
5. Keep examples synthetic or public-domain and use relative paths.
6. Run the contract validator and health gate.

## Adding an agent card

Keep one job per card. State `Goal:`, at least three responsibilities or boundaries, the expected
output, and where the role stops. A builder does not approve its own work. A cold reader must not
receive private context that would hide unclear prose.

## Adding runtime behavior

- Validate public inputs at construction time.
- Bound concurrency and retries.
- Serialize shared writes with a named resource lock.
- Preserve result order when callers depend on task order.
- Emit structured, durable failure evidence.
- Keep remote data transfer disabled until explicit consent and endpoint validation pass.

## Scheduled maintenance

The repository does not install a background service. Use
`skills/schedule-bounded-agent-work/SKILL.md` and `cards/scheduler.md` to map one idempotent command,
normally `agent-skills-check --json`, to Codex Automations, launchd, a systemd timer, cron, or GitHub
Actions. Document time zone, timeout, overlap behavior, logs, environment variable names, allowed
writes, next fire, and removal steps. Never put secret values in a schedule definition.

## Publication gate

Run all of the following from a clean intended diff:

```bash
.venv/bin/agent-skills-check
gitleaks dir . --no-banner --redact
gitleaks detect --source . --no-banner --redact
git diff --check
git status --short
```

`gitleaks dir` covers the current tree, including untracked artifacts; `gitleaks detect` covers Git
history. Publication is ready only when contracts, formatting, lint, tests, privacy scan, demo, and
both secret scans pass and the README describes the source that exists rather than planned
capability.
