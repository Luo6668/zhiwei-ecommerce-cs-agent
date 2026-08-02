# 阶段 7：项目文档与使用材料报告

## 目标

把项目从“能运行的 Demo”整理成“能展示、能解释、能复盘”的项目材料。

本阶段不修改核心业务逻辑，只补充和修正文档。

## 完成内容

### 1. README 重写

旧 README 中存在较多与当前轻量版不完全一致的重型技术描述，例如本地 Qwen、vLLM、MinerU、复杂 Reranker 等。为了让对外文档与当前可运行系统保持一致，本阶段将 README 调整为当前实际可运行版本：

- DeepSeek API；
- FastAPI；
- MySQL；
- Redis；
- RAG；
- Agent Trace；
- 自动评测看板。

### 2. 新增架构文档

新增 `ARCHITECTURE.md`，说明：

- 项目业务定位；
- 整体工作流；
- Tool Calling 与 RAG 分工；
- Redis 上下文设计；
- Trace 与评测模块；
- 与 EchoMind 类项目的区别和升级方向。

### 3. 新增使用演示

新增 `DEMO_SCRIPT.md`，用于快速验证系统核心能力：

- 订单查询；
- 多轮物流追问；
- 缺参数追问；
- 库存查询；
- 售前导购；
- 售后规则问答；
- 自动评测看板。

每个问题都附带预期效果和观察点。

### 4. 更新项目问答材料

重写 `INTERVIEW_GUIDE.md`，覆盖：

- 项目定位；
- Agent；
- Tool Calling；
- RAG；
- Redis 上下文；
- 兜底策略；
- Trace；
- 自动评测；
- 和 EchoMind 的对比；
- 项目不足与升级方向。

## 验收结果

- 文档已覆盖项目运行、演示、架构和核心设计说明。
- 文档内容与当前项目轻量版能力保持一致。
- 未改动核心业务逻辑。

## 相关文件

- `README.md`
- `ARCHITECTURE.md`
- `DEMO_SCRIPT.md`
- `INTERVIEW_GUIDE.md`
