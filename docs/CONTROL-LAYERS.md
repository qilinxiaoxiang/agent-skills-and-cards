# Rules, Skills, Memory, Agent Cards, and Hooks

This guide explains the portable control layers around an AI coding agent. The
concepts transfer across Claude Code, Codex, and other agent hosts, while file
formats and exact loading behavior remain host-specific.

## The five layers

| Layer | What it controls | Typical loading behavior | Best use |
|---|---|---|---|
| Rules | Cross-task operating policy | Project guidance loads before work; path-scoped rules may load only for matching files | Stable constraints, commands, and definitions of done |
| Skills | A repeatable task workflow | A small discovery record is visible first; full instructions and references load when selected | Research, reporting, deployment, review, and other named procedures |
| Memory | Facts, preferences, and history | A bounded index or host-selected context may load automatically; details are retrieved as needed | Durable context that helps judgment but does not enforce behavior |
| Agent cards | A specialist role and its tool, model, and context boundary | Loaded when that specialist or subagent is created | Delegating a bounded responsibility with a clean context |
| Hooks | Code that runs at a lifecycle event | Not carried as prose in the prompt; invoked when its event and matcher fire | Deterministic gates, validation, logging, and zero-exception steps |

Rules and memory are guidance, not hard enforcement. If a step must happen
every time, prefer executable code, a test, or a hook. A hook guarantees that
the configured action is invoked; it does not guarantee that a model called by
the hook will produce a good result.

## Current host mappings

The portable idea is the same, but adapters differ:

- Claude Code uses `CLAUDE.md`, `.claude/rules/`, `.claude/skills/`, and
  Markdown agent definitions under `.claude/agents/`.
- Codex uses `AGENTS.md`, skills, hooks, memories, and TOML agent definitions
  under `.codex/agents/` or the user-level equivalent.
- Claude Code loads applicable `CLAUDE.md` guidance at session start. Its
  automatic memory loads a bounded `MEMORY.md` index, then reads topic files on
  demand.
- Codex loads applicable `AGENTS.md` files from the project root toward the
  current working directory. Closer guidance overrides broader guidance.
- Both systems use progressive disclosure for skills: discovery metadata is
  cheap; the body and supporting files load only when the skill is selected.

These details change over time. Recheck the host documentation before teaching
specific limits or file locations.

## Where a new instruction belongs

Use the earliest layer that can reliably prevent the failure:

1. Put a stable, cross-task constraint in a rule.
2. Put a named, repeatable procedure in a skill.
3. Put a specialist's role, tools, model, and handoff contract in an agent card.
4. Put facts, preferences, and prior decisions in memory.
5. Put a zero-exception mechanical step in code, a test, or a hook.

Avoid copying the same instruction into every layer. Duplicates drift, create
conflicts, and consume context.

## MCP, connectors, and CLI tools

An MCP server or connector is usually the better boundary for shared SaaS
systems such as Notion, Slack, Asana, or a browser session. It offers structured
discovery and actions without teaching every skill a private API.

A CLI is usually the better boundary when:

- a mature command already supports the full workflow;
- exact local state, threading, draft mutation, or attachments matter;
- credentials can remain in the host's existing credential store;
- the tool should be easy to call from scripts and tests; or
- context efficiency is important.

Modern agent hosts can defer MCP tool schemas until a tool is needed, so it is
no longer accurate to say that every MCP schema permanently occupies the
prompt. A CLI is still often cheaper to describe and easier to wrap inside a
skill.

The strongest pattern is:

> A skill defines the workflow; an MCP tool or CLI supplies the capability; a
> hook or test protects the invariant.

## Maintenance loop

Maintain the harness in natural language and keep the result under version
control:

1. State the unexpected outcome and the expected behavior.
2. Ask the agent to reproduce the failure and identify its earliest cause.
3. Route the fix to the correct layer instead of adding another reminder.
4. Add a mechanical check when the requirement is objectively testable.
5. Remove obsolete or duplicated guidance.
6. Run the next real workflow and verify the observable result.

Prefer a small, tested harness over a large collection of copied prompts.

## Primary references

- [Agent Skills open standard](https://agentskills.io/)
- [AGENTS.md guide](https://agents.md/)
- [Claude Code memory and rules](https://code.claude.com/docs/en/memory)
- [Claude Code skills](https://code.claude.com/docs/en/skills)
- [Claude Code hooks](https://code.claude.com/docs/en/hooks)
- [Claude Code MCP](https://code.claude.com/docs/en/mcp)
- [Codex manual](https://developers.openai.com/codex/codex-manual.md)
