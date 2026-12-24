import { defineThemeConfig } from 'vuepress-theme-plume'
import collections from './collections.js'
import navbar from './navbar.js'

export default defineThemeConfig({
  logo: '/img/favicon.png',
  appearance: true,

  profile: {
    avatar: '/img/logo.jpg',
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

  // 站点升级公告栏（仅在首页右下角展示，会话内关闭后不再重复弹出，不遮挡顶部导航栏）
  bulletin: {
    layout: 'bottom-right',
    border: true,
    enablePage: page => page.path === '/',
    lifetime: 'session',
    id: 'cosmos-plume-v0.4',
    title: '🚀 漫游指南全新升级',
    contentType: 'markdown',
    content: [
      '欢迎来到升级后的 **《搜广推宇宙漫游指南》**！',
      '',
      '- 📚 **内容进阶**：搜索、推荐、计算广告、高阶 Tricks 与 LLM 新范式已扩展至 **70+ 篇**',
      '- 📖 **阅读偏好**：点击右上角书本图标，自由切换 **宽屏/全屏、护眼纸张、四套品牌色、专注模式与断点续读**',
      '- 🤖 **AI 伴读**：每篇文档标题旁支持 **一键复制 Markdown** 或直接在 **ChatGPT / Claude / Perplexity** 中提问',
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
