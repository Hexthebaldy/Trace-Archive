# SWE Agent 经验库（MySQL-only）MVP 技术方案

## 1. 背景与目标

面向团队内部 SWE Agent 使用场景，建设一个可沉淀“疑难问题与经验”的知识库系统，并通过 MCP 服务接入到各类 Agent。

MVP 目标：

1. 团队成员可上传经验（问题、解决过程、结论、技术栈标签）。
2. 检索时先按技术栈标签过滤，再做语义相似度检索（RAG）。
3. 提供 MCP 工具接口，Agent 可直接调用。
4. 使用MySQL，不依赖独立向量数据库。

## 2. 设计原则（MVP）

1. 简单优先：单体服务，先跑通闭环。
2. 可演进：后续可平滑升级到 MySQL 原生 Vector/ANN 或外部向量引擎。
3. 可控成本：先做“标签过滤 + 应用层向量重排”。
4. 可观测：记录检索命中、来源和质量反馈。

## 3. 总体架构

```text
[Client/UI/CLI]
      |
      v
[Experience Service (FastAPI)]
  |- HTTP API (管理/上传)
  |- MCP Server (Agent 调用)
  |- Ingest Pipeline (切分+Embedding)
  |- Search Pipeline (标签过滤+相似度计算)
      |
      v
[MySQL]
  |- experiences
  |- experience_chunks
```

说明：MVP 阶段建议将 HTTP API 与 MCP Server 放在同一服务内，降低部署与维护复杂度。

## 4. 核心业务流程

### 4.1 经验上传流程

1. 开发者提交经验内容：标题、问题描述、排查过程、解决方案、技术栈标签。
2. 服务写入 `experiences` 主记录。
3. 将可检索文本拼接并按策略切分（例如 400-800 tokens/chunk）。
4. 调用 Embedding 模型生成每个 chunk 向量。
5. 写入 `experience_chunks`。

### 4.2 检索流程（RAG）

1. Agent 调用 `experience.search(query, tags, top_k)`。
2. 服务端先按 `tags` 在 MySQL 过滤候选 chunk（限制候选数量，如 500）。
3. 服务端对 query 生成 embedding。
4. 在应用层计算候选 chunk 与 query 的余弦相似度并排序。
5. 返回 TopK chunk + 对应经验元数据（标题、作者、标签、链接/ID）。

## 5. 数据库设计（MySQL）

## 5.1 表：experiences

用途：经验主记录，面向管理与展示。

关键字段：

- `id` bigint PK
- `title` varchar(255)
- `problem` text
- `analysis_process` mediumtext
- `solution` mediumtext
- `takeaways` text
- `tags_json` json  （如 `["react","nodejs","ci"]`）
- `author` varchar(64)
- `status` tinyint   （1=active, 0=archived）
- `created_at` datetime
- `updated_at` datetime

建议索引：

- `idx_exp_status_updated (status, updated_at)`
- `idx_exp_author (author)`

## 5.2 表：experience_chunks

用途：检索单元，存 chunk 文本与向量。

关键字段：

- `id` bigint PK
- `experience_id` bigint FK -> experiences.id
- `chunk_index` int
- `chunk_text` mediumtext
- `tags_json` json  （从 experience 冗余，避免检索时频繁 join）
- `embedding_json` json  （例如 1536 维数组）
- `token_count` int
- `status` tinyint   （1=active）
- `created_at` datetime
- `updated_at` datetime

建议索引：

- `idx_chunk_expid (experience_id)`
- `idx_chunk_status_updated (status, updated_at)`

说明：MVP 先使用 `embedding_json` + 应用层相似度计算，后续可迁移到原生 `VECTOR` 列。

## 6. 检索策略细节

### 6.1 标签过滤（先过滤）

输入参数：`tags[]`

规则：

1. 若传入 tags，候选必须与至少一个标签匹配（OR）；可配置为全部匹配（AND）。
2. 默认按 `updated_at DESC` 预取候选，限制数量（如 500）。
3. 候选不足时，可放宽为仅按状态过滤。

实现建议：

- MVP 可通过 `JSON_CONTAINS(tags_json, '"react"')` 组合条件实现。
- 若性能不足，可加一张 `experience_chunk_tags(chunk_id, tag)` 倒排表做精确索引。

### 6.2 相似度计算（应用层）

1. 将 query embedding 与候选 embedding 做余弦相似度。
2. 排序后取 TopK。
3. 可加入简单打分融合：
   - `final_score = 0.85 * cosine + 0.15 * recency_score`

### 6.3 返回结构

每条命中返回：

- `experience_id`
- `chunk_id`
- `score`
- `title`
- `chunk_text`
- `tags`
- `author`
- `updated_at`

## 7. MCP 接口设计（MVP）

建议工具：

1. `experience.upsert`
   - 入参：`title, problem, analysis_process, solution, takeaways, tags[], author`
   - 出参：`experience_id, version, chunk_count`

2. `experience.search`
   - 入参：`query, tags[], top_k=5`
   - 出参：`hits[]`（含 chunk+元信息+score）

3. `experience.get`
   - 入参：`experience_id`
   - 出参：完整经验内容

4. `tag.list`
   - 入参：可空
   - 出参：标签列表与计数

鉴权：MVP 先用服务级 `API Token`。

## 8. 服务模块拆分（代码层）

```text
app/
  api/
    experience_routes.py
    search_routes.py
  mcp/
    tools.py
  services/
    ingest_service.py
    search_service.py
    scoring.py
  repositories/
    experience_repo.py
    chunk_repo.py
  embeddings/
    provider.py
  models/
    dto.py
  config.py
```

## 9. 非功能需求（MVP）

1. 性能：单次检索 P95 < 1.5s（候选 <= 500）。
2. 可用性：服务无状态，支持水平扩容。
3. 可观测：日志记录 `query/tags/top_k/candidate_count/hit_ids/latency`。
4. 安全：内部网络访问 + token 鉴权 + 敏感字段脱敏日志。

## 10. 里程碑计划

### M1（1 周）

1. 建表 + 基础 CRUD。
2. Embedding 接入 + chunk 入库。
3. HTTP 检索接口（标签过滤 + 应用层相似度）。

### M2（1 周）

1. MCP 工具发布（search/upsert/get/tag.list）。
2. 基础鉴权与调用日志。
3. 质量验收（命中率主观评审 + 延迟监控）。

### M3（后续演进）

1. 增加 `chunk_tags` 倒排表优化标签过滤性能。
2. 若 MySQL 版本支持向量列，迁移为库内向量检索。
3. 增加重排与反馈学习（点赞/踩、人工标注）。

## 11. 风险与应对

1. `JSON_CONTAINS` 在大数据量下可能慢。
   - 应对：候选上限 + 倒排表 + 分批计算。

2. 应用层向量计算 CPU 压力增长。
   - 应对：限制候选数、缓存热门 query、后续迁移原生向量检索。

3. 标签体系混乱影响过滤质量。
   - 应对：定义标准标签词表，新增标签需审核或归一化。

## 12. MVP 验收标准

1. 能上传经验并自动完成 chunk + embedding 入库。
2. `experience.search` 可按 tags 过滤并返回语义相关结果。
3. Agent 可通过 MCP 调用并拿到可直接用于回答的上下文。
4. 日志可追踪每次检索链路与耗时。

