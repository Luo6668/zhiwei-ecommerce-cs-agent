# 阶段 6：评测看板报告

## 本阶段目标

把阶段 5 生成的自动评测结果展示到 Web 页面里，让项目不只是“后台有评测脚本”，而是能在演示时直接看到系统质量指标和测试明细。

## 新增 / 修改内容

### 1. 后端评测接口

修改 `main.py`：

- 新增 `GET /eval/report`
  - 读取 `test_data/eval_results_v2.json`
  - 返回最新评测 summary 和 results
- 改造 `POST /eval/run`
  - 直接调用 `eval_runner.py` 的 V2 评测逻辑
  - 返回完整评测结果

这样页面可以：

- 打开时自动读取最近一次评测结果。
- 点击“启动全量评测”后重新跑测试集。

### 2. 前端评测看板

修改 `frontend/index.html`：

- 将旧的“意图准确率 / 检索召回率 / 生成质量 / 平均延迟”换成更贴近客服 Agent 的指标：
  - 总通过率
  - 路由准确率
  - 工具命中率
  - 平均响应
  - 上下文承接
  - 缺参数兜底
  - P95 响应
- 新增评测样例明细表：
  - Case
  - 通过 / 失败
  - 实际路由
  - 调用工具
  - 延迟

## 当前真实评测数据

页面读取的最新评测结果来自：

- `test_data/eval_results_v2.json`

最新结果：

```json
{
  "total": 12,
  "passed": 12,
  "pass_rate": 1.0,
  "route_accuracy": 1.0,
  "tool_call_accuracy": 1.0,
  "keyword_hit_rate": 1.0,
  "context_carry_rate": 1.0,
  "fallback_success_rate": 1.0,
  "avg_latency": 5.099,
  "p95_latency": 23.117
}
```

## 验证记录

### Python 语法检查

执行命令：

```bash
.venv/bin/python -B -c 'import ast, pathlib; files=["main.py","dialog.py","agent.py","trace.py","memory.py","context_state.py","fallback.py","mcp_server.py","eval_runner.py"]; [ast.parse(pathlib.Path(f).read_text(encoding="utf-8"), filename=f) for f in files]; print("syntax ok")'
```

结果：

```text
syntax ok
```

### 评测接口验证

执行命令：

```bash
curl -s http://127.0.0.1:5050/eval/report
```

结果：接口成功返回 `summary` 和 `results`。

### 聊天接口回归验证

执行命令：

```bash
curl -s -X POST http://127.0.0.1:5050/chat/sync \
  -H 'Content-Type: application/json' \
  --data '{"session_id":"smoke_phase6","question":"查一下订单1001的状态"}'
```

结果：

- 能正常返回订单 1001 信息。
- Trace 中显示 `query_order`。
- 来源显示 MySQL 订单表。
- 说明评测看板升级没有破坏原聊天主链路。

## 项目说明

如果被问到“你这个项目怎么评估效果”，可以这样说：

> 我给项目加了一个自动评测看板，不只是靠手动问几个问题。评测集覆盖订单查询、物流查询、库存查询、售后规则、售前推荐、多轮追问和缺参数兜底。页面会展示总通过率、路由准确率、工具命中率、上下文承接率、兜底成功率、平均响应时间和 P95 响应时间。这样每次改 Prompt、知识库或工具逻辑后，都能快速确认有没有影响核心链路。

如果被问到“这个看板有什么业务价值”，可以这样说：

> 客服 Agent 最大的问题是不稳定，今天能答对不代表改完 Prompt 后还能答对。所以我把常见业务问题沉淀成测试集，用看板观察每次迭代后的变化，特别关注工具有没有误调用、多轮上下文有没有丢、缺参数时有没有乱猜。这样项目就更接近真实业务里的可维护系统。

## 后续优化建议

1. 将评测样本从 12 条扩展到 30～50 条。
2. 增加 bad case 展开详情，显示失败原因和原始回答。
3. 记录每次评测历史，用折线图观察指标变化。
4. 对 P95 慢请求做缓存、规则直通或模型降级优化。
