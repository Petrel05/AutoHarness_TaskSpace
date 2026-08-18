from __future__ import annotations

from dataclasses import dataclass
import http.client
import json
import os
import socket
import time
from typing import Any, Sequence
import urllib.error
import urllib.request

from .usage import TokenUsage, estimate_tokens


Message = dict[str, str]


@dataclass
class LLMResponse:
    text: str
    usage: TokenUsage
    model: str
    raw: dict[str, Any] | None = None


class BaseLLMClient:
    model: str

    def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        response_format: dict[str, Any] | None = None,
    ) -> LLMResponse:
        raise NotImplementedError


class OpenAICompatibleClient(BaseLLMClient):
    """Minimal OpenAI-compatible chat completions client using the stdlib."""

    def __init__(
        self,
        *,
        base_url: str,
        api_key: str,
        model: str,
        timeout: float = 120.0,
        max_retries: int = 2,
        retry_delay: float = 0.5,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.model = model
        self.timeout = timeout
        self.max_retries = max(0, int(max_retries))
        self.retry_delay = max(0.0, float(retry_delay))

    @classmethod
    def from_env(cls, prefix: str) -> "OpenAICompatibleClient":
        base_url = os.environ.get(f"{prefix}_BASE_URL")
        api_key = os.environ.get(f"{prefix}_API_KEY")
        model = os.environ.get(f"{prefix}_MODEL")
        timeout = float(os.environ.get(f"{prefix}_TIMEOUT") or os.environ.get("LLM_TIMEOUT") or 120.0)
        max_retries = int(os.environ.get(f"{prefix}_RETRIES") or os.environ.get("LLM_RETRIES") or 2)
        missing = [
            name
            for name, value in [
                (f"{prefix}_BASE_URL", base_url),
                (f"{prefix}_API_KEY", api_key),
                (f"{prefix}_MODEL", model),
            ]
            if not value
        ]
        if missing:
            raise RuntimeError(
                "Missing model environment variables: " + ", ".join(missing)
            )
        return cls(
            base_url=base_url or "",
            api_key=api_key or "",
            model=model or "",
            timeout=timeout,
            max_retries=max_retries,
        )

    def _endpoint(self) -> str:
        if self.base_url.endswith("/chat/completions"):
            return self.base_url
        if self.base_url.endswith("/v1"):
            return f"{self.base_url}/chat/completions"
        return f"{self.base_url}/v1/chat/completions"

    def safe_config(self) -> dict[str, Any]:
        return {
            "base_url": self.base_url,
            "endpoint": self._endpoint(),
            "model": self.model,
            "api_key_present": bool(self.api_key),
            "api_key_length": len(self.api_key or ""),
            "timeout": self.timeout,
            "max_retries": self.max_retries,
        }

    def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        response_format: dict[str, Any] | None = None,
    ) -> LLMResponse:
        body: dict[str, Any] = {
            "model": self.model,
            "messages": list(messages),
            "temperature": temperature,
            "stream": False,
        }
        if max_tokens is not None:
            body["max_tokens"] = max_tokens
        if response_format is not None:
            body["response_format"] = response_format
        raw_body = ""
        last_transport_error: Exception | None = None
        payload: dict[str, Any] | None = None
        for attempt in range(self.max_retries + 1):
            request = urllib.request.Request(
                self._endpoint(),
                data=json.dumps(body).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                method="POST",
            )
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    raw_body = response.read().decode("utf-8")
                    payload = json.loads(raw_body)
                break
            except urllib.error.HTTPError as exc:
                detail = exc.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"LLM HTTP {exc.code}: {detail[:1000]}") from exc
            except json.JSONDecodeError as exc:
                preview = raw_body[:1000]
                raise RuntimeError(f"LLM returned non-JSON response: {preview}") from exc
            except (
                urllib.error.URLError,
                TimeoutError,
                socket.timeout,
                http.client.RemoteDisconnected,
                ConnectionResetError,
            ) as exc:
                last_transport_error = exc
                if attempt >= self.max_retries:
                    raise _transport_runtime_error(
                        exc=exc,
                        timeout=self.timeout,
                        model=self.model,
                        endpoint=self._endpoint(),
                    ) from exc
                time.sleep(self.retry_delay * (attempt + 1))
        if payload is None and last_transport_error is not None:
            raise _transport_runtime_error(
                exc=last_transport_error,
                timeout=self.timeout,
                model=self.model,
                endpoint=self._endpoint(),
            ) from last_transport_error
        if payload is None:
            raise RuntimeError("LLM request failed without response payload")

        choice = payload["choices"][0]
        message = choice.get("message") or {}
        text = _extract_message_text(message)
        prompt_text = "\n".join(m.get("content", "") for m in messages)
        usage = TokenUsage.from_api(payload.get("usage"), prompt_text, text)
        return LLMResponse(text=text, usage=usage, model=self.model, raw=payload)


def _transport_runtime_error(
    *,
    exc: Exception,
    timeout: float,
    model: str,
    endpoint: str,
) -> RuntimeError:
    if isinstance(exc, (TimeoutError, socket.timeout)):
        return RuntimeError(
            f"LLM request timed out after {timeout:.1f}s "
            f"(model={model}, endpoint={endpoint})"
        )
    return RuntimeError(
        f"LLM request failed after retryable transport error "
        f"(model={model}, endpoint={endpoint}): {exc}"
    )


class MockLLMClient(BaseLLMClient):
    """Deterministic local client for tests and dry runs."""

    def __init__(self, *, model: str = "mock-model", role: str = "generator") -> None:
        self.model = model
        self.role = role
        self.calls = 0

    def complete(
        self,
        messages: Sequence[Message],
        *,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        response_format: dict[str, Any] | None = None,
    ) -> LLMResponse:
        self.calls += 1
        prompt = "\n".join(m.get("content", "") for m in messages)
        if self.role == "judge" or "overall_score" in prompt or "评分" in prompt:
            text = self._judge_response(prompt)
        elif "rubric" in prompt.lower() or "评价标准" in prompt:
            text = self._rubric_response()
        else:
            text = self._script_response(prompt)
        usage = TokenUsage.from_text(prompt, text)
        return LLMResponse(text=text, usage=usage, model=self.model, raw={"mock": True})

    def _script_response(self, prompt: str) -> str:
        title = "午夜未完成的订单"
        theme = "人在被误解时仍然选择承担，真相来自一次克制的回望。"
        required = []
        marker = '"required_elements":'
        if marker in prompt:
            tail = prompt.split(marker, 1)[1][:300]
            required = [part.strip(' "[]，,') for part in tail.split(",")[:4]]
        required_line = "、".join([item for item in required if item]) or "核心线索"
        return (
            f"标题：《{title}》\n"
            f"具体主题：{theme}\n"
            "人物表：\n"
            "1. 林舟，便利店夜班店员，谨慎但有逃避倾向。\n"
            "2. 许曼，常来买热牛奶的护士，观察细致。\n"
            "3. 老周，附近小区保安，知道十年前的一段旧事。\n"
            "故事大纲：午夜订单连续出现，林舟以为有人恶作剧。"
            f"线索围绕{required_line}逐步展开，误导指向老周，"
            "最终发现订单来自自动续订系统，背后是一次迟到的道歉。\n"
            "分集剧情：\n"
            "第一集：午夜零点，系统弹出匿名订单，收货地址却不存在。\n"
            "第二集：林舟追查监控，发现许曼和老周都像在隐瞒。\n"
            "第三集：真相揭开，订单是旧手机账号留下的纪念提醒。"
            "林舟把热牛奶送到医院，完成一次温柔的告别。"
        )

    def _judge_response(self, prompt: str) -> str:
        score = 82
        if "标题" not in prompt or "人物表" not in prompt:
            score = 55
        payload = {
            "overall_score": score,
            "dimension_scores": {
                "task_following": 86,
                "logic_causality": 80,
                "theme_depth": 78,
                "character_depth": 76,
                "twist_suspense": 79,
                "structure_completeness": 88,
                "dialogue_scene": 74,
                "originality": 77,
            },
            "constraint_check": {
                "format_complete": True,
                "length_ok": True,
                "required_elements_ok": True,
                "notes": "Mock evaluation only.",
            },
            "strengths": ["结构完整", "主题表达清楚"],
            "issues": [
                {
                    "severity": "minor",
                    "location": "分集剧情第二集",
                    "description": "人物动机还可以更具体。",
                    "suggestion": "增加一个让角色必须行动的压力点。",
                }
            ],
            "revision_advice": ["强化关键选择的因果链。"],
            "scoring_rationale": "Mock judge checks format and returns a stable score.",
        }
        return json.dumps(payload, ensure_ascii=False)

    def _rubric_response(self) -> str:
        from .rubric import DEFAULT_RUBRIC

        return json.dumps(DEFAULT_RUBRIC, ensure_ascii=False)


def build_clients(mock: bool = False) -> tuple[BaseLLMClient, BaseLLMClient]:
    if mock:
        return (
            MockLLMClient(model="mock-generator", role="generator"),
            MockLLMClient(model="mock-judge", role="judge"),
        )
    return (
        OpenAICompatibleClient.from_env("GEN"),
        OpenAICompatibleClient.from_env("JUDGE"),
    )


def _extract_message_text(message: dict[str, Any]) -> str:
    content = message.get("content")
    if isinstance(content, str) and content:
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict):
                value = item.get("text") or item.get("content")
                if isinstance(value, str):
                    parts.append(value)
            elif isinstance(item, str):
                parts.append(item)
        if parts:
            return "\n".join(parts)
    for key in ("text", "output_text", "reasoning_content", "reasoning"):
        value = message.get(key)
        if isinstance(value, str) and value:
            return value
    return ""
