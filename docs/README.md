---
pageLayout: home
title: 搜广推算法教程 - 搜索推荐广告算法学习指南 | LLM时代搜广推宇宙漫游指南
head:
  - - meta
    - name: "google-site-verification"
      content: "431dPlmPLI_tMk0x689xN33EgmntaQ94j76LmuoVdyU"
  - - meta
    - name: "description"
      content: "体系化的开源搜广推算法教程，涵盖搜索引擎、推荐系统、计算广告核心技术。从基础指标到深度学习、竞价博弈、工程 Tricks 与 LLM 生成式新范式，适合算法工程师与数据科学家进阶学习。"
  - - meta
    - name: "keywords"
      content: "搜广推,搜索算法,推荐系统,计算广告,机器学习,深度学习,协同过滤,CTR预估,LLM,大语言模型,生成式推荐,RAG,算法工程师"
  - - meta
    - property: "og:title"
      content: "搜广推宇宙漫游指南 - 搜索、推荐与计算广告开源技术教程"
  - - meta
    - property: "og:description"
      content: "探索搜索、推荐、广告算法的迷人宇宙，从基础理论到工业实践，LLM 时代的技术成长指南"
  - - meta
    - property: "og:type"
      content: "website"
  - - meta
    - name: "author"
      content: "柯慕灵"

config:
  - type: hero
    full: true
    forceDark: true
    signDown: true
    effect: dark-veil
    hero:
      name: 搜广推宇宙漫游指南
      text: LLM 领航版 · v0.4
      tagline: 致敬《银河系漫游指南》｜系统串联搜索引擎、推荐系统与计算广告核心算法、工业级 Tricks 与大模型新范式（70+ 篇深度长文）
      actions:
        - theme: brand
          text: 踏上漫游之旅
          link: /zh/
          icon: ph:rocket-launch-duotone
        - theme: alt
          text: 术语黑话表
          link: /zh/8.附录与资源/1.glossary.md
          icon: ph:translate-duotone
        - theme: alt
          text: GitHub Star
          link: https://github.com/1985312383/search-rec-ads-cosmos-explorer
          icon: mdi:github
          target: _blank

  - type: features
    title: 🌌 六大核心星区，构建完整技术版图
    description: 拒绝碎片化拼凑，打通从经典数学模型到工业界大规模落地的认知闭环
    features:
      - title: 🔍 搜索引擎算法
        details: 从布尔检索、TF-IDF、BM25 到 Learning to Rank、查询意图理解、稠密向量检索与 Agentic Search
        link: /zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/1.boolean_model.md
        linkText: 探索搜索星系
      - title: 🎯 推荐系统算法
        details: 完整覆盖协同过滤、矩阵分解、双塔召回、Wide&Deep/DeepFM/DCN V2、DIN/DIEN/BST、LightGCN 与多目标 MMoE
        link: /zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/1.推荐算法的门派/1.intro.md
        linkText: 探索推荐星系
      - title: 💰 计算广告算法
        details: 深入拆解 CPM/CPC/oCPC 计费公式、DSP/SSP/ADX 实时竞价生态、GSP/VCG 机制设计与 ROI 约束智能出价
        link: /zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md
        linkText: 探索广告星系
      - title: ⚡ 工业级 Tricks & 选型心法
        details: 聚焦特征工程分桶交叉、负采样偏差修正、在线流式学习、Platt/Isotonic 概率校准与跨业务阶段模型选型哲学
        link: /zh/5.第五章：高阶心法与业界黑科技--Tricks & SOTA/1.实用Tricks经验宝库/1.feature_engineering.md
        linkText: 解锁实战黑科技
      - title: 🤖 LLM 时代搜广推新范式
        details: 系统剖析 LLM Embeddings+RS、LLM Tokens+RS 与端到端生成式/对话式推荐三大演进路线及工业落地挑战
        link: /zh/6.第六章：LLM时代下的搜广推新范式/3.LLM迈向更懂你的个性化/readme.md
        linkText: 驶向前沿哨站
      - title: 📊 评价驱动与实验科学
        details: 吃透 NDCG、MAP、AUC/GAUC、PCOC、ROAS 等核心指标与线上 A/B Testing 分流检验方法论
        link: /zh/1.第一章：万丈高楼平地起--基础知识夯实篇/2.评价驱动开发/1.search_metrics.md
        linkText: 夯实评价体系

  - type: text-image
    title: 📚 四阶递进式学习路线
    description: 循序渐进的章节编排，兼顾直觉比喻、严谨数学推导与可运行代码实现
    image: /img/learning-path.jpeg
    list:
      - title: 第一站 · 基础夯实（序章 - 第 1 章）
        description: 建立信息检索、用户画像、漏斗排序、探索与利用（E&E）及全链路评价指标直觉
      - title: 第二站 · 核心算法（第 2 - 4 章）
        description: 深入搜索、推荐、广告三大支柱领域的经典模型与深度学习架构演进脉络
      - title: 第三站 · 高阶心法与新范式（第 5 - 6 章）
        description: 掌握决定线上效果上限的特征/采样/校准 Tricks，拥抱大模型时代的个性化新范式
      - title: 第四站 · 动手实战与知识宝库（第 7 - 8 章）
        description: 结合 Torch-RecHub、RecBole 与公开工业数据集动手复现，完成从理论到工程的跃迁

  - type: image-text
    title: 🚀 大模型时代的搜广推进化加上全新伴读体验
    description: 不仅探讨 AI 如何重塑搜广推，文档站本身也升级了现代化的沉浸式 AI 伴读工具链
    image: /img/llm-revolution.jpeg
    list:
      - title: 🤖 一键 AI 伴读与 llms.txt 支持
        description: 每篇文档标题旁内置「复制 Markdown」及一键跳转 ChatGPT / Claude / Perplexity 追问公式与代码
      - title: 📖 个性化阅读偏好面板
        description: 支持标准/宽屏/全屏布局、暖色与羊皮纸护眼背景、四套宇宙主题配色、段落辅助线、专注模式与断点续读
      - title: 🔎 智能分词全文检索与悬浮内链预览
        description: 内置中英文智能分词极速搜索（Ctrl + K）与站内链接悬浮摘要卡片，跨章节查阅概念无需频繁跳转
      - title: 📡 RSS / Atom / JSON 全格式订阅
        description: 原生支持多格式订阅源与每页 Git 修订历史追踪，随时掌握最新章节校正动态

  - type: profile
    name: 柯慕灵
    description: 致力于用有温度的语言拆解复杂的搜广推算法与工程实践，与社区伙伴一起绘制 AI 时代的漫游地图
    avatar: /img/logo.jpg
    circle: true

  - type: custom
---

## 🗺️ 快速选定你的专属漫游航线

无论你是初入算法领域的在校生，还是希望横向打通「搜、广、推 + LLM」全栈视野的工程师，都可以从下方直接进入对应星区：

<CardGrid :cols="{ sm: 1, md: 2, lg: 3 }">
  <LinkCard
    title="🔰 新手启航：序章与基础夯实"
    icon="ph:compass-duotone"
    href="/zh/0.序章：搜广推的世界，你好！/1.欢迎来到搜广推宇宙/1.intro.md"
    description="从生活场景理解搜广推三兄弟的协同关系，掌握 IR 核心概念、评价指标与数学数据结构内功。"
  />
  <LinkCard
    title="🔍 搜索纵深：从倒排索引到神经检索"
    icon="ph:magnifying-glass-duotone"
    href="/zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/3.bm25.md"
    description="吃透 BM25 饱和度与长度归一化、Pointwise/Pairwise/Listwise LTR、Query 改写与稠密语义检索。"
  />
  <LinkCard
    title="🎯 推荐全景：从协同过滤到深度模型"
    icon="ph:heart-duotone"
    href="/zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/2.深度学习文艺复兴/5.ranking_models.md"
    description="20 篇系统长文详尽拆解 CF、MF、双塔召回、DeepFM、DCN V2、DIN/DIEN/BST、GNN 与多目标优化。"
  />
  <LinkCard
    title="💰 商业引擎：计算广告与竞价博弈"
    icon="ph:megaphone-duotone"
    href="/zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md"
    description="用严谨公式串联 eCPM、DSP/SSP/ADX 实时竞价链路、GSP/VCG 拍卖定价与 ROI 约束智能出价。"
  />
  <LinkCard
    title="⚡ 实战进阶：高阶 Tricks & LLM 范式"
    icon="ph:lightning-duotone"
    href="/zh/5.第五章：高阶心法与业界黑科技--Tricks & SOTA/1.实用Tricks经验宝库/1.feature_engineering.md"
    description="深入特征工程、负采样修正、在线学习、概率校准与大模型赋能个性化的三大主流技术范式。"
  />
  <LinkCard
    title="🧰 动手实战与宝藏资源库"
    icon="ph:code-duotone"
    href="/zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md"
    description="端到端迷你搜广推实战蓝图、术语黑话词典、顶会经典论文清单与公开基准数据集一站配齐。"
  />
</CardGrid>
