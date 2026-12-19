"""Hermes personal agent runtime. One instance per resident."""
import asyncio
import os

import httpx

RESIDENT_ID = os.environ["RESIDENT_ID"]
CONTROL_PLANE = os.environ["CONTROL_PLANE_URL"]
SANDBOX = "/sandbox"


async def request_tool(tool: str, target: str | None = None, args: dict | None = None) -> dict:
    """Every tool call goes through the control plane. Fail closed on any error."""
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            resp = await client.post(f"{CONTROL_PLANE}/tool-call", json={
                "resident_id": RESIDENT_ID,
                "tool": tool,
                "target": target,
                "args": args or {},
            })
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            # Fail closed: if the permission check is unreachable, do not execute.
            return {"allowed": False, "error": f"permission check failed: {e}"}


async def main():
    print(f"Hermes agent starting for {RESIDENT_ID}")
    # Provisioning handshake
    async with httpx.AsyncClient(timeout=30) as client:
        await client.post(f"{CONTROL_PLANE}/residents", json={
            "resident_id": RESIDENT_ID,
            "display_name": RESIDENT_ID,
        })
    print(f"{RESIDENT_ID} provisioned and awaiting tasks")
    # Task loop would connect to the Telegram gateway / village layer here.
    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(main())
