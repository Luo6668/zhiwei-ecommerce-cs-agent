import json
import statistics
import time
from datetime import datetime
from pathlib import Path

from dialog import get_manager
from memory import get_memory


CASE_PATH = Path("test_data/eval_cases_v2.json")
REPORT_PATH = Path("EVALUATION_REPORT_V2.md")
RESULT_PATH = Path("test_data/eval_results_v2.json")


def _contains_all(answer: str, keywords: list[str]) -> tuple[bool, list[str]]:
    missing = [kw for kw in keywords if kw.lower() not in answer.lower()]
    return not missing, missing


def _contains_keyword_groups(answer: str, keyword_groups: list[list[str]]) -> tuple[bool, list[list[str]]]:
    lowered_answer = answer.lower()
    missing_groups = []
    for group in keyword_groups:
        if not any(str(keyword).lower() in lowered_answer for keyword in group):
            missing_groups.append(group)
    return not missing_groups, missing_groups


def _tool_hit(actual_tool_calls: list[dict], expected_tools: list[str]) -> tuple[bool, list[str]]:
    actual = [item.get("name") for item in actual_tool_calls]
    missing = [tool for tool in expected_tools if tool not in actual]
    return not missing, missing


def _context_hit(context_slots: dict, expected_context: dict) -> tuple[bool, dict]:
    missing = {}
    for key, expected_value in expected_context.items():
        if context_slots.get(key) != expected_value:
            missing[key] = {"expected": expected_value, "actual": context_slots.get(key)}
    return not missing, missing


def _percent(value: float) -> str:
    return f"{round(value * 100, 1)}%"


def run_eval() -> dict:
    cases = json.loads(CASE_PATH.read_text(encoding="utf-8"))
    manager = get_manager()
    memory = get_memory()

    results = []
    latencies = []

    for case in cases:
        session_id = case["session_id"]
        memory.clear(session_id)

        for pre_question in case.get("pre_questions", []):
            manager.process(pre_question, session_id)

        started = time.time()
        response = manager.process(case["question"], session_id)
        latency = round(time.time() - started, 3)
        latencies.append(latency)

        answer = response.get("answer", "")
        tool_calls = response.get("tool_calls", [])
        context_slots = response.get("context_slots", {})
        route = _infer_route(response.get("intent"), tool_calls)

        allowed_routes = case.get("allowed_routes") or [case.get("expected_route")]
        route_ok = route in allowed_routes
        tools_ok, missing_tools = _tool_hit(tool_calls, case.get("expected_tools", []))
        if case.get("expected_keyword_groups"):
            keywords_ok, missing_keywords = _contains_keyword_groups(answer, case["expected_keyword_groups"])
        else:
            keywords_ok, missing_keywords = _contains_all(answer, case.get("expected_keywords", []))
        context_ok, missing_context = _context_hit(context_slots, case.get("expected_context", {}))
        passed = route_ok and tools_ok and keywords_ok and context_ok

        results.append(
            {
                "id": case["id"],
                "question": case["question"],
                "answer": answer,
                "route": route,
                "expected_route": case.get("expected_route"),
                "route_ok": route_ok,
                "tool_calls": tool_calls,
                "missing_tools": missing_tools,
                "missing_keywords": missing_keywords,
                "context_slots": context_slots,
                "missing_context": missing_context,
                "latency": latency,
                "passed": passed,
            }
        )

    total = len(results)
    passed_count = sum(1 for item in results if item["passed"])
    route_ok_count = sum(1 for item in results if item["route_ok"])
    tool_ok_count = sum(1 for item in results if not item["missing_tools"])
    keyword_ok_count = sum(1 for item in results if not item["missing_keywords"])
    context_cases = [item for item in results if item["missing_context"] or "expected_context" in next(c for c in cases if c["id"] == item["id"])]
    context_ok_count = sum(1 for item in context_cases if not item["missing_context"])
    fallback_cases = [item for item in results if item["expected_route"] == "parameter_missing"]
    fallback_ok_count = sum(1 for item in fallback_cases if item["passed"])

    sorted_latencies = sorted(latencies)
    p95_index = min(len(sorted_latencies) - 1, int(len(sorted_latencies) * 0.95))

    summary = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total": total,
        "passed": passed_count,
        "pass_rate": round(passed_count / total, 4) if total else 0,
        "route_accuracy": round(route_ok_count / total, 4) if total else 0,
        "tool_call_accuracy": round(tool_ok_count / total, 4) if total else 0,
        "keyword_hit_rate": round(keyword_ok_count / total, 4) if total else 0,
        "context_carry_rate": round(context_ok_count / len(context_cases), 4) if context_cases else 0,
        "fallback_success_rate": round(fallback_ok_count / len(fallback_cases), 4) if fallback_cases else 0,
        "avg_latency": round(statistics.mean(latencies), 3) if latencies else 0,
        "p95_latency": sorted_latencies[p95_index] if sorted_latencies else 0,
    }

    payload = {"summary": summary, "results": results}
    RESULT_PATH.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    REPORT_PATH.write_text(_build_markdown_report(payload), encoding="utf-8")
    return payload


def _build_markdown_report(payload: dict) -> str:
    summary = payload["summary"]
    rows = []
    for item in payload["results"]:
        status = "通过" if item["passed"] else "失败"
        rows.append(
            f"| {item['id']} | {status} | {item['route']} | {item['latency']}s | "
            f"{', '.join(t.get('name', '') for t in item['tool_calls']) or '-'} |"
        )

    bad_cases = [item for item in payload["results"] if not item["passed"]]
    bad_case_text = "\n".join(
        f"- `{item['id']}`：缺工具 {item['missing_tools']}，缺关键词 {item['missing_keywords']}，上下文问题 {item['missing_context']}"
        for item in bad_cases
    ) or "- 暂无失败样例。"

    return f"""# 自动评测报告 V2

## 总览

- 生成时间：{summary['generated_at']}
- 测试样本数：{summary['total']}
- 总通过率：{_percent(summary['pass_rate'])}
- 路由准确率：{_percent(summary['route_accuracy'])}
- 工具调用命中率：{_percent(summary['tool_call_accuracy'])}
- 关键词命中率：{_percent(summary['keyword_hit_rate'])}
- 上下文承接成功率：{_percent(summary['context_carry_rate'])}
- 缺参数兜底成功率：{_percent(summary['fallback_success_rate'])}
- 平均响应时间：{summary['avg_latency']}s
- P95 响应时间：{summary['p95_latency']}s

## 明细

| Case | 结果 | 路由 | 延迟 | 工具 |
|---|---|---:|---:|---|
{chr(10).join(rows)}

## Bad Case

{bad_case_text}

## 评测说明

这套评测不是只看大模型回答好不好，而是拆成几层来看：

1. 路由是否正确：该查数据库的有没有走工具，该查知识库的有没有走 RAG。
2. 工具是否调用正确：订单问题是否调用订单工具，物流问题是否调用物流工具。
3. 关键词是否命中：答案里是否包含业务上必须出现的信息。
4. 上下文是否承接：用户第二轮说“物流呢”“游戏”时，能否继承上一轮订单号、预算、品类等槽位。
5. 兜底是否稳定：缺订单号、缺商品编号时是否主动追问，而不是乱猜。
"""


def _infer_route(intent: str, tool_calls: list[dict]) -> str:
    if intent == "parameter_missing":
        return "parameter_missing"
    if tool_calls:
        tool_names = {item.get("name") for item in tool_calls}
        if tool_names and tool_names <= {"search_knowledge"}:
            return "rag"
        return "tool_call"
    return intent or "unknown"


if __name__ == "__main__":
    result = run_eval()
    print(json.dumps(result["summary"], ensure_ascii=False, indent=2))
