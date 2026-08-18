from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import time
import traceback

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from autotts_script.cases import load_cases
from autotts_script.clients import build_clients
from autotts_script.cli import load_env_file
from autotts_script.evaluation import _build_sample_record, _write_sample_exports
from autotts_script.usage import TokenUsage
from autotts_script.workflow import (
    BudgetExceeded,
    RunContext,
    WorkflowResult,
    load_workflow,
    normalize_workflow_result,
)


class CheckpointWorkflowLLM:
    def __init__(self, client, ctx: RunContext, checkpoint_path: Path) -> None:
        self.client = client
        self.ctx = ctx
        self.checkpoint_path = checkpoint_path
        self.checkpoint_path.parent.mkdir(parents=True, exist_ok=True)
        self.cached_calls = self._load_cached_calls()
        self.call_index = 0

    def complete(
        self,
        *,
        system: str,
        user: str,
        temperature: float = 0.7,
        max_tokens: int | None = 1600,
        purpose: str = "generation",
    ) -> str:
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]
        prompt_text = system + "\n" + user
        prompt_chars = len(prompt_text)
        call_no = self.call_index
        self.call_index += 1

        if call_no < len(self.cached_calls):
            item = self.cached_calls[call_no]
            if item.get("purpose") != purpose:
                raise RuntimeError(
                    "Checkpoint call mismatch at "
                    f"{call_no}: cached={item.get('purpose')} current={purpose}"
                )
            usage = TokenUsage(**item["usage"])
            text = str(item["text"])
            self.ctx.record(
                "llm_checkpoint_replay",
                call_index=call_no,
                purpose=purpose,
                completion_chars=len(text),
            )
            self.ctx.record_call(
                purpose=purpose,
                model=str(item["model"]),
                usage=usage,
                prompt_chars=int(item.get("prompt_chars") or prompt_chars),
                completion_chars=int(item.get("completion_chars") or len(text)),
            )
            return text

        response = self.client.complete(
            messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        usage = response.usage
        if usage.total_tokens <= 0:
            usage = TokenUsage.from_text(prompt_text, response.text)
        item = {
            "call_index": call_no,
            "purpose": purpose,
            "model": response.model,
            "usage": usage.as_dict(),
            "prompt_chars": prompt_chars,
            "completion_chars": len(response.text),
            "text": response.text,
        }
        with self.checkpoint_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(item, ensure_ascii=False) + "\n")
        self.ctx.record_call(
            purpose=purpose,
            model=response.model,
            usage=usage,
            prompt_chars=prompt_chars,
            completion_chars=len(response.text),
        )
        return response.text

    def _load_cached_calls(self) -> list[dict]:
        if not self.checkpoint_path.exists():
            return []
        calls = []
        for line_no, line in enumerate(
            self.checkpoint_path.read_text(encoding="utf-8").splitlines(),
            start=1,
        ):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                calls.append(json.loads(stripped))
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f"Invalid checkpoint JSON at line {line_no}: {exc}"
                ) from exc
        return calls


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Checkpointed sample-workflow runner")
    parser.add_argument("--env-file")
    parser.add_argument("--workflow", required=True)
    parser.add_argument("--prompts", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--case-id", required=True)
    parser.add_argument("--beta", type=float, default=0.5)
    parser.add_argument("--emergency-token-cap", type=int, default=300_000)
    parser.add_argument("--gen-timeout", type=float)
    args = parser.parse_args(argv)

    if args.env_file:
        load_env_file(args.env_file)
    if args.gen_timeout:
        os.environ["GEN_TIMEOUT"] = str(args.gen_timeout)

    cases = [case for case in load_cases(args.prompts) if case.id == args.case_id]
    if not cases:
        raise RuntimeError(f"Case not found: {args.case_id}")
    case = cases[0]

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    workflow_name, run_fn, _module = load_workflow(args.workflow)
    shutil.copyfile(args.workflow, out_dir / f"{workflow_name}_snapshot.py")

    generator, _judge = build_clients(mock=False)
    ctx = RunContext(
        case_id=case.id,
        workflow_name=workflow_name,
        beta=args.beta,
        emergency_token_cap=args.emergency_token_cap,
    )
    llm = CheckpointWorkflowLLM(generator, ctx, out_dir / "llm_checkpoint.jsonl")
    started_at = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    ctx.record("start", case_id=case.id, beta=args.beta)

    try:
        value = run_fn(case, llm, args.beta, ctx)
        result = normalize_workflow_result(value, ctx=ctx)
        result.success = True
        ctx.record("finish", success=True)
    except BudgetExceeded as exc:
        ctx.record("finish", success=False, error=str(exc))
        result = WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={"production_usage": ctx.production_usage.as_dict(), "llm_calls": ctx.calls},
            success=False,
            error=str(exc),
        )
    except Exception as exc:
        ctx.record("finish", success=False, error=str(exc))
        result = WorkflowResult(
            script="",
            trace=list(ctx.trace),
            metadata={
                "production_usage": ctx.production_usage.as_dict(),
                "llm_calls": ctx.calls,
                "traceback": traceback.format_exc(limit=8),
            },
            success=False,
            error=str(exc),
        )

    record = _build_sample_record(
        case=case,
        beta=args.beta,
        workflow_name=workflow_name,
        workflow_result=result,
        ctx=ctx,
        started_at=started_at,
        stage="full",
        sample_index=1,
        repeats=1,
    )
    records_path = out_dir / "records.jsonl"
    records_path.write_text(json.dumps(record, ensure_ascii=False) + "\n", encoding="utf-8")
    _write_sample_exports(out_dir=out_dir, records=[record])
    summary = {
        "workflow_name": workflow_name,
        "case_count": 1,
        "success_count": 1 if result.success else 0,
        "production_tokens": ctx.production_usage.as_dict()["total_tokens"],
        "artifacts_path": str(out_dir / "artifacts"),
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if result.success else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
