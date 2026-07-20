# Repository instructions

Read `README.md`, then `docs/AI-MAINTENANCE.md`, before changing this repository.

- Keep demonstrations synthetic or public-domain and keep every path repository-relative.
- Skills own task procedures; cards own role/context boundaries; Python owns deterministic state,
  concurrency, validation, and failure behavior.
- Preserve bounded concurrency, named resource locks, positive retry limits, durable failures, and
  builder/reviewer separation. Do not replace these contracts with prompt-only instructions.
- Local retrieval is the default. Remote vectors require an HTTPS endpoint and explicit
  data-egress consent.
- Scheduled work must call one idempotent command through a host-native scheduler with time-zone,
  timeout, overlap, logging, write, and human-approval boundaries.
- Do not add private skills, personal memory, credentials, absolute workstation paths, company
  material, real applications, or employer submission capability.
- Before handoff, run `agent-skills-check`, `gitleaks dir . --no-banner --redact`, and
  `gitleaks detect --source . --no-banner --redact`.
