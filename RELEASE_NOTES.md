# v0.1.0 — 2026-12-18

## Closed

- **Control plane** (`control-plane/main.py`): provision, policy evaluation, zone-action schema validation, seal-before-write audit path.
- **Evidence layer** (`seal/evidence.py`): content-addressed canonical payloads in WORM storage, three-check verification (re-hash, chain walk, payload-hash match).
- **Hash-chain seal adapter** (`seal/adapter.py`): genesis-anchored chain, S3 Object Lock compliance-mode backend, chain verification.
- **Schema validator** (`control-plane/schemas.py`): per-tool, per-zone JSON Schema enforcement; unknown tools refused before sealing.
- **Baselines** (`baselines/pi-brain/`): identity template, memory contract, representation schema, six-zone spec (Rev 4) pinned verbatim.

## Ordering invariant

Every state transition: canonicalize → validate schema → seal to WORM → write Postgres row with seal foreign keys. Seal failure aborts the write. Postgres is a read index, never source of truth.

## Explicit non-goals (deferred)

- Separate verifier sidecar with independent credentials — breaks enforcer-recursion but not yet built.
- Payload encryption at rest in the WORM bucket.
- Multi-resident provisioning automation beyond the single-resident scaffold.

## Measurement

The sealed trail is the product. If it can be replayed and verified independently of the running stack, v0.1 holds.