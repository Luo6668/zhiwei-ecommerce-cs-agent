# 阶段 2：Agent Trace 增强测试报告

测试时间：2026-08-02

## 本阶段目标

让每一轮客服回答都能展示更清楚的 Agent 执行链路，方便演示和项目讲解：

```text
用户问题 → 初始意图识别 → 上下文判断 → 工具 / 知识库调用 → 回答生成
```

## 修改范围

新增文件：

- `trace.py`

修改文件：

- `agent.py`
- `dialog.py`
- `main.py`
- `frontend/index.html`

本阶段没有重写 Agent 主链路，也没有修改数据库表、知识库文件或核心工具实现。

## 实现内容

### 1. 记录真实工具调用

`agent.py` 在 Agent 执行过程中记录实际调用过的工具名称和参数，例如：

```json
{"name": "query_order", "args": {"order_id": "1001"}}
```

这样页面展示的不再只是靠关键词猜测，而是能看到 Agent 实际调用了什么工具。

### 2. 标准化 Trace 数据结构

`trace.py` 统一生成结构化 Trace，包含：

- `ability`：本轮使用的业务能力
- `tool`：调用的工具
- `source`：数据来源
- `latency`：响应耗时
- `raw_intent`：初始识别意图
- `route`：最终执行路由
- `used_history`：是否使用历史上下文
- `history_count`：读取了几条历史消息
- `tool_calls`：真实工具调用记录
- `steps`：可展示的执行步骤

### 3. 区分初始识别和最终执行路由

有些订单问题初始意图可能被识别为 `rag`，但 Agent 实际调用了订单工具。

因此 Trace 中新增：

```text
初始识别 rag，最终执行路由 tool_call
```

这比只展示一个意图更真实，也更适合项目讲解。

### 4. 前端展示执行链路

聊天气泡底部新增“查看 Agent 执行链路”，展开后能看到：

1. 意图识别
2. 上下文判断
3. 执行方式
4. 回答生成
5. 项目说明

## 测试结果

### 订单查询

测试问题：

```text
查一下订单1001的状态
```

结果：通过。

关键 Trace：

```text
ability: 订单查询
tool: query_order
source: MySQL 订单表
route: tool_call
```

说明：系统实际调用订单查询工具，从 MySQL 订单表返回订单状态、商品、金额、快递信息。

### 物流查询

测试问题：

```text
查订单1001物流
```

结果：通过。

关键 Trace：

```text
ability: 物流追踪
tool: query_logistics
source: MySQL 物流表
route: tool_call
```

### 知识库问答

测试问题：

```text
跨境商品清关需要提供什么？
```

结果：通过。

关键 Trace：

```text
ability: 知识库检索
tool: search_knowledge
source: RAG 知识库
route: rag
```

### 多轮上下文承接

前置问题：

```text
学生买电脑预算5000左右推荐什么？
```

追问：

```text
游戏
```

结果：通过。

关键 Trace：

```text
ability: 多轮上下文承接
used_history: true
history_count: 2
raw_intent: chitchat
intent: followup
```

说明：系统能识别“游戏”不是闲聊，而是对上一轮电脑推荐场景的补充。

## 实际检查结果

已完成：

- Python 语法检查：通过
- 订单查询接口测试：通过
- 物流查询接口测试：通过
- RAG 知识库接口测试：通过
- 多轮上下文接口测试：通过

未执行：

- `ruff check`：当前虚拟环境未安装 `ruff`

## 当前项目说明

这个阶段可以这样讲：

> 我在项目里做了 Agent Trace 可观测能力。用户每问一个问题，系统会记录初始意图、最终执行路由、是否使用历史上下文、实际调用的工具、数据来源和响应耗时。比如用户查订单时，Trace 会显示最终走的是 Tool Calling，并调用 `query_order` 从 MySQL 订单表查数据；用户问清关规则时，Trace 会显示走 RAG 知识库检索。这样方便调试，也方便定位 Agent 误判、工具调用失败或知识库命中不准的问题。

## 下一步建议

进入阶段 3：结构化上下文记忆。

目标是从历史消息中提取并保存：

- 预算
- 用途
- 商品编号
- 订单号
- 用户偏好

这样用户说“物流呢”“便宜点”“游戏”这类短句时，系统不只是读取聊天记录，而是能明确知道要复用哪个业务参数。
