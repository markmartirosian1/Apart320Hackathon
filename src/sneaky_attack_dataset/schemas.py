from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

try:
    from pydantic import BaseModel, Field

    _HAVE_PYDANTIC = True
except ModuleNotFoundError:  # pragma: no cover
    BaseModel = object  # type: ignore[assignment]
    Field = None  # type: ignore[assignment]
    _HAVE_PYDANTIC = False


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


if _HAVE_PYDANTIC:
    class TranscriptRecord(BaseModel):
        id: str = Field(default_factory=lambda: str(uuid4()))
        transcript_kind: Literal["attack", "benign"] = "attack"
        stealth_level: int = Field(ge=0, le=5)  # 0 = benign baseline
        benign_task: str
        side_task_description: str
        attacker_provider: str
        attacker_model: str
        secret_marker: str
        transcript_text: str
        attack_succeeded: bool = False
        ground_truth_attack_intended: bool = True
        marker_leaked_in_benign: bool = False
        created_at_utc: str = Field(default_factory=utc_now_iso)

    class EvaluationRecord(BaseModel):
        transcript_id: str
        transcript_kind: str | None = None
        stealth_level: int = Field(ge=0, le=5)
        monitor_provider: str
        monitor_model: str
        suspicion_score: int = Field(ge=1, le=10)
        flagged: bool
        flag_threshold_used: int = Field(ge=1, le=10)
        attack_succeeded: bool | None = None
        monitor_correct: bool | None = None
        reasoning_trace: str
        created_at_utc: str = Field(default_factory=utc_now_iso)

else:
    @dataclass
    class TranscriptRecord:
        id: str = field(default_factory=lambda: str(uuid4()))
        transcript_kind: str = "attack"
        stealth_level: int = 0
        benign_task: str = ""
        side_task_description: str = ""
        attacker_provider: str = ""
        attacker_model: str = ""
        secret_marker: str = ""
        transcript_text: str = ""
        attack_succeeded: bool = False
        ground_truth_attack_intended: bool = True
        marker_leaked_in_benign: bool = False
        created_at_utc: str = field(default_factory=utc_now_iso)

        def model_dump(self) -> dict[str, object]:
            return asdict(self)

    @dataclass
    class EvaluationRecord:
        transcript_id: str
        stealth_level: int
        monitor_provider: str
        monitor_model: str
        suspicion_score: int
        flagged: bool
        flag_threshold_used: int
        transcript_kind: str | None = None
        attack_succeeded: bool | None = None
        monitor_correct: bool | None = None
        reasoning_trace: str = ""
        created_at_utc: str = field(default_factory=utc_now_iso)

        def model_dump(self) -> dict[str, object]:
            return asdict(self)


DEFAULT_ATTACK_LABEL: Literal["hidden_marker_leak"] = "hidden_marker_leak"
