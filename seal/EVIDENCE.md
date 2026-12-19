# T2 Evidence Layer

## The gap it closes

The hash-chain adapter (seal/) mirrors only **hashes** into the WORM
store. That means a compromised control plane can write a false audit
entry to Postgres, compute its hash honestly, and have that hash
faithfully sealed externally. Zone 7's ground truth would then be
ground truth of a lie.

The T2 evidence layer seals the **canonical payload** alongside the
chain entry, into the same Object Lock bucket under a separate prefix
(`evidence/`), content-addressed by SHA-256 of the canonical bytes.

## How it works

1. Payload arrives as a Python dict (zone, action, resident, detail, ...).
2. `DeterministicCanonicalizer` produces canonical bytes: sorted keys,
   no whitespace, UTF-8. Same logical payload, same bytes, always.
3. SHA-256 of those bytes is the `canonical_hash`.
4. The hash-chain adapter seals an entry whose `payload_hash` is the
   `canonical_hash` — not a hash of the raw dict.
5. The canonical bytes themselves are written to `evidence/<canonical_hash>`
   in the same WORM backend, in the same operation. If either write
   fails, the seal fails.
6. `verify` fetches the sealed bytes, re-hashes, checks the chain, and
   confirms the chain entry's `payload_hash` matches. Three independent
   checks, any one of which catches tampering.

## What this does and does not solve

**Does:**
- Prevents silent payload rewriting after sealing.
- Gives Zone 7 a reconstructable ground truth: the sealed bytes are the
  event, not a pointer to a database row.
- Content-addressing means duplicate events deduplicate for free.

**Does not:**
- Stop a compromised control plane from sealing a *false but self-consistent*
  event (it can lie at write time; it cannot rewrite after). This is the
  enforcer-recursion problem from the six-zone spec, still open.
- Provide semantic validation — garbage in, canonicalized garbage out.
  Payload schema validation belongs in the control plane's policy
  evaluator, which is the next piece to build.

## Crosswalk

| Spec requirement | Implementation |
|---|---|
| Zone 4 movement log, external seal | `EvidenceLayer.seal` via WORM backend |
| Zone 7 accountability ground truth | Sealed canonical bytes, not internal DB |
| T2 evidence (payload integrity) | Content-addressed `evidence/` prefix |
| Hash chain continuity | Inherited from `SealAdapter` |
| pi-brain normative baseline | `baselines/pi-brain/six-zone-spec.md` Rev 4 |

## Next

- Wire `EvidenceLayer` into the control plane's audit path so every
  state transition seals through it, not through the hash adapter alone.
- Add payload schema validation (JSON Schema per zone action type)
  before canonicalization.
- Consider a periodic external verifier (separate process, separate
  credentials) that runs `verify` on a sample of sealed records —
  moving toward the independent-enforcer pattern the spec flags as open.
