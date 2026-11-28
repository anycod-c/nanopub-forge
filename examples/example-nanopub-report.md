# Nanopublication 断言卡报告

> 本报告由 build_result.py 从 nanopubs.json 确定性渲染;
> 每条断言可用 [p页 §节 块] 锚点回原文,quote 经逐字校验。

## 来源元数据(source)
- **title**: Attention Is All You Need
- **authors**: ['Vaswani, Ashish', 'Shazeer, Noam', 'Parmar, Niki', 'Uszkoreit, Jakob', 'Jones, Llion', 'Gomez, Aidan N.', 'Kaiser, Łukasz', 'Polosukhin, Illia']
- **year**: 2017
- **venue**: NIPS 2017 (31st Conference on Neural Information Processing Systems)
- **identifiers**: {'arxiv': '1706.03762'}
- **version**: v7 (arXiv stamp: 2 Aug 2023)

- 断言总数:44;状态:success
- 质量摘要:{"passed": 44, "failed": 0, "warn_count": 0, "per_check": {}}

## 断言卡
### 1. np-043e4f7cad44
- **断言**: 作者提出了一个名为 Transformer 的新网络架构,该架构仅基于注意力机制。
- **结构**: (Vaswani et al. (作者)) --[proposes]--> (the Transformer (based solely on attention mechanisms))
- **条件/限定**: ['a new simple network architecture']
- **证据**[p1 §Abstract p01-b001]: "We propose a new simple network architecture, the Transformer, based solely on attention mechanisms" (direct)
- **置信度**: high — quote 与断言逐字对应

### 2. np-504d6cac9a10
- **断言**: Transformer 不使用循环与卷积(完全弃用 recurrence 与 convolutions)。
- **结构**: (the Transformer) --[uses]--> (attention mechanisms only (no recurrence, no convolutions))
- **条件/限定**: ['dispensing with recurrence and convolutions entirely']
- **否定**: true
- **证据**[p1 §Abstract p01-b001]: "dispensing with recurrence and convolutions entirely" (direct)
- **置信度**: high — 同一命题句的后半分句,逐字摘录

### 3. np-7a0389a6b073
- **断言**: Transformer 在 WMT 2014 English-to-German 翻译任务上取得 28.4 BLEU。
- **结构**: (the Transformer (摘要中的 our model)) --[achieves]--> (28.4 BLEU on WMT 2014 English-to-German)
- **条件/限定**: ['摘要未细分 base/big,按上下文指作者最优模型']
- **证据**[p1 §Abstract p01-b001]: "Our model achieves 28.4 BLEU on the WMT 2014 Englishto-German translation task" (direct)
- **置信度**: high — 数值 28.4 精确匹配

### 4. np-9e08fdea9a05
- **断言**: 在 WMT 2014 English-to-German 任务上,Transformer 超过既有最佳结果(含集成)2 BLEU 以上。
- **结构**: (the Transformer) --[improves]--> (existing best results (including ensembles) by over 2 BLEU)
- **条件/限定**: ['WMT 2014 English-to-German translation task']
- **证据**[p1 §Abstract p01-b001]: "improving over the existing best results, including ensembles, by over 2 BLEU" (direct)
- **置信度**: high — 数值 2 与比较方向逐字匹配

### 5. np-9c48c910de31
- **断言**: 在 WMT 2014 English-to-French 任务上,Transformer 建立新的单模型最优 BLEU 41.8。
- **结构**: (the Transformer) --[achieves]--> (41.8 BLEU (new single-model state-of-the-art) on WMT 2014 English-to-French)
- **条件/限定**: ['after training for 3.5 days on eight GPUs', 'WMT 2014 English-to-French translation task']
- **证据**[p1 §Abstract p01-b001]: "establishes a new single-model state-of-the-art BLEU score of 41.8 after training for 3.5 days on eight GPUs" (direct)
- **置信度**: high — 数值 41.8/3.5/8 精确匹配;注意与 6.1 节正文 41.0 存在文内冲突(见 contradicts 卡)

### 6. np-f38f4b9b315d
- **断言**: 摘要声称:该类模型在两个机器翻译任务上质量更优。
- **结构**: (the Transformer 类模型) --[reports]--> (superior in quality)
- **条件/限定**: ['two machine translation tasks']
- **证据**[p1 §Abstract p01-b001]: "Experiments on two machine translation tasks show these models to be superior in quality" (direct)
- **置信度**: medium — quote 直接陈述,但 superlative 无具体数值支撑

### 7. np-2ffc8ffaab7b
- **断言**: 摘要声称:该类模型更可并行。
- **结构**: (the Transformer 类模型) --[reports]--> (more parallelizable)
- **条件/限定**: ['对比对象为 dominant sequence transduction models']
- **证据**[p1 §Abstract p01-b001]: "while being more parallelizable" (direct)
- **置信度**: medium — 逐字摘录;比较基准在同句前半

### 8. np-0a6326f35b47
- **断言**: 摘要声称:该类模型训练时间显著更短。
- **结构**: (the Transformer 类模型) --[reports]--> (requiring significantly less time to train)
- **证据**[p1 §Abstract p01-b001]: "requiring significantly less time to train" (direct)
- **置信度**: medium — 逐字摘录;定性陈述无数值

### 9. np-1bb8c9d6cf26
- **断言**: Transformer 成功应用于 English constituency parsing,泛化到翻译之外的任务。
- **结构**: (the Transformer) --[generalizes_to]--> (English constituency parsing (other tasks))
- **条件/限定**: ['both with large and limited training data']
- **证据**[p1 §Abstract p01-b001]: "The Transformer generalizes well to other tasks by applying it successfully to English constituency parsing" (direct)
- **置信度**: high — quote 直接陈述泛化主张

### 10. np-83d83f83131a
- **断言**: 在作者所知范围内,Transformer 是首个完全依赖自注意力计算输入输出表示、不使用序列对齐 RNN 或卷积的转导模型。
- **结构**: (the Transformer) --[reports]--> (the first transduction model relying entirely on self-attention)
- **条件/限定**: ['to the best of our knowledge', 'without sequence-aligned RNNs or convolution']
- **证据**[p2 §1 p02-b009]: "the Transformer is the first transduction model relying entirely on self-attention to compute representations of its input and output without using sequencealigned RNNs or convolution" (direct)
- **置信度**: high — quote 直接陈述;first 声明带 to the best of our knowledge 限定

### 11. np-096f0bf3ba24
- **断言**: Transformer 编码器由 N=6 个相同层堆叠而成。
- **结构**: (the Transformer encoder) --[uses]--> (a stack of N = 6 identical layers)
- **证据**[p3 §3.1 p03-b002]: "The encoder is composed of a stack of N = 6 identical layers" (direct)
- **置信度**: high — 数值 6 精确匹配

### 12. np-088fd5d6b0e3
- **断言**: 每个编码器层的第一个子层是多头自注意力机制。
- **结构**: (每个编码器层 (each encoder layer)) --[uses]--> (multi-head self-attention mechanism (第一子层))
- **条件/限定**: ['每个层有两个子层']
- **证据**[p3 §3.1 p03-b002]: "The first is a multi-head self-attention mechanism" (direct)
- **置信度**: high — 逐字摘录;与 FFN 子层拆为两条

### 13. np-1334674b35c4
- **断言**: 每个编码器层的第二个子层是逐位置全连接前馈网络。
- **结构**: (每个编码器层 (each encoder layer)) --[uses]--> (position-wise fully connected feed-forward network (第二子层))
- **证据**[p3 §3.1 p03-b002]: "the second is a simple, positionwise fully connected feed-forward network" (direct)
- **置信度**: high — 逐字摘录;positionwise 连写为抽取伪影

### 14. np-b7036e937e55
- **断言**: 每个编码器层的两个子层周围都采用残差连接。
- **结构**: (每个编码器子层) --[uses]--> (a residual connection around each sub-layer)
- **条件/限定**: ['引用 [11]']
- **证据**[p3 §3.1 p03-b002]: "We employ a residual connection [11] around each of the two sub-layers" (direct)
- **置信度**: high — 逐字摘录;layer normalization 拆为下一条

### 15. np-ba7addd37ded
- **断言**: 编码器子层的残差连接之后接层归一化。
- **结构**: (每个编码器子层) --[uses]--> (layer normalization (after residual connection))
- **条件/限定**: ['引用 [1]']
- **证据**[p3 §3.1 p03-b002]: "followed by layer normalization [1]" (direct)
- **置信度**: high — 逐字摘录

### 16. np-ae43df95cbcb
- **断言**: 在较大的 dk 下,加性注意力优于未缩放的点积注意力。
- **结构**: (additive attention) --[outperforms]--> (dot product attention without scaling)
- **条件/限定**: ['for larger values of dk', '小 dk 下两者表现相近']
- **证据**[p4 §3.2.1 p04-b004]: "additive attention outperforms dot product attention without scaling for larger values of dk" (direct)
- **置信度**: high — 比较方向与限定逐字匹配;此处为论文转述他人结论 [3]

### 17. np-667ba9846812
- **断言**: 作者推测:大 dk 下点积幅值过大,把 softmax 推入梯度极小的区域。
- **结构**: (作者 (We suspect)) --[reports]--> (for large dk, dot products grow large in magnitude, pushing softmax into extremely-small-gradient regions)
- **条件/限定**: ['作者标注为推测 (suspect)']
- **证据**[p4 §3.2.1 p04-b004]: "We suspect that for large values of dk , the dot products grow large in magnitude, pushing the softmax function into regions where it has extremely small gradients" (direct)
- **置信度**: medium — 原文为推测(suspect),置信度按原文限定降级

### 18. np-88e837ad2ba5
- **断言**: 为抵消点积过大的效应,作者对点积进行缩放。
- **结构**: (作者 (scaled dot-product attention)) --[uses]--> (scaling the dot products)
- **条件/限定**: ["缩放系数 1/√dk;抽取文本中公式形如 '√1d . k',公式语义不臆测"]
- **证据**[p4 §3.2.1 p04-b004]: "To counteract this effect, we scale the dot products" (direct)
- **置信度**: medium — quote 为逐字摘录;缩放系数的公式抽取存在伪影,记入 qualifiers 与 uncertainties

### 19. np-d99328bf9800
- **断言**: 多头注意力允许模型在不同位置上共同关注不同表示子空间的信息。
- **结构**: (multi-head attention) --[enables]--> (jointly attending to information from different representation subspaces at different positions)
- **证据**[p5 §3.2.2 p05-b002]: "Multi-head attention allows the model to jointly attend to information from different representation subspaces at different positions" (direct)
- **置信度**: high — quote 直接陈述 allow 关系

### 20. np-fa27dae55afa
- **断言**: 单注意力头下,平均化会抑制上述跨子空间关注能力。
- **结构**: (single attention head (averaging)) --[limits]--> (joint attention across different representation subspaces)
- **证据**[p5 §3.2.2 p05-b002]: "With a single attention head, averaging inhibits this." (inference)
- **置信度**: medium — this 指代前句的跨子空间关注能力,需跨句推理;两条 quote 支撑

### 21. np-d5e25c0385bb
- **断言**: 作者在标准 WMT 2014 English-German 数据集(约 4.5 million 句对)上训练。
- **结构**: (作者 (training data)) --[reports]--> (standard WMT 2014 English-German dataset, about 4.5 million sentence pairs)
- **证据**[p7 §5.1 p07-b004]: "We trained on the standard WMT 2014 English-German dataset consisting of about 4.5 million sentence pairs" (direct)
- **置信度**: high — 数值 4.5 精确匹配

### 22. np-e2b6fe0ca3f3
- **断言**: EN-DE 训练句子用 byte-pair encoding 编码,共享源-目标词表约 37000 token。
- **结构**: (EN-DE 训练句子) --[uses]--> (byte-pair encoding with a shared source-target vocabulary of about 37000 tokens)
- **条件/限定**: ['引用 [3]']
- **证据**[p7 §5.1 p07-b004]: "Sentences were encoded using byte-pair encoding [3], which has a shared sourcetarget vocabulary of about 37000 tokens" (direct)
- **置信度**: high — 数值 37000 精确匹配;sourcetarget 连写为抽取伪影

### 23. np-16a8cb54aa87
- **断言**: English-French 使用了显著更大的 WMT 2014 数据集(36M sentences)。
- **结构**: (English-French 训练数据) --[reports]--> (the significantly larger WMT 2014 English-French dataset, 36M sentences)
- **证据**[p7 §5.1 p07-b004]: "For English-French, we used the significantly larger WMT 2014 English-French dataset consisting of 36M sentences" (direct)
- **置信度**: high — 数值 36M 精确匹配;词表拆为下一条

### 24. np-5b85d10a2b36
- **断言**: English-French 的 token 切分为 32000 word-piece 词表。
- **结构**: (English-French tokenization) --[uses]--> (a 32000 word-piece vocabulary)
- **条件/限定**: ['引用 [38]']
- **证据**[p7 §5.1 p07-b004]: "split tokens into a 32000 word-piece vocabulary" (direct)
- **置信度**: high — 数值 32000 精确匹配

### 25. np-9ccb4cb16680
- **断言**: 每个训练批包含约 25000 源 token 与 25000 目标 token 的句对。
- **结构**: (training batch (每个训练批)) --[reports]--> (approximately 25000 source tokens and 25000 target tokens per batch)
- **条件/限定**: ['句对按近似序列长度组织']
- **证据**[p7 §5.1 p07-b004]: "Each training batch contained a set of sentence pairs containing approximately 25000 source tokens and 25000 target tokens" (direct)
- **置信度**: high — 数值 25000 精确匹配

### 26. np-7dec91bdf5d3
- **断言**: base 模型按论文超参数训练时,每个训练步约需 0.4 秒。
- **结构**: (Transformer (base) 每训练步) --[reports]--> (about 0.4 seconds per training step)
- **条件/限定**: ['using the hyperparameters described throughout the paper', '8 块 NVIDIA P100 GPU 单机']
- **证据**[p7 §5.2 p07-b004]: "each training step took about 0.4 seconds" (direct)
- **置信度**: high — 数值 0.4 精确匹配;硬件设定来自同块前句

### 27. np-5b1c1a0ca228
- **断言**: 在 WMT 2014 EN-DE 任务上,Transformer(big) 超过此前最佳已报告模型(含集成)2.0 BLEU 以上。
- **结构**: (Transformer (big)) --[outperforms]--> (the best previously reported models (including ensembles) by more than 2.0 BLEU)
- **条件/限定**: ['WMT 2014 English-to-German translation task']
- **证据**[p8 §6.1 p08-b004]: "outperforms the best previously reported models (including ensembles) by more than 2.0 BLEU" (direct)
- **置信度**: high — 数值 2.0 与比较方向逐字匹配

### 28. np-c3a464084991
- **断言**: Transformer(big) 在 WMT 2014 EN-DE 上建立新的 SOTA BLEU 28.4。
- **结构**: (Transformer (big)) --[achieves]--> (a new state-of-the-art BLEU score of 28.4 on WMT 2014 English-to-German)
- **条件/限定**: ['WMT 2014 English-to-German translation task']
- **证据**[p8 §6.1 p08-b004]: "establishing a new state-of-the-art BLEU score of 28.4" (direct)
- **置信度**: high — 数值 28.4 精确匹配;任务限定来自同句前半

### 29. np-dad60eaa54ce
- **断言**: Transformer(big) 的 EN-DE 训练耗时 3.5 天,使用 8 块 P100 GPU。
- **结构**: (Transformer (big) EN-DE 训练) --[reports]--> (3.5 days on 8 P100 GPUs)
- **条件/限定**: ['The configuration of this model is listed in the bottom line of Table 3']
- **证据**[p8 §6.1 p08-b004]: "Training took 3.5 days on 8 P100 GPUs" (direct)
- **置信度**: high — 数值 3.5/8/100 精确匹配

### 30. np-3f0d26d1746f
- **断言**: base 模型也超过所有此前已发表模型与集成,且训练成本仅为竞争模型的很小一部分。
- **结构**: (Transformer (base)) --[outperforms]--> (all previously published models and ensembles)
- **条件/限定**: ['at a fraction of the training cost of any of the competitive models']
- **证据**[p8 §6.1 p08-b004]: "Even our base model surpasses all previously published models and ensembles" (direct)
- **置信度**: high — 比较方向逐字匹配;成本限定来自同句后半

### 31. np-525b627682cc
- **断言**: 6.1 节正文报告:Transformer(big) 在 WMT 2014 EN-FR 上取得 BLEU 41.0。
- **结构**: (Transformer (big)) --[achieves]--> (a BLEU score of 41.0 on WMT 2014 English-to-French)
- **条件/限定**: ['6.1 节正文口径', 'WMT 2014 English-to-French translation task']
- **证据**[p8 §6.1 p08-b005]: "our big model achieves a BLEU score of 41.0" (direct)
- **置信度**: low — 正文数值 41.0 与摘要/Table 2 的 41.8 冲突,见 contradicts 卡

### 32. np-8a3d72cc4a0a
- **断言**: Transformer(big) 在 WMT 2014 EN-FR 上超过所有此前已发表单模型,训练成本不足先前 SOTA 模型的 1/4。
- **结构**: (Transformer (big)) --[outperforms]--> (all of the previously published single models)
- **条件/限定**: ['at less than 1/4 the training cost of the previous state-of-the-art model', 'WMT 2014 English-to-French translation task']
- **证据**[p8 §6.1 p08-b005]: "outperforming all of the previously published single models" (direct)
- **置信度**: high — 比较方向逐字匹配;成本限定来自同句

### 33. np-2ee99bd4a29a
- **断言**: Transformer(big) 的 EN-FR 模型使用 dropout 率 0.1(而非 0.3)。
- **结构**: (Transformer (big) EN-FR) --[uses]--> (dropout rate Pdrop = 0.1 (instead of 0.3))
- **证据**[p8 §6.1 p08-b005]: "The Transformer (big) model trained for English-to-French used dropout rate Pdrop = 0.1, instead of 0.3" (direct)
- **置信度**: high — 数值 0.1/0.3 精确匹配

### 34. np-27202baf97d0
- **断言**: 论文内部数值冲突:摘要与 Table 2 报告 EN-FR 大模型 BLEU 为 41.8,而 6.1 节正文写 41.0。
- **结构**: (摘要与 Table 2 的 41.8) --[contradicts]--> (6.1 节正文的 41.0)
- **条件/限定**: ["摘要: 'establishes a new single-model state-of-the-art BLEU score of 41.8'", 'Table 2 文本层亦见 41.8(Transformer (big) 行)', '冲突位置: 摘要(p1)/Table 2(p8) vs 6.1 节正文(p8);以数据行为准的判断留给下游']
- **证据**[p8 §6.1 p08-b005]: "our big model achieves a BLEU score of 41.0" (inference)
- **置信度**: low — 冲突判定需跨块比较;Table 2 文本层抽取有错位,数值归属按序列推断,已记 uncertainties

### 35. np-694089233cf6
- **断言**: 减小注意力 key 尺寸 dk 会损害模型质量。
- **结构**: (reducing the attention key size dk) --[causes]--> (hurts model quality)
- **条件/限定**: ['Table 3 rows (B)']
- **证据**[p9 §6.2 p09-b003]: "reducing the attention key size dk hurts model quality" (direct)
- **置信度**: high — 原文 uses hurts 因果语汇

### 36. np-7e7a1389549e
- **断言**: 更大模型质量更好。
- **结构**: (bigger models) --[causes]--> (better model quality)
- **条件/限定**: ['rows (C) and (D), as expected']
- **证据**[p9 §6.2 p09-b003]: "bigger models are better" (direct)
- **置信度**: medium — 原文 qualitative 陈述,as expected 限定保留

### 37. np-5886b761fd35
- **断言**: dropout 对避免过拟合非常有用。
- **结构**: (dropout) --[causes]--> (very helpful in avoiding over-fitting)
- **条件/限定**: ['rows (C) and (D)']
- **证据**[p9 §6.2 p09-b003]: "dropout is very helpful in avoiding over-fitting" (direct)
- **置信度**: medium — 原文 qualitative 陈述

### 38. np-d097c84c258b
- **断言**: 行 E 用学习式位置嵌入替换正弦位置编码后,结果与 base 模型几乎相同。
- **结构**: (learned positional embeddings (row E)) --[matches]--> (base model results (nearly identical))
- **条件/限定**: ['替换对象为 sinusoidal positional encoding']
- **证据**[p9 §6.2 p09-b003]: "we replace our sinusoidal positional encoding with learned positional embeddings [9], and observe nearly identical results to the base model" (direct)
- **置信度**: high — nearly identical 逐字匹配

### 39. np-865b54a1b2f9
- **断言**: Transformer(4 层) 在 WSJ Section 23 成分句法分析上取得 F1 91.3(仅 WSJ 判别式训练)。
- **结构**: (Transformer (4 layers)) --[achieves]--> (WSJ 23 F1 91.3 (WSJ only, discriminative))
- **条件/限定**: ['Results are on Section 23 of WSJ']
- **证据**[p10 §6.3 p10-b001]: "Transformer (4 layers) WSJ only, discriminative 91.3" (direct)
- **涉及图表**: Table 4
- **置信度**: medium — 数值 91.3 精确匹配;表格行抽取存在错位风险,行归属按文本序列推断

### 40. np-2c6cebb9ddce
- **断言**: Transformer(4 层) 半监督设置下在 WSJ Section 23 取得 F1 92.7。
- **结构**: (Transformer (4 layers)) --[achieves]--> (WSJ 23 F1 92.7 (semi-supervised))
- **条件/限定**: ['Results are on Section 23 of WSJ']
- **证据**[p10 §6.3 p10-b001]: "Transformer (4 layers) semi-supervised 92.7" (direct)
- **涉及图表**: Table 4
- **置信度**: medium — 数值 92.7 精确匹配;表格行抽取存在错位风险

### 41. np-d9e1d07bca35
- **断言**: 仅用 40K 句的 WSJ 训练集训练时,Transformer 仍超过 BerkeleyParser。
- **结构**: (the Transformer) --[outperforms]--> (the BerkeleyParser [29])
- **条件/限定**: ['training only on the WSJ training set of 40K sentences', '对比 RNN sequence-to-sequence 模型 [37]']
- **证据**[p10 §6.3 p10-b003]: "the Transformer outperforms the BerkeleyParser [29] even when training only on the WSJ training set of 40K sentences" (direct)
- **置信度**: high — 比较方向与数据量限定逐字匹配

### 42. np-e8d0c59f4893
- **断言**: 翻译任务上,Transformer 的训练速度显著快于基于 RNN 或卷积层的架构。
- **结构**: (the Transformer) --[outperforms]--> (architectures based on recurrent or convolutional layers (on training speed))
- **条件/限定**: ['significantly faster', 'for translation tasks']
- **证据**[p10 §Conclusion p10-b005]: "the Transformer can be trained significantly faster than architectures based on recurrent or convolutional layers" (direct)
- **置信度**: high — 比较方向逐字匹配;比较维度(训练速度)写入限定

### 43. np-fba439bdff95
- **断言**: 在 WMT 2014 EN-DE 与 EN-FR 两个翻译任务上,作者都取得了新的 SOTA。
- **结构**: (作者 (we)) --[achieves]--> (a new state of the art on both tasks)
- **条件/限定**: ['WMT 2014 English-to-German', 'WMT 2014 English-to-French']
- **证据**[p10 §Conclusion p10-b005]: "On both WMT 2014 English-to-German and WMT 2014 English-to-French translation tasks, we achieve a new state of the art" (direct)
- **置信度**: high — quote 直接陈述;与摘要/6.1 的 SOTA 声明一致

### 44. np-3747f24daaca
- **断言**: 在前一任务(EN-DE)上,作者的最佳模型超过所有此前已报告的集成。
- **结构**: (our best model (EN-DE)) --[outperforms]--> (all previously reported ensembles)
- **条件/限定**: ['former task = WMT 2014 English-to-German']
- **证据**[p10 §Conclusion p10-b005]: "In the former task our best model outperforms even all previously reported ensembles" (inference)
- **置信度**: medium — former task 指代需跨句消解(指 EN-DE),两条 quote 支撑

## 不确定与边界
- 抽取文本存在连字换行合并伪影:摘要 'Englishto-German'(原文 English-to-German)、'sequencealigned'(sequence-aligned)、'positionwise'(position-wise)、'sourcetarget'(source-target);quote 以抽取文本层为准逐字校验,语义不受影响
- 公式抽取伪影:3.2.1 节缩放公式在文本层形如 '√1d . k'(应为 1/√dk),公式语义不臆测,相应断言只用文字陈述
- Table 2/Table 4 的表格文本层存在列错位,单元格-行名归属按文本序列推断;涉及表格数值的断言 confidence=medium
- 论文内部数值冲突:摘要与 Table 2 的 EN-FR 大模型 BLEU 为 41.8,6.1 节正文为 41.0;已产出 contradicts 卡
- base 模型 EN-DE BLEU 27.3 在 Table 2 文本层无法可靠归属到 base 行,按最小充分证据规则不产出该断言(extraction_limit)
- 章节归属为页级映射(部分块标注的 section 是同页上一节编号),断言卡的 section 字段已按论文自身标题结构校正

## 使用边界
- quote 为逐字摘录并经脚本校验;断言语义正确性由置信度依据披露,
  机器校验不保证语义解释正确。图内数值、公式语义不臆测。