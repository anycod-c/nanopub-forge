# 断言拆解规则(Atomization Rules v1)

目标:**一段结论 → 若干条各自可独立判断真假的原子断言**。
每条断言 = 一个主语 + 一个受控谓词 + 一个宾语(+条件/限定),不把整段话塞进一个字段。

## 粒度判据

一条断言合格的充要条件:

1. **单一命题**:恰好陈述一件事,单独读它就能回答"真/假/无法判断"。
2. **单一谓词**:predicate 只有一个(受控词表内);比较、因果、取得各是一类,不叠加。
3. **自足可读**:不依赖上下文代词;读者不需要回到原段就能理解它在说什么。
4. **忠实限定**:原句的条件、范围、程度、否定一个不丢,全部落在
   `assertion.text` 正文或 `qualifiers` 字段。

## 拆分操作

| 原句形态 | 拆法 | 示例 |
|---|---|---|
| 并列:"A and B" | 拆成两条 | "achieves 28.4 BLEU on EN-DE and 41.8 on EN-FR" → 两条 achieves |
| 因果链:X→Y→Z | 拆成相邻两跳;"X 导致 Z"只在原文明说时才单独成条 | "pre-training enables few-shot learning which improves accuracy" → enables 一条 + improves 一条 |
| 比较句:"X outperforms Y by k" | 一条 outperforms;数值差进 object | 不拆成 X>Y 与 Y<X |
| 数值+条件:"k under settings S" | 一条 achieves/achieves 类;S 进 qualifiers | "27.3 BLEU with beam size 4" → qualifiers:["beam size 4"] |
| 否定句 | 保留否定:pred=fails_to/contradicts 或 negated=true | "fails to generalize" |
| 背景句/动机句 | 不产出断言卡(不是结论);若 task.md 要求覆盖背景则 predicate=reports | |
| 方法描述句 | 只在描述其**效果/性质**时产出;纯结构描述用 reports+uses 视任务要求 | |
| 引用他人结果("[12] showed X") | predicate=reports,subject=被引工作;来源元数据仍是本文,断言注明转述 | |

## 保留规则(不可丢)

- **数字**:数值、单位、百分号、名次必须逐字保留(校验器 H5 会逐个数字回查证据)。
- **比较方向**:outperforms/underperforms 的主宾方向必须与原文一致。
- **范围词**:only/first/largest/on X dataset/for Y language 一律保留。
- **限定语**:may/suggests/approximately → confidence 降级 + confidence_basis 说明;
  原文的 "suggests" 不许写成 "proves"。
- **否定**:not/no/without/fails 不得改成肯定句。

## 不要拆的情形

- 固定术语内部:"recall and precision" 指同一个 F 度量语境、
  "training and validation set" 指同一数据划分 → 可不拆(谓词仍须单一)。
- 拆完失去可判断性:"the model is larger and better" 拆出的 "the model is larger"
  若原文无具体数值支撑,宁可不产出该条(找不到最小证据就别写)。
- 一句一个命题就不拆(避免碎到无意义)。

## 指代消解

摘要/结论里的 "our model / our method / it" 必须替换为具体名称
(如 "the Transformer"),名称以论文自称优先;无法确定先行词时该句不产出断言,
记 uncertainties。

## 数量建议

- 一篇典型论文的**关键结论**(摘要/结果/结论节)产出 8–30 条原子断言;
- 题面/case 指定数量或范围时严格服从;
- 质量优先于数量:20 条真原子断言 > 40 条复合断言。
