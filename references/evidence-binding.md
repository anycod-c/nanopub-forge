# 证据绑定规范(Evidence Binding v1)

每条断言至少绑一条证据。证据 = **最小充分**的原文片段 + 可机器校验的位置。

## 证据字段

```json
{
  "quote": "achieves 27.3 BLEU on the WMT 2014 English-to-German translation task",
  "page": 8,
  "block_id": "p08-b002",
  "section": "6.1",
  "evidence_kind": "direct",
  "involves_figure_or_table": false
}
```

| 字段 | 必填 | 含义 | 校验 |
|---|---|---|---|
| `quote` | ✓ | **逐字摘录**的原文片段,不改写、不翻译、不跨句拼接 | 归一化后必须是所指页文本子串(validate H1) |
| `page` | ✓ | PDF 物理页码(1 起) | 整数且在范围内(H7) |
| `block_id` | 强烈建议 | 段块地址 `p{页}-b{序}`,来自 paragraphs.json | quote 必须落在该块(H2;跨块降级警告) |
| `section` | 建议 | 章节号或标题词 | 软信息 |
| `evidence_kind` | ✓ | `direct`(原句直接陈述)或 `inference`(需跨句/跨节推断) | inference 需附 supporting_quotes(W3) |
| `involves_figure_or_table` | 涉及时必填 | 证据来自图表题注/图内 | 题注块引用未标注会警告(W6) |

## 最小充分判据

1. **恰好够用**:quote 去掉任何一头,断言就失去支撑 → 长度合适;
   校验器对 `len(quote) > 3×断言长度+60` 给 W2 警告。
2. **含关键数字**:断言里出现的每个数字(指标值/数量/年份)必须能在 quote 或
   qualifiers 里逐字找到(校验器 H5 逐个数字回查)。数值断言的 quote 必须含该数值。
   豁免:紧邻字母的标识符数字(F1、P100、T5 等)不回查;M/B/K 量级(36M/45B)仍回查;
   断言里改写数字形态(4.5 million 写成 450 万)会被拒——数值形态与原文一致。
3. **单点优先**:一条 quote 支撑一条断言;需要多处的证据 →
   evidence_kind=inference 并给 `supporting_quotes` 数组,或在 uncertainties 说明。
4. **太短无效**:归一化后 <6 字符的 quote 直接 fail(H8)。

## 直接证据 vs 间接推论

| | direct | inference |
|---|---|---|
| 定义 | 原文某句直接陈述该命题 | 跨句/跨节/跨图表推断得出 |
| 绑定 | 1 条逐字 quote | ≥2 条 quote(`supporting_quotes`) + 推理一句话说明 |
| 置信度 | 可 high(quote 与断言数值精确对应) | 通常 medium;confidence_basis 必须写推理链 |
| 示例 | "achieves 28.4 BLEU" ← 断言"在 EN-DE 上取得 28.4 BLEU" | "方法 X 优于 Y" ← 表 2 的 Y 数值 + 正文"Y is the previous best" |

**禁止**:把 inference 写成 direct;把"论文认为可能"写成事实;
quote 里塞入自己的改写词(会导致 H1 失败,这是提示,不是障碍)。

## 图表证据

- 图注/表注是文本,可逐字摘录并校验 → 首选锚点;
- 图内曲线/柱状的数值**不臆测**:题面未给数据表时,该数值断言不产出,
  记 uncertainties(`extraction_limit`);
- 表格内数字若在正文文本层可抽到,quote 摘含数字的表行文本,
  `involves_figure_or_table` 标注表号。

## 找不到证据怎么办

- 断言在原文找不到支撑片段 → **不产出该断言卡**;
- 若该命题本身是任务要求必须回答的 → 写入 result 的 uncertainties
  ("未找到支撑:…"),运行状态降级 partial;
- 绝不编造 quote 或把相近句子改两个字凑数(H1 会拒绝,而且这是诚信问题)。

## 断言与证据冲突

原文两处说法矛盾(如摘要与正文数值不同):
1. 两条都产出,predicate=contradicts 的断言卡记录冲突;
2. uncertainties 记一条 conflict 项,给出两个位置的锚点;
3. confidence 都降为 low,confidence_basis 写明冲突点。
