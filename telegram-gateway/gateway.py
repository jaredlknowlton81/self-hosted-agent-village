"""Telegram gateway: routes resident messages to their Hermes agent."""
import os

import httpx

CONTROL_PLANE = os.environ["CONTROL_PLANE_URL"]


async def route_message(resident_id: str, text: str) -> str:
    """Forward a resident message to the control plane for dispatch."""
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(f"{CONTROL_PLANE}/dispatch", json={
            "resident_id": resident_id,
            "message": text,
        })
        return resp.text


# Webhook handler and bot token management land here in the next phase.
print("Telegram gateway scaffold ready")
