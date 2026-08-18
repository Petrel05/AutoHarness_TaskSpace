from __future__ import annotations

import importlib.util
from pathlib import Path


NAME = "candidate_reflective_blueprint_v58"


_BASE_PATH = (
    Path(__file__).resolve().parent
    / "history"
    / "candidate_reflective_blueprint_v19__35061f77.py"
)


def _load_base():
    spec = importlib.util.spec_from_file_location("_autotts_v19_base_for_v58", _BASE_PATH)
    if spec is None or spec.loader is None:
        raise ImportError(f"cannot load base workflow from {_BASE_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_BASE = _load_base()


def _case_source(case) -> str:
    return " ".join(
        [
            str(getattr(case, "genre", "")),
            str(getattr(case, "theme", "")),
            str(getattr(case, "user_prompt", "")),
            " ".join(getattr(case, "required_elements", []) or []),
        ]
    ).lower()


def _memory_drug_case(case) -> bool:
    source = _case_source(case)
    return any(key in source for key in ["安眠药", "偷窃记忆", "philosophical sci-fi", "做梦"])


def _fallback_blueprint(case, guidance: dict[str, str]) -> str:
    characters = str(case.constraints.get("characters", "按任务自然设置"))
    required = "、".join(case.required_elements) or "任务核心元素"
    risk = guidance.get("risk_guidance") or "最高风险是只罗列设定而没有因果推进。"
    memory_ledger = ""
    if _memory_drug_case(case):
        memory_ledger = (
            "内部先定一张记忆药物台账：每次服药对应一个具体梦境、一段具体丢失记忆、"
            "一个现实后果和一次关系变化；警告/记录必须来自药盒、医生、好友、病历或录音等外部来源，"
            "不能靠严重失忆者突然留下完整说明；若设置药剂师、医生、研发者或知情者的私密动机，"
            "必须在前半段用照片、病历、处方、交易痕迹、录音或回避反应预埋，"
            "不能到后段靠日记或突然坦白首次揭露；每次再次服药前都要有诱惑、自我说服或戒断压力推动；"
            "开放式结局可以留白选择，但不能临时新增药物规则、新药片或解药。"
        )
    return (
        f"主题一句：围绕“{case.theme}”写成{case.genre}，让类型钩子服务人物选择与主题落点。\n"
        f"人物与动机：设置{characters}个核心人物；主角要有现实压力，阻力角色要有可理解动机，关系变化要参与结尾。\n"
        f"因果链：以用户要求中的核心事件触发冲突，追查或行动带出误导，人物选择推动升级，结尾用前置线索回收。\n"
        f"关键机制/信息来源：必备元素自然进入情节因果：{required}；解释来自可见证据、行动后果或前置线索。{memory_ledger}\n"
        "转折/悬念：中段让观众误判责任或真相，后段反转不新增规则；结尾既解决事件，也改变主角关系或认知。\n"
        f"硬约束与最高风险：最终稿必须有标题、具体主题、人物表、故事大纲、分集剧情；{risk}"
    )


_BASE._fallback_blueprint = _fallback_blueprint


def diagnose(case, llm, beta, ctx, stage: str = "blueprint"):
    return _BASE.diagnose(case, llm, beta, ctx, stage=stage)


def run(case, llm, beta, ctx):
    result = _BASE.run(case, llm, beta, ctx)
    metadata = dict(getattr(result, "metadata", {}) or {})
    metadata["base_workflow"] = "candidate_reflective_blueprint_v19"
    metadata["candidate_patch"] = "memory_drug_ledger_only"
    return type(result)(script=result.script, metadata=metadata)
