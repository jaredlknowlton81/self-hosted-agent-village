# Six-Zone Native Dialogue & Governance Architecture
## Locked Baseline — December 12, 2026
## Revision 4 Pointer — December 13, 2026

**Source:** Diagram shared in conversation (Dec 12, 2026). Functional zones, interfaces, governance boundaries, feedback escalation T1–T8.

**Status:** Spec only. No implementation. This is the first published version of a unified technical-plus-social escalation registry.

**Revision 4 (2026-12-13):** SPEC.md in jaredlknowlton81/six-zone-governance bumped to Revision 4. New Section 13 — Accountability & Remedy (Zone Seven, cross-cutting). Adds three cost classes (material, moral, structural), anti-diffusion floor, constitutional cost-externalization invariant, meaningful-exit test (five holdings), T1–T9 remedy routing with closure protocol, Andor mapping, honest limit on log trust. Standalone draft: ACCOUNTABILITY.md in same repo. Commit: cdafcc27.

---

## 1. Zone Map

### Zone 1 — Constitutional Kernel
Non-negotiable guarantees. Protect autonomy and technical effectiveness. Prevent unauthorized overrides of foundational rights. Maps to: Cedar policy language (AWS/Gavel) forbid rules that permits cannot override. **Rev 4 addition:** second kernel invariant — no person, agent, collective, or institution may externalize the cost of its own governance failure onto the party whose agency it was obligated to protect.

### Zone 2 — Local Sovereignty
Community decision-making authority and infrastructure. Permission-committed bridges (L1–L4) between local nodes. Explicitly authorized handoffs only. Maps to: Microsoft Entra automatic agent identities (one per agent, 60-day inactivity disable).

### Zone 3 — Cross-Network Interoperability
Explicit scope, expiry, revocation of permissions. Prevent silent authority transfer. Maps to: Hyland-AWS passport pattern — W3C Verifiable Credentials checked at two gateway points (before start, before every tool call).

### Zone 4 — Movement Log & Evidence Provenance
Timestamped, hash-linked record of every observation, interpretation, decision, outcome, closure. Maps to: S3 Object Lock in compliance mode, or DarkMatter sealed proof bundles (independently verifiable, stored outside system). **Rev 4 note:** accountability layer's integrity depends on this layer — if the log is falsified, Zone Seven audits with the criminal's own notes. External seal required.

### Zone 5 — Local Governance & Consent
Every inter-zone handoff requires consent. Material protocol changes require explicit authorization from consenting parties. Maps to: Das EP-51 non-delegable owner veto; AgentCore separation-of-duties approval (different principal approves than authored).

### Zone 6 — Feedback, Escalation & Remediation
Detect-timestamp-preserve-route-review-remediate-verify-close workflow. T1–T8 trigger registry. Maps to: Gavel tiered autonomy 0–3 + liveness monitor; Agentic Circuit Breaker escalate-and-recover step. **Rev 4:** each trigger now carries a remedy clause routing cost to the owing party.

### Zone 7 — Accountability & Remedy (Rev 4, cross-cutting)
Detect, attribute, route, and close the cost of any governance failure. Three cost classes with named owners: material to the zone exercising blocking power, moral to specific enabling actors named in the movement log, structural to the seam designers. Anti-diffusion floor: liability cannot sink below the actor holding narrowest decisive control. Meaningful-exit test: five holdings checked before any exit counts as exercised — housing, livelihood, accumulated memory, identity credentials, infrastructure access. Closure protocol: detect-timestamp-attribute-notify-deadline-verify-close, escalating zone to gateway to kernel on failure.

---

## 2. T1–T8 Escalation Trigger Registry

| ID | Trigger | Condition | Response |
|----|---------|-----------|----------|
| T1 | Exit Obstruction | Participant cannot leave freely or without penalty | Escalate for immediate examination of exit mechanism; resolve obstruction; verify exit is effective and non-punitive. **Rev 4:** remedy clause — compensation timeline, thirty days. Meaningful-exit test runs before exit declared exercised. |
| T2 | Permission Persistence | Permissions remain after expiry or revocation | Purge; validate from-source access; contain unauthorized access; verify expiry or revocation enforcement. **Rev 4:** moral-cost attribution to the actor who re-granted. |
| T3 | Clustered Exits | Multiple agents leave within relevant period | Investigate possible systemic causes without presuming causation; audit inter-agent dependencies; track departures as misconduct. **Rev 4:** structural cost to the gateway policy that failed to isolate the cluster. |
| T4 | Viability Failure | Community, subsystem, or governance arrangement fails | Investigate root cause; reorganize governance structure; reconstitute or sunset public quotient. **Rev 4:** splits — material to infrastructure provider, structural to whoever certified the zone viable. |
| T5 | Unresolved Reconciliation | Condition/reconciliation remains unresolved beyond applicable requirements | Preserve relative identity; unresolved differences; re-escalate; stop treating repeated escalation as resolution; preserve audit evidence. **Rev 4:** hard ninety-day clock or escalate to Zone Six review. |
| T6 | Verified Contradiction or Retry Exhaustion | Contradiction is verified or a process exhausts its prescribed retry budget | Stop treating repeated retries as resolution; preserve evidence; re-escalate with full context. **Rev 4:** mandatory review escalation into Zone Six policy review. |
| T7 | Correlated Infrastructure Failure | Multiple failures appear active within shared infrastructure | Investigate common dependency; authorize intrusive recovery; meet the common dependency and track recovery and verification. **Rev 4:** cross-zone case — cost distributes proportionally to each zone's share of the correlated dependency, proven by movement log. |
| T8 | Policy Review Trigger | Three consecutive deadline overruns within 30-day rolling window | Require witnessed policy review; preserve the most recent requirements; need cite-and-review records; require corrective action. **Rev 4:** also freezes the offending zone's authority transfers until remediated. |
| T9 | Accountability Layer Failure (Rev 4) | Routed cost fails verification at zone level | Escalate one level — zone to cross-network gateway. If it fails there, hits Constitutional Kernel directly; no zone veto. |

**Assembly note:** No off-the-shelf component covers T1–T8 as a unified registry. Assemble from Gavel liveness monitor (SLA timers), Anthropic conflict-classification logic (T5/T6), custom dispute ledger (T7), and custom taxonomy (T1–T4, T8). Rev 4 adds T9 as the escalation path for the accountability layer itself.

---

## 3. Governance Principles (1–7)

1. Dialogue is not authorization.
2. No objection recorded does not mean authorization.
3. Authority remains local unless explicitly and narrowly delegated.
4. Majority decisions cannot override reserved local authority.
5. Material protocol changes require technically effective, explicit consent and non-punitive process.
6. Material protocol changes require explicit consent from the parties whose consent is required.
7. Escalation must be evidence-based, reviewable, and accountable.

**Deployment requirement:** Deployment and implementation capabilities require independent verification.

**Rev 4 addition — Accountability principle:** Liability follows exercised power. The cost of preserving agency belongs primarily to those who design, control, and benefit from the system — not to those whose agency the system fails to protect.

---

## 4. Component Mapping (Open-Source / Production)

| Zone | Component | Type | Caveat |
|------|-----------|------|--------|
| 1 | Cedar (AWS) | Policy language | Forbid rules no permit can override |
| 2 | Microsoft Entra agent identities | Identity infra | 60-day inactivity auto-disable |
| 3 | W3C Verifiable Credentials (Hyland-AWS passport) | Credential check | Two gateway points |
| 4 | S3 Object Lock / DarkMatter proof engine | Immutable log | DarkMatter: no independent witness co-sign today |
| 5 | Das EP-51 / AgentCore SoD | Consent gate | EP-51: non-delegable owner veto |
| 6 | Gavel tiers 0–3 + Circuit Breaker | Escalation runtime | Degrade mode (autonomy drop) not in diagram |
| 7 | Custom (Rev 4) | Accountability runtime | No off-the-shelf equivalent; routes to zones 1, 4, 6 |

---

## 5. Seam Interfaces (Custom Build Required)

1. **Cedar ↔ W3C credentials:** Cedar does not natively evaluate W3C Verifiable Credential presentations. Bridge: credential-to-Cedar attribute translation layer.
2. **Entra ↔ provenance chain:** Entra identity events do not emit hash-linked audit entries. Bridge: event-to-receipt adapter writing to S3 Object Lock or DarkMatter bundle.
3. **T3 clustered-exit → Gavel governance chain:** No routing from multi-agent departure clustering into a governance review chain. Bridge: departure-event aggregator feeding Gavel tier escalation.
4. **Rev 4 — Accountability ↔ provenance:** Zone Seven reads the movement log for attribution. If the log is the falsified artifact, the layer has no independent ground truth. Bridge: external seal (S3 Object Lock compliance mode or DarkMatter proof bundle) outside any single zone's control.

These seams are where T-triggers would actually fire in a running system. Estimated integration effort: weekend prototype.

---

## 6. External Parallel Tracks (Not in Tracker Set)

- **Sangam Kumar Das (IETF drafts, Nov 2026):** Cross-organizational agent supervision. Self-expiring authority, threshold membership, independent enforcement points, EP-51 owner veto. Reference implementation: 188/188 tests passed. Families: EP-41/42 supervisor formation, EP-45/46 policy compatibility (strict intersection), EP-51/52 native-effect admission. Sub-claims E23-S001–S100. E23-S079: irreversible ops require fresh remediation authorization. E23-S065: contradictory receipts → DISPUTED, not newest-timestamp.
- **Autonomous Intelligence / ChronaGate:** 61-day red team, zero unauthorized executions. Pre-execution authorization grants.
- **Gavel:** Open-source governance runtime. Proposal → policy check → sandbox evidence → deterministic review → independent attestation → independent approval → scoped execution token → verified outcome. Tiered autonomy 0–3. Constitutional invariants.
- **Agentic Circuit Breaker:** Six runtime functions — observe, evaluate, contain, degrade, escalate, recover. Degrade = autonomy drop, middle path between fail-closed and remediation.
- **Containment Framework (Dec 2026 paper):** Five controls — verification gates, blast-radius limits, checkpointing with compensation, abstention with human escalation, independent audit traces.
- **Anthropic political-economy post (Dec 8, 2026):** Tragedy of commons, free-riding mapped to agent swarms. Quota rules and individual accountability tested in controlled reproductions.

---

## 7. Gap Analysis

- **Technical enforcement:** Converging (Das, Gavel, ChronaGate, Circuit Breaker).
- **Social escalation (T5/T6):** Anthropic only; no enforcement substrate.
- **Unified T1–T8 registry:** Nobody. This diagram is first known attempt. Rev 4 extends to T9.
- **Independent verification of witnesses:** Partial everywhere (DarkMatter admits no co-sign; Das claims it; Gavel has attestation but not third-party).
- **Accountability routing (Rev 4):** Specified in SPEC Section 13 but not implemented. The anti-diffusion floor and meaningful-exit test are the highest-risk components — both depend on the movement log's external seal.
- **Enforcer recursion (Rev 4, open):** Who enforces Zone Seven when Zone Seven fails? T9 routes to the kernel, but the kernel is text, not runtime. Unresolved.

---

## 8. Open Questions for Next Baseline

1. Does Das E23-S098 renegotiation epoch map to T8 policy-review trigger, or is there a structural hole?
2. Can Gavel's liveness monitor express T1 (exit obstruction) as a timeout-on-departure invariant?
3. Who operates the independent witness for zone-4 provenance in a non-DarkMatter deployment?
4. Edge City Bhutan (Mar 23–30, 2027): is formal-enforcement-plus-social-escalation on the agenda?
5. **Rev 4:** Can the meaningful-exit test's five holdings be evaluated automatically, or does it require a human witness at the gateway?
6. **Rev 4:** Who pays when the accountability layer itself is the failure — is T9's kernel escalation sufficient, or does the architecture need a Zone Eight?

---

## Notes

- Baseline date: 2026-12-12. Incremental updates only on material changes.
- Rev 4 pointer added 2026-12-13: SPEC.md Revision 4 live in six-zone-governance repo (commit cdafcc27). Accountability layer drafted as Zone Seven, cross-cutting. Not yet adopted into vault baseline — pressure-test before locking.
- Distinguishes confirmed facts (component capabilities, test counts) from project claims (roadmap phases, patent status).
- No email/calendar access used.
- Primary sources: foresight.org, edgecity.live, darkmatterlabs.org, IETF datatracker, arXiv (Containment Framework), Anthropic engineering blog.