"""Structured context extraction for ecommerce customer service.

大白话：聊天历史像“整段聊天记录”，结构化上下文像“便签纸”。
用户说过订单号、预算、用途、商品编号后，我们把这些关键信息单独摘出来，
后面用户只说“物流呢”“游戏”“便宜点”，Agent 也更容易接上。
"""

from __future__ import annotations

import re
from typing import Any


ORDER_RE = re.compile(r"(?<![A-Za-z0-9])(?:OD)?\d{4,}(?![A-Za-z0-9])", re.IGNORECASE)
PRODUCT_RE = re.compile(r"(?<![A-Za-z0-9])P\d{3,}(?![A-Za-z0-9])", re.IGNORECASE)
BUDGET_RE = re.compile(r"(\d{3,6})\s*(?:元|块|左右|以内|预算)?")

USE_CASE_KEYWORDS = {
    "游戏": ["游戏", "打游戏", "电竞", "3a", "主机"],
    "学习": ["学生", "上课", "学习", "论文", "大学生"],
    "办公": ["办公", "文档", "表格", "开会"],
    "编程": ["编程", "代码", "开发", "python", "java"],
    "剪辑": ["剪辑", "视频", "渲染", "建模"],
}

CATEGORY_KEYWORDS = {
    "电脑": ["电脑", "笔记本", "游戏本", "轻薄本"],
    "手机": ["手机", "iphone", "安卓"],
    "平板": ["平板", "ipad"],
    "配件": ["充电器", "耳机", "键盘", "鼠标"],
}


def _first_match(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    if not match:
        return None
    return match.group(0).upper()


def _extract_order_id(text: str) -> str | None:
    if not any(keyword in text for keyword in ["订单", "物流", "快递", "包裹", "到哪", "取消"]):
        return None
    return _first_match(ORDER_RE, text)


def _extract_budget(text: str, order_id: str | None = None) -> int | None:
    cleaned_text = text
    if order_id:
        cleaned_text = cleaned_text.replace(order_id, " ")
    cleaned_text = PRODUCT_RE.sub(" ", cleaned_text)
    candidates = []
    for match in BUDGET_RE.finditer(cleaned_text):
        value = int(match.group(1))
        # 排除订单号、商品编号中的数字，保留常见预算区间。
        if 300 <= value <= 100000:
            candidates.append(value)
    if not candidates:
        return None
    return candidates[0]


def _keyword_bucket(text: str, mapping: dict[str, list[str]]) -> str | None:
    lowered = text.lower()
    for label, keywords in mapping.items():
        if any(keyword.lower() in lowered for keyword in keywords):
            return label
    return None


def extract_context_slots(text: str) -> dict[str, Any]:
    """Extract business slots from user text."""
    slots: dict[str, Any] = {}

    order_id = _extract_order_id(text)
    if order_id:
        slots["last_order_id"] = order_id

    product_id = _first_match(PRODUCT_RE, text)
    if product_id:
        slots["last_product_id"] = product_id

    budget = _extract_budget(text, order_id=order_id)
    if budget:
        slots["budget"] = budget

    use_case = _keyword_bucket(text, USE_CASE_KEYWORDS)
    if use_case:
        slots["use_case"] = use_case

    category = _keyword_bucket(text, CATEGORY_KEYWORDS)
    if category:
        slots["category"] = category

    if any(keyword in text for keyword in ["物流", "快递", "到哪"]):
        slots["last_business_intent"] = "logistics"
    elif any(keyword in text for keyword in ["订单", "状态"]):
        slots["last_business_intent"] = "order"
    elif any(keyword in text for keyword in ["退", "退款", "换货", "售后"]):
        slots["last_business_intent"] = "aftersales"
    elif any(keyword in text for keyword in ["推荐", "买", "预算", "哪个好", "对比"]):
        slots["last_business_intent"] = "shopping_guide"

    return slots


def merge_context_slots(old_slots: dict[str, Any], new_slots: dict[str, Any]) -> dict[str, Any]:
    """Merge new slots into old slots, keeping the latest explicit user info."""
    merged = dict(old_slots or {})
    for key, value in new_slots.items():
        if value not in (None, "", []):
            merged[key] = value
    return merged


def format_context_for_agent(slots: dict[str, Any]) -> str:
    """Turn structured slots into a short prompt block for the Agent."""
    if not slots:
        return ""

    labels = {
        "last_order_id": "最近订单号",
        "last_product_id": "最近商品编号",
        "budget": "预算",
        "use_case": "使用场景",
        "category": "商品类别",
        "last_business_intent": "最近业务意图",
    }
    lines = ["系统提示: 以下是从历史对话中提取出的结构化上下文，请优先用于理解短句追问。"]
    for key, label in labels.items():
        if key in slots:
            value = slots[key]
            if key == "budget":
                value = f"{value}元"
            lines.append(f"- {label}: {value}")
    return "\n".join(lines)
