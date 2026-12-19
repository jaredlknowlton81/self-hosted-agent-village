# External Seal Adapter — Zone 4 Movement Log

Closes the architectural gap flagged in `baselines/pi-brain/six-zone-spec.md`:
Zone 4 requires a movement log that the system being audited **cannot falsify**.
The in-stack `audit_log` (PostgreSQL) is internal; this adapter mirrors every
audit entry to an external store.

## Two backends

| Backend | When | Tamper resistance |
|---|---|---|
| `LocalChainBackend` | Dev / air-gapped | Append-only hash chain on disk. Falsifiable by root on same host — dev only. |
| `S3ObjectLockBackend` | Production | S3 Object Lock, **compliance mode**. WORM retention; `BypassGovernanceRetention` and `DeleteObject` denied even to bucket owner. |

## Chain structure

Each sealed entry is a frozen dataclass:

- `seq` — monotonic sequence number
- `resident_id` / `action` — what happened
- `payload_hash` — SHA-256 of the audit payload (payload itself stays in PostgreSQL)
- `prev_hash` — hash of the previous sealed entry (`genesis` for seq 1)
- `ts` — epoch timestamp
- `control_plane_sig` — signature from the control plane's key, binding the entry to the actor who wrote it

Entries form a **hash chain**: breaking any link is detectable by `verify_chain()`
without needing the original payloads. This is the Zone 7 ground truth.

## Wiring

The control plane calls `SealAdapter.seal_audit_entry()` immediately after every
`audit_log` INSERT — fire-and-forget on the hot path, with the seal write
async-retried. `audit_chain_health()` is exposed on a read-only admin endpoint
and run by the sidecar's healthcheck every five minutes.

## S3 bucket policy (required for production)

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyDeleteAndBypass",
      "Effect": "Deny",
      "Principal": "*",
      "Action": ["s3:DeleteObject", "s3:BypassGovernanceRetention", "s3:PutObject"],
      "Resource": "arn:aws:s3:::YOUR-BUCKET/audit-seal/*"
    }
  ]
}
```

Object Lock must be enabled at bucket creation in **compliance mode** with a
retention period (recommend 1 year, extendable). Compliance mode cannot be
disabled or overridden by anyone, including the AWS account root.

## What this does not solve

- It seals **hashes**, not payloads. A compromised control plane could still
  write a false payload to PostgreSQL whose hash is faithfully sealed.
  Payload integrity requires the six-zone T2 evidence layer (not yet built).
- The `control_plane_sig` field is only as strong as the key management.
  Production should use a hardware-backed key (YubiKey, TPM, or KMS) — see
  the open enforcer-recursion item in the six-zone spec.
