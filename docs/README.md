---
pageLayout: home
title: 搜广推宇宙漫游指南 - 搜索、推荐与计算广告开源算法教程 | 生成式领航版
head:
  - - meta
    - name: "google-site-verification"
      content: "431dPlmPLI_tMk0x689xN33EgmntaQ94j76LmuoVdyU"
  - - meta
    - name: "description"
      content: "体系化的开源搜广推算法教程，涵盖搜索引擎、推荐系统、计算广告核心技术。从基础指标到深度学习、竞价博弈、工程 Tricks、LLM 生成式新范式与 Torch-RecHub 全链路实战。"
  - - meta
    - name: "keywords"
      content: "搜广推,搜索算法,推荐系统,计算广告,Torch-RecHub,深度学习,协同过滤,CTR预估,LLM,生成式推荐,TIGER,HSTU,HLLM,RAG"
  - - meta
    - property: "og:title"
      content: "搜广推宇宙漫游指南 - 搜索、推荐与计算广告开源技术教程"
  - - meta
    - property: "og:description"
      content: "探索搜索、推荐、广告算法的迷人宇宙，从基础理论到生成式前沿与 Torch-RecHub 工业实战"
  - - meta
    - property: "og:type"
      content: "website"
  - - meta
    - name: "author"
      content: "柯慕灵"

config:
  - type: CosmosHero
    full: true
    forceDark: true
    signDown: true
    backgroundImage: /img/cosmos-hero-bg.jpg
    hero:
      name: 搜广推宇宙漫游指南
      tagline: 生成式时代的算法星际航图
      text: 致敬《银河系漫游指南》 · 96 篇体系化长文贯通搜索、推荐与计算广告核心算法、工业级因果与工程底座，深度联动 Torch-RecHub 复现 TIGER / HSTU / HLLM 生成式新范式
      actions:
        - theme: brand
          text: 踏上漫游之旅
          link: /zh/
          icon: ph:rocket-launch-duotone
        - theme: alt
          text: Torch-RecHub 实战
          link: /zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md
          icon: simple-icons:pytorch
        - theme: alt
          text: GitHub Star
          link: https://github.com/1985312383/search-rec-ads-cosmos-explorer
          icon: mdi:github
          target: _blank

  - type: features
    title: 六大核心星区，构建完整技术版图
    description: 拒绝碎片化拼凑，打通从经典数学推导、顶会架构演进到大规模工业落地的认知闭环
    features:
      - title: 搜索引擎算法
        icon: ph:magnifying-glass-duotone
        details: 从布尔检索、BM25、Learning to Rank 到 DPR/ColBERT/SPLADE 神经检索、十亿级分片尾延迟治理与流式 RAG 搜索架构
        link: /zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/1.boolean_model.md
        linkText: 探索搜索星系
      - title: 推荐系统算法
        icon: ph:heart-duotone
        details: 完整覆盖协同过滤、双塔与多兴趣召回、COLD 粗排蒸馏、DeepFM/DCN V2、DIN 到 TWIN/LONGER 万级终身序列、GNN 与 PRM/DPP 重排
        link: /zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/1.推荐算法的门派/1.intro.md
        linkText: 探索推荐星系
      - title: 计算广告算法
        icon: ph:megaphone-duotone
        details: 深入拆解 DNF 布尔定向、自然与广告动态混排、延迟转化反馈 DFM、Shapley 归因与 Ghost Ads、PID 预算平滑、DCO 与反作弊风控
        link: /zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md
        linkText: 探索广告星系
      - title: 工业高阶心法与底座
        icon: ph:lightning-duotone
        details: 聚焦特征与负采样纠偏 Tricks、PAL/IPS/DR 因果去偏、Uplift 增益建模、长效 LTV 预估、STAR/PEPNet 多场景与百亿动态 Embedding 底座
        link: /zh/5.第五章：高阶心法与业界黑科技--Tricks & SOTA/1.实用Tricks经验宝库/1.feature_engineering.md
        linkText: 解锁工业黑科技
      - title: 生成式新纪元（曲率引擎）
        icon: ph:sparkle-duotone
        details: 循序渐进拆解 Semantic ID (RQ-VAE)、字节 HLLM 双层架构、Google TIGER 生成式检索、Meta HSTU、快手 OneRec 召排一体、Agentic Search & GEO 与 AIGB
        link: /zh/6.第六章：生成式新纪元--搜广推宇宙的曲率引擎/1.生成式推荐演进之路/1.intro.md
        linkText: 驶向 2026 前沿哨站
      - title: Torch-RecHub 全链路实战
        icon: ph:code-duotone
        details: 深度联动 Datawhale 开源推荐框架 Torch-RecHub，亲手跑通双塔召回、精排演武场、Ali-CCP 两率预估、生成式复现与 ONNX/向量检索部署
        link: /zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md
        linkText: 进入代码练兵场

  - type: text-image
    title: 四阶递进式学习路线
    description: 循序渐进的章节编排，兼顾场景直觉比喻、严谨公式手算与折叠式白盒代码实现
    image: /img/learning-path.jpeg
    width: 380
    list:
      - title: 第一站 · 基础夯实（序章 ～ 第 1 章）
        description: 建立信息检索、用户画像、多级漏斗、探索与利用（E&E）及离线/在线 A/B 实验评价直觉
      - title: 第二站 · 三大引擎（第 2 ～ 4 章）
        description: 贯通搜索、推荐、计算广告三大支柱领域从统计基线到深度学习SOTA的完整演进脉络
      - title: 第三站 · 高阶心法与生成式跃迁（第 5 ～ 6 章）
        description: 掌握决定线上成败的去偏校准与工程底座，拥抱从漏斗筛选迈向序列生成的范式革命
      - title: 第四站 · Torch-RecHub 实战与百宝箱（第 7 章 & 附录）
        description: 在 MovieLens、Criteo、Ali-CCP 等工业数据集上复现训练并导出 ONNX / Faiss 服务，真正学以致用

  - type: image-text
    title: 现代化的沉浸式 AI 伴读体验
    description: 不仅系统探讨 AI 如何重塑搜广推，文档站本身也全面配备了新一代伴读工具链
    image: /img/llm-revolution.jpeg
    width: 380
    list:
      - title: 一键 AI 伴读与 llms.txt 原生支持
        description: 每篇标题旁内置「复制 Markdown」及一键携带上下文打开 ChatGPT / Claude / Perplexity 答疑推导
      - title: 个性化阅读偏好定制面板
        description: 支持标准/宽屏/全屏布局、暖色与羊皮纸护眼背景、四套宇宙主题配色、阅读辅助线、专注模式与断点续读
      - title: 智能分词全文检索与悬浮内链预览
        description: 内置中英文智能分词极速搜索（Ctrl + K）与跨章节链接悬浮摘要卡片，查阅前置概念无需中断阅读流
      - title: 多格式订阅与演进追踪
        description: 原生提供 RSS / Atom / JSON 订阅源与 Git 贡献修订记录，持续跟进最新顶会精读与实战更新

  - type: profile
    name: 柯慕灵
    description: "写前烧香拜两拜，机魂大悦无 Bug · Torch-RecHub 项目负责人\n致力于用有温度的语言拆解硬核的搜广推算法与工程实践，与开源社区伙伴一起绘制生成式时代的星际漫游地图。"
    avatar: /img/avatar.png
    circle: true

  - type: custom
---

## 🗺️ 快速选定你的专属漫游航线

无论你是初入算法领域的在校生，还是希望横向打通「搜、广、推 + 生成式大模型」全栈视野的工程师，都可以从下方直接跃迁至对应星区：

<CardGrid :cols="{ sm: 1, md: 2, lg: 3 }">
  <LinkCard
    title="新手启航：序章与基础夯实"
    icon="ph:compass-duotone"
    href="/zh/0.序章：搜广推的世界，你好！/1.欢迎来到搜广推宇宙/1.intro.md"
    description="从生活场景理解搜广推三兄弟的协同关系，吃透 IR 核心概念、全链路评价指标与数学数据结构内功。"
  />
  <LinkCard
    title="搜索纵深：从倒排索引到神经检索"
    icon="ph:magnifying-glass-duotone"
    href="/zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/3.bm25.md"
    description="掌握 BM25 饱和度与长度归一化、Pointwise/Pairwise/Listwise LTR、DPR/ColBERT/SPLADE 与混合搜索架构。"
  />
  <LinkCard
    title="推荐全景：从协同过滤到万级序列"
    icon="ph:heart-duotone"
    href="/zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/2.深度学习文艺复兴/5.ranking_models.md"
    description="22 篇系统长文详尽拆解 CF、双塔召回、COLD 粗排、DeepFM/DCN V2、DIN/SIM/TWIN/LONGER 与 PRM/DPP 重排。"
  />
  <LinkCard
    title="商业引擎：计算广告与竞价博弈"
    icon="ph:megaphone-duotone"
    href="/zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md"
    description="用严谨公式串联 eCPM、DNF 布尔定向、动态混排、延迟转化 DFM、GSP/VCG 拍卖定价与 PID 预算平滑。"
  />
  <LinkCard
    title="前沿跃迁：生成式搜广推曲率引擎"
    icon="ph:sparkle-duotone"
    href="/zh/6.第六章：生成式新纪元--搜广推宇宙的曲率引擎/1.生成式推荐演进之路/1.intro.md"
    description="完整拆解 Semantic ID (RQ-VAE)、字节 HLLM、Google TIGER、Meta HSTU、快手 OneRec、Agentic Search 与 AIGB。"
  />
  <LinkCard
    title="Torch-RecHub 实战与随身百宝箱"
    icon="ph:code-duotone"
    href="/zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md"
    description="6 篇递进实战打通召回、精排、多任务 ESMM、生成式复现与 ONNX/Faiss 部署，配套 100+ 黑话词典与数据集。"
  />
</CardGrid>
