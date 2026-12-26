from src.audit_log import append_vote, replay_votes
from src.models import JudgeVote


def test_append_and_replay(tmp_path):
    log_file = tmp_path / "events.jsonl"
    v1 = JudgeVote(
        event_id="e1",
        fight_id="quest18-f1",
        round_num=1,
        judge_id="J1",
        canonical_time_sec=300.0,
        received_time_sec=301.2,
        score_a=10,
        score_b=9,
    )
    append_vote(log_file, v1)
    loaded = replay_votes(log_file)

    assert loaded == [v1]
