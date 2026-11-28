# 字段字典(Field Dictionary v1)

断言卡(nanopub)逐字段定义。类型后标 ✓=必填,+ =强烈建议。

## 断言卡顶层

| 字段 | 类型 | 要求 | 校验 |
|---|---|---|---|
| `np_id` | string ✓ | `np-` + 12 位十六进制;脚本按内容重算,手改不一致会被拒 | finalize 重算 / validate H6 |
| `assertion` | object ✓ | 见下 | |
| `evidence` | object ✓ | 见下 | |
| `provenance` | object ✓ | 见下 | |
| `quality` | object ✓ | 见下 | |

## `assertion`

| 字段 | 类型 | 要求 |
|---|---|---|
| `text` | string ✓ | 完整断言句,自足可读,含全部条件与限定;语义语言跟随任务(未指明→中文,术语/数值保留原文) |
| `subject` | string ✓ | 断言主体;指代已消解为具体名 |
| `predicate` | string ✓ | 受控词表值(relation-vocab.md);validate H4 |
| `object` | string ✓ | 断言客体/数值/比较对象 |
| `qualifiers` | array(string) | 条件与限定:数据集、设置、范围、单位;为空给 `[]` |
| `negated` | boolean | 是否否定陈述;默认 false |

## `evidence`

| 字段 | 类型 | 要求 |
|---|---|---|
| `quote` | string ✓ | 逐字摘录的最小充分片段(6–120 字符建议);H1 页级逐字校验 |
| `page` | int ✓ | PDF 物理页码,1 起;H7 |
| `block_id` | string + | `p{页:02d}-b{序:03d}`;H2 块级校验 |
| `section` | string | 章节号/标题词(软信息) |
| `evidence_kind` | string ✓ | `direct` 或 `inference`;inference 必须给 `supporting_quotes` |
| `supporting_quotes` | array(string) | inference 时的补充逐字引文 |
| `involves_figure_or_table` | string | 涉及图表时填 "Figure 3" / "Table 2";题注引用需标注(W6) |

## `provenance`

| 字段 | 类型 | 要求 |
|---|---|---|
| `source_paper` | object ✓ | 至少含 title 或 identifiers(arxiv/doi) 之一 |
| `section` | string ✓ | 断言所在章节 |
| `extraction.method` | string ✓ | 固定 `model-read+script-verify` |
| `extraction.engine` | string ✓ | extract_pdf.py 实际引擎名 |

## `quality`

| 字段 | 类型 | 要求 |
|---|---|---|
| `confidence` | string ✓ | `high`/`medium`/`low`;缺省 finalize 自动补 medium |
| `confidence_basis` | string ✓ | 一句话依据:"数值精确匹配""跨节推断""quote 与断言改写对应"等 |
| `granularity_note` | string | 拆分决策说明(为什么这样拆/不拆) |
| `flags` | array(string) | 脚本/审校标记:near_duplicate_of:… 等 |

## 工作文件顶层(nanopubs.json)

| 字段 | 类型 | 说明 |
|---|---|---|
| `nanopubs` | array ✓ | 断言卡数组 |
| `source_meta` | object ✓ | 论文级元数据(source-metadata.md) |
| `status` | string ✓ | success/partial/cannot_determine/refused |
| `status_reason` | string | 非 success 必填 |
| `uncertainties` | array(string) ✓ | 未报告/不确定/冲突/抽取限制,显式声明 |
| `changes` | array(object) ✓ | 变更记录(dedup/修正/合并),无则 `[]` |
| `quality_summary` | object | validate 摘要回填(passed/failed/warn_count) |
