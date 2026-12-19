"""Village control plane: provisioning, routing, permission checks, audit."""
import hashlib
import json
import os
from contextlib import asynccontextmanager

import asyncpg
import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATABASE_URL = os.environ["DATABASE_URL"]
MODEL_GATEWAY = os.environ.get("MODEL_GATEWAY", "https://openrouter.ai/api/v1")

pool: asyncpg.Pool | None = None
approval_policy: str = ""


@asynccontextmanager
async def lifespan(app: FastAPI):
    global pool, approval_policy
    pool = await asyncpg.create_pool(DATABASE_URL)
    with open("/app/APPROVAL.md") as f:
        approval_policy = f.read()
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
    args: dict = {}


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
    """Fail-closed permission check before any tool executes."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT status FROM residents WHERE id = $1", req.resident_id)
        if row is None or row["status"] != "active":
            await _audit(req.resident_id, req.tool, req.target, "blocked", {"reason": "resident not active"})
            raise HTTPException(403, "Resident not active")

        allowed = _evaluate_policy(req.tool, req.target)
        outcome = "allowed" if allowed else "blocked"
        await _audit(req.resident_id, req.tool, req.target, outcome, req.args)
        if not allowed:
            raise HTTPException(403, f"Policy blocked tool '{req.tool}' on target '{req.target}'")
    return {"allowed": True}


@app.post("/inference")
async def proxy_inference(resident_id: str, payload: dict):
    """Model gateway. All inference routes through here for metering and budget caps."""
    async with httpx.AsyncClient(timeout=120) as client:
        resp = await client.post(f"{MODEL_GATEWAY}/chat/completions", json=payload, headers={
            "Authorization": f"Bearer {os.environ.get('OPENROUTER_API_KEY', '')}"
        })
    await _audit(resident_id, "inference", MODEL_GATEWAY, "allowed", {"tokens": resp.json().get("usage", {})})
    return resp.json()


async def _audit(resident_id: str, action: str, target: str | None, outcome: str, detail: dict):
    async with pool.acquire() as conn:
        await conn.execute(
            "INSERT INTO audit_log (resident_id, action, target, outcome, detail) VALUES ($1, $2, $3, $4, $5::jsonb)",
            resident_id, action, target, outcome, json.dumps(detail),
        )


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
