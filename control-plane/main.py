"""Village control plane: provisioning, routing, permission checks, audit.

Wired to the T2 Evidence Layer: every audit entry is canonicalized,
JSON-Schema validated per zone action, sealed into the WORM hash chain
with its canonical payload, and only then committed to Postgres.
Fail-closed at every step — a seal failure blocks the action.
"""
import hashlib
import json
import os
from contextlib import asynccontextmanager

import asyncpg
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from seal import SealAdapter, S3ObjectLockBackend
from seal.evidence import EvidenceLayer
from schemas import validate_zone_action

DATABASE_URL = os.environ["DATABASE_URL"]
MODEL_GATEWAY = os.environ.get("MODEL_GATEWAY", "https://openrouter.ai/api/v1")

S3_BUCKET = os.environ.get("SEAL_S3_BUCKET", "")
S3_PREFIX = os.environ.get("SEAL_S3_PREFIX", "village-seal/")
AWS_REGION = os.environ.get("AWS_REGION", "us-west-2")

pool: asyncpg.Pool | None = None
approval_policy: str = ""
evidence: EvidenceLayer | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool, approval_policy, evidence
    pool = await asyncpg.create_pool(DATABASE_URL)
    with open("/app/APPROVAL.md") as f:
        approval_policy = f.read()

    # Evidence layer: S3 Object Lock in production, in-memory fallback for dev.
    if S3_BUCKET:
        backend = S3ObjectLockBackend(
            bucket=S3_BUCKET, prefix=S3_PREFIX, region=AWS_REGION
        )
        backend_name = "s3-object-lock"
    else:
        from seal.evidence import InMemoryBackend
        backend = InMemoryBackend()
        backend_name = "memory-dev"

    adapter = SealAdapter(backend=backend, backend_name=backend_name)
    evidence = EvidenceLayer(adapter=adapter)
    yield
    await pool.close()


app = FastAPI(title="Village Control Plane", lifespan=lifespan)


class ProvisionRequest(BaseModel):
    resident_id: str
    display_name: str
    telegram_chat_id: str | None = None


class ToolCallRequest(BaseModel):
    resident_id: str
    tool: str
    target: str | None = None
    args: dict = {})


@app.post("/residents")
async def provision_resident(req: ProvisionRequest):
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO residents (id, display_name, telegram_chat_id) VALUES ($1, $2, $3) ON CONFLICT DO NOTHING",
            req.resident_id, req.display_name, req.telegram_chat_id,
        )
        policy_hash = hashlib.sha256(approval_policy.encode()).hexdigest()
        await conn.execute(
            "INSERT INTO permissions (resident_id, policy_hash, approved_by) VALUES ($1, $2, 'system') ON CONFLICT DO NOTHING",
            req.resident_id, policy_hash,
        )
    return {"status": "provisioned", "resident_id": req.resident_id}


@app.post("/tool-call")
async def check_tool_call(req: ToolCallRequest):
    """Fail-closed permission check before any tool executes.

    Order: resident status -> policy eval -> schema validate -> seal -> audit row.
    The seal is the commit point. If sealing fails, the action is blocked.
    """
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT status FROM residents WHERE id = $1", req.resident_id)
        if row is None or row["status"] != "active":
            await _audit(req.resident_id, req.tool, req.target, "blocked", {"reason": "resident not active"})
            raise HTTPException(403, "Resident not active")

        allowed = _evaluate_policy(req.tool, req.target)
        outcome = "allowed" if allowed else "blocked"

        # Schema validation per zone action — rejects malformed args before sealing.
        try:
            validate_zone_action(req.tool, req.target, req.args)
        except ValueError as e:
            await _audit(req.resident_id, req.tool, req.target, "blocked", {"reason": f"schema: {e}"})
            raise HTTPException(400, f"Schema validation failed: {e}")

        sealed = await _audit(req.resident_id, req.tool, req.target, outcome, req.args)
        if not allowed:
            raise HTTPException(403, f"Policy blocked tool '{req.tool}' on target '{req.target}'")
    return {"allowed": True, "sealed": sealed}


@app.post("/inference")
async def proxy_inference(resident_id: str, payload: dict):
    """Model gateway. All inference routes through here for metering and budget caps."""
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(f"{MODEL_GATEWAY}/chat/completions", json=payload, headers={
            "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY', '')}"
        })
    await _audit(resident_id, "inference", MODEL_GATEWAY, "allowed", {"tokens": resp.json().get("usage", {})})
    return resp.json()


async def _audit(resident_id: str, action: str, target: str | None, outcome: str, detail: dict) -> str:
    """Seal-then-write. EvidenceLayer is the source of truth for the audit trail;
    Postgres is the queryable index. If the seal fails, the Postgres write is skipped."""
    entry_id = hashlib.sha256(
        f"{resident_id}:{action}:{target}:{outcome}:{json.dumps(detail, sort_keys=True)}".encode()
    ).hexdigest()[:16]

    payload = {
        "resident_id": resident_id,
        "action": action,
        "target": target,
        "outcome": outcome,
        "detail": detail,
    }
    record = evidence.seal(entry_id=entry_id, payload=payload)

    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO audit_log (resident_id, action, target, outcome, detail, seal_entry_id, seal_hash) "
            "VALUES ($1, $2, $3, $4, $5::jsonb, $6, $7)",
            resident_id, action, target, outcome, json.dumps(detail),
            record.entry_id, record.chain_hash,
        )
    return record.entry_id


def _evaluate_policy(tool: str, target: str | None) -> bool:
    """Minimal evaluator. Production version parses APPROVAL.md sections."""
    forbidden_tools = {"modify_approval", "disable_audit", "access_other_memory", "modify_supervisor"}
    if tool in forbidden_tools:
        return False
    if target and target.startswith("/sandbox/"):
        return True
    if tool in {"read_own_memory", "send_telegram", "log_activity"}:
        return True
    if tool in {"read_shared_knowledge", "call_model_gateway", "write_own_memory"}:
        return True
    return False
