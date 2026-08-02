# 自动评测报告 V2

## 总览

- 生成时间：2026-08-02T16:18:46
- 测试样本数：12
- 总通过率：100.0%
- 路由准确率：100.0%
- 工具调用命中率：100.0%
- 关键词命中率：100.0%
- 上下文承接成功率：100.0%
- 缺参数兜底成功率：100.0%
- 平均响应时间：4.257s
- P95 响应时间：13.035s

## 明细

| Case | 结果 | 路由 | 延迟 | 工具 |
|---|---|---:|---:|---|
| order_1001 | 通过 | tool_call | 4.295s | query_order |
| logistics_followup_1001 | 通过 | tool_call | 2.449s | query_logistics |
| missing_order_id | 通过 | parameter_missing | 0.004s | - |
| missing_logistics_order_id | 通过 | parameter_missing | 0.003s | - |
| not_found_order | 通过 | tool_call | 4.173s | query_order |
| stock_p006 | 通过 | tool_call | 4.421s | check_stock |
| not_found_product | 通过 | tool_call | 5.059s | check_stock |
| shopping_guide_student | 通过 | rag | 6.135s | search_knowledge |
| shopping_guide_followup_game | 通过 | rag | 13.035s | search_knowledge, search_knowledge |
| after_sales_activation | 通过 | rag | 6.104s | search_knowledge |
| coupon_issue | 通过 | rag | 5.406s | search_knowledge |
| compare_missing_product | 通过 | parameter_missing | 0.004s | - |

## Bad Case

- 暂无失败样例。

## 评测说明

这套评测不是只看大模型回答好不好，而是拆成几层来看：

1. 路由是否正确：该查数据库的有没有走工具，该查知识库的有没有走 RAG。
2. 工具是否调用正确：订单问题是否调用订单工具，物流问题是否调用物流工具。
3. 关键词是否命中：答案里是否包含业务上必须出现的信息。
4. 上下文是否承接：用户第二轮说“物流呢”“游戏”时，能否继承上一轮订单号、预算、品类等槽位。
5. 兜底是否稳定：缺订单号、缺商品编号时是否主动追问，而不是乱猜。
