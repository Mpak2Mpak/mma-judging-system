from __future__ import annotations

import random
from pathlib import Path

from src.audit_log import append_many, replay_votes
from src.consensus import evaluate_round
from src.models import JudgeVote


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = int((len(ordered) - 1) * pct)
    return ordered[idx]


def run_simulation(
    num_fights: int = 200,
    rounds_per_fight: int = 3,
    lock_window_sec: float = 2.0,
    seed: int = 42,
    log_path: str | Path = "data/simulated_events.jsonl",
) -> dict[str, float]:
    rng = random.Random(seed)
    judges = ["J1", "J2", "J3"]
    all_votes: list[JudgeVote] = []

    for f_idx in range(num_fights):
        fight_id = f"fight-{f_idx + 1}"
        true_winner_a = rng.random() < 0.55

        for rnd in range(1, rounds_per_fight + 1):
            canonical_t = float(f_idx * 1000 + rnd * 300)
            for j_id in judges:
                lag = max(0.05, rng.gauss(1.1, 0.75))
                is_outlier = rng.random() < 0.08

                if true_winner_a:
                    score_a, score_b = (9, 10) if is_outlier else (10, 9)
                else:
                    score_a, score_b = (10, 9) if is_outlier else (9, 10)

                all_votes.append(
                    JudgeVote(
                        event_id=f"{fight_id}-r{rnd}-{j_id}",
                        fight_id=fight_id,
                        round_num=rnd,
                        judge_id=j_id,
                        canonical_time_sec=canonical_t,
                        received_time_sec=canonical_t + lag,
                        score_a=score_a,
                        score_b=score_b,
                    )
                )

    append_many(log_path, all_votes)
    replayed = replay_votes(log_path)

    lags = [v.received_time_sec - v.canonical_time_sec for v in replayed]
    late_count = sum(1 for lag in lags if lag > lock_window_sec)

    grouped: dict[tuple[str, int], list[JudgeVote]] = {}
    for v in replayed:
        grouped.setdefault((v.fight_id, v.round_num), []).append(v)

    split_rounds = 0
    for round_votes in grouped.values():
        res = evaluate_round(round_votes)
        if res.decision in ("split_a", "split_b"):
            split_rounds += 1

    total_rounds = len(grouped)
    summary = {
        "total_votes": float(len(replayed)),
        "p50_lag_sec": round(percentile(lags, 0.50), 3),
        "p95_lag_sec": round(percentile(lags, 0.95), 3),
        "p99_lag_sec": round(percentile(lags, 0.99), 3),
        "late_pct": round((late_count / max(1, len(replayed))) * 100, 2),
        "split_round_pct": round((split_rounds / max(1, total_rounds)) * 100, 2),
    }
    return summary


if __name__ == "__main__":
    stats = run_simulation()
    for key, val in stats.items():
        print(f"{key}: {val}")
