from __future__ import annotations

from dataclasses import dataclass, field
import importlib.util
import json
from pathlib import Path
import time
from types import ModuleType
from typing import Any, Callable

from .cases import ScriptCase
from .clients import BaseLLMClient, LLMResponse, Message
from .usage import TokenUsage, estimate_tokens


class BudgetExceeded(RuntimeError):
    pass


@dataclass
class WorkflowResult:
    script: str
    trace: list[dict[str, Any]] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    success: bool = True
    error: str | None = None


class RunContext:
    def __init__(
        self,
        *,
        case_id: str,
        workflow_name: str,
        beta: float,
        emergency_token_cap: int,
        live_trace_path: str | Path | None = None,
        record_key: str | None = None,
    ) -> None:
        self.case_id = case_id
        self.workflow_name = workflow_name
        self.beta = beta
        self.emergency_token_cap = emergency_token_cap
        self.production_usage = TokenUsage()
        self.calls: list[dict[str, Any]] = []
        self.trace: list[dict[str, Any]] = []
        self.generator_model: str | None = None
        self.live_trace_path = Path(live_trace_path) if live_trace_path else None
        self.record_key = record_key
        if self.live_trace_path:
            self.live_trace_path.parent.mkdir(parents=True, exist_ok=True)
            self.live_trace_path.touch(exist_ok=True)

    def record(self, event: str, **payload: Any) -> None:
        safe_payload = _json_safe(payload)
        item = {"event": event, **safe_payload}
        self.trace.append(item)
        self._write_live_event(item)

    def record_call(
        self,
        *,
        purpose: str,
        model: str,
        usage: TokenUsage,
        prompt_chars: int,
        completion_chars: int,
    ) -> None:
        item = {
            "purpose": purpose,
            "model": model,
            "usage": usage.as_dict(),
            "prompt_chars": prompt_chars,
            "completion_chars": completion_chars,
        }
        if self.generator_model is None:
            self.generator_model = model
        self.calls.append(item)
        self.production_usage.add(usage)
        self.record("llm_call", **item)
        if self.production_usage.total_tokens > self.emergency_token_cap:
            raise BudgetExceeded(
                f"production token cap exceeded: "
                f"{self.production_usage.total_tokens} > {self.emergency_token_cap}"
            )

    def _write_live_event(self, item: dict[str, Any]) -> None:
        if not self.live_trace_path:
            return
        live_item = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "case_id": self.case_id,
            "workflow_name": self.workflow_name,
            "beta": self.beta,
            "record_key": self.record_key,
            **item,
        }
        with self.live_trace_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(_json_safe(live_item), ensure_ascii=False) + "\n")


class WorkflowLLM:
    def __init__(self, client: BaseLLMClient, ctx: RunContext) -> None:
        self.client = client
        self.ctx = ctx

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        purpose: str = "generation",
    ) -> str:
        messages: list[Message] = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        response = self.client.complete(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        prompt_text = system + "\n" + user
        usage = response.usage
        if usage.total_tokens <= 0:
            usage = TokenUsage.from_text(prompt_text, response.text)
        self.ctx.record_call(
            purpose=purpose,
            model=response.model,
            usage=usage,
            prompt_chars=len(prompt_text),
            completion_chars=len(response.text),
        )
        return response.text


WorkflowFn = Callable[[ScriptCase, WorkflowLLM, float, RunContext], WorkflowResult | str]


def load_workflow(path: str | Path) -> tuple[str, WorkflowFn, ModuleType]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    module_name = f"workflow_{path.stem}_{abs(hash(path))}"
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot import workflow from {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    run = getattr(module, "run", None)
    if not callable(run):
        raise RuntimeError(f"Workflow {path} must define callable run(case, llm, beta, ctx)")
    name = str(getattr(module, "NAME", path.stem))
    return name, run, module


def normalize_workflow_result(
    value: WorkflowResult | str,
    *,
    ctx: RunContext,
) -> WorkflowResult:
    if isinstance(value, WorkflowResult):
        result = value
    else:
        result = WorkflowResult(script=str(value))
    if not result.trace:
        result.trace = list(ctx.trace)
    else:
        result.trace = [*ctx.trace, *result.trace]
    result.metadata.setdefault("production_usage", ctx.production_usage.as_dict())
    result.metadata.setdefault("llm_calls", ctx.calls)
    result.metadata.setdefault("script_estimated_tokens", estimate_tokens(result.script))
    return result


def _json_safe(value: Any) -> Any:
    if isinstance(value, dict):
        return {str(k): _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    return str(value)
