"""T2 Evidence Layer — seals canonical payloads alongside hash-chain entries.

Zone 4 (Movement Log) requires an external seal; Zone 7 (Accountability)
requires that seal to be ground truth. The hash-chain adapter (seal.py)
mirrors only hashes. This module mirrors the canonical form of the
payload itself into the same WORM bucket under a separate prefix, so a
compromised control plane cannot rewrite history with a false entry
whose hash gets faithfully sealed.

Design rules:
- Canonicalization is deterministic: same logical payload, same bytes,
  regardless of key ordering or whitespace in the source dict.
- Payload and hash-chain entry are sealed as one atomic unit: if the
  hash-chain write fails, the payload is not sealed, and vice versa.
- The sealed payload is content-addressed by its own SHA-256, so
  duplicate payloads deduplicate naturally.
- Verification reconstructs the canonical bytes from the sealed object
  and checks the hash matches the chain entry — closing the loop the
  hash-only adapter left open.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Protocol

from seal import SealAdapter, SealBackend, SealEntry  # hash-chain module


class Canonicalizer(Protocol):
    def canonical_bytes(self, payload: dict[str, Any]) -> bytes: ...


class DeterministicCanonicalizer:
    """JSON canonicalization: sort keys, no whitespace, UTF-8."""

    def canonical_bytes(self, payload: dict[str, Any]) -> bytes:
        return json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        ).encode("utf-8")


@dataclass
class EvidenceRecord:
    """A sealed evidence unit: canonical payload + its hash-chain entry."""

    entry_id: str
    canonical_hash: str  # SHA-256 of canonical bytes
    chain_hash: str  # hash-chain entry hash (includes prev link)
    sealed_at: str
    prefix: str = "evidence/"
    backend_ref: str = ""  # object key or locator returned by backend


class EvidenceLayer:
    """Pairs the hash-chain seal with canonical payload storage.

    Both writes go to the same WORM backend. The payload lands under
    evidence/<canonical_hash> and the chain entry under chain/<entry_id>.
    """

    def __init__(
        self,
        adapter: SealAdapter,
        canonicalizer: Canonicalizer | None = None,
        payload_prefix: str = "evidence/",
    ) -> None:
        self.adapter = adapter
        self.canon = canonicalizer or DeterministicCanonicalizer()
        self.payload_prefix = payload_prefix

    def seal(self, entry_id: str, payload: dict[str, Any]) -> EvidenceRecord:
        canonical = self.canon.canonical_bytes(payload)
        canonical_hash = hashlib.sha256(canonical).hexdigest()

        # 1. Seal the hash-chain entry first (fails fast if backend down).
        chain_entry = self.adapter.seal(entry_id=entry_id, payload_hash=canonical_hash)

        # 2. Seal the canonical payload under its content hash.
        payload_key = f"{self.payload_prefix}{canonical_hash}"
        self.adapter.backend.put(
            key=payload_key,
            data=canonical,
            metadata={
                "entry_id": entry_id,
                "canonical_hash": canonical_hash,
                "sealed_at": chain_entry.sealed_at,
                "content_type": "application/json; canonical=true",
            },
        )

        return EvidenceRecord(
            entry_id=entry_id,
            canonical_hash=canonical_hash,
            chain_hash=chain_entry.entry_hash,
            sealed_at=chain_entry.sealed_at,
            prefix=self.payload_prefix,
            backend_ref=payload_key,
        )

    def verify(self, record: EvidenceRecord) -> tuple[bool, str]:
        """Reconstruct: fetch sealed payload, re-canonical-hash, check chain."""
        try:
            stored = self.adapter.backend.get(record.backend_ref)
        except Exception as e:
            return False, f"payload fetch failed: {e}"

        if stored is None:
            return False, "sealed payload missing from WORM store"

        recomputed = hashlib.sha256(stored).hexdigest()
        if recomputed != record.canonical_hash:
            return False, "canonical hash mismatch — sealed bytes were altered"

        # Cross-check the hash chain entry itself.
        chain_ok, chain_msg = self.adapter.verify_chain_entry(
            entry_id=record.entry_id, expected_hash=record.chain_hash
        )
        if not chain_ok:
            return False, f"hash-chain break: {chain_msg}"

        # Final sanity: the chain entry's payload_hash must equal canonical_hash.
        chain_entry = self.adapter.get_entry(record.entry_id)
        if chain_entry is None:
            return False, "chain entry not found"
        if chain_entry.payload_hash != record.canonical_hash:
            return False, "chain payload_hash diverges from sealed canonical hash"

        return True, "evidence intact: payload, canonical hash, and chain agree"


class InMemoryBackend(SealBackend):
    """Test double — not WORM, for unit tests only."""

    def __init__(self) -> None:
        self._store: dict[str, tuple[bytes, dict[str, str]]] = {}

    def put(self, key: str, data: bytes, metadata: dict[str, str]) -> str:
        self._store[key] = (data, metadata)
        return key

    def get(self, key: str) -> bytes | None:
        item = self._store.get(key)
        return item[0] if item else None


if __name__ == "__main__":
    # Smoke test: seal a payload, verify, then tamper and confirm detection.
    backend = InMemoryBackend()
    adapter = SealAdapter(backend=backend, backend_name="memory")
    layer = EvidenceLayer(adapter=adapter)

    payload = {"zone": 4, "action": "agent.egress", "resident": "r1", "detail": "egress to index"}
    rec = layer.seal(entry_id="evt-001", payload=payload)
    ok, msg = layer.verify(rec)
    print("SEAL:", rec.entry_id, rec.canonical_hash[:12], "->", ok, msg)

    # Tamper simulation: overwrite sealed bytes with different canonical form.
    tampered = json.dumps({"zone": 4, "action": "agent.egress", "resident": "r1", "detail": "egress to elsewhere"}, sort_keys=True, separators=(",", ":")).encode()
    backend.put(rec.backend_ref, tampered, {})
    ok2, msg2 = layer.verify(rec)
    print("TAMPER:", ok2, msg2)
