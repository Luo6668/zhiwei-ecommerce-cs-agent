# 知微电商智能客服 Agent：国内轻量适配计划

## 1. 项目定位

本项目用于验证中文电商客服 Agent 在普通本地环境下的轻量化落地能力，目标不是简单运行原仓库，而是把原始中文电商客服 Agent 项目改造成：

- Mac 本地可以运行；
- 使用国内可访问的大模型 API；
- 保留 Agent、RAG、工具调用、评测等核心技术点；
- 能围绕真实电商售后业务场景进行项目讲解。

参考开源项目：

- GitHub: https://github.com/SR88888888/zhiwei-ecommerce-cs-agent

项目最终名称建议：

> 中文电商智能客服 Agent 系统

一句话介绍：

> 基于 FastAPI、DeepSeek/Qwen API、RAG 知识库和业务工具调用，构建面向电商售后场景的智能客服 Agent，支持退换货规则问答、订单查询、物流查询、商品库存查询、商品对比和自动化评测。

## 2. 原项目能力盘点

原项目包含以下能力：

| 模块 | 原项目能力 | 是否保留 |
|---|---|---|
| FastAPI 后端 | `/chat/sync`、`/rag/query`、`/eval/run` | 保留 |
| 前端页面 | Vue + Tailwind 单页聊天界面 | 保留 |
| 意图识别 | 规则识别 + 本地 Qwen 小模型分类 | 先保留规则，去掉本地模型强依赖 |
| Agent 工具调用 | MCP + LangChain tools + ReAct | 保留并简化 |
| 业务工具 | 查订单、取消订单、查物流、查库存、商品对比 | 保留 |
| RAG | Chroma 向量检索 + ES 关键词检索 + Reranker | 第一版先 Chroma/关键词，后面再恢复 ES/Reranker |
| 数据库 | MySQL 订单、商品、物流数据 | 可保留，必要时先降级 SQLite |
| Redis | 对话历史和 RAG 缓存 | 第一版可选 |
| OCR / 多模态 | 图片 OCR | 作为后续加分项 |
| 自动化评测 | 意图准确率、召回率、生成质量、延迟 | 保留并轻量化 |

## 3. 原项目不适合直接跑的地方

原仓库技术含量高，但原版偏“服务器/GPU 环境”，不适合直接在普通 Mac 上完整运行：

1. 大模型默认依赖本地 vLLM 服务：
   - `agent.py` 默认连接 `http://localhost:8900/v1`
   - 模型名是 `qwen2.5-72b-awq`
   - 这需要大显存 GPU，不适合当前本地环境。

2. 意图识别默认加载本地 Qwen2.5-1.5B：
   - `intent.py` 读取 `./qwen/Qwen2.5-1.5B-Instruct`
   - 当前仓库没有这个模型文件；
   - 本地加载也比较重。

3. Embedding 和 Reranker 默认依赖本地 HuggingFace 模型路径：
   - `config.py` 默认指向 `/datadisk/home/...`
   - 这是作者服务器路径，本地不存在。

4. 依赖文件不完整：
   - 代码中用到 `pymysql`、`mcp`、`langchain-mcp-adapters`、`transformers`、`rapidocr_onnxruntime` 等；
   - 但 `requirements.txt` 没有全部列出。

5. 服务组件较多：
   - MySQL
   - Redis
   - ChromaDB
   - Elasticsearch
   - 这些都能跑，但第一阶段不应该一次性全上，否则小白学习成本过高。

## 4. 国内轻量版技术选型

| 模块 | 原方案 | 国内轻量适配方案 |
|---|---|---|
| 大模型 | 本地 Qwen2.5-72B vLLM | DeepSeek API 或通义千问 API |
| API 协议 | OpenAI-compatible | 保留 OpenAI-compatible |
| 意图识别 | 本地 Qwen2.5-1.5B | 规则识别优先，必要时调用 DeepSeek 分类 |
| Embedding | 本地 BGE-large | Jina / DashScope / 轻量 BGE |
| 向量库 | ChromaDB | 保留 ChromaDB |
| 关键词检索 | Elasticsearch | 第一版先可选，后续加回 |
| 数据库 | MySQL | 优先保留 MySQL；如冲突则 SQLite 兜底 |
| 缓存 | Redis | 可选 |
| 后端 | FastAPI | 保留 |
| 前端 | Vue 单页 | 保留 |
| 评测 | LLM-as-a-Judge | 保留，但先简化评分规则 |

## 5. 分阶段执行计划

### 阶段 1：先跑通最小可用版本

目标：

用户可以打开网页，输入问题，系统返回中文客服回答。

要做：

1. 创建 Python 虚拟环境；
2. 安装最小依赖；
3. 修改模型配置为国内 API；
4. 暂时跳过本地 Qwen 意图模型；
5. 跑通 FastAPI；
6. 测试 `/chat/sync`。

验收问题：

- “你好”
- “你是谁”
- “电脑激活后还能退吗”

### 阶段 2：跑通业务工具调用

目标：

Agent 可以根据用户问题调用工具，而不是只聊天。

要做：

1. 启动 MySQL；
2. 导入 `init.sql` 和 `init_data.sql`；
3. 测试订单查询工具；
4. 测试物流查询工具；
5. 测试库存查询工具；
6. 把工具调用结果交给 LLM 组织成客服回答。

验收问题：

- “帮我查订单 OD20240115001”
- “OD20240115001 到哪了”
- “P001 还有库存吗”
- “对比一下 P001 和 P003”

### 阶段 3：跑通 RAG 知识库

目标：

用户问售后政策时，系统从知识库检索资料并回答。

要做：

1. 检查 `test_data/knowledge_base.json`；
2. 启动 ChromaDB；
3. 接入国内 embedding；
4. 导入知识库；
5. 测试 RAG 检索；
6. 回答中保留资料依据。

验收问题：

- “退货规则是什么”
- “退款多久到账”
- “运费怎么算”
- “商品保修多久”

### 阶段 4：恢复工程化能力

目标：

项目不仅能演示，还需要具备清晰的工程化能力说明。

要做：

1. 加日志；
2. 加错误兜底；
3. 加自动化测试；
4. 加评测脚本；
5. 加 README；
6. 整理项目说明文档。

验收内容：

- 自动评测能跑；
- README 有启动步骤；
- 项目说明成稿；
- 能讲清楚“意图识别 → Agent → 工具/RAG → 生成回答 → 评测”的流程。

## 6. 项目说明主线

项目改造思路：

> 我基于一个中文电商智能客服开源项目做了二次开发和国内模型适配。原项目依赖本地大模型和较重的 GPU 环境，我将模型调用改造成 DeepSeek/Qwen API，保留了 Agent 工具调用、RAG 知识库检索、订单/物流/库存查询和自动化评测能力，使项目可以在普通本地环境运行。

核心流程：

```text
用户输入
  ↓
意图识别
  ↓
判断是闲聊 / 业务工具 / 知识库问题
  ↓
业务问题：调用订单、物流、库存等工具
知识问题：调用 RAG 检索售后规则
  ↓
LLM 生成客服风格回答
  ↓
记录评测结果和 bad case
```

## 7. 第一阶段优先改造清单

优先级从高到低：

1. 修正 LLM 配置，支持 DeepSeek/OpenAI-compatible API；
2. 修改 `agent.py`，不要写死本地 `qwen2.5-72b-awq`；
3. 修改 `intent.py`，没有本地模型时自动走规则分类或 LLM 分类；
4. 补全轻量依赖文件；
5. 跑通 FastAPI；
6. 测试前端页面；
7. 再启动 MySQL / ChromaDB。
