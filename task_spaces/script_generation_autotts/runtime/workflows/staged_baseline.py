from __future__ import annotations

from autotts_script.workflow import WorkflowResult


NAME = "staged_baseline"


SYSTEM = "你是中文短剧/微电影编剧。输出中文，遵守任务约束。"


def run(case, llm, beta, ctx):
    ctx.record("baseline_start", strategy="fixed_staged")
    theme = llm.complete(
        system=SYSTEM,
        user=(
            "请为下面任务生成一个更具体、更可拍的剧本主题。"
            "只输出“具体主题：...”一段。\n\n"
            f"{case.to_prompt_block()}"
        ),
        temperature=0.65,
        max_tokens=None,
        purpose="stage_theme",
    )
    characters = llm.complete(
        system=SYSTEM,
        user=(
            "基于任务和具体主题，生成人物表。每个人物包含介绍、关系、动机。"
            "控制人物数量符合约束。\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n具体主题：\n{theme}"
        ),
        temperature=0.7,
        max_tokens=None,
        purpose="stage_characters",
    )
    outline = llm.complete(
        system=SYSTEM,
        user=(
            "基于任务、主题和人物表，生成故事大纲。强调因果链、冲突升级、"
            "误导线索或转折，以及合理结尾。\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n{theme}\n\n人物表：\n{characters}"
        ),
        temperature=0.7,
        max_tokens=None,
        purpose="stage_outline",
    )
    episodes = llm.complete(
        system=SYSTEM,
        user=(
            "基于任务、主题、人物表和故事大纲，写最终剧本。"
            "必须使用一级标题：标题、具体主题、人物表、故事大纲、分集剧情。"
            "保留人物动机和关系，分集剧情体现转折和结尾解释。\n\n"
            f"任务：\n{case.to_prompt_block()}\n\n"
            f"{theme}\n\n人物表草案：\n{characters}\n\n故事大纲草案：\n{outline}"
        ),
        temperature=0.72,
        max_tokens=None,
        purpose="stage_final_script",
    )
    ctx.record("baseline_finish", chars=len(episodes))
    return WorkflowResult(
        script=episodes,
        metadata={
            "strategy": "fixed_staged",
            "intermediate_chars": {
                "theme": len(theme),
                "characters": len(characters),
                "outline": len(outline),
            },
        },
    )
