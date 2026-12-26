# Combat Judging Telemetry

An open-source prototype exploring **remote multi-judge scoring** in combat sports under the 10-point must system.

Instead of just storing scorecards, this project models the core systems problems of real-time remote judging:
- **Deterministic Consensus:** Computing round tallies, split-round rates, and inter-rater agreement across multiple judges.
- **Append-Only Audit Logging:** Recording every score event in JSON Lines (`events.jsonl`) so scorecards can be replayed and verified deterministically.
- **Latency & Jitter Simulation:** Measuring how broadcast/stream delay affects lock windows and flagging late or desynced submissions.

## Planned Architecture
- `src/models.py` — Data structures for judge score submissions
- `src/audit_log.py` — Append-only event logging and replay
- `src/consensus.py` — Round tally, disagreement flags, and agreement metrics
- `src/simulator.py` — Synthetic fight & network-jitter generator

## Status
**Phase 0:** Repository initialized.
