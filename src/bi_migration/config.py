from __future__ import annotations
import json
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Config:
    source_tools: tuple = ("tableau", "qlik")
    target_tool: str = "quicksight"
    retire_max_monthly_views: int = 20
    parity_tolerance_pct: float = 0.5
    parity_warn_pct: float = 0.1
    max_quarantine_rate: float = 0.2
    wave_capacity: int = 12
    effort_points_per_complexity: float = 0.4

    @classmethod
    def from_json(cls, text: str) -> "Config":
        d = json.loads(text)
        if "source_tools" in d:
            d["source_tools"] = tuple(d["source_tools"])
        return cls(**d)
