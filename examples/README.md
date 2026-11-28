# Examples — 最小调用示例(自备材料,非平台正式案例结果)

> **这些文件是一次真实管线的产物**,材料为自备论文 fixture
> (arXiv:1706.03762v7,"Attention Is All You Need",本地 PDF)。
> **明确标注:这是示例,不是平台 3 个正式案例的答案,也不模仿白板内容。**
> 其中 44 条断言卡可作为"20 条断言样例"的复用素材。
>
> 本 Skill 还在另两篇结构迥异的真实论文上做了跨论文验证(产物存于开发工作区,
> 未随 Skill 分发):BERT(arXiv:1810.04805v2)20 条断言 20/20 通过,
> GPT-3(arXiv:2005.14165v4)11 条断言 11/11 通过;三篇的段块切分重复 3 次
> 字节级一致。覆盖单栏/双栏、15/16/75 页、表格密集型论文。

## 文件清单

| 文件 | 内容 | 产出方式 |
|---|---|---|
| `example-case.json` | 自拟案例:case_id + 示意 output_contract | 手写(标注非正式) |
| `example-contract-map.json` | output_contract → 工作字段映射 | 手写 |
| `example-nanopubs.json` | 定型后的 44 条断言卡(含确定性 np_id) | 模型拆解 → `finalize_nanopubs.py` |
| `example-quality-report.json` | 校验报告:44/44 通过,0 warn | `validate_nanopubs.py`(对真实抽取文本) |
| `example-result.json` | result.json(case_id + contract 全字段 + 诚实字段) | `build_result.py --quality-report` |
| `example-nanopubs.jsonl` | 逐行机器可读导出(44 行) | `build_result.py` |
| `example-nanopub-report.md` | 人读报告(带 [p页 §节 块] 锚点) | `build_result.py` |

## 这次真实运行做了什么

1. `extract_pdf.py` 抽取 fixture PDF(引擎 pdftotext,15 页,非扫描件);
2. `split_sections.py` 识别 24 个章节;`segment_paragraphs.py` 产出 71 个
   块地址(p01-b001 式);
3. 模型按 atomization-rules/evidence-binding/relation-vocab 拆解关键结论节
   (Abstract/1/3/3.1/3.2.1/3.2.2/5.1/6.1/6.2/6.3/Conclusion)填 44 张卡;
4. `finalize_nanopubs.py` 重算确定性 ID、去重、排序;
5. `validate_nanopubs.py` 全部硬检查通过(quote 逐字命中页+块、数值逐个溯源、
   谓词在词表、SPO 完整、ID 一致);
6. `build_result.py` 组装三个产物;`check_output.py` 终检 exit 0。

## 可复现性

- 所有 quote 逐字来自该 PDF 的文本层,可对 arXiv PDF 复核;
- np_id 为内容寻址(sha1),重复运行 finalize/validate 字节级一致(已验证);
- 本目录不附 PDF(平台限制文本文件);复现方法见 `docs/USAGE.md`,
  材料可换为任意论文。

## 覆盖的代表性情形

- 数值断言(28.4 BLEU / 41.8 / 0.4s 等 15 个不同数值,全部可溯源);
- 比较方向(outperforms/underperforms 方向规则)、实际使用受控谓词 12 种(词表共定义 18 种);
- 条件/限定保留(qualifiers:beam、dropout、数据集、训练设置);
- 直接证据 vs 间接推论(inference 卡附 supporting_quotes);
- 图表证据(Table 4 题注锚点 + involves_figure_or_table 标注);
- **真实文内冲突**(摘要/Table 2 的 41.8 vs 6.1 节正文的 41.0):
  contradicts 卡 + uncertainty + 双方 confidence=low;
- 诚实跳过(base 模型 27.3 因表格文本层无法可靠归属而**不产出**,记
  extraction_limit)——展示"找不到最小证据就不写"的纪律。
