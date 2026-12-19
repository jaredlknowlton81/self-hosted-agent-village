# Self-Hosted Agent Village

A personal, self-hosted implementation of the Agent Village architecture: isolated Hermes agents, private memory, sandboxed execution, and a permission layer you control.

**This is not a fork of Edge-City/agentvillage.** It is a ground-up rebuild of the *pattern* using components you own, designed to integrate with your existing governance and knowledge systems.

## The Five Systems

1. **Village layer (ODIN)** — coordinates residents, matches requests and offers, manages shared village state.
2. **Personal agents (Hermes)** — one independent agent per resident, each with its own config, memory, tools, and permissions.
3. **Memory and knowledge** — private per-agent memory plus a shared, access-controlled village knowledge base.
4. **Permission layer (APPROVAL.md)** — explicit policy for what agents can do without asking.
5. **Model infrastructure** — OpenRouter initially, local models later, behind a single gateway.

## Stack

- Ubuntu/Debian + Docker + Docker Compose
- PostgreSQL for identities, permissions, village metadata
- Telegram bots for resident communication
- OpenRouter for inference (swap to local via the gateway)
- Isolated container per resident

## Cost target

$20–50/month on a 4–8 GB VPS for a modest personal deployment. Local models need more hardware but the agent infrastructure itself runs fine without a GPU.

## Integration with your existing repos

| Repo | Role in this project |
| --- | --- |
| [six-zone-governance](https://github.com/jaredlknowlton81/six-zone-governance) | Constitutional kernel, zone mapping, T1 exit triggers |
| [right-to-leave](https://github.com/jaredlknowlton81/right-to-leave) | Consent-as-continuous-practice; agent refusal and exit rights |
| [pi-brain](https://github.com/jaredlknowlton81/pi-brain) | Source of truth: identity templates, memory contracts, representation schemas |

See [INTEGRATION.md](INTEGRATION.md) for the crosswalk.

## Quick start

```bash
git clone https://github.com/jaredlknowlton81/self-hosted-agent-village.git
cd self-hosted-agent-village
docker compose up -d
```

## Status

Scaffold and architecture docs. Runtime code (supervisor, control plane, Telegram gateway) is the next build phase.
