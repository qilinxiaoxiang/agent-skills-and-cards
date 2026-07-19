# Agent Skills and Cards

A small, privacy-safe kit for turning repeated agent work into inspectable skills, role cards, and
bounded execution.

The repository demonstrates four mechanics that prose prompts alone do not provide:

- a fixed parallel-worker limit;
- named resource locks for tasks that must not overlap;
- bounded retries with structured failure records;
- local SQLite full-text memory with source and timestamp metadata.

It follows the method described in
[Software Is Switching Operators](https://shawnxiang.com/articles/agentic-life-os/): people define
the outcome and decision boundary, agents operate through explicit contracts, deterministic code
controls concurrency and state, and reviewers inspect the result.

## Run the synthetic demo

```bash
python3 -m venv .venv
.venv/bin/pip install -e '.[dev]'
.venv/bin/agent-skills-demo --workdir /tmp/agent-skills-demo
.venv/bin/pytest
.venv/bin/python scripts/privacy_check.py
```

The demo runs independent text jobs with two workers, serializes two jobs sharing one resource,
retries one transient error, writes durable failure events, and retrieves a local memory record.

## Repository map

- `src/agent_skills_and_cards/runner.py` — bounded parallel runner, resource locks, retries, JSONL
  failure history.
- `src/agent_skills_and_cards/memory.py` — local SQLite FTS5 memory.
- `src/agent_skills_and_cards/vector_policy.py` — explicit data-egress policy for optional remote
  vector services.
- `skills/` — sanitized skill examples using public-domain or synthetic inputs.
- `cards/` — agent and reviewer role cards with separate responsibilities.

## Remote vector boundary

Local FTS5 search is the default and sends no document text away. A remote vector service is only
allowed when configuration sets `enabled=true`, supplies an endpoint, and records explicit
`data_egress_consent=true`. Enabling it means document text may leave the machine; this repository
does not hide that tradeoff or enable it automatically.

No private memory, company instructions, personal paths, credentials, or copied internal skills
are included.

## License

MIT
