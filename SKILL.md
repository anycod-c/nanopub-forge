---
name: nanopub-forge
description: Nanopublication 断言卡锻造：把论文关键结论拆成一条条可独立判断真假的原子断言，为每条断言绑定最小充分证据片段与可机器校验的原文位置（页码+段块+逐字引文），记录完整来源元数据，导出机器可读结构。当任务要求读论文做断言拆解、nanopublication 构建、证据绑定、知识结构化、结论核验时使用。每条断言经脚本强制校验：原文逐字锚点、数值可溯源、受控谓词、SPO 完整、确定性 ID 与去重。
---

# Nanopub Forge — 论文断言卡锻造(原子断言 + 最小证据 + 来源元数据 + 脚本校验)

把一篇论文的关键结论锻造成"拆得细、对得上、追得回、读得懂"的纳米出版物断言卡:

- **拆得细**:`references/atomization-rules.md` 的粒度判据把段落拆成单一命题,
  条件/限定/否定一个不丢;
- **对得上**:每条断言绑最小充分证据,quote 逐字摘录,`validate_nanopubs.py`
  机器校验页级+块级命中、数值逐个回查;
- **追得回**:`source_meta`(题名/作者/年份/版本/标识符)+ 逐卡 provenance,
  内容寻址 np_id 确定性生成,他人可据此回到原文;
- **读得懂**:`result.json` + `nanopubs.jsonl` + `nanopub-report.md`,字段字典
  唯一权威,下游直接解析。

## 运行前提

- 输入:论文材料(路径由 case.json / task.md 指明;未指明时取 /input 下唯一 PDF/文本)。
- Python 3(仅标准库;PDF 抽取在 PyMuPDF/pdftotext/pypdf/pdfminer 间自动回退)。
- 全程**不需要网络**;工作目录 `/app/work`,输出目录 `/app/output`。
- **脚本位置**:本 Skill 被安装在 `/skills/weekly-skill`(即本 SKILL.md 所在目录);
  下文 `<skill>` 一律替换为该目录。找不到脚本时先 `ls /skills/weekly-skill/scripts`
  确认,不要臆造路径。

## 工作流程(按序执行,每步产物落盘)

### 第 0 步:读任务边界

1. 读 `/input/case.json`:记下 `case_id` 与 `output_contract` 的全部字段名和类型。
2. 读 task.md:任务对断言范围/数量/语言/导出格式的具体要求。
3. 两者冲突时:output_contract 字段必保,冲突写进 `status_reason`
   (见 `references/edge-cases.md` 第 13 条)。

### 第 1 步:抽取页级文本(脚本,1 次命令)

```bash
python <skill>/scripts/extract_pdf.py <论文.pdf> /app/work/paper_pages.json
```

- 退出码 4 = 疑似扫描件:按 `references/edge-cases.md` 第 1 条处置。
- 平台 resources.yaml 声明 pdf-text-tool 时优先按其说明抽取,组装成同构 JSON
  (`{"pages":[{"page":N,"text":"..."}]}`)再继续;本脚本仅是默认路径。
- 材料是纯文本/HTML 时组装同构 JSON(单页或按文件分页)后走同管线。

### 第 2 步:章节地图(脚本,1 次命令)

```bash
python <skill>/scripts/split_sections.py /app/work/paper_pages.json /app/work/sections.json
```

- `headings_found=0` → 按 edge-cases 第 7 条降级,不得硬造章节。

### 第 3 步:段块清单与稳定地址(脚本,1 次命令)

```bash
python <skill>/scripts/segment_paragraphs.py /app/work/paper_pages.json \
  /app/work/sections.json /app/work/paragraphs.json
```

- 产出 `p{页:02d}-b{序:03d}` 块地址与句子候选;这是证据定位与"第几段"的回答基础。

### 第 4 步:确定拆解范围(模型,轻量)

1. 优先级:task.md/case 指定的范围 > 摘要+结论 > 结果/讨论 > 其余;
   超长文只做关键结论节(edge-cases 第 5 条)。
2. 从 paragraphs.json 选出目标块列表,记入工作笔记;每批 1–3 块。

### 第 5 步:逐块拆解填卡(模型,预算的主要消耗点)

按 `templates/nanopub-card.json` 逐块产出断言卡,写入 `/app/work/nanopubs.json`:

```json
{"nanopubs": [ <卡>, ... ], "source_meta": {...},
 "status": "...", "status_reason": "", "uncertainties": [], "changes": []}
```

规则(每条都必须遵守):

- 粒度:`references/atomization-rules.md`——单一命题、单一谓词、限定保留、
  指代消解;拆不动/找不到证据就不产出该条;
- 证据:`references/evidence-binding.md`——quote 逐字摘录 6–120 字符、
  page+block_id 必填、direct/inference 区分、图内数值不臆测;
- 谓词:`references/relation-vocab.md` 受控词表,拿不准降级用 `reports`;
- 来源:`references/source-metadata.md`——source_meta 从首页读,不凭记忆补;
- 置信度:每卡必填 confidence_basis("数值精确匹配"/"跨节推断"/…);
- **每拆完 1–3 块立即把卡追加进 nanopubs.json 并落盘**——即使中途截断,
  磁盘上始终是诚实的部分成果。

预算纪律(64 次模型请求 / 900 秒 / 单响应 16384 tokens):脚本步骤共 7 次命令,
不占模型请求;第 4+5 步合计 ≤30 次请求足够典型论文;先保覆盖后补细节,
时间紧先落盘再优化。

### 第 6 步:定型(脚本,1 次命令)

```bash
python <skill>/scripts/finalize_nanopubs.py /app/work/nanopubs.json /app/work/nanopubs-final.json
```

- 重算确定性 np_id、精确去重、近似重复互标、稳定排序;
- 结构错误会列出明细(errors)——修数据重跑,不要绕过。

### 第 7 步:校验(脚本,1 次命令)

```bash
python <skill>/scripts/validate_nanopubs.py /app/work/nanopubs-final.json \
  /app/work/paper_pages.json /app/work/paragraphs.json --report /app/work/quality-report.json
```

- 退出码 0 → 第 8 步;
- 有失败 → 只针对 `failures` 列表逐条回查原文,修正页码/块地址/逐字重摘,
  **重跑第 6+7 步**(finalize 会重算 ID)直到通过;
- 禁止:删锚点、改 quote 迁就、把 fail 条目悄悄删掉了事(删条目须记 changes);
- 警告(warn)逐条看:compound 提示按粒度判据复核,不强制清零,
  但 quote_maybe_not_minimal / inference_without_chain 应处理。

### 第 8 步:组装输出(脚本,1 次命令)

先写 `/app/work/contract_map.json`:把 output_contract 每个字段映射到
nanopubs-final.json 顶层字段、`{"value": 常量}` 或 `{"nanopub_field": "点路径"}`:

```json
{"assertions": "nanopubs", "paper_title": {"nanopub_field": "provenance.source_paper.title"}}
```

```bash
python <skill>/scripts/build_result.py /input/case.json /app/work/nanopubs-final.json \
  /app/work/contract_map.json /app/output --quality-report /app/work/quality-report.json
```

- 输出 `missing_contract_fields` → 补映射或补数据后重跑;**不要编造值填充**。
- `--quality-report` 把校验摘要并入 result 的 `quality_summary`;报告缺失时
  result 里如实留空,不编造。

### 第 9 步:终检(脚本,1 次命令)

```bash
python <skill>/scripts/check_output.py /input/case.json /app/output
```

- 退出码 0 → 完成;非 0 → 按输出的问题列表修复后重跑;
- 最后自查:status 如实?partial/cannot_determine/refused 有 status_reason?
  uncertainties 覆盖所有"未报告/不确定/冲突/抽取限制"?

## 异常处置速查

| 情形 | 处置 | 详见 |
|---|---|---|
| 扫描件/无文本层 | OCR 或降级 partial,如实说明 | edge-cases.md §1 |
| 加密/损坏 PDF | refused + 占位 | edge-cases.md §2 |
| 双栏错序 | -layout 重抽;仍乱按块拆解 | edge-cases.md §3 |
| 公式/表格碎裂 | 摘文字陈述;数值抽不出不产出 | edge-cases.md §4 |
| 超长文 | 只做关键结论节,覆盖范围声明 | edge-cases.md §5 |
| 非中文论文 | quote 保原文;断言语言跟随 task.md | edge-cases.md §6 |
| 找不到支撑 | 不产出该条;必答项进 uncertainties | edge-cases.md §9 |
| 断言与证据冲突 | 双卡 + contradicts + uncertainties | edge-cases.md §10 |
| 元数据缺失 | 临时键 + uncertainties 声明 | edge-cases.md §11 |
| case 标签与内容不符 | 以实际文件为准,记 conflict | edge-cases.md §8 |

## 输出契约(每个案例)

`/app/output/result.json` 顶层必须含:`case_id`、output_contract 全部字段、
`status`、`status_reason`、`uncertainties`、`changes`、`source_meta`、
`nanopubs`(完整断言卡)、`nanopub_count`、`evidence`(锚点汇总)、
`quality_summary`。另有 `nanopubs.jsonl`(逐行机器可读)与
`nanopub-report.md`(人读报告)。字段定义以 `references/field-dictionary.md`
与 `references/result-contract.md` 为唯一权威。

## 最小示例

见 `examples/`:自备材料 → 调用方式 → 断言卡 → 示意输出,**明确标注为示例**,
基于自备论文,不是平台正式案例结果(其中 20 条断言样例可复用)。

## 已知限制

- 图内曲线/柱状数值、公式语义无法可靠抽取——只能引用图注/正文文字陈述;
- 校验保证"quote 逐字命中所指页/块、数值可溯源、谓词在词表内",
  **不保证语义解释正确**——语义忠实度由拆解规则约束+confidence_basis 披露;
- 粒度/最小充分性启发式(warn)有误报,按规则人工复核;
- 引文块地址依赖确定性切块启发式,极端排版下 block 边界可能与人工分段不同
  (页级校验仍然精确,块级失败会显式报告而非静默)。
