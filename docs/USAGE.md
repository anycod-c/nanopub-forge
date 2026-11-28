# USAGE — 完整调用说明

## 一次完整调用(论文 PDF → 断言卡输出)

```bash
S=/skills/weekly-skill            # Skill 安装目录(以实际为准)
IN=/input                         # 案例输入目录
mkdir -p /app/work /app/output

# 1) 页级抽取
python $S/scripts/extract_pdf.py $IN/paper.pdf /app/work/paper_pages.json

# 2) 章节地图
python $S/scripts/split_sections.py /app/work/paper_pages.json /app/work/sections.json

# 3) 段块清单(稳定地址 p{页}-b{序})
python $S/scripts/segment_paragraphs.py /app/work/paper_pages.json \
  /app/work/sections.json /app/work/paragraphs.json

# 4+5) 模型工作:确定范围、逐块拆解填卡 → /app/work/nanopubs.json
#      规则:SKILL.md 第 5 步 + references/*.md;每 1-3 块落盘一次

# 6) 定型:确定性 ID + 去重 + 排序
python $S/scripts/finalize_nanopubs.py /app/work/nanopubs.json /app/work/nanopubs-final.json

# 7) 校验:锚点/粒度/词表/数值溯源 → quality-report.json
python $S/scripts/validate_nanopubs.py /app/work/nanopubs-final.json \
  /app/work/paper_pages.json /app/work/paragraphs.json --report /app/work/quality-report.json

# 8) 组装输出(contract_map 映射 output_contract;校验摘要并入 quality_summary)
python $S/scripts/build_result.py $IN/case.json /app/work/nanopubs-final.json \
  /app/work/contract_map.json /app/output --quality-report /app/work/quality-report.json

# 9) 终检
python $S/scripts/check_output.py $IN/case.json /app/output
```

## 命令明细

### extract_pdf.py `<in.pdf> <out.json> [--engine auto|fitz|pdftotext|pypdf|pdfminer]`

- 输出:`{"ok", "engine", "pages":[{"page","text","chars"}], "meta"}`。
- 退出码:0 成功;2 输入不存在/过小;3 全引擎失败;4 成功但疑似扫描件(仍写出 JSON)。
- 纯文本材料:手工组装 `{"pages":[{"page":1,"text":"..."}]}` 后走后续步骤。

### split_sections.py `<paper_pages.json> <out_sections.json>`

- 章节地图;`stats.headings_found=0` 表示没识别到标题,按 edge-cases §7 降级。

### segment_paragraphs.py `<paper_pages.json> <sections.json> <out.json>`

- 段块地址 `p{页:02d}-b{序:03d}`;句子切分为断言拆解提供候选单元;
- `section` 为页级映射(`section_confidence` 标明精确度)。

### finalize_nanopubs.py `<draft.json> <out_final.json>`

- 重算 np_id(内容寻址 sha1)、精确去重(记 changes)、近似重复互标、稳定排序;
- 结构错误(缺 text/quote/predicate/page)→ 退出码 1 并列明细。

### validate_nanopubs.py `<nanopubs.json> <pages.json> <paragraphs.json> [--report r.json] [--vocab v.json] [--no-block-check]`

- 硬失败(H1-H8):锚点页级/块级、SPO、词表、数值溯源、ID 一致、页范围、quote 过短;
- 警告(W1-W7):复合断言、超摘、间接证据无链、否定不一致、近重复、题注未标、缺块地址;
- 退出码:0 全过;1 有硬失败;2 输入错误。`--no-block-check` 用于纯文本材料。

### build_result.py `<case.json> <nanopubs-final.json> <contract_map.json> <out_dir>`

- 产出 `result.json` + `nanopubs.jsonl` + `nanopub-report.md`;
- contract_map 机制见 references/result-contract.md;缺字段退出码 3(不编造);
- `--quality-report` 自动把校验摘要并入 result 的 `quality_summary`,无需手工回填;
  报告缺失时 result 里如实留空。

### check_output.py `<case.json> <out_dir>`

- 终检:contract 覆盖与类型、status 口径、nanopubs 结构、jsonl 行数一致、产物齐全。

## FAQ

**Q: 断言该用中文还是原文语言写?**
quote 永远逐字原文;断言 text 跟随 task.md,未指明用中文(术语/数值/指标名保留英文)。

**Q: 校验报 quote_not_found_on_page?**
最常见:改写了原文/拼接两处/页码错。回到所指页逐字重摘,不要删锚点。

**Q: number_not_in_evidence?**
断言里的数字必须逐字出现在 quote 或 qualifiers。数值断言的 quote 必须含该数值;
 qualifiers 里的设置值同样要能回原文。

**Q: 材料没有 PDF 只有 HTML/纯文本?**
组装同构 `{"pages":[...]}`;块校验用 `--no-block-check`。

**Q: output_contract 字段在数据里没有?**
只能补真实数据或用 `{"value": ...}` 显式常量(如语言标记);绝不编造答案字段。

## 版本与维护

- 当前版本:nanopub-forge v1.0(SKILL.md frontmatter name 下方可核对)
- 变更记录方式:result 的 `changes` 字段记录每次运行内的去重/修正/合并;
  Skill 本身的跨版本变更记录在本节追加(日期 + 变更摘要)
- 已知限制与失败模式:`docs/LIMITS.md`;异常处置:`references/edge-cases.md`
- 维护边界:不自动更新受控词表;领域扩展走 `--vocab` 并在 uncertainties 声明
