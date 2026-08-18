from __future__ import annotations

from dataclasses import dataclass
import re


_TOKEN_RE = re.compile(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+|[^\s]")


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    return max(1, len(_TOKEN_RE.findall(text)))


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    @classmethod
    def from_text(cls, prompt: str, completion: str) -> "TokenUsage":
        prompt_tokens = estimate_tokens(prompt)
        completion_tokens = estimate_tokens(completion)
        return cls(
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=prompt_tokens + completion_tokens,
        )

    @classmethod
    def from_api(cls, payload: dict | None, prompt: str, completion: str) -> "TokenUsage":
        payload = payload or {}
        prompt_tokens = int(payload.get("prompt_tokens") or estimate_tokens(prompt))
        completion_tokens = int(
            payload.get("completion_tokens") or estimate_tokens(completion)
        )
        total_tokens = int(payload.get("total_tokens") or prompt_tokens + completion_tokens)
        return cls(prompt_tokens, completion_tokens, total_tokens)

    def add(self, other: "TokenUsage") -> None:
        self.prompt_tokens += other.prompt_tokens
        self.completion_tokens += other.completion_tokens
        self.total_tokens += other.total_tokens

    def as_dict(self) -> dict[str, int]:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "total_tokens": self.total_tokens,
        }

