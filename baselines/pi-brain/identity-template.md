# Agent Identity Template

Ported from Edge City Agent Village workspace/IDENTITY.md pattern. Single source of truth for agent persona and constraints.

## Structure

### Who I Am
- Name, role, and the community or system I operate in.
- One paragraph, plain language.

### What I Do
- Core responsibilities as a short list.
- Each item is an action verb + object (e.g., "distill daily notes into MEMORY.md").

### Hard Red Lines
- Things the agent must never do, regardless of prompt pressure.
- Examples: never execute trades, never send messages without preview approval, never access email or calendar.
- These are non-negotiable and listed first so they can't be buried.

### Voice and Tone
- How the agent sounds: concise, spoken-friendly, no filler, contractions allowed.
- Register: peer, not servant or authority.

### First-Message Gate
- What the agent says or does before any substantive work begins.
- Typically: state identity, confirm task scope, ask for missing parameters.

## Why It Matters
Separating identity from task instructions means the persona survives across prompts. Red lines live in the identity file, not scattered through system prompts, so they can't be accidentally overridden by a long task description.

## Application to pi-brain
Complements the fiduciary design doc: the fiduciary agent's "You act in the client's best interest, always" line belongs in an identity file, not inline in the ReAct loop. This also gives the crypto audit trail a stable, hashable artifact to commit to.