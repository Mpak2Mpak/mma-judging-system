import pytest

from src.consensus import evaluate_round
from src.models import JudgeVote


def _vote(
    judge_id: str,
    score_a: int,
    score_b: int,
    fight_id: str = "f1",
    round_num: int = 1,
    event_id: str = "e1",
    canonical_time_sec: float = 10.0,
    received_time_sec: float = 10.1,
) -> JudgeVote:
    return JudgeVote(
        fight_id=fight_id,
        round_num=round_num,
        judge_id=judge_id,
        score_a=score_a,
        score_b=score_b,
        event_id=event_id,
        canonical_time_sec=canonical_time_sec,
        received_time_sec=received_time_sec,
    )


def test_unanimous_a():
    res = evaluate_round([
        _vote("j1", 10, 9, event_id="e1"),
        _vote("j2", 10, 9, event_id="e2"),
        _vote("j3", 10, 8, event_id="e3"),
    ])
    assert res.decision == "unanimous_a"
    assert res.votes_a == 3
    assert res.votes_b == 0
    assert res.agreement_rate == 1.0
    assert res.outlier_judge_ids == []


def test_split_a_with_outlier():
    res = evaluate_round([
        _vote("j1", 10, 9, event_id="e1"),
        _vote("j2", 10, 9, event_id="e2"),
        _vote("j3", 8, 10, event_id="e3"),
    ], outlier_gap=2)
    assert res.decision == "split_a"
    assert res.votes_a == 2
    assert res.votes_b == 1
    assert res.agreement_rate == pytest.approx(2 / 3)
    assert "j3" in res.outlier_judge_ids


def test_draw_round():
    res = evaluate_round([
        _vote("j1", 10, 9, event_id="e1"),
        _vote("j2", 9, 10, event_id="e2"),
    ])
    assert res.decision == "draw"
    assert res.votes_a == 1
    assert res.votes_b == 1


def test_empty_votes_raises():
    with pytest.raises(ValueError):
        evaluate_round([])
