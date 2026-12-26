from __future__ import annotations

from dataclasses import dataclass
from statistics import median
from typing import Sequence

from src.models import JudgeVote


@dataclass(frozen=True)
class RoundConsensus:
    fight_id: str
    round_num: int
    decision: str  # "unanimous_a", "unanimous_b", "split_a", "split_b", "draw"
    votes_a: int
    votes_b: int
    median_score_a: float
    median_score_b: float
    outlier_judge_ids: list[str]
    agreement_rate: float


def evaluate_round(votes: Sequence[JudgeVote], outlier_gap: int = 2) -> RoundConsensus:
    if not votes:
        raise ValueError("votes must not be empty")

    fight_id = votes[0].fight_id
    round_num = votes[0].round_num

    wins_a = sum(1 for v in votes if v.score_a > v.score_b)
    wins_b = sum(1 for v in votes if v.score_b > v.score_a)
    total = len(votes)

    if wins_a == total:
        decision = "unanimous_a"
    elif wins_b == total:
        decision = "unanimous_b"
    elif wins_a > wins_b:
        decision = "split_a"
    elif wins_b > wins_a:
        decision = "split_b"
    else:
        decision = "draw"

    diffs = [v.score_a - v.score_b for v in votes]
    med_diff = median(diffs)
    outliers = [
        v.judge_id
        for v, diff in zip(votes, diffs)
        if abs(diff - med_diff) >= outlier_gap
    ]

    majority_wins = max(wins_a, wins_b)
    agreement_rate = majority_wins / total

    return RoundConsensus(
        fight_id=fight_id,
        round_num=round_num,
        decision=decision,
        votes_a=wins_a,
        votes_b=wins_b,
        median_score_a=float(median(v.score_a for v in votes)),
        median_score_b=float(median(v.score_b for v in votes)),
        outlier_judge_ids=outliers,
        agreement_rate=agreement_rate,
    )
