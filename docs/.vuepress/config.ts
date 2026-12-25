import { viteBundler } from '@vuepress/bundler-vite'
import { defineUserConfig } from 'vuepress'
import { plumeTheme } from 'vuepress-theme-plume'

export default defineUserConfig({
  bundler: viteBundler(),
  base: '/search-rec-ads-cosmos-explorer/',
  lang: 'zh-CN',
  title: '搜广推宇宙漫游指南',
  description: '探索搜索、推荐、广告算法的迷人宇宙，LLM 领航带你从基础到前沿！',

  head: [
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/search-rec-ads-cosmos-explorer/img/logo.svg' }],
    ['link', { rel: 'alternate icon', href: '/search-rec-ads-cosmos-explorer/img/favicon.png' }],
  ],

  theme: plumeTheme({
    hostname: 'https://1985312383.github.io',
    docsRepo: 'https://github.com/1985312383/search-rec-ads-cosmos-explorer',
    docsBranch: 'main',
    docsDir: 'docs',

    // Git 协同与历史追踪：编辑此页、最后更新时间、贡献者面板、变更历史
    editLink: true,
    lastUpdated: {
      formatOptions: { dateStyle: 'short', timeStyle: 'short' },
    },
    contributors: {
      mode: 'block',
    },
    changelog: {
      maxCount: 10,
      repoUrl: 'https://github.com/1985312383/search-rec-ads-cosmos-explorer',
    },

    // 本地全文搜索（基于 MiniSearch + Intl.Segmenter 中英文智能分词与分片懒加载）
    search: {
      provider: 'local',
    },

    // 代码块一键复制（含移动端支持）
    copyCode: {
      showInMobile: true,
    },

    // 生成 LLM 友好的 /llms.txt、/llms-full.txt 及单页 .md，配合标题栏 AI 伴读菜单使用
    llmstxt: {
      locale: 'all',
      llmsTxt: true,
      llmsFullTxt: true,
      llmsPageTxt: true,
    },

    // 内置插件增强：开发/生产均开启 Git 历史收集，图片支持高清灯箱预览与下载
    plugins: {
      git: true,
      photoSwipe: {
        download: true,
      },
    },

    // Shiki 代码高亮增强：行号、长代码折叠、Diff/Focus/Highlight 标记、缩进引导线、彩色括号
    codeHighlighter: {
      themes: {
        light: 'vitesse-light',
        dark: 'vitesse-dark',
      },
      lineNumbers: true,
      collapsedLines: 40,
      notationDiff: true,
      notationErrorLevel: true,
      notationFocus: true,
      notationHighlight: true,
      notationWordHighlight: true,
      renderIndentGuides: true,
      colorizedBrackets: true,
    },

    // Markdown 全量增强特性（其余如 math/katex、hint、alert、tabs、codeTabs、steps、fileTree、plot、icon、obsidian 默认已开启）
    markdown: {
      abbr: true,
      annotation: true,
      codeTree: { icon: 'colored' },
      fileTree: { icon: 'colored' },
      npmTo: true,
      field: true,
      table: {
        copy: true,
        align: 'center',
      },
      timeline: true,
      collapse: true,
      chat: true,
      demo: true,
      qrcode: true,
      pdf: true,
      bilibili: true,
      youtube: true,
      codepen: true,
      codeSandbox: true,
      jsfiddle: true,
      imageSize: 'local',
      image: {
        figure: true,
        lazyload: true,
        mark: true,
        size: true,
      },
      mermaid: true,
      echarts: true,
      chartjs: true,
    },
  }),
})
