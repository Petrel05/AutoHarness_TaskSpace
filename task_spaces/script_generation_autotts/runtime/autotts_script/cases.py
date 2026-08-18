from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class ScriptCase:
    id: str
    genre: str
    theme: str
    user_prompt: str
    constraints: dict[str, Any]

    @property
    def output_format(self) -> list[str]:
        value = self.constraints.get("output_format", [])
        return [str(item) for item in value]

    @property
    def required_elements(self) -> list[str]:
        value = self.constraints.get("required_elements", [])
        return [str(item) for item in value]

    def to_prompt_block(self) -> str:
        return (
            f"任务ID: {self.id}\n"
            f"体裁: {self.genre}\n"
            f"主题线索: {self.theme}\n"
            f"用户要求: {self.user_prompt}\n"
            f"硬约束: {json.dumps(self.constraints, ensure_ascii=False)}"
        )


def load_cases(path: str | Path, limit: int | None = None) -> list[ScriptCase]:
    cases: list[ScriptCase] = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line_no, line in enumerate(handle, start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                payload = json.loads(stripped)
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at line {line_no}: {exc}") from exc
            cases.append(
                ScriptCase(
                    id=str(payload["id"]),
                    genre=str(payload["genre"]),
                    theme=str(payload["theme"]),
                    user_prompt=str(payload["user_prompt"]),
                    constraints=dict(payload.get("constraints", {})),
                )
            )
            if limit is not None and len(cases) >= limit:
                break
    return cases


def select_smoke_cases(cases: list[ScriptCase], count: int = 3) -> list[ScriptCase]:
    if len(cases) <= count:
        return list(cases)
    picks = [0, len(cases) // 2, len(cases) - 1]
    selected: list[ScriptCase] = []
    for idx in picks:
        if cases[idx] not in selected:
            selected.append(cases[idx])
        if len(selected) == count:
            return selected
    for case in cases:
        if case not in selected:
            selected.append(case)
        if len(selected) == count:
            break
    return selected

