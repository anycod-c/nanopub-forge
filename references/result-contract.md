# result.json 输出契约(Result Contract v1)

## 组成

`build_result.py` 产出的 result.json 顶层含三层内容:

1. **case_id** — 与 /input/case.json 一致(逐字);
2. **output_contract 全部字段** — 由 contract_map.json 显式映射,类型按声明 coerce;
   缺映射/缺字段/类型不符 → 脚本退出码 3 并列明细,**不编造值**;
3. **诚实性与可核验附加字段**(始终存在):

| 字段 | 类型 | 内容 |
|---|---|---|
| `status` | string | success / partial / cannot_determine / refused |
| `status_reason` | string | 非 success 时必填:异常原因 + 可人工接管位置 |
| `uncertainties` | array(string) | 未报告/不确定/冲突/抽取限制(显式声明,可空数组) |
| `changes` | array(object) | 变更记录:dedup、修正、合并(含 rule 与计数) |
| `source_meta` | object | 论文级来源元数据 |
| `nanopubs` | array(object) | 完整断言卡数组(定型后) |
| `nanopub_count` | int | 断言条数 |
| `evidence` | array(object) | 全部锚点汇总 {np_id, page, block_id, section, quote, evidence_kind} |
| `quality_summary` | object | validate_nanopubs 摘要(passed/failed/warn_count/per_check) |
| `notes_files` | array(string) | ["nanopubs.jsonl", "nanopub-report.md"] |
| `generated_at` | string | UTC ISO 时间 |
| `method` | string | "nanopub-forge v1 (…)" |

## contract_map.json 机制

output_contract 的字段名与工作数据(nanopubs.json 顶层)的映射:

```json
{
  "assertions": "nanopubs",
  "case_language": {"value": "zh"},
  "paper_title": {"nanopub_field": "provenance.source_paper.title"},
  "evidence_anchors": "evidence"
}
```

- `"<顶层字段名>"` — 直接取 nanopubs.json 顶层字段(nanopubs/evidence/source_meta/status/…);
- `{"value": <字面值>}` — 常量;
- `{"nanopub_field": "<点路径>"}` — 取首条断言卡内路径(如 assertion.predicate);
- 未映射且同名存在的字段自动取同名;都不存在 → 报 missing_contract_fields。

## 机器可读导出

- `nanopubs.jsonl`:一条断言一行 UTF-8 JSON,行数=nanopub_count(终检核对);
- 下游解析不需要人工清洗:字段字典(references/field-dictionary.md)是唯一权威定义。

## 状态判定口径

| 状态 | 触发条件 |
|---|---|
| success | 覆盖任务要求的结论范围,校验全过,无重大抽取限制 |
| partial | 扫描件/超长/乱序等导致覆盖不全,或部分断言降级 |
| cannot_determine | 材料无法支持任何断言产出(如只有目录页) |
| refused | 材料不可读(加密/损坏)或任务超范围 |

`score=0`/排队/占位不是成绩;人工评审(human_review_only)出分前一切分数都不存在。
