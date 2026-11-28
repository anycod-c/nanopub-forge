# Nanopub Forge

一个面向 Agent 的 Nanopublication 断言卡锻造 Skill：**原子断言拆解 → 最小证据绑定 → 来源元数据 → 机器校验 → 结构化导出**。

## 为什么

基础 Agent 做论文断言抽取的高频失败不是"不会拆"，而是：

- **锚点漂移**：quote 凭印象改写、页码错位，断言回不了原文；
- **数字臆造**：27.3 写成 27.3%、漏单位、转写数字形态（4.5 million → 450万）；
- **整段塞一个字段**：复合句不拆，条件/限定/否定被丢弃；
- **谓词随手写**：is/about/related to 泛滥，比较方向随意；
- **来源缺失**：凭记忆补 DOI/年份，重复运行结果不可复现；
- **假 partial**：只报成功，不披露未报告与不确定项。

本 Skill 把这些机械工作变成**确定性脚本保证**，把语义判断留给 Agent，并强制记录证据与不确定性。

## 快速开始

~~~bash
S=/skills/weekly-skill        # Skill 安装目录（即本仓库）
python $S/scripts/extract_pdf.py paper.pdf /app/work/paper_pages.json
python $S/scripts/split_sections.py /app/work/paper_pages.json /app/work/sections.json
python $S/scripts/segment_paragraphs.py /app/work/paper_pages.json /app/work/sections.json /app/work/paragraphs.json
# 模型按 SKILL.md 第 5 步逐块拆解填卡 → /app/work/nanopubs.json
python $S/scripts/finalize_nanopubs.py /app/work/nanopubs.json /app/work/nanopubs-final.json
python $S/scripts/validate_nanopubs.py /app/work/nanopubs-final.json /app/work/paper_pages.json \
  /app/work/paragraphs.json --report /app/work/quality-report.json
python $S/scripts/build_result.py /input/case.json /app/work/nanopubs-final.json \
  /app/work/contract_map.json /app/output --quality-report /app/work/quality-report.json
python $S/scripts/check_output.py /input/case.json /app/output
~~~

产出：`/app/output/` 下 `result.json`（case_id + output_contract 全字段 + status/uncertainties/changes + 完整断言卡）、`nanopubs.jsonl`（逐行机器可读）、`nanopub-report.md`（人读报告）。

完整用法：[docs/USAGE.md](docs/USAGE.md)

## 核心机制

| 题面要求 | 机制 |
|---|---|
| 拆得细 | 粒度判据成文（单一命题/谓词、并列因果拆分、条件保留、指代消解）+ 校验器复合标记 |
| 对得上 | quote 逐字页级(H1)+块级(H2)校验、数值逐个溯源(H5)、最小充分性启发式(W2) |
| 追得回 | source_meta 元数据规范 + 逐卡 provenance + 内容寻址 np_id（sha1，重复运行可复现） |
| 读得懂 | result.json + nanopubs.jsonl + report.md，字段字典唯一权威，contract_map 对接 output_contract |

- **18 个受控谓词**（方向规则成文，拿不准降级 `reports`）
- **direct / inference 证据分级**：间接推论必须附支撑引文链
- **精确去重 + 近重复互标**：键含 SPO 全要素，矛盾卡不静默合并
- **诚实状态机**：success/partial/cannot_determine/refused + status_reason + uncertainties 显式存在

## 验证

在 3 篇结构迥异的真实论文上验证（Transformer/BERT/GPT-3，15/16/75 页）：

- 75 条断言卡全部通过机器校验（quote 逐字命中页+块、数值逐个溯源、谓词在词表、SPO 完整、ID 一致）；
- 段块切分与定型/校验重复 3 次字节级一致；
- 9 类注入缺陷（改写 quote/篡改数值/错块/错页/越表谓词/空主语/短 quote/ID 篡改/复合断言）全部被精确捕获。

## 环境

- Python 3.9+（仅标准库）
- PDF 抽取按可用性在 PyMuPDF/pdftotext/pypdf/pdfminer 间自动回退，实际引擎写入产物元数据
- 不联网、不装依赖

## 设计原则

1. **校验器只保证可机器判定的事**：锚点逐字、数值溯源、词表、SPO、ID 一致；语义正确性由规则成文 + confidence_basis 披露，不冒充机器保证。
2. **找不到最小证据就不产出该断言**：宁缺毋假；必答项进 uncertainties。
3. **确定性优先**：np_id 内容寻址、块地址稳定、脚本零随机。
4. **不伪造**：缺元数据/抽取限制/文内冲突如实声明（含真实文内数值冲突的 contradicts 卡示例）。

## 示例

[examples/README.md](examples/README.md)：44 条真实运行断言卡（含 20+ 条可复用样例）、示意 output_contract 对接、真实文内冲突处置。示例明确标注为自备论文产物，不是任何平台正式案例的答案。

## 已知限制

见 [docs/LIMITS.md](docs/LIMITS.md)。简言之：图内数值/公式语义不抽取、扫描件依赖平台 OCR、校验不保证语义解释、粒度启发式有误报。

## 许可

[MIT License](LICENSE)

## 版本与维护

- 当前版本:nanopub-forge v1.0(2026-11-28)
- 运行内变更记录在 result 的 `changes` 字段;跨版本变更在本节追加
- 词表扩展:用 `--vocab` 提供,并在结果 uncertainties 中声明,不修改内置词表
