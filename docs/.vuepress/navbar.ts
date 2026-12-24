import { defineNavbarConfig } from 'vuepress-theme-plume'

export default defineNavbarConfig([
  {
    text: '首页',
    link: '/',
    icon: 'ph:planet-duotone',
  },
  {
    text: '漫游指南',
    link: '/zh/',
    icon: 'ph:compass-duotone',
    activeMatch: '^/zh/$',
  },
  {
    text: '章节速览',
    icon: 'ph:list-magnifying-glass-duotone',
    items: [
      {
        text: '第一站 · 基础夯实',
        items: [
          {
            text: '序章：搜广推的世界，你好！',
            link: '/zh/0.序章：搜广推的世界，你好！/1.欢迎来到搜广推宇宙/1.intro.md',
            icon: 'ph:hand-waving-duotone',
          },
          {
            text: '第一章：基础知识夯实篇',
            link: '/zh/1.第一章：万丈高楼平地起--基础知识夯实篇/1.核心概念连连看/1.information_retrieval.md',
            icon: 'ph:stack-duotone',
          },
        ],
      },
      {
        text: '第二站 · 核心算法',
        items: [
          {
            text: '第二章：搜索算法',
            link: '/zh/2.第二章：搜索算法--信息海洋的智能导航员/1.经典召回模型/1.boolean_model.md',
            icon: 'ph:magnifying-glass-duotone',
          },
          {
            text: '第三章：推荐算法',
            link: '/zh/3.第三章：推荐算法--比你更懂你的贴心小棉袄/1.推荐算法的门派/1.intro.md',
            icon: 'ph:heart-duotone',
          },
          {
            text: '第四章：计算广告',
            link: '/zh/4.第四章：计算广告--流量变现的魔法引擎/1.核心概念与生态/1.terminology.md',
            icon: 'ph:megaphone-duotone',
          },
        ],
      },
      {
        text: '第三站 · 高阶与前沿',
        items: [
          {
            text: '第五章：高阶心法 Tricks & SOTA',
            link: '/zh/5.第五章：高阶心法与业界黑科技--Tricks & SOTA/1.实用Tricks经验宝库/1.feature_engineering.md',
            icon: 'ph:lightning-duotone',
          },
          {
            text: '第六章：LLM 时代搜广推新范式',
            link: '/zh/6.第六章：LLM时代下的搜广推新范式/3.LLM迈向更懂你的个性化/readme.md',
            icon: 'ph:robot-duotone',
          },
          {
            text: '第七章：动手实战路线图',
            link: '/zh/7.第七章：动手实战--Talk is cheap, show me the code!/1.overview.md',
            icon: 'ph:code-duotone',
          },
        ],
      },
    ],
  },
  {
    text: '知识宝库',
    icon: 'ph:books-duotone',
    items: [
      {
        text: '术语黑话表 (Glossary)',
        link: '/zh/8.附录与资源/1.glossary.md',
        icon: 'ph:translate-duotone',
      },
      {
        text: '宝藏书籍与论文清单',
        link: '/zh/8.附录与资源/2.resources.md',
        icon: 'ph:bookmark-simple-duotone',
      },
      {
        text: '常用公开数据集',
        link: '/zh/8.附录与资源/3.datasets.md',
        icon: 'ph:database-duotone',
      },
      {
        text: '贡献指南与共建社群',
        link: '/zh/8.附录与资源/4.contributing.md',
        icon: 'ph:users-three-duotone',
      },
    ],
  },
  {
    text: 'Torch-RecHub',
    link: 'https://datawhalechina.github.io/torch-rechub/',
    icon: 'simple-icons:pytorch',
  },
])
