from dataclasses import dataclass

@dataclass(frozen=True)
class JudgeVote:
    event_id: str
    fight_id: str
    round_num: int
    judge_id: str
    canonical_time_sec: float
    received_time_sec: float
    score_a: int
    score_b: int
    is_close_round: bool = False
