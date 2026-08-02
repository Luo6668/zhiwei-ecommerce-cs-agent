import uvicorn
import json
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import time
import base64
import logging
from dialog import get_manager
from typing import Optional
from trace import build_agent_trace

logger = logging.getLogger(__name__)

app = FastAPI(title="Zhiwei Agent API")

@app.on_event("startup")
async def preload_models():
    import logging
    logger = logging.getLogger(__name__)
    try:
        from llms import get_reranker
        r = get_reranker()
        if r:
            logger.info("BGE Reranker 预加载成功")
        else:
            logger.warning("BGE Reranker 预加载失败")
    except Exception as e:
        logger.warning("BGE Reranker 预加载异常: %s", str(e))

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str
    session_id: str = "default_session"
    image: Optional[str] = None

def build_trace_meta(question: str, intent: str, latency: float) -> dict:
    """把机器意图翻译成页面可展示的链路信息。"""
    q = question.lower()

    if intent == "followup":
        return {
            "ability": "多轮上下文承接",
            "tool": "Redis 会话记忆 + Agent 推理",
            "source": "历史对话 + 业务知识库",
            "latency": latency,
        }

    if intent == "chitchat":
        return {
            "ability": "闲聊接待",
            "tool": "FAQ / 直接回复",
            "source": "内置欢迎话术",
            "latency": latency,
        }

    if any(k in question for k in ["订单", "状态"]) and not any(k in question for k in ["物流", "快递", "取消"]):
        return {"ability": "订单查询", "tool": "query_order", "source": "MySQL 订单表", "latency": latency}
    if any(k in question for k in ["物流", "快递", "到哪"]):
        return {"ability": "物流追踪", "tool": "query_logistics", "source": "MySQL 物流表", "latency": latency}
    if any(k in question for k in ["取消", "不想要"]):
        return {"ability": "订单取消", "tool": "cancel_order", "source": "MySQL 订单表", "latency": latency}
    if any(k in question for k in ["库存", "有货", "多少钱", "价格"]):
        return {"ability": "库存/价格查询", "tool": "check_stock", "source": "MySQL 商品库存表", "latency": latency}
    if any(k in question for k in ["对比", "区别", "哪个好"]):
        return {"ability": "商品对比", "tool": "compare_products", "source": "MySQL 商品表", "latency": latency}
    if any(k in question for k in ["退", "退款", "换货", "售后", "包邮", "运费", "激活"]):
        return {"ability": "售后规则问答", "tool": "search_knowledge", "source": "RAG 知识库", "latency": latency}
    if "p00" in q or "p01" in q:
        return {"ability": "商品信息查询", "tool": "check_stock", "source": "MySQL 商品表", "latency": latency}

    return {
        "ability": "Agent 综合问答",
        "tool": "LLM / Tool Calling 自动选择",
        "source": "大模型 + 业务上下文",
        "latency": latency,
    }

@app.post("/chat/sync")
async def chat_sync(request: ChatRequest):
    start_time = time.time()
    manager = get_manager()

    image_bytes = None
    if request.image:
        try:
            b64_data = request.image.split(",")[-1] if "," in request.image else request.image
            image_bytes = base64.b64decode(b64_data)
        except Exception as e:
            logger.error("图片解码失败: %s", str(e))

    response = manager.process(request.question, request.session_id, image_data=image_bytes)

    latency = round(time.time() - start_time, 2)
    intent = response.get("intent", "unknown") if isinstance(response.get("intent"), str) else getattr(response.get("intent"), "value", "unknown")
    trace = build_agent_trace(
        question=request.question,
        intent=intent,
        latency=latency,
        raw_intent=response.get("raw_intent"),
        intent_confidence=response.get("intent_confidence"),
        used_history=response.get("used_history", False),
        history_count=response.get("history_count", 0),
        tool_calls=response.get("tool_calls", []),
        context_slots=response.get("context_slots", {}),
        updated_slots=response.get("updated_slots", {}),
        response_type=response.get("type", "agent_reasoning"),
    )
    return {
        "answer": response.get("answer", "系统异常，请稍后重试。"),
        "intent": intent,
        "latency": latency,
        "trace": trace,
    }

@app.post("/rag/query")
async def rag_query_api(request: ChatRequest):
    from rag import rag_query
    result = rag_query(request.question)
    return result

@app.get("/")
async def serve_frontend():
    return FileResponse("frontend/index.html")

def _load_eval_report() -> dict:
    report_path = Path("test_data/eval_results_v2.json")
    if not report_path.exists():
        return {
            "summary": {
                "total": 0,
                "passed": 0,
                "pass_rate": 0,
                "route_accuracy": 0,
                "tool_call_accuracy": 0,
                "keyword_hit_rate": 0,
                "context_carry_rate": 0,
                "fallback_success_rate": 0,
                "avg_latency": 0,
                "p95_latency": 0,
            },
            "results": [],
        }
    return json.loads(report_path.read_text(encoding="utf-8"))


@app.get("/eval/report")
async def get_eval_report():
    return _load_eval_report()


@app.post("/eval/run")
async def run_eval():
    from eval_runner import run_eval as run_eval_v2

    return run_eval_v2()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
