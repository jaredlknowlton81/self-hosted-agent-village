# Agent Village Memory Contract

Ported from Edge City Agent Village (Edge-City/agentvillage). Two-layer memory system for durable agent knowledge.

## Layer 1: Daily Notes
- Append-only log of each session's key events, decisions, and observations.
- One file per day, timestamped entries.
- No curation at write time — capture everything raw.

## Layer 2: Distilled MEMORY.md
- Periodic job (every few days) reads recent daily notes and extracts durable facts.
- Format: short bullet points, one fact per line, dated.
- Overwrites stale entries rather than accumulating duplicates.
- Only promote facts that survived at least two independent sessions.

## Contract Rules
1. Daily notes are never edited after the day ends.
2. MEMORY.md is the only file agents read for long-term context at session start.
3. Distillation is a separate, explicit job — not done inline during normal operation.
4. Each distilled entry cites the daily-note dates it came from.

## Why It Matters
This separates capture from compression. The model does judgment at distillation time, not at recall time, which keeps session-start context small and reliable.

## Application to pi-brain
Map onto existing research notes: daily automation outputs become Layer 1, weekly tracker baselines become Layer 2. The fiduciary audit-trail design doc is a candidate for Layer 2 promotion once it stabilizes.