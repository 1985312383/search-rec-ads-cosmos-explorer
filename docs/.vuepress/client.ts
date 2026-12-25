import type { ClientConfig } from 'vuepress/client'
import { defineMermaidConfig } from '@vuepress/plugin-markdown-chart/client'
import { h } from 'vue'
import { Layout } from 'vuepress-theme-plume/client'
import PageContextMenu from 'vuepress-theme-plume/features/PageContextMenu.vue'
import { defineClientConfig } from 'vuepress/client'
import CosmosHero from './components/CosmosHero.vue'
import './styles/index.css'

defineMermaidConfig({
  theme: 'default',
  themeVariables: isDarkMode => ({
    dark: isDarkMode,

    // === 基础颜色 ===
    background: isDarkMode ? '#1e1e1e' : '#fff',

    // === 边框颜色 ===
    border1: isDarkMode ? '#555' : '#ccc',
    border2: isDarkMode ? '#666' : '#ddd',

    // === 主要颜色系统 ===
    primaryColor: isDarkMode ? '#c8abfa' : '#6f42c1',
    primaryBorderColor: isDarkMode ? '#669' : '#99c',
    primaryTextColor: isDarkMode ? '#c8abfa' : '#6f42c1',

    secondaryColor: isDarkMode ? '#ffb500' : '#ff9500',
    secondaryBorderColor: isDarkMode ? '#fff' : '#000',
    secondaryTextColor: isDarkMode ? '#ddd' : '#333',

    tertiaryColor: isDarkMode ? '#282828' : '#efeef4',
    tertiaryBorderColor: isDarkMode ? '#bbb' : '#242424',
    tertiaryTextColor: isDarkMode ? '#ddd' : '#333',

    // === 节点和流程图 ===
    mainBkg: isDarkMode ? 'rgb(159 122 234 / 0.16)' : 'rgb(159 122 234 / 0.14)',
    nodeBorder: isDarkMode ? '#669' : '#99c',
    nodeTextColor: isDarkMode ? '#c8abfa' : '#6f42c1',
    edgeLabelBackground: isDarkMode ? '#333' : '#ddd',
    arrowheadColor: isDarkMode ? '#d3d3d3' : '#333',

    // === 错误和状态 ===
    errorBkgColor: isDarkMode ? '#8b2635' : '#eb4d5d',
    errorTextColor: '#fff',
    excludeBkgColor: isDarkMode ? '#4a4a4a' : '#eeeeee',

    // === Subgraph/Cluster ===
    clusterBkg: isDarkMode ? '#242631' : '#f8f9fa',
    clusterBorder: isDarkMode ? '#5a6278' : '#dee2e6',

    // === 甘特图 ===
    sectionBkgColor: isDarkMode ? '#2d2d2d' : '#f9f9f9',
    sectionBkgColor2: isDarkMode ? '#3d3d3d' : '#f0f0f0',
    altSectionBkgColor: isDarkMode ? '#1a1a1a' : '#ffffff',
    gridColor: isDarkMode ? '#555' : '#ddd',
    todayLineColor: isDarkMode ? '#ff6b6b' : '#ff4757',

    // === 任务颜色 ===
    taskBkgColor: isDarkMode ? '#4a4a4a' : '#f9f9f9',
    taskBorderColor: isDarkMode ? '#666' : '#ccc',
    taskTextColor: isDarkMode ? '#ddd' : '#333',
    taskTextDarkColor: isDarkMode ? '#fff' : '#000',
    taskTextClickableColor: isDarkMode ? '#5dade2' : '#3498db',
    taskTextOutsideColor: isDarkMode ? '#ddd' : '#333',

    activeTaskBorderColor: isDarkMode ? '#c8abfa' : '#6f42c1',
    activeTaskBkgColor: isDarkMode ? 'rgba(200, 171, 250, 0.2)' : 'rgba(111, 66, 193, 0.1)',

    doneTaskBorderColor: isDarkMode ? '#27ae60' : '#2ecc71',
    doneTaskBkgColor: isDarkMode ? 'rgba(39, 174, 96, 0.2)' : 'rgba(46, 204, 113, 0.1)',

    critBorderColor: '#e74c3c',
    critBkgColor: isDarkMode ? 'rgba(231, 76, 60, 0.2)' : 'rgba(231, 76, 60, 0.1)',

    // === Git图表颜色 ===
    git1: isDarkMode ? '#ff6b6b' : '#ff4757',
    git2: isDarkMode ? '#4ecdc4' : '#00d2d3',
    git3: isDarkMode ? '#45b7d1' : '#0984e3',
    git4: isDarkMode ? '#f9ca24' : '#fdcb6e',
    git5: isDarkMode ? '#6c5ce7' : '#a29bfe',
    git6: isDarkMode ? '#fd79a8' : '#e84393',
    git7: isDarkMode ? '#00b894' : '#00cec9',

    // === 序列图 ===
    labelColor: isDarkMode ? '#ffffff' : '#000000',
    signalColor: isDarkMode ? '#74b9ff' : '#0984e3',
    signalTextColor: isDarkMode ? '#9e9e9e' : '#242424',
    labelBoxBorderColor: isDarkMode ? '#666' : '#ccc',
    labelBoxBkgColor: isDarkMode ? '#2d3436' : '#f8f9fa',
    labelTextColor: isDarkMode ? '#ddd' : '#333',
    loopTextColor: isDarkMode ? '#ddd' : '#333',

    noteBkgColor: isDarkMode ? '#c96' : '#fff5ad',
    noteTextColor: isDarkMode ? '#000' : '#242424',
    noteBorderColor: isDarkMode ? '#c86' : '#333',

    activationBorderColor: isDarkMode ? '#666' : '#ccc',
    activationBkgColor: isDarkMode ? '#3d3d3d' : '#f0f0f0',
    sequenceNumberColor: isDarkMode ? '#ffffff' : '#000000',

    actorBorder: isDarkMode ? '#666' : '#ccc',
    actorBkg: isDarkMode ? '#2d3436' : '#f8f9fa',
    actorTextColor: isDarkMode ? '#ddd' : '#333',
    actorLineColor: isDarkMode ? '#666' : '#ccc',

    // === Timeline时间线图 ===
    cScale0: isDarkMode ? '#2d3436' : '#e3f2fd',
    cScale1: isDarkMode ? '#636e72' : '#f3e5f5',
    cScale2: isDarkMode ? '#00b894' : '#e8f5e8',
    cScale3: isDarkMode ? '#0984e3' : '#fff3e0',
    cScale4: isDarkMode ? '#6c5ce7' : '#fce4ec',
    cScale5: isDarkMode ? '#fd79a8' : '#f1f8e9',

    cScaleLabel0: isDarkMode ? '#ffffff' : '#1565c0',
    cScaleLabel1: isDarkMode ? '#ffffff' : '#7b1fa2',
    cScaleLabel2: isDarkMode ? '#ffffff' : '#2e7d32',
    cScaleLabel3: isDarkMode ? '#ffffff' : '#ef6c00',
    cScaleLabel4: isDarkMode ? '#ffffff' : '#c2185b',
    cScaleLabel5: isDarkMode ? '#ffffff' : '#558b2f',
  }),
  class: {
    hideEmptyMembersBox: true,
  },
  flowchart: {
    htmlLabels: true,
    curve: 'basis',
  },
  look: 'handDrawn',
})

export default defineClientConfig({
  enhance({ app }) {
    app.component('CosmosHero', CosmosHero)
  },
  layouts: {
    Layout: () => h(Layout, null, {
      'doc-title-after': () => h(PageContextMenu),
    }),
  },
}) as ClientConfig
