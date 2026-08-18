from __future__ import annotations

from autotts_script.workflow import WorkflowResult


NAME = "direct_baseline"


SYSTEM = (
    "你是中文短剧/微电影编剧。严格遵守用户约束，输出中文，"
    "必须包含：标题、具体主题、人物表、故事大纲、分集剧情。"
)


def run(case, llm, beta, ctx):
    ctx.record("baseline_start", strategy="single_call")
    user = (
        "请直接完成下面的剧本生成任务，不要解释创作过程。\n\n"
        f"{case.to_prompt_block()}\n\n"
        "输出要求：\n"
        "1. 严格使用这些一级标题：标题、具体主题、人物表、故事大纲、分集剧情。\n"
        "2. 人物表需包含人物介绍、关系、动机。\n"
        "3. 分集剧情要体现冲突推进、转折或解释。\n"
        "4. 遵守长度、人物数量和必备元素约束。"
    )
    script = llm.complete(
        system=SYSTEM,
        user=user,
        temperature=0.75,
        max_tokens=None,
        purpose="direct_script",
    )
    ctx.record("baseline_finish", chars=len(script))
    return WorkflowResult(script=script, metadata={"strategy": "single_call"})
