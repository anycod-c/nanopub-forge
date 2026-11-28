# 来源元数据规范(Source Metadata v1)

"追得回"的保证:每条断言都能经元数据回到论文、作者、年份、版本。

## 顶层 `source_meta` 结构

```json
{
  "title": "Attention Is All You Need",
  "authors": ["Vaswani, Ashish", "Shazeer, Noam"],
  "year": 2017,
  "venue": "NeurIPS",
  "version": "v6",
  "identifiers": {"arxiv": "1706.03762", "doi": "10.5555/3295222.3295349"},
  "url": "https://arxiv.org/abs/1706.03762"
}
```

| 字段 | 必填 | 抽取位置 | 缺失处置 |
|---|---|---|---|
| `title` | ✓ | 首页最大字号行/页眉;extract 后第 1 块 | 找不到 → 文件名前缀,uncertainties 记录 |
| `authors` | ✓ | 首页作者行;保持"姓, 名"原文顺序 | 不全就只列可读出的,记 `authors_partial` |
| `year` | ✓ | 版权行/首页日期/页眉 | 无 → version 里找;再无 → null+uncertainties |
| `venue` | 建议 | 首页会议/期刊名/页眉 | 无 → 空串,不猜 |
| `version` | 建议 | arXiv 戳(vN)/修订日期 | 无 → null |
| `identifiers` | 强烈建议 | DOI 行/arXiv ID/首页脚注 | 都无 → 空对象,uncertainties 记录 |
| `url` | 建议 | arXiv/C会议页 | 无 → 空串 |

## 抽取纪律

1. **只从材料里读**,不凭论文标题记忆补 DOI/arXiv 号(标签与内容冲突时以实际文件为准);
2. 标题里的换行/连字合并后要与首页文本一致;
3. 作者列表太长(>10)可截断 + `authors_truncated: true`;
4. 每条断言卡的 `provenance.source_paper` 至少含 identifiers 或 title(两者之一即可唯一定位),
   `provenance.section` 记断言所在章节。

## provenance(逐卡)

```json
"provenance": {
  "source_paper": {"title": "...", "identifiers": {"arxiv": "..."}},
  "section": "6.1",
  "extraction": {"method": "model-read+script-verify", "engine": "pdftotext"}
}
```

- `extraction.method` 固定 `model-read+script-verify`(模型摘录+脚本逐字校验);
- `extraction.engine` 取 extract_pdf.py 实际使用的引擎名(fitz/pdftotext/…),
  用于复现差异定位。
