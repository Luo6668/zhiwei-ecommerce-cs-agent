"""Agent Trace helpers.

这个文件只负责把一次客服问答背后的链路整理成可展示的信息。
它不参与模型决策，也不改变原来的业务逻辑。
"""

from __future__ import annotations

from typing import Any


TOOL_LABELS = {
    "query_order": ("订单查询", "MySQL 订单表"),
    "cancel_order": ("订单取消", "MySQL 订单表"),
    "query_logistics": ("物流追踪", "MySQL 物流表"),
    "check_stock": ("库存/价格查询", "MySQL 商品库存表"),
    "compare_products": ("商品对比", "MySQL 商品表"),
    "search_knowledge": ("知识库检索", "RAG 知识库"),
}


def _tool_summary(tool_calls: list[dict[str, Any]]) -> tuple[str, str, str]:
    if not tool_calls:
        return "LLM / 规则判断", "大模型 + 业务上下文", "Agent 综合问答"

    names = []
    sources = []
    abilities = []
    for call in tool_calls:
        name = call.get("name", "unknown")
        ability, source = TOOL_LABELS.get(name, (name, "业务工具"))
        names.append(name)
        sources.append(source)
        abilities.append(ability)

    return " / ".join(dict.fromkeys(names)), " / ".join(dict.fromkeys(sources)), " / ".join(dict.fromkeys(abilities))


def build_agent_trace(
    *,
    question: str,
    intent: str,
    latency: float,
    raw_intent: str | None = None,
    intent_confidence: float | None = None,
    used_history: bool = False,
    history_count: int = 0,
    tool_calls: list[dict[str, Any]] | None = None,
    context_slots: dict[str, Any] | None = None,
    updated_slots: dict[str, Any] | None = None,
    response_type: str = "agent_reasoning",
) -> dict[str, Any]:
    """Build a stable, frontend-friendly Agent trace payload."""
    tool_calls = tool_calls or []
    context_slots = context_slots or {}
    updated_slots = updated_slots or {}
    tool, source, ability = _tool_summary(tool_calls)
    business_tools = {"query_order", "cancel_order", "query_logistics", "check_stock", "compare_products"}
    tool_names = {call.get("name") for call in tool_calls}
    if tool_names & business_tools:
        route_label = "tool_call"
    elif "search_knowledge" in tool_names:
        route_label = "rag"
    else:
        route_label = intent

    if intent == "followup":
        ability = "多轮上下文承接"
        source = "历史对话 + 业务工具/知识库"
        if not tool_calls:
            tool = "Redis 会话记忆 + Agent 推理"
    elif intent == "chitchat":
        ability = "闲聊接待"
        tool = "FAQ / 直接回复"
        source = "内置欢迎话术"
    elif not tool_calls:
        # 对 RAG 或推荐类问题，模型有时会直接生成或通过知识库工具生成。
        if intent == "rag":
            ability = "知识库问答"
            tool = "search_knowledge / LLM 综合"
            source = "RAG 知识库 + 大模型"

    steps = [
        {
            "name": "意图识别",
            "detail": f"初始识别 {raw_intent or intent}，最终执行路由 {route_label}",
        },
        {
            "name": "上下文判断",
            "detail": (
                f"{'使用' if used_history else '未使用'}历史对话，最近读取 {history_count} 条记录；"
                f"结构化槽位 {len(context_slots)} 个，本轮更新 {len(updated_slots)} 个"
            ),
        },
        {
            "name": "执行方式",
            "detail": f"调用 {tool}，数据来源：{source}",
        },
        {
            "name": "回答生成",
            "detail": f"生成客服回复，耗时 {latency}s，类型：{response_type}",
        },
    ]

    if intent_confidence is not None:
        steps[0]["detail"] += f"，置信度约 {round(intent_confidence, 2)}"

    return {
        "ability": ability,
        "tool": tool,
        "source": source,
        "latency": latency,
        "intent": intent,
        "raw_intent": raw_intent or intent,
        "route": route_label,
        "used_history": used_history,
        "history_count": history_count,
        "context_slots": context_slots,
        "updated_slots": updated_slots,
        "tool_calls": tool_calls,
        "steps": steps,
        "execution_summary": f"本轮通过 {ability} 能力处理，主要使用 {tool}，来源为 {source}。",
    }
