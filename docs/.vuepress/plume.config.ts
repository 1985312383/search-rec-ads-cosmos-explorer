import { defineThemeConfig } from 'vuepress-theme-plume'
import collections from './collections.js'
import navbar from './navbar.js'

export default defineThemeConfig({
  logo: '/img/logo.svg',
  appearance: true,

  profile: {
    avatar: '/img/avatar.png',
    name: '柯慕灵',
    description: '探索搜索、推荐、广告算法的宇宙奥秘',
    circle: true,
  },

  navbar,
  collections,

  social: [
    {
      icon: 'github',
      link: 'https://github.com/1985312383/search-rec-ads-cosmos-explorer',
    },
  ],
  navbarSocialInclude: ['github'],

  // 右侧目录显示 H2 ~ H4 标题，方便快速定位算法细节与公式推导
  outline: [2, 4],

  // 过渡动画与主题切换圆形剪切动画
  transition: {
    page: true,
    postList: true,
    appearance: 'circle-clip',
  },

  // 控制自动生成 frontmatter（保持 permalink: false 以兼容既有中文路径链接）
  autoFrontmatter: {
    permalink: false,
    createTime: true,
    title: false,
  },

  // 阅读偏好面板（支持窄/宽/全屏宽度切换、暖色/护眼纸张背景、多套主题品牌色、阅读辅助线、专注模式、断点续读）
  readerPreferences: {
    width: { presets: ['narrow', 'wide', 'full'] },
    theme: { presets: ['default', 'warm', 'sepia'] },
    brand: {
      presets: [
        {
          name: 'ocean',
          label: '星海青蓝',
          color: '#5086a1',
          tokens: {
            'vp-c-brand-1': '#5086a1',
            'vp-c-brand-2': '#6aa1b7',
            'vp-c-brand-3': '#8cccd5',
            'vp-c-brand-soft': 'rgba(131, 208, 218, 0.28)',
          },
        },
        {
          name: 'nebula',
          label: '极光星云紫',
          color: '#7c3aed',
          tokens: {
            'vp-c-brand-1': '#7c3aed',
            'vp-c-brand-2': '#8b5cf6',
            'vp-c-brand-3': '#a78bfa',
            'vp-c-brand-soft': 'rgba(139, 92, 246, 0.22)',
          },
        },
        {
          name: 'emerald',
          label: '赛博翡翠绿',
          color: '#059669',
          tokens: {
            'vp-c-brand-1': '#059669',
            'vp-c-brand-2': '#10b981',
            'vp-c-brand-3': '#34d399',
            'vp-c-brand-soft': 'rgba(16, 185, 129, 0.22)',
          },
        },
        {
          name: 'amber',
          label: '恒星琥珀金',
          color: '#d97706',
          tokens: {
            'vp-c-brand-1': '#d97706',
            'vp-c-brand-2': '#f59e0b',
            'vp-c-brand-3': '#fbbf24',
            'vp-c-brand-soft': 'rgba(245, 158, 11, 0.22)',
          },
        },
      ],
    },
    readAid: { modes: ['mask', 'left', 'right'], default: null },
    focusMode: true,
    resume: { prompt: true, ttl: 90, max: 300, minPercent: 0.05 },
    storagePrefix: 'sra-cosmos',
  },

  // 站内链接悬浮卡片预览
  linkPreview: {
    showExcerpt: true,
    excerptLength: 140,
    showHeadings: true,
    headingsLimit: 3,
    showTags: true,
    showUpdatedTime: true,
  },

  // 文章底部智能相关章节推荐
  relatedPosts: {
    limit: 4,
    showExcerpt: true,
    excerptLength: 80,
  },

  // 跨集合专栏系列支持
  series: {
    index: true,
    autoCreate: true,
  },

  // RSS / Atom / JSON Feed 订阅支持
  feed: {
    perCollection: true,
    includeDocCollections: true,
    formats: ['rss', 'atom', 'json'],
    limit: 50,
    channel: {
      title: '搜广推宇宙漫游指南 (LLM 领航版)',
      description: '探索搜索、推荐、广告算法的迷人宇宙，LLM 领航带你从基础到前沿！',
      language: 'zh-CN',
      author: {
        name: '柯慕灵',
        url: 'https://github.com/1985312383',
      },
    },
  },

  // 站点升级公告栏（仅在进入漫游指南起始页 /zh/ 时于右下角轻量提示，不遮挡首页首屏深空视觉与按钮）
  bulletin: {
    layout: 'bottom-right',
    border: true,
    enablePage: page => page.path === '/zh/',
    lifetime: 'session',
    id: 'cosmos-plume-v0.8.1',
    title: '🚀 v0.8 重磅更新上线',
    contentType: 'markdown',
    content: [
      '欢迎来到全面升级的 **《搜广推宇宙漫游指南》**（全站已达 **96 篇深度长文**）：',
      '',
      '- 🔥 **生成式曲率引擎**：重磅上线 **Semantic ID (RQ-VAE)、字节 HLLM、Google TIGER、Meta HSTU、快手 OneRec、Agentic Search & GEO、AIGB 与大一统底座**',
      '- 🏗️ **Torch-RecHub 全链路实战**：第七章全新重构上线 **召回纠偏、Criteo/DIN 精排、Ali-CCP 多任务 ESMM、生成式复现与 ONNX/向量检索部署** 6 大篇章',
      '- 🤖 **沉浸式 AI 伴读**：支持右上角 **宽屏/护眼/多主题色** 定制及每页标题旁 **一键复制 Markdown / AI 提问**',
    ].join('\n'),
  },

  // 原创与开源许可声明
  copyright: {
    license: {
      name: 'MIT License',
      url: 'https://github.com/1985312383/search-rec-ads-cosmos-explorer/blob/main/LICENSE',
    },
    author: {
      name: '柯慕灵',
      url: 'https://github.com/1985312383',
    },
    creation: 'original',
  },

  footer: {
    message: '🌌 致敬《银河系漫游指南》 · Don\'t Panic! · Powered by <a target="_blank" href="https://v2.vuepress.vuejs.org/">VuePress</a> & <a target="_blank" href="https://theme-plume.vuejs.press">vuepress-theme-plume</a>',
    copyright: 'Copyright © 2025-present 柯慕灵 & Contributors · MIT Licensed',
  },
})
