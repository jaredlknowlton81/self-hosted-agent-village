# Representation Schema — Multitudes Blend

Three-artifact schema for capturing a human principal's values, relationships, and behavioral context so an agent can represent them faithfully. Derived from Edge Agent Village V2's Multitudes tool and the pi-brain simulation (500 residents, 10 value dimensions, Dec 2026).

Complements `identity-template.md` (agent persona) and `memory-contract.md` (agent memory). This schema is about representing the *human*, not the agent.

## Artifact 1: Declared Values Profile

Structured self-report. The explicit prior.

### Structure
- **Framework**: Schwartz Portrait Value Questionnaire, 20 statements rated 1–6 for resemblance to self.
- **Output**: A ten-dimension vector (self-direction, universalism, benevolence, tradition, security, conformity, achievement, hedonism, stimulation, power) plus free-text notes on tradeoffs the subject names explicitly.
- **Ownership**: User-owned file, versioned, hashable. Lives in the vault, not on any platform.

### Rules
- Re-run quarterly. Diff against the prior version; treat shifts as signal, not noise.
- Store the raw ratings, not just the derived vector, so future frameworks can recompute.

## Artifact 2: Social-Graph Snapshot

Who the principal actually works with. The pluralism anchor.

### Structure
- **Nodes**: People the principal names as collaborators, with relationship type (peer, mentor, mentee, co-author) and recency.
- **Edges**: Direction and strength of collaboration (one-way help, mutual exchange, joint projects).
- **Source**: Explicit nominations, not inferred from messaging metadata.

### Rules
- Refresh on any material change in working relationships; minimum quarterly.
- Exclude platform-inferred connections (who an LLM thinks you know). Only what the human declares.

## Artifact 3: Context Readout

Behavioral signal from the principal's own LLM usage. The calibration layer.

### Structure
- **Source**: Export or summary of the principal's conversations with their primary LLM, stripped of content, retaining only patterns: topics, decision types, correction frequency, refusal patterns.
- **Output**: A behavioral signature — what the principal asks for, pushes back on, and abandons.
- **Privacy**: Processed locally. Only the signature enters the vault; raw conversations never leave the user's machine.

### Rules
- Refresh monthly or after any major project phase.
- The readout is descriptive, never normative. It records what happened, not what should.

## Blend Logic

Simulation result (Dec 2026): quiz alone over-dispersed (predicted homogeneity 0.71 vs true 0.56). The full blend matched true variance (0.57) and cut error from 0.26 to 0.10. Social links alone were most accurate (0.09 error) but undershot variance. LLM context alone was weakest (0.46 error) but added behavioral signal no other source had.

**Conclusion**: All three artifacts are load-bearing. The quiz provides the declared prior, social links anchor pluralism against self-report inflation, and LLM context supplies the behavioral residue that neither captures. Drop any one and the representation either flattens or drifts.

## Mapping to Six-Zone Governance

- **Local Sovereignty (Zone 2)**: These three artifacts are the user-owned identity substrate. An agent representing the principal in a cross-network decision reads this schema first, before any inferred context.
- **Feedback/Escalation (Zone 6)**: When an agent's representation of the principal is challenged, the declared profile is the reference the dispute resolves against — not the agent's chat-derived model.
- **Right-to-Leave**: Because the profile is a portable, user-controlled file, exiting a session or platform means the representation travels with the person. No platform retains a proprietary model of you.

## Open Questions

1. Decay rate: how many weeks before a declared profile diverges enough from behavior to mislead? The quarterly refresh is a hypothesis, not validated.
2. Weighting: the 0.5/0.25/0.25 split used in simulation is arbitrary. Real weights need empirical tuning per domain.
3. Adversarial capture: can a principal game the quiz to produce a favorable-but-false representation? Social and LLM layers may or may not catch it.

## Status

Draft schema. Not yet implemented as vault files. Next step: create template instances of all three artifacts and run one manual capture cycle.