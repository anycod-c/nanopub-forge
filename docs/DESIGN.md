# DESIGN — 方法与创新点

## 设计目标(对应题面四个问题)

| 题面问题 | 机制 |
|---|---|
| 拆得细 | atomization-rules 粒度判据(单一命题/谓词/限定保留/指代消解);validate W1 复合标记 |
| 对得上 | 最小充分 quote + 页级(H1)+块级(H2)逐字校验 + 数值逐个回查(H5) |
| 追得回 | source_meta 完整元数据 + 逐卡 provenance + 内容寻址 np_id(可重算) |
| 读得懂 | result.json + nanopubs.jsonl + report.md;字段字典唯一权威;终检核对 |

## 与基础 Agent 的对照差异(使用增益的来源)

基础 Agent 读论文写断言时的高频失败,本 Skill 用脚本把机械部分变成确定性保证:

1. **锚点漂移**:quote 凭印象改写/页码错 → H1/H2 逐字校验,失败必回查;
2. **数字臆造/改写**:27.3 写成 27.3%、漏单位 → H5 逐个数字回查 quote/qualifiers;
3. **整段塞一个"断言"字段** → 粒度判据+W1 复合标记,迫使拆分;
4. **谓词随手写**(is/about/related to) → 受控词表 18 值,方向规则成文;
5. **来源缺失/凭记忆补 DOI** → source-metadata 只许从材料读,np_id 内容寻址可复核;
6. **重复断言** → 精确去重(记 changes)+近重复互标;
7. **不可复现** → np_id 重算一致(H6)+extraction.engine 记录;
8. **假 partial**:只报"成功" → status 口径成文,uncertainties 强制显式存在。

效率增益:基础 Agent 反复回原文找位置;本管线先给块地址清单,模型只读
1-3 块/请求,校验失败只回查 failures 列表对应位置,不必重读全文。

## 创新点

1. **粒度判据成文 + 机器辅助**:判据不是一句"要拆细",而是可执行规则集
   (并列/因果/比较/否定/指代各成条),校验器对可机器检测子集强制、
   对语义子集给出带原因的警告——判据边界诚实。
2. **数值溯源检查(H5)**:断言中每个数字串必须逐字出现在证据或限定中,
   这是"忠实原文"的最强机器信号,我们未见同类开源 Skill 内置此项。
3. **内容寻址断言 ID**:np_id = sha1(断言+证据+来源) 前缀,重复运行可复现,
   去重/合并/引用都以 ID 为键,天然支持后续 nanopublication RDF 化。
4. **direct/inference 显式区分**:间接推论必须附支撑引文链(W3),
   不允许把推断伪装成原文陈述。
5. **块地址体系 p{页}-b{序}**:比"页码"细一级,比字符偏移稳(对换行不敏感),
   定位可被人工复核。

## 公平对照设计(增益可验证性)

- 相同输入(同案例材料、同任务文本)、相同工具权限(同 PDF 抽取工具);
- 加载本 Skill 与不加载各跑:本管线的中间产物(paper_pages/sections/paragraphs/
  quality-report)记录了每步证据,可逐条核对断言-原文对应;
- 白板(平台固定对照)由平台提供,本 Skill 不产出、不模仿白板内容。

## 与完整 nanopublication 的关系

真实 nanopublication( nanopubs.org )= Assertion + Provenance + PublicationInfo
(RDF/trig 序列化)。本 Skill 产出其 JSON 同构物:assertion/evidence(→Provenance)/
source_meta(→PublicationInfo);np_id 内容寻址与 nanopub 的 nanopub URI 思想一致。
导出保持 JSON(评测环境无 RDF 依赖),jsonl 便于下游程序直接消费。
