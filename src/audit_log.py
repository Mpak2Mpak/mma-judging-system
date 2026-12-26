from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

from src.models import JudgeVote


def append_vote(log_path: str | Path, vote: JudgeVote) -> None:
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(asdict(vote), ensure_ascii=False) + "\n")


def replay_votes(log_path: str | Path) -> list[JudgeVote]:
    path = Path(log_path)
    if not path.exists():
        return []
    votes: list[JudgeVote] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            votes.append(JudgeVote(**json.loads(line)))
    return votes


def append_many(log_path: str | Path, votes: Iterable[JudgeVote]) -> None:
    for vote in votes:
        append_vote(log_path, vote)
