# RAG Retrieval Eval Report

## Summary

- Dataset: `D:\AIProjects\06-第六周：RAG (Part 2)：RAG工业级项目实战\FinInsRAG-V3\swxy(1)\swxy\backend\app\eval\rag_eval_dataset.jsonl`
- Eval Time: 2026-05-28 22:58:35
- Total Questions: 5
- Error Count: 5

## Metrics

| Metric | Value |
|---|---:|
| Doc Recall@1 | 0.0000 |
| Doc Recall@3 | 0.0000 |
| Doc Recall@5 | 0.0000 |
| MRR@5 | 0.0000 |
| Avg Latency ms | 11.14 |

## Failed Cases

| ID | Question | Gold Doc | Top Docs | Error | Latency ms |
|---|---|---|---|---|---:|
| q001 | 世运电路2023年中报的营收表现如何？ | 【兴证电子】世运电路2023中报点评.pdf |  | ModuleNotFoundError: No module named 'datrie' | 36.79 |
| q002 | 世运电路的成长性体现在哪些方面？ | 【兴证电子】世运电路2023中报点评.pdf |  | ModuleNotFoundError: No module named 'datrie' | 4.74 |
| q003 | 报告中如何评价世运电路的盈利能力？ | 【兴证电子】世运电路2023中报点评.pdf |  | ModuleNotFoundError: No module named 'datrie' | 4.96 |
| q004 | 世运电路在汽车电子领域有什么布局或机会？ | 【兴证电子】世运电路2023中报点评.pdf |  | ModuleNotFoundError: No module named 'datrie' | 4.54 |
| q005 | 这份报告对世运电路未来业绩有什么判断？ | 【兴证电子】世运电路2023中报点评.pdf |  | ModuleNotFoundError: No module named 'datrie' | 4.67 |

## Per Question Details

| ID | User ID | Recall@1 | Recall@3 | Recall@5 | RR@5 | References | Latency ms | Top Docs |
|---|---|---:|---:|---:|---:|---:|---:|---|
| q001 | test_user_001 | 0 | 0 | 0 | 0.0000 | 0 | 36.79 |  |
| q002 | test_user_001 | 0 | 0 | 0 | 0.0000 | 0 | 4.74 |  |
| q003 | test_user_001 | 0 | 0 | 0 | 0.0000 | 0 | 4.96 |  |
| q004 | test_user_001 | 0 | 0 | 0 | 0.0000 | 0 | 4.54 |  |
| q005 | test_user_001 | 0 | 0 | 0 | 0.0000 | 0 | 4.67 |  |
