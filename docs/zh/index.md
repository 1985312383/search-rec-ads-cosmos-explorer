---
title: 搜广推宇宙漫游指南
createTime: 2025/06/06 17:40:45
tags:
  - 漫游指南
  - 学习路线
  - 搜广推全景
---

> 💫 **“Don't Panic! 在搜广推的浩瀚宇宙中，算法是星辰，数据是引力，而用户体验与商业效率的平衡是我们要抵达的彼岸。”**

欢迎登上 **《搜广推宇宙漫游指南（LLM 领航版）》**！这是一份面向 **搜索（Search）、推荐（Recommendation）、计算广告（Advertising）** 三大互联网核心引擎的开源体系化教程。无论你是刚踏入算法领域的探索者，还是希望在 LLM 时代横向拓展技术视野的工程师，这里都为你准备好了清晰的星际坐标。

::: tip 💡 全新升级的沉浸式阅读体验
本站已全面升级至新一代 **Plume** 文档引擎，为你开启多项实用伴读能力：
- **📖 阅读偏好定制**：点击顶部导航栏右侧的「阅读偏好」图标，可自由切换 **窄屏 / 宽屏 / 全屏布局**、**暖色 / 羊皮纸护眼模式**、**四套主题配色**、**段落阅读辅助线**、**专注模式**，并支持 **自动记录阅读进度（断点续读）**。
- **🤖 AI 一键伴读**：每篇章节标题右侧均提供 **「复制页面（Markdown）」** 按钮与下拉菜单，支持直接携带当前章节上下文打开 **ChatGPT / Claude / Perplexity** 进行公式推导答疑（全站亦已生成 `/llms.txt` 与 `/llms-full.txt`）。
- **🔎 智能检索与悬浮预览**：顶部搜索框（`Ctrl + K`）支持 **中英文智能分词全文检索**；将鼠标悬停在正文的站内链接上，即可预览目标章节摘要与大纲。
:::

---

## 📊 内容建设现状与版本里程碑

本指南秉持 **「场景直觉引入 → 统一数学视角与极简例子 → 模型演进之路（折叠实现代码） → 调参心法与思考题」** 的写作原则持续打磨，目前已建成 **96 篇** 风格高度统一的结构化技术长文：

| 星区章节 | 当前状态 | 篇幅规模 | 核心覆盖内容 |
| :--- | :---: | :---: | :--- |
| **序章 · 欢迎来到搜广推宇宙** | <Badge type="tip" text="已完成" /> | 4 篇 | 搜广推三兄弟协同关系、行业商业价值、五大星系全景与高效学习心法 |
| **第一章 · 基础知识夯实篇** | <Badge type="tip" text="已完成" /> | 13 篇 | IR/画像/排序/召回率与精确率/E&E 概念、搜广推评价指标与 A/B 测试、概率/线代/优化/索引数据结构 |
| **第二章 · 搜索算法篇** | <Badge type="tip" text="完整版" /> | 15 篇 | 布尔/VSM/TF-IDF/BM25(& BM25+)、LTR 三大流派、Query 理解扩展、DPR/ColBERT/SPLADE 神经检索、混合检索分片尾延迟治理与流式 RAG 架构 |
| **第三章 · 推荐算法篇** | <Badge type="tip" text="完整版" /> | 22 篇 | 协同过滤/矩阵分解/混合推荐、双塔与多兴趣召回、**COLD 粗排蒸馏**、DeepFM/DCN V2 精排、DIN/DIEN/BST 到 **SIM/TWIN/LONGER 万级终身序列**、GNN、**PRM/DPP 重排** 及冷启动/多样性/公平性/多目标 |
| **第四章 · 计算广告篇** | <Badge type="tip" text="完整版" /> | 10 篇 | 计费术语与 RTB 生态、GSP/VCG 与 ROI 出价、**DNF 布尔定向与 Filtered ANN**、**自然与广告动态混排**、**延迟转化反馈 DFM**、**Shapley 归因与 Ghost Ads**、**PID/对偶预算平滑**、**DCO 动态创意** 与 **三级反作弊风控** |
| **第五章 · 高阶心法与业界黑科技** | <Badge type="tip" text="完整版" /> | 10 篇 | 特征工程/负采样/在线学习/模型校准/选型哲学、**PAL 位置去偏与 IPS/DR**、**Uplift 因果增益建模**、**Offline RL 与 ZILN LTV 预估**、**STAR/PEPNet 多场景推荐**、**百亿动态 Embedding 与低延迟 GPU 推理底座** |
| **第六章 · 生成式新纪元（曲率引擎）** | <Badge type="tip" text="2026 前沿" /> | 11 篇 | **生成式文艺复兴总纲**、**QARM 与 RQ-VAE Semantic ID**、**字节 HLLM 双层大模型**、**Google TIGER 生成式检索**、**Meta HSTU & Scaling Law**、**快手 OneRec 召排一体 & GRPO**、**混合 RAG / Agentic Search / GEO**、**AIGB 扩散出价** 与 **搜广推大一统底座** |
| **第七章 · 动手实战篇（CosmosArena）** | <Badge type="tip" text="Torch-RecHub + gRPC" /> | 6 篇 | 以 **Torch-RecHub** 为算法内核构建 **5 路独立 gRPC 微服务沙盒《星海引擎 CosmosArena》**：涵盖 **Protobuf 实时特征库**、**DSSM+HSTU+RQVAE 多路召回**、**DIN 注意力白盒透视与 GSP/PID 广告拍卖**、**60 秒增量学习零停机热切** 与 **分屏角色扮演观测驾驶舱** |
| **附录 & 结语 · 百宝箱与星辰大海** | <Badge type="tip" text="持续更新" /> | 5 篇 | 100+ 行业黑话术语表、经典书籍与顶会论文精选、搜广推公开基准数据集、开源贡献指南与结语 |

---

## 🗺️ 四阶学习路线图

::: steps
1. **第一阶段：基础夯实（序章 ～ 第一章）· 预计 2 周**

   **适合人群**：初学者、跨方向转行工程师、技术型产品经理  
   **核心收获**：建立「流量漏斗（召回 → 粗排 → 精排 → 重排）」全局观，吃透 `Precision@K`、`NDCG`、`AUC/GAUC`、`eCPM`、`ROAS` 等指标及线上 A/B 实验统计检验准则，避免后续陷入“只调模型不看业务指标”的误区。

2. **第二阶段：核心算法（第二章 ～ 第四章）· 预计 4–6 周**

   **适合人群**：算法工程师、后端/数据工程师、高校研究生  
   **核心收获**：贯通搜、广、推三大领域的底层共通点与差异点——理解搜索如何平衡**词法精确匹配（BM25）与语义泛化（双塔/Cross-Encoder）**，推荐如何从**协同矩阵演进到序列注意力与多任务学习**，广告如何通过**拍卖机制（GSP/VCG）与智能出价将预测概率转化为商业收益**。

3. **第三阶段：高阶进阶与大模型范式（第五章 ～ 第六章）· 预计 3 周**

   **适合人群**：进阶算法工程师、资深开发者  
   **核心收获**：掌握教科书很少展开但工业界决定成败的实战细节（特征分桶哈希、In-batch 负采样纠偏、Streaming 更新、PCOC 校准），并厘清大模型在低延迟工业约束下与传统搜广推结合的三条落地路径。

4. **第四阶段：动手复现与持续深耕（第七章 ～ 附录）· 长期实践**

   **适合人群**：所有学习者与开源共建者  
   **核心收获**：借助公开数据集（MovieLens、Amazon、Criteo、MS MARCO、KuaiRec）与开源框架（`Torch-RecHub`、`RecBole`、`Faiss`）亲手跑通完整 Pipeline，把公式真正变成工程直觉。
:::

---

## 📋 全章节快速传送门

将鼠标悬停在下方卡片或链接上即可预览内容概览，点击直达对应章节：

### 🌅 第一站：认知启蒙与基础内功

<CardGrid>
  <LinkCard
    title="序章：搜广推的世界，你好！"
    icon="ph:hand-waving-duotone"
    href="/zh/0.序章：搜广推的世界，你好！/1.欢迎来到搜广推宇宙/1.intro.md"
    description="认识搜索、推荐、计算广告三兄弟的场景价值、五大知识星系全景与费曼式学习方法。"
  />
  <LinkCard
    title="第一章：万丈高楼平地起 —— 基础知识夯实篇"
    icon="ph:stack-duotone"
    href="/zh/1.第一章：万丈高楼平地起--基础知识夯实篇/1.核心概念连连看/1.information_retrieval.md"
    description="核心概念连连看（IR/画像/排序/E&E）、评价驱动开发（搜广推指标与 A/B 测试）、数学与索引数据结构内功。"
  />
</CardGrid>

### 🚀 第二站：搜、推、广三大核心引擎

<CardGrid>
  <LinkCard
    title="第二章：搜索算法 —— 信息海洋的智能导航员"
    icon="ph:magnifying-glass-duotone"
    href="/zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/1.boolean_model.md"
    description="布尔与向量空间模型、BM25 精讲、Learning to Rank 三大流派、查询理解扩展、稠密语义检索与 LLM 原生搜索。"
  />
  <LinkCard
    title="第三章：推荐算法 —— 比你更懂你的贴心小棉袄"
    icon="ph:heart-duotone"
    href="/zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/1.推荐算法的门派/1.intro.md"
    description="协同过滤与矩阵分解、深度学习召回与精排（Wide&Deep/DeepFM/DCN V2）、序列注意力（DIN/DIEN/BST）、图神经网络及冷启动/多样性/多目标进阶。"
  />
  <LinkCard
    title="第四章：计算广告 —— 流量变现的魔法引擎"
    icon="ph:megaphone-duotone"
    href="/zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md"
    description="广告计费术语与数学闭环、DSP/SSP/ADX/DMP 交易市场博弈、RTB 毫秒级竞价机制、GSP/VCG 与 ROI/oCPC 智能出价策略。"
  />
</CardGrid>

### ⚡ 第三站：工业黑科技、生成式新纪元与实战

<CardGrid>
  <LinkCard
    title="第五章：高阶心法与业界黑科技 —— Tricks & SOTA"
    icon="ph:lightning-duotone"
    href="/zh/5.第五章：高阶心法与业界黑科技--Tricks & SOTA/1.实用Tricks经验宝库/1.feature_engineering.md"
    description="特征工程/负采样/在线学习/校准、PAL 与 IPS/DR 去偏、Uplift 建模、长效 LTV、STAR/PEPNet 多场景及百亿动态 Embedding 底座。"
  />
  <LinkCard
    title="第六章：生成式新纪元 —— 搜广推宇宙的曲率引擎"
    icon="ph:robot-duotone"
    href="/zh/6.第六章：生成式新纪元--搜广推宇宙的曲率引擎/1.生成式推荐演进之路/1.intro.md"
    description="沿着 Semantic ID (RQ-VAE) → 字节 HLLM → Google TIGER → Meta HSTU → 快手 OneRec 完整拆解生成式浪潮，并涵盖 Agentic Search、GEO 与 AIGB。"
  />
  <LinkCard
    title="第七章：动手实战 —— Talk is cheap, show me the code!"
    icon="ph:code-duotone"
    href="/zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md"
    description="以 Torch-RecHub 为内核从零打造 5 路独立 gRPC 微服务动态沙盒《星海引擎 CosmosArena》：分屏扮演多画像用户交互，实时观测 RQVAE 新品破冰、DIN 注意力、GSP 拍卖与 60 秒增量学习零停机热切。"
  />
</CardGrid>

### 📚 第四站：知识宝库与开源共建

<CardGrid>
  <LinkCard
    title="附录与资源：漫游者的随身百宝箱"
    icon="ph:books-duotone"
    href="/zh/8.附录与资源/1.glossary.md"
    description="搜广推术语黑话速查表、经典书籍推荐、顶会必读论文清单、工业级公开数据集与开源贡献指南。"
  />
  <LinkCard
    title="结语：学无止境，探索不止，一起卷向未来！"
    icon="ph:rocket-launch-duotone"
    href="/zh/9.结语：学无止境，探索不止，一起卷向未来！/1.epilogue.md"
    description="回望搜广推技术演进脉络，建立持续追踪前沿的技术雷达，加入开源社区一起点亮更多星图。"
  />
</CardGrid>

---

## 🤝 关于作者与共建邀约

这份指南最初源于作者在搜广推算法学习与实践过程中的体系化笔记，旨在消除「散落论文博客的知识壁垒」「理论与工业约束的认知鸿沟」以及「传统教程在 LLM 时代的滞后感」。

搜广推的知识宇宙无比辽阔，个人的视野终有边界。如果你在阅读过程中发现任何公式疏漏、表述不清，或愿意分享你的实战案例与代码实现，诚挚欢迎：
- 在 GitHub 提交 [Issue](https://github.com/1985312383/search-rec-ads-cosmos-explorer/issues) 或 Pull Request（点击每页左下角 **「编辑此页」** 即可快速跳转对应源文件）；
- 阅读 [贡献指南](./8.附录与资源/4.contributing.md) 了解内容规范与本地预览流程。

准备好了吗？系好安全带，点击下方「下一页」或任意章节卡片，正式开启你的搜广推宇宙漫游之旅吧！
