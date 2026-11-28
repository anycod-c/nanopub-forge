# 受控谓词词表(Relation Vocabulary v1)

predicate 只能取下表 18 个值。校验器 H4 强制执行;词表随本 Skill 分发,
可用 `--vocab vocab.json` 覆盖(JSON: `{"predicates": [...]}`)。

| predicate | 定义 | 方向规则 (subject → object) | 示例 |
|---|---|---|---|
| `proposes` | 提出方法/模型/框架/数据集/任务 | subject=作者或论文,object=产物 | (the authors) proposes (the Transformer) |
| `achieves` | 在指定任务/数据集/指标上取得具体数值 | object 必须含指标+数值 | (Transformer base) achieves (27.3 BLEU on WMT14 EN-DE) |
| `outperforms` | 性能优于 | subject=更优者;数字差可进 object | (Transformer big) outperforms (all previously published en-fr models) |
| `underperforms` | 性能次于 | subject=更差者 | (BERT-small) underperforms (BERT-large on GLUE) |
| `matches` | 与…相当/持平 | 比较双方,方向不敏感 | (GPT-3 175B) matches (fine-tuned baselines on some tasks) |
| `improves` | 相对基线/先前版本提升 | object=被提升对象或提升量 | (pre-training) improves (downstream accuracy) |
| `correlates_with` | 统计相关(非因果) | 不得用于明确因果 | (model capacity) correlates_with (few-shot performance) |
| `causes` | 明确因果(原文有 causal 语汇) | 慎用;相关关系用 correlates_with | (layer normalization) causes (faster convergence) |
| `enables` | 使能/使得成为可能 | object=被使能力 | (attention) enables (parallel training) |
| `requires` | 依赖/需要 | object=依赖物 | (GPT-3 few-shot) requires (no gradient updates) |
| `limits` | 局限/受制 | object=限制因素 | (the approach) limits (long-context reasoning) |
| `reports` | 中性报告事实/数据/观察 | 不含比较方向 | (the authors) reports (loss spike at 200k steps) |
| `confirms` | 实验证实(文内假设) | subject=实验/结果 | (ablation B) confirms (the benefit of multi-head attention) |
| `contradicts` | 与…矛盾(含文内冲突) | 记录冲突用 | (Table 3) contradicts (the abstract's 28.4 BLEU) |
| `generalizes_to` | 泛化到新域/任务/语言 | object=目标域 | (the method) generalizes_to (multilingual settings) |
| `fails_to` | 未能做到 | object=未达成目标 | (the baseline) fails_to (converge without warm-up) |
| `uses` | 使用(方法/数据/组件) | object=所用物 | (Transformer) uses (multi-head self-attention) |
| `other` | 以上皆不适用 | **必须在 notes 说明**,且逐篇尽量 ≤10% | |

## 选择规则

1. 有数值的"取得类"结论 → `achieves`;有比较 → `outperforms`/`underperforms`/`matches`;
2. 因果语汇(cause/lead to/due to)→ `causes`;仅共现/相关性 → `correlates_with`;
3. 拿不准时降级用 `reports`(中性,不失真),不要硬套高级谓词;
4. `other` 占比超过该来源断言的 10% → 视为词表覆盖不足,uncertainties 记录,
   不要批量灌 other。

## 扩展词表

若案例材料领域特殊(如生物医学),可用 `--vocab` 提供扩展词表;扩展条目必须在
result 的 uncertainties 里声明"使用了扩展词表(条目名)",保证下游可复现。
