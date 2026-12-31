![logo](docs/.vuepress/public/img/logo.jpg)

# 🚀 搜广推宇宙漫游指南

<div align="center">

![Version](https://img.shields.io/badge/version-v0.8.0-blue.svg) ![License](https://img.shields.io/badge/license-MIT-green.svg) ![Build](https://img.shields.io/badge/build-passing-brightgreen) ![Stars](https://img.shields.io/github/stars/1985312383/search-rec-ads-cosmos-explorer?style=social)

**致敬《银河系漫游指南》| 探索搜索、推荐、广告算法的宇宙奥秘**

> 💫 **"在搜广推的宇宙中，算法是星辰，数据是引力，而用户体验是我们要抵达的彼岸。"**
> 
> 🌌 欢迎登上这艘开往算法宇宙的飞船，让我们一起探索那些改变世界的神奇算法！

[📚 在线阅读](https://1985312383.github.io/search-rec-ads-cosmos-explorer/) | [🚀 快速开始](https://1985312383.github.io/search-rec-ads-cosmos-explorer/zh/) | [📖 学习路线](#-学习路线图) | [💡 贡献指南](#-参与贡献)

</div>

---

## 缘起

在学习搜广推（搜索、推荐、广告）的过程中，我发现该领域的知识点繁杂、技术迭代迅速，初学者往往面临三大痛点：

- **知识壁垒**：内容分散在不同课程、论文和博客中，缺乏系统性梳理。
- **认知鸿沟**：理论与一线工业实践存在差距，难以有效衔接。
- **技术滞后**：传统资料未能及时跟进 LLM 时代的技术变革。

为了解决这些问题，我发起了这个开源项目——《搜广推宇宙漫游指南》，希望通过系统化的内容组织和前沿视角，为同样在学习路上的朋友们提供一份"导航地图"，帮助大家少走弯路。

## 🌌 这份指南的独特之处

本指南致力于提供一份"活"的、与时俱进的学习资源，其核心特色在于：

* **体系化设计**：从基础概念到工程实践，覆盖搜索、推荐、广告三大领域的核心知识体系。
* **前沿视角**：深度覆盖 2025–2026 生成式与智能体浪潮，系统剖析 **RQ-VAE Semantic ID、字节 HLLM 双层大模型、Google TIGER 生成式检索、Meta HSTU、快手 OneRec 召排一体、Agentic Search & GEO、AIGB 条件扩散生成式出价与搜广推大一统底座**。
* **实战导向**：不仅有算法原理的透彻讲解，更有丰富的代码示例、实战项目与业界经验，杜绝纸上谈兵。
* **现代阅读体验**：基于最新 VuePress 2.x 与 `vuepress-theme-plume` 构建，内置 **AI 一键伴读与 Markdown 复制（`llms.txt`）**、**宽屏/护眼/多主题色阅读偏好面板**、**中英文智能分词全文搜索**、**内链悬浮摘要预览**、**Mermaid 架构图** 及 **RSS/Atom/JSON 订阅**。

## 🎯 谁应该阅读这份指南？

**🔰 算法新手** - 计算机专业学生、转行开发者  
想要进入搜广推领域，但不知道从何开始？这份指南将成为你最好的启蒙老师！

**💻 工程师** - 后端/前端开发者、数据工程师  
已有编程基础，想要在搜广推领域发展？这里有你需要的所有核心技术！

**🎯 算法专家** - 资深算法工程师、技术专家  
想要了解LLM时代的新趋势和实践经验？这里会持续跟踪业界正在探索的技术方向！

**🏢 产品&业务** - 产品经理、业务分析师  
需要深入理解技术原理来做出更好的产品决策？这份指南帮你建立技术直觉！



## 🗺️ 学习路线图

指南内容遵循从理论到实践的学习路径，分为四个核心阶段：

*   **第一站：基础夯实 (第0-1章)**
    *   **目标**：建立扎实的理论基础，理解搜广推核心概念与评价指标。
    *   **关键词**：`机器学习` `深度学习` `概率统计` `评价指标`

*   **第二站：核心算法 (第2-4章)**
    *   **目标**：深入搜索、推荐、广告三大领域的核心算法原理。
    *   **关键词**：`BM25` `LTR` `语义检索` `协同过滤` `DeepFM` `CTR/CVR预估` `智能出价`

*   **第三站：高阶进阶 (第5-6章)**
    *   **目标**：掌握前沿技术与业界正在探索的实践。
    *   **关键词**：`多任务学习` `强化学习` `因果推断` `LLM` `RAG`

*   **第四站：动手实战 (第7章)**
    *   **目标**：将理论知识转化为代码，构建完整的实战项目。
    *   **关键词**：`搜索引擎` `推荐系统` `向量数据库`

<details>
<summary>📚 点击查看详细目录结构</summary>

```
📦 search-rec-ads-cosmos-explorer
├── 📁 docs/
│   ├── 📁 .vuepress/        # VuePress 2 & Plume 主题配置（collections / navbar / plume.config）
│   ├── 📄 README.md         # 文档站首页
│   └── 📁 zh/               # 中文教程主集合（95+ 篇）
│       ├── 📄 index.md
│       ├── 📁 0.序章：搜广推的世界，你好！/
│       ├── 📁 1.第一章：万丈高楼平地起--基础知识夯实篇/
│       ├── 📁 2.第二章：搜索算法--信息海洋的智能导航员/
│       ├── 📁 3.第三章：推荐算法--比你更懂你的贴心小棉袄/
│       ├── 📁 4.第四章：计算广告--流量变现的魔法引擎/
│       ├── 📁 5.第五章：高阶心法与业界黑科技--Tricks & SOTA/
│       ├── 📁 6.第六章：生成式新纪元--搜广推宇宙的曲率引擎/
│       ├── 📁 7.第七章：动手实战--Talk is cheap, show me the code!/
│       ├── 📁 8.附录与资源/
│       └── 📁 9.结语：学无止境，探索不止，一起卷向未来！/
└── 📄 package.json
```

</details>

## 💻 本地开发与打包预览

推荐 Node.js `>= 22.12`，在项目根目录执行以下命令即可启动本地热更新开发或打包静态站点演示：

```bash
# 1. 安装依赖
npm install

# 2. 启动本地开发预览（支持热更新）
npm run docs:dev

# 3. 生产环境打包构建（产物输出至 docs/.vuepress/dist）
npm run docs:build

# 4. 本地启动打包产物预览服务器
npm run docs:preview
```

## 🚧 项目状态与更新计划

> **⚠️ 重要提醒：本项目正处于活跃的建设阶段！**

作者在业余时间持续更新，部分章节仍会继续校正、补充案例和完善公式说明。**欢迎通过 Star ⭐ 关注项目进展，你的关注是作者持续创作的最大动力！**

| 版本 | 状态 | 内容更新 | 说明 |
|------|------|----------|------|
| `v0.0.1` | ✅ | 序章部分内容 | 项目启动，搭建基础框架 |
| `v0.0.2` | ✅ | 推荐算法门派章节 | 第三章推荐算法基础内容 |
| `v0.0.3` | ✅ | 推荐算法深度学习文艺复兴 | 深度学习推荐模型详解 |
| `v0.0.4` | ✅ | 推荐算法推荐系统进阶话题 | 完善推荐算法章节内容 |
| `v0.1.0` | ✅ | 第三章：推荐算法完整版 | 推荐算法全章节内容完成 |
| `v0.2.0` | ✅ | 第一章：评价驱动开发 | 基础知识夯实篇评价指标完成 |
| `v0.3.x` | ✅ | 第二章：搜索算法 | 经典召回、LTR、查询理解、DPR/ColBERT/SPLADE 神经检索与现代混合搜索架构已完成 |
| `v0.4.x` | ✅ | 第四章：计算广告 | 生态、DNF 检索定向、动态混排、延迟转化 DFM、Shapley 归因、PID 预算平滑、DCO 与反作弊已补齐 |
| `v0.5.x` | ✅ | 第五章：高阶心法与架构 | 特征/采样/校准 Tricks、PAL/IPS/DR 因果去偏、Uplift 建模、ZILN LTV、多场景 STAR/PEPNet 与百亿动态 Embedding 底座已完成 |
| `v0.6.x` | ✅ | 第六章：LLM 与生成式新范式 | 多模态对齐 HLLM/QARM、Semantic ID、混合 RAG、Agentic Search & GEO、Meta HSTU、快手 OneRec、AIGB 与搜广推大一统底座已上线 |
| `v0.7.x` | ✅ | 第七章：动手实战（CosmosArena） | 以姊妹开源框架 Torch-RecHub 为算法底座，构建《星海引擎 CosmosArena》5 路纯 gRPC 微服务动态沙盒（含分屏角色扮演观测驾驶舱与 60 秒在线增量微调零停机热切）及 6 篇配套实战教程 |
| `v0.8.0` | ✅ | 全站体系成型（95+ 篇） | 第三章补齐万级超长序列（SIM/TWIN/LONGER）与粗排/重排（COLD/PRM），升级新一代 Plume AI 伴读文档站 |
| `v1.0.0` | 🎯 | 持续打磨与社区共建 | 持续补充更多企业级实战案例与前沿顶会精读 |

**🗺️ 更新完成度概览**:
1. ✅ **序章 & 第一章** 概念、评价指标与数学数据结构内功（已完成）
2. ✅ **第二章** 搜索算法：从倒排 BM25 到 ColBERT/SPLADE 与流式 RAG（已完成）
3. ✅ **第三章** 推荐算法：从 CF 到超长行为序列（SIM/TWIN/LONGER）及粗排/精排/重排全链路（已完成）
4. ✅ **第四章** 计算广告：检索定向、混排、延迟转化预估、竞价、预算 Pacing、归因、创意与反作弊（已完成）
5. ✅ **第五章** 工业高阶心法：实战 Tricks、因果去偏与 Uplift、RL/LTV、多场景与百亿推荐 Infra（已完成）
6. ✅ **第六章** 大模型与生成式时代：Semantic ID、HSTU、OneRec、Agentic Search & GEO、AIGB 与大一统底座（已完成）
7. ✅ **第七章** 动手实战：基于 Torch-RecHub + gRPC 构建《星海引擎 CosmosArena》5 路微服务动态沙盒与 60 秒增量学习白盒观测驾驶舱（已完成）


## 🤝 参与贡献

一个人的力量终究有限，这个宏大的知识工程，非常需要社区的共同努力。我们热烈欢迎各种形式的贡献：

* **✍️ 内容贡献**：修正错别字、技术错误，或补充案例、代码、最佳实践。
* **🔧 技术贡献**：优化网站功能、构建速度、阅读体验。
* **💬 参与讨论**：在 [Issues](https://github.com/1985312383/search-rec-ads-cosmos-explorer/issues) 中提出建议、反馈问题或参与技术探讨。

请参考 [**贡献指南**](https://1985312383.github.io/search-rec-ads-cosmos-explorer/zh/8.%E9%99%84%E5%BD%95%E4%B8%8E%E8%B5%84%E6%BA%90/4.contributing.html) 了解如何参与。

也欢迎各位想要共建的小伙伴进群~

<img width=400px src="docs/.vuepress/public/img/qq_qrcode.jpg"></img>

## 📄 版权声明

本项目采用 [MIT 许可证](LICENSE)。


### 📚 参考资源
- 各大技术公司与推荐领域专家的开源项目与技术博客
- 学术论文与会议资料 (SIGIR, KDD, WWW, RecSys 等)
- 开源社区的优秀项目与工具
- 市面上优秀的推荐算法领域专业书籍
- RecBole、DeepCTR、Torch-RecHub 等优秀开源项目

### 👨‍💻‍ 贡献者

[![contributors](https://contrib.rocks/image?repo=1985312383/search-rec-ads-cosmos-explorer)](https://github.com/1985312383/search-rec-ads-cosmos-explorer/graphs/contributors)

---

![Alt](https://repobeats.axiom.co/api/embed/0a0472c0f67dd490f012b4f0ad27f1cbe10ea142.svg "Repobeats analytics image")

## ⭐️ 项目 Star 历史

<a href="https://www.star-history.com/#1985312383/search-rec-ads-cosmos-explorer&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=1985312383/search-rec-ads-cosmos-explorer&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=1985312383/search-rec-ads-cosmos-explorer&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=1985312383/search-rec-ads-cosmos-explorer&type=Date" />
 </picture>
</a>


**🌟 如果这个项目对你有帮助，欢迎给个 Star ⭐**

**让我们一起探索搜广推算法的宇宙奥秘！**

[⬆ 回到顶部](#-搜广推宇宙漫游指南)

</div>
