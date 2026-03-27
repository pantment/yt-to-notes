from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class Transcript:
    video_id: str
    segments: list[Any]
    text: str
