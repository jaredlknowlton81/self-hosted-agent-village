# Integration Crosswalk

How this repo connects to your existing systems.

## six-zone-governance

- **Constitutional Kernel** → APPROVAL.md is the runtime enforcement of the kernel's invariants.
- **T1 (Right to Leave)** → every agent instance gets an exit pathway; refusal is a first-class action, not an error.
- **Zone 7 (Exit Remedy)** → the exit protocol from right-to-leave is wired into the supervisor's halt path.
- **Mapping file:** `six-zone-governance/MAPPING-AgentVillage-OffGrid.md`
- **Delta research:** `six-zone-governance/research/deltas/edge-city-agent-village-delta.md`

## right-to-leave

- **PATTERN.md** → the consent-as-continuous-practice loop is the interaction model between resident and agent.
- **UNFUNDED-NODE-EXIT-PROTOCOL.md** → adopted verbatim as the agent's exit procedure when policy or resources fail.
- **MEANINGFUL-EXIT-BRIDGE.md** → defines what constitutes a *complete* exit versus a partial one.

## pi-brain

- **research/agent-village/identity-template.md** → each Hermes instance is provisioned from this template.
- **research/agent-village/memory-contract.md** → the private-memory schema every agent must follow.
- **research/agent-village/representation-schema.md** → how agents represent themselves and each other in the village layer.
- **research/agent-village/six-zone-governance-spec-dec-2026.md** → the normative spec this implementation is measured against.
- **AGENTS.md / ETHICS.md** → the pi-brain constitution is inherited by every agent at provisioning time.

## Design rule

pi-brain is the source of truth. This repo is the runtime. six-zone-governance is the law. right-to-leave is the conscience. None of the four may drift from the others without an explicit, versioned delta recorded in pi-brain.
