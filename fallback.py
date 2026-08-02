import re
from typing import Optional


PRODUCT_ID_RE = re.compile(r"\bP\d{3,}\b", re.IGNORECASE)


def build_missing_parameter_reply(query: str, context_slots: dict) -> Optional[str]:
    """对明显缺少关键参数的问题做确定性追问。

    这层兜底放在 Agent 调大模型之前，目的不是替代 Agent，而是避免
    “查订单”“物流呢”这类问题在缺少订单号时被模型乱猜。
    """
    text = query.strip()

    has_order_context = bool(context_slots.get("last_order_id"))
    has_product_context = bool(context_slots.get("last_product_id"))
    product_ids = PRODUCT_ID_RE.findall(text)

    if _looks_like_order_query(text) and not has_order_context:
        return "可以的，请您提供一下订单号，例如 1001，我再帮您查询订单状态。"

    if _looks_like_logistics_query(text) and not has_order_context:
        return "可以帮您查物流，请先提供订单号，例如 1001。"

    if _looks_like_cancel_query(text) and not has_order_context:
        return "取消订单需要先确认订单号，请您提供订单号，例如 1001。"

    if _looks_like_stock_query(text) and not has_product_context and not product_ids:
        return "可以帮您查库存和价格，请提供商品编号，例如 P006。"

    if _looks_like_compare_query(text) and len(product_ids) < 2:
        return "商品对比需要至少两个商品编号，请您像这样发送：P006 和 P007 对比一下。"

    return None


def normalize_tool_result(result: str) -> str:
    """把工具层的原始错误结果转成更稳定的客服话术。"""
    if not result:
        return "当前系统没有返回有效结果，请稍后重试，或补充更具体的信息。"

    if "未找到订单" in result or "订单" in result and "不存在" in result:
        return f"{result}。请您检查订单号是否输入正确，或提供下单手机号/邮箱给人工客服进一步核对。"

    if "未找到商品" in result:
        return f"{result}。请您检查商品编号是否正确，例如 P006；也可以描述预算和用途，我帮您推荐可选商品。"

    if "知识库检索失败" in result or "未找到相关信息" in result:
        return "当前知识库没有检索到足够信息。您可以换个说法，或补充订单号、商品型号、售后场景，我再帮您查。"

    if "失败" in result or "异常" in result:
        return f"{result}。系统可能暂时繁忙，建议稍后重试；如果比较紧急，可以转人工客服处理。"

    return result


def _looks_like_order_query(text: str) -> bool:
    return "订单" in text and not any(k in text for k in ["物流", "快递", "取消", "退"])


def _looks_like_logistics_query(text: str) -> bool:
    return any(k in text for k in ["物流", "快递", "包裹", "到哪", "派送"])


def _looks_like_cancel_query(text: str) -> bool:
    return "取消" in text and "订单" in text


def _looks_like_stock_query(text: str) -> bool:
    return any(k in text for k in ["库存", "有货", "查价格", "商品价格"])


def _looks_like_compare_query(text: str) -> bool:
    return any(k in text for k in ["对比", "比较", "区别", "哪个好"])
