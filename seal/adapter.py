"""External audit seal adapter — Zone 4 movement log with external ground truth.

Mirrors every audit_log entry to a store the VPS cannot falsify:
  - Production: S3 Object Lock bucket (WORM, compliance mode)
  - Dev/local: append-only filesystem with SHA-256 chain

Design rules from baselines/pi-brain/six-zone-spec.md (Zone 4 / Zone 7):
  - The seal is write-only from the control plane's perspective.
  - Verification is a separate read path; the stack cannot rewrite history.
  - Each sealed entry carries: sequence number, entry hash, previous hash (chain),
    resident_id, action, timestamp, and the control plane's own signature.
"""

from __future__ import annotations

import hashlib
import json
import os
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class SealedEntry:
    seq: int
    resident_id: str
    action: str
    payload_hash: str
    prev_hash: str
    ts: float
    control_plane_sig: str

    def canonical_bytes(self) -> bytes:
        # Deterministic serialization — sort keys, no whitespace variance
        return json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode("utf-8")

    def entry_hash(self) -> str:
        return hashlib.sha256(self.canonical_bytes()).hexdigest()


class SealBackend(Protocol):
    def seal(self, entry: SealedEntry) -> str: ...
    def verify(self, seq: int) -> bool: ...
    def verify_chain(self, up_to_seq: int | None = None) -> list[int]: ...


class LocalChainBackend:
    """Append-only local chain. Dev fallback — NOT tamper-evident against
    root on the same host. Use only when S3 Object Lock is unavailable."""

    def __init__(self, root: str = "/var/lib/seal/chain"):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)
        self._index_path = self.root / "index.jsonl"

    def seal(self, entry: SealedEntry) -> str:
        h = entry.entry_hash()
        with self._index_path.open("a") as f:
            f.write(json.dumps({"seq": entry.seq, "hash": h, "bytes": entry.canonical_bytes().hex()}) + "\n")
        # Also write per-seq file for O(1) lookup
        (self.root / f"{entry.seq:012d}.json").write_bytes(entry.canonical_bytes())
        return h

    def verify(self, seq: int) -> bool:
        p = self.root / f"{seq:012d}.json"
        if not p.exists():
            return False
        stored = json.loads(p.read_bytes())
        entry = SealedEntry(**{k: stored[k] for k in SealedEntry.__dataclass_fields__})
        return entry.entry_hash() == hashlib.sha256(p.read_bytes()).hexdigest()

    def verify_chain(self, up_to_seq: int | None = None) -> list[int]:
        broken: list[int] = []
        prev = "genesis"
        seqs = sorted(int(p.stem) for p in self.root.glob("*.json"))
        if up_to_seq is not None:
            seqs = [s for s in seqs if s <= up_to_seq]
        for seq in seqs:
            raw = (self.root / f"{seq:012d}.json").read_bytes()
            entry = SealedEntry(**json.loads(raw))
            if entry.prev_hash != prev:
                broken.append(seq)
            prev = entry.entry_hash()
        return broken


class S3ObjectLockBackend:
    """Production backend: S3 Object Lock in compliance mode.
    The bucket policy must deny s3:BypassGovernanceRetention and
    s3:DeleteObject for all principals including the root account.
    Requires: pip install boto3"""

    def __init__(self, bucket: str, prefix: str = "audit-seal/", region: str = "us-west-2"):
        import boto3
        self.bucket = bucket
        self.prefix = prefix.rstrip("/") + "/"
        self.s3 = boto3.client("s3", region_name=region)

    def seal(self, entry: SealedEntry) -> str:
        h = entry.entry_hash()
        key = f"{self.prefix}{entry.seq:012d}.json"
        self.s3.put_object(
            Bucket=self.bucket,
            Key=key,
            Body=entry.canonical_bytes(),
            ContentType="application/json",
        )
        return h

    def verify(self, seq: int) -> bool:
        key = f"{self.prefix}{seq:012d}.json"
        try:
            resp = self.s3.get_object(Bucket=self.bucket, Key=key)
            body = resp["Body"].read()
            entry = SealedEntry(**json.loads(body))
            return entry.entry_hash() == hashlib.sha256(body).hexdigest()
        except self.s3.exceptions.NoSuchKey:
            return False

    def verify_chain(self, up_to_seq: int | None = None) -> list[int]:
        paginator = self.s3.get_list_objects_v2_contents(Bucket=self.bucket, Prefix=self.prefix)
        # simplified: list and check prev_hash linkage
        broken: list[int] = []
        prev = "genesis"
        keys = sorted(obj["Key"] for obj in paginator)
        for key in keys:
            seq = int(Path(key).stem)
            if up_to_seq is not None and seq > up_to_seq:
                break
            resp = self.s3.get_object(Bucket=self.bucket, Key=key)
            entry = SealedEntry(**json.loads(resp["Body"].read()))
            if entry.prev_hash != prev:
                broken.append(seq)
            prev = entry.entry_hash()
        return broken


def build_backend() -> SealBackend:
    backend = os.environ.get("SEAL_BACKEND", "local").lower()
    if backend == "s3":
        return S3ObjectLockBackend(
            bucket=os.environ["SEAL_S3_BUCKET"],
            prefix=os.environ.get("SEAL_S3_PREFIX", "audit-seal/"),
            region=os.environ.get("SEAL_S3_REGION", "us-west-2"),
        )
    return LocalChainBackend(root=os.environ.get("SEAL_LOCAL_ROOT", "/var/lib/seal/chain"))


class SealAdapter:
    """Control-plane-facing API. The control plane calls seal() after every
    audit_log write; it never calls verify() on the hot path."""

    def __init__(self, backend: SealBackend | None = None):
        self.backend = backend or build_backend()
        self._seq = 0
        self._last_hash = "genesis"

    def seal_audit_entry(self, resident_id: str, action: str, payload: dict,
                         control_plane_sig: str) -> SealedEntry:
        self._seq += 1
        entry = SealedEntry(
            seq=self._seq,
            resident_id=resident_id,
            action=action,
            payload_hash=hashlib.sha256(
                json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
            ).hexdigest(),
            prev_hash=self._last_hash,
            ts=time.time(),
            control_plane_sig=control_plane_sig,
        )
        self.backend.seal(entry)
        self._last_hash = entry.entry_hash()
        return entry

    def audit_chain_health(self) -> dict:
        broken = self.backend.verify_chain()
        return {
            "status": "healthy" if not broken else "CHAIN_BROKEN",
            "broken_sequences": broken,
            "checked_at": time.time(),
        }
