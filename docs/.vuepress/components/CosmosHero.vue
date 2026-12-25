<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, useTemplateRef, watch } from 'vue'
import { withBase } from 'vuepress/client'
import { useData, VPButton } from 'vuepress-theme-plume/client'

interface HeroAction {
  theme?: 'brand' | 'alt' | 'sponsor'
  text: string
  link: string
  icon?: string
  suffixIcon?: string
  target?: string
  rel?: string
}

interface Props {
  full?: boolean
  forceDark?: boolean
  signDown?: boolean
  backgroundImage?: string
  index?: number
  onlyOnce?: boolean
  hero?: {
    name?: string
    tagline?: string
    text?: string
    actions?: HeroAction[]
  }
}

const props = withDefaults(defineProps<Props>(), {
  full: true,
  forceDark: true,
  signDown: true,
  backgroundImage: '/img/cosmos-hero-bg.jpg',
  index: 0,
  onlyOnce: false,
})

const { isDark } = useData()
const canvasRef = useTemplateRef<HTMLCanvasElement>('canvasRef')
const webglReady = ref(false)

const bgUrl = computed(() => withBase(props.backgroundImage || '/img/cosmos-hero-bg.jpg'))
const actions = computed(() => props.hero?.actions ?? [])

function scrollToNextSection() {
  if (typeof window === 'undefined')
    return
  window.scrollTo({
    top: window.innerHeight - 56,
    behavior: 'smooth',
  })
}

let defaultTheme: string | undefined
let cleanupWebGL: (() => void) | null = null

function applyForceDark() {
  if (typeof document === 'undefined' || !props.forceDark)
    return
  defaultTheme ??= document.documentElement.dataset.theme
  document.documentElement.dataset.theme = 'dark'
  document.documentElement.classList.add('force-dark', 'effect-cosmos-flow')
  nextTick(() => {
    isDark.value = true
  })
}

function restoreTheme() {
  if (typeof document === 'undefined' || !props.forceDark)
    return
  isDark.value = defaultTheme === 'dark'
  if (defaultTheme)
    document.documentElement.dataset.theme = defaultTheme
  document.documentElement.classList.remove('force-dark', 'effect-cosmos-flow')
}

watch(() => props.forceDark, () => {
  applyForceDark()
})

const VERTEX_SHADER = /* glsl */ `
attribute vec2 position;
attribute vec2 uv;
varying vec2 vUv;
void main() {
  vUv = uv;
  gl_Position = vec4(position, 0.0, 1.0);
}
`

// 60fps Fluid Deep-Space Shader:
// 1. Domain-warped FBM curl flow animating cosmos-hero-bg.jpg (nebula mist & planetary horizon ripples)
// 2. Silky flowing volumetric aurora ribbons in ocean-cyan, starlight-teal & cosmic-violet
// 3. Orbiting golden-cyan energy pulses sweeping along the astrolabe navigation rings
// 4. Drifting multi-layer twinkling stardust + gentle mouse parallax, with calm dark center sanctuary
const FRAGMENT_SHADER = /* glsl */ `
precision highp float;

uniform sampler2D uTex;
uniform vec2 uResolution;
uniform vec2 uTexSize;
uniform vec2 uMouse;
uniform float uTime;
uniform float uTexLoaded;

varying vec2 vUv;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

mat2 rot2(float a) {
  float c = cos(a), s = sin(a);
  return mat2(c, -s, s, c);
}

float fbm(vec2 p) {
  float v = 0.0;
  float amp = 0.5;
  mat2 m = rot2(0.55);
  for (int i = 0; i < 4; i++) {
    v += amp * noise(p);
    p = m * p * 2.03 + vec2(1.7, 9.2);
    amp *= 0.5;
  }
  return v;
}

vec2 getCoverUv(vec2 uv, vec2 res, vec2 tex) {
  float screenAspect = res.x / max(res.y, 1.0);
  float texAspect = tex.x / max(tex.y, 1.0);
  vec2 scale = vec2(1.0);
  if (screenAspect > texAspect) {
    scale.y = texAspect / screenAspect;
  } else {
    scale.x = screenAspect / texAspect;
  }
  return (uv - 0.5) * scale + 0.5;
}

float starLayer(vec2 p, float t, float density) {
  vec2 id = floor(p * density);
  vec2 gv = fract(p * density) - 0.5;
  float rnd = hash21(id);
  if (rnd < 0.86) return 0.0;
  vec2 offset = (vec2(rnd, fract(rnd * 37.13)) - 0.5) * 0.62;
  float d = length(gv - offset);
  float twinkle = 0.55 + 0.45 * sin(t * (1.4 + rnd * 3.2) + rnd * 62.8);
  float spark = smoothstep(0.085, 0.0, d) * twinkle;
  return spark * smoothstep(0.86, 0.995, rnd);
}

void main() {
  float aspect = uResolution.x / max(uResolution.y, 1.0);
  vec2 uv = vUv;
  // OGL Texture defaults to flipY = true, so uv=(0,0) is already bottom-left of image
  vec2 coverUv = getCoverUv(uv, uResolution, uTexSize);

  // Centered coordinates with aspect correction
  vec2 p = (uv - 0.5) * vec2(aspect, 1.0);
  float radialDist = length(p * vec2(0.76, 1.02));

  // Calm dark sanctuary in the center so hero typography remains crystal clear
  float peripheryMask = smoothstep(0.16, 0.58, radialDist);
  float horizonMask = smoothstep(0.46, 0.02, uv.y);
  float activeMask = clamp(peripheryMask + horizonMask * 0.75, 0.0, 1.0);

  // 1. Domain-warped fluid velocity field
  float t = uTime;
  vec2 q = vec2(
    fbm(p * 1.85 + vec2(t * 0.14, -t * 0.09)),
    fbm(p * 1.85 + vec2(-t * 0.11, t * 0.13) + vec2(5.2, 1.3))
  );
  vec2 r = vec2(
    fbm(p * 2.6 + 2.2 * q + vec2(1.7, 9.2) + 0.18 * t),
    fbm(p * 2.6 + 2.2 * q + vec2(8.3, 2.8) - 0.15 * t)
  );
  vec2 flowOffset = (r - 0.5) * 0.036 * activeMask;
  vec2 parallax = (uMouse - 0.5) * 0.014 * activeMask;

  // Sample cosmos-hero-bg.jpg with subtle chromatic fluid dispersion
  vec2 sampleUv = clamp(coverUv + flowOffset + parallax, 0.002, 0.998);
  vec3 baseCol = vec3(0.024, 0.038, 0.082);
  if (uTexLoaded > 0.5) {
    float disp = 0.0032 * activeMask;
    float cr = texture2D(uTex, clamp(sampleUv + flowOffset * 0.25 + vec2(disp, 0.0), 0.002, 0.998)).r;
    float cg = texture2D(uTex, sampleUv).g;
    float cb = texture2D(uTex, clamp(sampleUv - flowOffset * 0.25 - vec2(disp, 0.0), 0.002, 0.998)).b;
    baseCol = vec3(cr, cg, cb) * 1.16;
  }

  // 2. Flowing translucent cosmic aurora streams (ocean-cyan <-> nebula-indigo <-> violet)
  float wave1 = sin(p.x * 2.6 + r.x * 4.8 - t * 0.55) * 0.5 + 0.5;
  float wave2 = cos(p.y * 3.1 - r.y * 4.2 + t * 0.42) * 0.5 + 0.5;
  float ribbon = pow(clamp(wave1 * wave2 * fbm(p * 2.2 + r * 1.8 - t * 0.12) * 2.05, 0.0, 1.0), 1.65);

  vec3 cyanCol = vec3(0.18, 0.72, 0.96);
  vec3 tealCol = vec3(0.16, 0.84, 0.76);
  vec3 violetCol = vec3(0.52, 0.38, 0.96);
  vec3 auroraPalette = mix(cyanCol, violetCol, smoothstep(-0.6, 0.7, p.x + sin(t * 0.25) * 0.3));
  auroraPalette = mix(auroraPalette, tealCol, r.y * 0.45);

  // Horizon atmospheric wave breathing along the lower planetary arc
  float arcY = -0.34 - 0.16 * (p.x * p.x);
  float horizonGlow = exp(-abs(p.y - arcY) * 9.5) * (0.55 + 0.45 * sin(p.x * 4.5 - t * 0.9 + r.x * 3.0));
  vec3 horizonAurora = mix(vec3(0.22, 0.78, 0.98), vec3(0.58, 0.44, 0.98), smoothstep(-0.5, 0.6, p.x)) * horizonGlow * 0.26;

  // 3. Orbiting golden-cyan energy comets sweeping along the astrolabe ring
  float ringRadius = length(p);
  float angle = atan(p.y, p.x);
  float ringBand1 = exp(-abs(ringRadius - 0.68) * 95.0);
  float ringBand2 = exp(-abs(ringRadius - 0.79) * 110.0);
  float comet1 = pow(0.5 + 0.5 * sin(angle * 2.0 - t * 0.85), 8.0);
  float comet2 = pow(0.5 + 0.5 * sin(angle * 3.0 + t * 0.62 + 1.7), 10.0);
  vec3 orbitPulse = (ringBand1 * comet1 * vec3(0.96, 0.78, 0.42) + ringBand2 * comet2 * vec3(0.38, 0.84, 0.98)) * 0.42 * peripheryMask;

  // 4. Multi-layer drifting stardust
  vec2 starDrift1 = p + vec2(t * 0.012, t * 0.007) + parallax * 0.6;
  vec2 starDrift2 = p * 1.45 - vec2(t * 0.008, -t * 0.011) + parallax * 1.1;
  float stars = starLayer(starDrift1, t, 14.0) * 0.75 + starLayer(starDrift2, t + 4.0, 22.0) * 0.55;
  vec3 starCol = mix(vec3(0.82, 0.93, 1.0), vec3(1.0, 0.88, 0.68), hash21(floor(starDrift1 * 14.0))) * stars * peripheryMask;

  // Combine layers while protecting center text readability
  vec3 col = baseCol;
  col += auroraPalette * ribbon * activeMask * 0.34;
  col += horizonAurora;
  col += orbitPulse;
  col += starCol;

  // Soft center cushion & seamless bottom transition
  float centerCushion = 1.0 - 0.22 * (1.0 - smoothstep(0.0, 0.45, radialDist));
  col *= centerCushion;
  col = mix(col, vec3(0.03, 0.045, 0.09), smoothstep(0.10, 0.0, uv.y) * 0.48);

  gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
`

onMounted(async () => {
  applyForceDark()

  if (typeof window === 'undefined')
    return

  if (window.matchMedia?.('(prefers-reduced-motion: reduce)').matches)
    return

  const canvas = canvasRef.value
  const parent = canvas?.parentElement
  if (!canvas || !parent)
    return

  try {
    const { Mesh, Program, Renderer, Texture, Triangle, Vec2 } = await import('ogl')

    const renderer = new Renderer({
      canvas,
      dpr: Math.min(window.devicePixelRatio || 1, 2),
      alpha: false,
      antialias: false,
    })
    const gl = renderer.gl

    const texture = new Texture(gl, {
      wrapS: gl.CLAMP_TO_EDGE,
      wrapT: gl.CLAMP_TO_EDGE,
      minFilter: gl.LINEAR,
      magFilter: gl.LINEAR,
    })

    const texSize = new Vec2(1344, 756)
    const uTexLoaded = { value: 0 }

    const img = new Image()
    img.crossOrigin = 'anonymous'
    img.onload = () => {
      texture.image = img
      texSize.set(img.naturalWidth || 1344, img.naturalHeight || 756)
      uTexLoaded.value = 1
      webglReady.value = true
    }
    img.src = bgUrl.value

    const geometry = new Triangle(gl)
    const resolution = new Vec2(parent.clientWidth || 1280, parent.clientHeight || 720)
    const mouseCurrent = new Vec2(0.5, 0.5)
    const mouseTarget = { x: 0.5, y: 0.5 }

    const program = new Program(gl, {
      vertex: VERTEX_SHADER,
      fragment: FRAGMENT_SHADER,
      uniforms: {
        uTex: { value: texture },
        uResolution: { value: resolution },
        uTexSize: { value: texSize },
        uMouse: { value: mouseCurrent },
        uTime: { value: 0 },
        uTexLoaded,
      },
    })

    const mesh = new Mesh(gl, { geometry, program })

    const resize = () => {
      const w = parent.clientWidth || window.innerWidth
      const h = parent.clientHeight || window.innerHeight
      renderer.setSize(w, h)
      resolution.set(w, h)
    }
    const ro = new ResizeObserver(resize)
    ro.observe(parent)
    resize()

    const onPointerMove = (e: PointerEvent) => {
      const rect = parent.getBoundingClientRect()
      if (rect.width > 0 && rect.height > 0) {
        mouseTarget.x = Math.min(1, Math.max(0, (e.clientX - rect.left) / rect.width))
        mouseTarget.y = Math.min(1, Math.max(0, 1 - (e.clientY - rect.top) / rect.height))
      }
    }
    window.addEventListener('pointermove', onPointerMove, { passive: true })

    let raf = 0
    let visible = true
    const t0 = performance.now()

    const tick = (now: number) => {
      if (!visible) {
        raf = 0
        return
      }
      program.uniforms.uTime.value = (now - t0) * 0.001
      mouseCurrent.x += (mouseTarget.x - mouseCurrent.x) * 0.06
      mouseCurrent.y += (mouseTarget.y - mouseCurrent.y) * 0.06
      renderer.render({ scene: mesh })
      raf = requestAnimationFrame(tick)
    }

    const io = new IntersectionObserver((entries) => {
      visible = entries.some(entry => entry.isIntersecting)
      if (visible && !raf)
        raf = requestAnimationFrame(tick)
    })
    io.observe(parent)
    raf = requestAnimationFrame(tick)

    cleanupWebGL = () => {
      if (raf)
        cancelAnimationFrame(raf)
      io.disconnect()
      ro.disconnect()
      window.removeEventListener('pointermove', onPointerMove)
    }
  }
  catch (err) {
    console.warn('[CosmosHero] WebGL fallback to static image:', err)
  }
})

onUnmounted(() => {
  cleanupWebGL?.()
  cleanupWebGL = null
  restoreTheme()
})
</script>

<template>
  <div
    class="vp-home-hero cosmos-flow-hero"
    :class="{
      full: props.full,
      once: props.onlyOnce,
      first: props.index === 0,
    }"
  >
    <!-- Static instant fallback background (zero flash before WebGL texture mounts) -->
    <div
      class="home-hero-bg"
      :style="{ backgroundImage: `url(${bgUrl})` }"
    />

    <!-- 60fps WebGL Fluid Nebula & Starlight Canvas -->
    <canvas
      ref="canvasRef"
      class="cosmos-flow-canvas"
      :class="{ ready: webglReady }"
    />

    <div class="hero-container">
      <div class="hero-content">
        <h1 v-if="props.hero?.name" class="hero-name" v-html="props.hero.name" />
        <p v-if="props.hero?.tagline" class="hero-tagline" v-html="props.hero.tagline" />
        <p v-if="props.hero?.text" class="hero-text" v-html="props.hero.text" />

        <div v-if="actions.length" class="actions">
          <div class="action">
            <VPButton
              v-for="action in actions"
              :key="action.link"
              tag="a"
              size="medium"
              :theme="action.theme"
              :text="action.text"
              :href="action.link"
              :target="action.target"
              :rel="action.rel"
              :icon="action.icon"
              :suffix-icon="action.suffixIcon"
            />
          </div>
        </div>
      </div>
    </div>

    <button
      v-if="props.signDown && props.full"
      type="button"
      class="cosmos-sign-down"
      aria-label="向下滚动浏览更多"
      @click="scrollToNextSection"
    >
      <span class="cosmos-sign-chevron" />
    </button>
  </div>
</template>

<style scoped>
.vp-home-hero {
  position: relative;
  width: 100%;
  overflow: hidden;
  background-color: #050914;
}

.vp-home-hero.first {
  margin-top: calc(0px - var(--vp-nav-height));
}

.vp-home-hero.full {
  height: 100vh;
}

.vp-home-hero.full.once {
  height: calc(100vh - var(--vp-footer-height, 0px));
}

.home-hero-bg {
  position: absolute;
  inset: 0;
  z-index: 0;
  background-repeat: no-repeat;
  background-position: center;
  background-size: cover;
}

.cosmos-flow-canvas {
  position: absolute;
  inset: 0;
  z-index: 1;
  display: block;
  width: 100%;
  height: 100%;
  opacity: 0;
  transition: opacity 0.6s ease;
}

.cosmos-flow-canvas.ready {
  opacity: 1;
}

.hero-container {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.hero-content {
  width: max-content;
  max-width: 840px;
  padding: 0 24px;
  margin: -36px auto 0;
  text-align: center;
  pointer-events: none;
}

.hero-name,
.hero-tagline {
  width: fit-content;
  max-width: 100%;
  margin: 0 auto;
  pointer-events: auto;
}

.hero-name {
  background: var(--vp-bg-home-hero-name, linear-gradient(120deg, #f0f9ff 0%, #7dd3fc 46%, #a5b4fc 100%));
  -webkit-background-clip: text;
  background-clip: text;
  -webkit-text-fill-color: transparent;
}

.hero-tagline {
  color: var(--vp-c-home-hero-tagline, rgba(226, 232, 240, 0.94));
}

.hero-text {
  color: var(--vp-c-home-hero-text, rgba(186, 201, 222, 0.86));
  white-space: pre-wrap;
  pointer-events: auto;
}

.actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  margin-top: 30px;
}

.action {
  display: flex;
  flex-wrap: wrap;
  gap: 16px 22px;
  align-items: center;
  justify-content: center;
}

.action :deep(.vp-button) {
  margin: 0;
  pointer-events: auto;
}

.cosmos-sign-down {
  position: absolute;
  bottom: 26px;
  left: 50%;
  z-index: 3;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 38px;
  height: 38px;
  padding: 0;
  cursor: pointer;
  background: rgba(15, 23, 42, 0.45);
  border: 1px solid rgba(125, 211, 252, 0.28);
  border-radius: 999px;
  backdrop-filter: blur(6px);
  transform: translateX(-50%);
  transition: border-color 0.2s ease, background-color 0.2s ease;
  animation: cosmos-float 2.4s ease-in-out infinite;
}

.cosmos-sign-down:hover {
  background: rgba(30, 41, 59, 0.75);
  border-color: rgba(125, 211, 252, 0.65);
}

.cosmos-sign-chevron {
  display: block;
  width: 9px;
  height: 9px;
  margin-top: -3px;
  border-right: 2px solid rgba(224, 242, 254, 0.88);
  border-bottom: 2px solid rgba(224, 242, 254, 0.88);
  transform: rotate(45deg);
}

@keyframes cosmos-float {
  0%, 100% {
    transform: translate(-50%, 0);
  }
  50% {
    transform: translate(-50%, 6px);
  }
}
</style>
