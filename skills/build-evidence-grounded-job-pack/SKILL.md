---
name: build-evidence-grounded-job-pack
description: Build a local, reviewed job-application material pack from a job description, candidate evidence, and a source map. Use when screening role fit, tailoring resume or cover-letter content, producing claim-to-source mappings, or checking employer-facing material before a human decides whether to apply.
---

# Build an evidence-grounded job pack

## Inputs

- Save the job description with its source URL or snapshot hash.
- Provide candidate evidence as named records with exact supporting text and source paths or URLs.
- Provide eligibility, privacy, length, and role-family constraints. Mark unknown facts as unknown.

## Workflow

1. Normalize the company, role, and source URL so the caller can check duplicates.
2. Extract three to five hiring outcomes plus hard eligibility constraints. Separate a weak fit from
   a writing problem.
3. Write a strategy that marks every evidence record `SELECT`, `SUPPORT`, or `OMIT`. Include a
   concrete interview reason and compare it with a strong ordinary candidate for the same role.
4. Give the strategy and selected evidence to the builder. Draft only claims that the evidence
   supports; do not turn adjacent experience into claimed experience.
5. Map every substantive visible claim to an evidence ID, source, and exact support.
6. Give the job description, evidence, draft, and claim map to the reviewer. Require it to try to
   refute support, fit, and boundary compliance.
7. Give only the job description and final material to the cold reader. Do not leak the profile,
   strategy, claim map, repository, or prior review. Require it to flag unexplained terms and state
   the interview reason in plain language.
8. Hash the inputs and outputs. Mark the pack ready only when both reviews pass every hard gate.

## Hard gates

- Reject unsupported or inflated claims instead of softening the review language.
- Keep claim support repository-relative or URL-based; do not expose private absolute paths.
- Do not infer work authorization, credentials, dates, metrics, or employment status.
- Stop at a reviewed local material pack. Do not create accounts, read inbox codes, open an
  application form, contact an employer, or submit anything.

## Output

Return a local pack containing:

- `strategy.json` — outcomes, fit, evidence decisions, and interview reason;
- `material.*` — employer-facing material;
- `claim-sources.json` — visible claims and exact support;
- `review.json` — evidence-aware adversarial review;
- `cold-reader.json` — blind comprehension review;
- `application-pack.json` — hashes, hard-gate results, and terminal state.

The pack is decision support. A human retains the decision to apply and every external action.
