# 异常处置(Edge Cases v1)

按情形查表处置;每种处置都要求**如实写进 result 的 uncertainties 或 status_reason**,
不许静默跳过。

## 1. PDF 无文本层(扫描件)

- 信号:`extract_pdf.py` 退出码 4,`likely_scanned=true`。
- 处置:平台若在 `environment/resources.yaml` 声明 ocr-tool,按其说明 OCR 后组装
  页级 JSON 继续;否则只对能读出的部分产出断言,status=partial,
  status_reason 注明"扫描件、无文本层,产出基于 X 页可读内容"。
- 禁止:凭论文标题记忆编造内容。

## 2. 加密/损坏 PDF

- 空密码尝试失败 → status=refused,status_reason 注明"PDF 加密/损坏,无法读取";
  output_contract 字段给占位(如 "")并在 uncertainties 说明,不编造。

## 3. 双栏错序/阅读序混乱

- 信号:段落出现跨栏拼接、句序跳跃、quote 校验大量失败。
- 处置:用 `pdftotext -layout` 重抽(手动按页组装同构 JSON)再重跑;
  仍乱 → 以块为单位拆解,section_confidence=unknown 记 uncertainties。

## 4. 公式/表格抽取碎裂

- 公式语义不臆测:quote 只摘正文对公式的**文字陈述**;
- 表格行碎成多块:quote 摘含目标数值的单行文本,block_id 用该数值所在块;
- 数值所在行抽不出 → 该断言不产出,uncertainties 记 extraction_limit。

## 5. 超长文(>40 页或 >20000 字/节)

- 只对**关键结论**节(摘要/结果/结论/讨论)产出断言卡;
- 覆盖范围写进 uncertainties("仅覆盖 p1-p3, p14-p16 结论部分");
- 预算纪律:每次请求只喂 1-3 个块。

## 6. 非中文论文/中英混排

- quote 一律保留原文语言逐字摘录;
- 断言 text 语言跟随 task.md(未指明→中文,方法名/指标/数值保留英文原文);
- 例:"Transformer 在 WMT14 EN-DE 上取得 27.3 BLEU"。

## 7. 找不到章节标题(headings_found=0)

- segment_paragraphs 照常产块(块地址不依赖章节);
- section 字段置 null,section_confidence="unknown";
- uncertainties 记一条"章节地图不可用,定位仅页级+块级"。

## 8. case 标签与内容不符

- 题面/案例标签声称某领域但实际文件不符 → **以实际文件为准**,
  uncertainties 记 conflict 项;不依据错误标签补造数据(题面明文要求)。

## 9. 断言找不到支撑片段

- 该断言不产出;若任务明确要求该问题的答案 → uncertainties 记
  "未找到支撑:<命题摘要>(查过 <页/块范围>)",status 视覆盖情况 partial;
- 禁止:改写原文凑 quote、降低摘录标准。

## 10. 断言与证据冲突

- 摘要与正文/表与正文数值不一致 → 两张卡都产出(predicate=contradicts),
  uncertainties 记 conflict,双方 confidence=low,confidence_basis 写明冲突点。

## 11. 来源元数据缺失

- title/authors 都读不出(如只有正文片段)→ source_meta 给
  {"title": null, "note": "材料未含元数据页"},每卡 provenance.source_paper
  用 quote 所在块文本前 24 字符做临时键,np_id 仍确定性生成(以临时键为 source_key),
  uncertainties 记 `source_metadata_missing`。

## 12. 重复运行结果不一致

- np_id 内容寻址,天然稳定;若模型两次拆解条数不同 → 以当次为准,
  在 result.changes 记"断言粒度决策差异",不要试图伪造确定性;
- 需要严格确定性时,把上次 nanopubs.json 作为对照逐条 diff(人工/模型判断),
  只输出合并意见,不静默混合两轮结果。

## 13. 输出语言/字段与 output_contract 冲突

- output_contract 字段必保;断言 text 语言等冲突写进 status_reason
  (contract_map 用 {"value": ...} 显式给常量),不编造。
