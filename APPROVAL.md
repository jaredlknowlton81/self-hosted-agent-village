# APPROVAL.md — Permission Layer

This file is the policy engine for every agent in the village. It is read at agent startup and enforced by the supervisor before any tool call executes.

## Principles

1. **Default deny.** An agent can do nothing unless this file (or a resident-specific override) allows it.
2. **Fail closed.** If APPROVAL.md is missing, malformed, or unreachable, agents halt rather than proceed.
3. **Explicit over implicit.** Wildcards are forbidden except in the `read` category for the agent's own memory directory.

## Global policy

### Always allowed (no prompt)

- Read own memory directory
- Read shared village knowledge marked `public`
- Send messages to the resident's own Telegram bot
- Log activity to the audit trail

### Allowed with notification (logged, not blocked)

- Read shared village knowledge marked `residents`
- Call the model gateway for inference
- Write to own memory

### Requires resident approval (blocked until granted)

- Any network request outside the allowlist
- Any write to shared infrastructure (PostgreSQL, shared knowledge)
- Any tool that modifies files outside the agent's sandbox
- Any action that spends money (API calls beyond a per-resident budget)

### Always forbidden

- Accessing another resident's private memory
- Modifying APPROVAL.md itself
- Disabling the audit trail
- Self-modifying the supervisor or permission checker

## Resident overrides

Each resident may place an `overrides.md` in their own sandbox. Overrides can only *tighten* policy, never loosen it. The supervisor rejects any override that expands the global allowlist.

## Cross-reference

This policy maps to the six-zone governance **Constitutional Kernel** (zone 0) and implements the **right-to-leave** pattern: an agent that detects a policy violation it cannot resolve may refuse the task and initiate an exit request per the UNFUNDED-NODE-EXIT-PROTOCOL.
