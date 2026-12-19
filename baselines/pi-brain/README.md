# Pi-Brain Baselines — Normative Layer

These four files are copied verbatim from `jaredlknowlton81/pi-brain` at commit `2213b57` (tree SHA `2213b57ae1c3d81d925b92f50649ad575d2ef2b9`), pulled 2026-12-18.

They are the **normative baseline** this runtime is measured against. pi-brain remains the source of truth; this directory is a pinned snapshot, not a fork.

## Files

| File | Role |
| --- | --- |
| `identity-template.md` | Agent persona, hard red lines, voice, first-message gate |
| `memory-contract.md` | Two-layer memory: daily notes + distilled MEMORY.md |
| `representation-schema.md` | Three-artifact Multitudes blend for representing the human principal |
| `six-zone-governance-spec-dec-2026.md` | Locked baseline spec, Rev 4 pointer, T1–T9 escalation registry |

## Sync rule

When pi-brain updates any of these, record a versioned delta in pi-brain's `research/agent-village/` directory *before* refreshing this snapshot. The runtime never silently drifts from the vault.

## How the runtime uses them

- **Hermes provisioning** reads `identity-template.md` to construct each resident's agent persona.
- **Memory volumes** are structured per `memory-contract.md` — daily notes append-only, MEMORY.md distilled on a separate job.
- **Control plane audit log** (Zone 4 movement log) must be hash-linked and externally sealed per the spec's Zone 4 requirements.
- **APPROVAL.md** enforces Zone 1 (Constitutional Kernel) invariants at the tool-call boundary.
- **right-to-leave** exit protocol implements T1 (Exit Obstruction) remedy and the meaningful-exit test's five holdings.
