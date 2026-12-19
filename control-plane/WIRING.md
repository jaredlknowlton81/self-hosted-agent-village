# Wiring: EvidenceLayer into the control-plane audit path

## What changed

`control-plane/main.py` no longer writes audit rows directly. The `_audit`
function now:

1. **Canonicalizes** the audit payload (resident, action, target, outcome, detail)
   via the EvidenceLayer's deterministic canonicalizer.
2. **Validates** the tool call against `schemas.py` — per-zone required fields
   and types — before sealing. Malformed actions are blocked with HTTP 400
   and still get a sealed "blocked" record, so the refusal itself is attested.
3. **Seals** the canonical payload through `EvidenceLayer.seal()`, which writes
   both the hash-chain entry and the content-addressed payload bytes to the
   WORM backend (S3 Object Lock in production, in-memory for dev).
4. **Indexes** the seal reference (`seal_entry_id`, `seal_hash`) into Postgres
   alongside the queryable audit row.

## Ordering guarantee

Seal-before-Postgres. If the WORM write fails, the Postgres INSERT is skipped
and the action returns an error to the caller. Postgres is a read-optimized
index over the sealed trail, never the source of truth.

## Schema validation scope

- Shape only: required fields, types, non-empty strings.
- Not semantics: whether the resident is permitted to perform the action is
  still the policy evaluator's job (fail-closed, APPROVAL.md).
- Unknown tools fail schema validation (no seal) and are then blocked by
  policy — double fail-closed.

## New dependency surface

- `seal.evidence.EvidenceLayer` (existing module, unchanged API)
- `seal.S3ObjectLockBackend` for production; `InMemoryBackend` auto-selected
  when `SEAL_S3_BUCKET` is unset.
- New env vars: `SEAL_S3_BUCKET`, `SEAL_S3_PREFIX`, `AWS_REGION`.

## What this does not solve

The enforcer-recursion problem remains: the control plane still signs its own
seal requests. The separate-verifier process (sampling sealed records with
independent credentials) is the next layer — flagged in EVIDENCE.md and the
six-zone baseline's Zone 7 gap analysis.

## Baseline promotion convention

`baselines/pi-brain/` is a vendored snapshot. pi-brain is the source of truth;
tracker edits land there first, and any prose change gets deliberately promoted
here rather than copied silently.
