---
name: public-lecture-explainer
description: Explain a public-domain or synthetic lecture PDF as a source-bound learning page.
---

# Public lecture explainer

## Inputs

- A public-domain or synthetic PDF.
- Intended learner level.
- Page range.

## Method

1. Render every selected page before interpreting it.
2. Extract the learning objective, dependency chain, and worked examples.
3. Tie every explanation to a page number.
4. Mark any added analogy as an analogy, not source content.
5. Ask a blind reader to explain each concept without the authoring notes.

## Output

Create an accessible page with a concept map, stepwise explanation, one synthetic exercise, and a
page-linked source table. Do not redistribute copyrighted slides beyond short necessary excerpts.
