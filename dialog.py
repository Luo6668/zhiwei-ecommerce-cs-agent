import logging
from typing import Dict, Any
from rag import rag_query
from agent import get_agent
from intent import get_recognizer, FAQ_ANSWERS, IntentType
from memory import get_memory
from context_state import extract_context_slots, merge_context_slots, format_context_for_agent
from fallback import build_missing_parameter_reply

logger = logging.getLogger(__name__)

class DialogManager:
    def __init__(self):
        self.agent = get_agent()
        self.recognizer = get_recognizer()

    def process(self, query: str, session_id: str = "default", tenant_id: str = "default", image_data: bytes = None, skip_cache: bool = False, agent: bool = True) -> Dict[str, Any]:
        has_image = bool(image_data)
        final_query = query
        memory = get_memory()
        history = memory.get_history(session_id, window=3)
        previous_slots = memory.get_context(session_id)
        extracted_slots = extract_context_slots(query)
        context_slots = merge_context_slots(previous_slots, extracted_slots)
        memory.set_context(session_id, context_slots)

        if image_data:
            from multimodal import get_processor
            try:
                img_desc = get_processor().process_image(image_data)
                final_query = f"系统提示: 用户上传了一张图片，内容如下\n{img_desc}\n\n用户提问:\n{query}"
            except Exception as e:
                logger.error("图片识别异常: %s", str(e))

        intent_res = self.recognizer.recognize(query, has_image=has_image)
        intent = intent_res.intent
        is_short_followup = bool(history) and len(query.strip()) <= 12

        # 1. chitchat 命中 FAQ 直接返回
        if intent == IntentType.CHITCHAT:
            if query in FAQ_ANSWERS:
                return {
                    "answer": FAQ_ANSWERS[query],
                    "intent": "chitchat",
                    "raw_intent": "chitchat",
                    "intent_confidence": getattr(intent_res, "confidence", None),
                    "used_history": False,
                    "history_count": len(history),
                    "context_slots": context_slots,
                    "updated_slots": extracted_slots,
                    "tool_calls": [],
                    "context": [],
                    "score": 1.0,
                    "type": "fast_chitchat"
                }

        if agent:
            missing_parameter_reply = build_missing_parameter_reply(query, context_slots)
            if missing_parameter_reply:
                memory.add_message(session_id, "user", final_query)
                memory.add_message(session_id, "assistant", missing_parameter_reply)
                return {
                    "answer": missing_parameter_reply,
                    "intent": "parameter_missing",
                    "raw_intent": intent.value if hasattr(intent, "value") else str(intent),
                    "intent_confidence": getattr(intent_res, "confidence", None),
                    "used_history": bool(history),
                    "history_count": len(history),
                    "context_slots": context_slots,
                    "updated_slots": extracted_slots,
                    "tool_calls": [],
                    "context": [],
                    "score": 0.95,
                    "type": "parameter_fallback"
                }

            # 2. 将意图标签注入 Agent，让 Agent 根据标签选择工具
            intent_label = intent.value if hasattr(intent, "value") else str(intent)
            if is_short_followup:
                intent_label = "followup"
            intent_hint = ""
            if intent == IntentType.RAG:
                intent_hint = "系统提示: 该问题已被识别为知识咨询类(rag)，请优先调用 search_knowledge 工具检索知识库回答。"
            elif intent == IntentType.TOOL_CALL:
                intent_hint = "系统提示: 该问题已被识别为业务操作类(tool_call)，请根据用户需求调用相应的业务工具(query_order/cancel_order/query_logistics/check_stock)。"
            elif intent == IntentType.CHITCHAT:
                intent_hint = "系统提示: 该问题已被识别为闲聊类(chitchat)，请直接友好回复，无需调用工具。"
            elif intent == IntentType.IMAGE_QUERY:
                intent_hint = "系统提示: 用户上传了图片，请结合图片内容回答问题。"
            else:
                intent_hint = "系统提示: 该问题意图未明确，请自行分析并选择合适的工具调用或直接回答。"

            if is_short_followup:
                intent_hint = (
                    "系统提示: 用户当前输入很短，极可能是对上一轮客服追问的补充。"
                    "请务必结合历史对话理解用户真实需求，不要把它当成新的闲聊问题；"
                    "如果上一轮在做商品推荐、订单查询或售后咨询，请沿着上一轮业务继续回答。"
                )

            context_block = format_context_for_agent(context_slots)
            agent_input = f"{intent_hint}\n用户问题: {final_query}" if intent_hint else final_query
            res = self.agent.run(agent_input, session_id=session_id, context=context_block)

            memory.add_message(session_id, "user", final_query)
            memory.add_message(session_id, "assistant", res.answer)

            return {
                "answer": res.answer,
                "intent": intent_label,
                "raw_intent": intent.value if hasattr(intent, "value") else str(intent),
                "intent_confidence": getattr(intent_res, "confidence", None),
                "used_history": bool(history),
                "history_count": len(history),
                "context_slots": context_slots,
                "updated_slots": extracted_slots,
                "tool_calls": res.tool_calls or [],
                "context": [],
                "score": 0.9,
                "type": "agent_reasoning"
            }

        return rag_query(final_query, tenant_id, skip_cache)

_manager = None

def get_manager() -> DialogManager:
    global _manager
    if not _manager:
        _manager = DialogManager()
    return _manager
