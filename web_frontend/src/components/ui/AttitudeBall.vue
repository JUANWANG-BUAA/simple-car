<template>
  <div class="attitude-ball" ref="containerRef">
    <canvas ref="canvasRef"></canvas>
    <button class="reset-view" type="button" title="重置视角" aria-label="重置视角" @click="resetView">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" width="13" height="13">
        <path d="M3 12a9 9 0 1 0 3-6.7" />
        <path d="M3 4v5h5" />
      </svg>
    </button>
    <div v-if="showOverlay" class="attitude-overlay">
      <div class="attitude-label yaw">
        <span class="label">Yaw</span>
        <strong>{{ formatAngle(yaw) }}°</strong>
      </div>
      <div class="attitude-label pitch">
        <span class="label">Pitch</span>
        <strong>{{ formatAngle(pitch) }}°</strong>
      </div>
      <div class="attitude-label roll">
        <span class="label">Roll</span>
        <strong>{{ formatAngle(roll) }}°</strong>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted, watch } from 'vue'
import {
  BoxGeometry,
  Color,
  ConeGeometry,
  DirectionalLight,
  Group,
  HemisphereLight,
  MathUtils,
  Mesh,
  MeshBasicMaterial,
  MeshPhysicalMaterial,
  PerspectiveCamera,
  PMREMGenerator,
  Scene,
  SphereGeometry,
  Timer,
  TorusGeometry,
  WebGLRenderer
} from 'three'
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js'
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'

const props = defineProps({
  yaw: { type: Number, default: 0 },
  pitch: { type: Number, default: 0 },
  roll: { type: Number, default: 0 },
  showOverlay: { type: Boolean, default: true }
})

const containerRef = ref<HTMLDivElement>()
const canvasRef = ref<HTMLCanvasElement>()

let scene: Scene
let camera: PerspectiveCamera
let renderer: WebGLRenderer
let yawGroup: Group
let pitchGroup: Group
let rollGroup: Group
let payloadMaterial: MeshPhysicalMaterial
let frontArrowMaterial: MeshBasicMaterial
let markMaterial: MeshBasicMaterial
let yawRingMaterial: MeshBasicMaterial
let pitchRingMaterial: MeshBasicMaterial
let rollRingMaterial: MeshBasicMaterial
let baseMaterial: MeshBasicMaterial
let northMaterial: MeshBasicMaterial
let hemiLight: HemisphereLight
let directionalLight: DirectionalLight
let controls: OrbitControls
let pmrem: PMREMGenerator
let timer: Timer
let animationId: number

// 三轴万向节模型（替代球体）：yaw/pitch/roll 三环嵌套 + 中心载荷箱体。
// 环为细线几何（信号色实色，亮暗背景均清晰）；箱体非对称，姿态变化一目了然。
// 数值语义与旧球体完全一致：yawGroup→Y、pitchGroup→Z(负)、rollGroup→X。
const PALETTES = {
  light: {
    background: 0xf4f6f8,
    payload: 0x3d4a58, // 箱体（深灰蓝，亮背景清晰）
    mark: 0x2a3a4a, // 环上标记点（深色，亮背景可见）
    yawRing: 0x5c7cba,
    pitchRing: 0x3e7c55,
    rollRing: 0x8f6a20,
    frontArrow: 0x5c7cba,
    base: 0xcfd5dd,
    north: 0x8f6a20
  },
  dark: {
    background: 0x0e1318,
    payload: 0xc8d0d8, // 箱体（浅灰，暗背景清晰）
    mark: 0xf0f3f6, // 标记点（白，暗背景可见）
    yawRing: 0x8aa0d8,
    pitchRing: 0x7fb08e,
    rollRing: 0xc9a75f,
    frontArrow: 0x8aa0d8,
    base: 0x52626e,
    north: 0xc9a75f
  }
} as const

// 姿态平滑插值状态：cur 当前渲染值 / tgt 目标值（来自 props）
const cur = { yaw: 0, pitch: 0, roll: 0 }
const tgt = { yaw: 0, pitch: 0, roll: 0 }

const formatAngle = (angle: number) => angle.toFixed(1)

const isDarkTheme = () => document.documentElement.dataset.theme === 'dark'

const applyThemeColors = () => {
  if (!scene) return
  const dark = isDarkTheme()
  const palette = dark ? PALETTES.dark : PALETTES.light

  scene.background = new Color(palette.background)

  if (payloadMaterial) {
    payloadMaterial.color.set(palette.payload)
    payloadMaterial.opacity = dark ? 0.95 : 0.92
  }
  if (frontArrowMaterial) frontArrowMaterial.color.set(palette.frontArrow)
  if (markMaterial) markMaterial.color.set(palette.mark)
  if (yawRingMaterial) yawRingMaterial.color.set(palette.yawRing)
  if (pitchRingMaterial) pitchRingMaterial.color.set(palette.pitchRing)
  if (rollRingMaterial) rollRingMaterial.color.set(palette.rollRing)
  if (baseMaterial) baseMaterial.color.set(palette.base)
  if (northMaterial) northMaterial.color.set(palette.north)

  if (hemiLight) hemiLight.intensity = dark ? 0.55 : 0.7
  if (directionalLight) directionalLight.intensity = dark ? 0.85 : 0.9
}

let themeObserver: MutationObserver | null = null

/** 在指定环上放置一个高对比标记点，让环的自身旋转可见（对称环的旋转不可辨）。 */
const addRingMark = (
  parent: Group,
  material: MeshBasicMaterial,
  radius: number,
  axis: 'x' | 'y' | 'z'
) => {
  const mark = new Mesh(new SphereGeometry(0.035, 10, 8), material)
  mark.position[axis] = radius
  parent.add(mark)
}

const initThree = () => {
  if (!canvasRef.value || !containerRef.value) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight
  const dark = isDarkTheme()
  const palette = dark ? PALETTES.dark : PALETTES.light

  // Scene
  scene = new Scene()
  scene.background = new Color(palette.background)

  // Camera - viewer looking at the gimbal from front
  camera = new PerspectiveCamera(45, width / height, 0.1, 1000)
  camera.position.set(0, 0, 5)
  camera.lookAt(0, 0, 0)

  // Renderer
  renderer = new WebGLRenderer({
    canvas: canvasRef.value,
    antialias: true,
    alpha: true
  })
  renderer.setSize(width, height)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))

  // 环境反射：RoomEnvironment PMREM —— 光栅化下的"光追观感"近似，
  // 载荷箱体获得真实高光与反射
  pmrem = new PMREMGenerator(renderer)
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture

  // ============ 三轴万向节（嵌套旋转 = 云台机械结构） ============

  // 环上标记点材质：高对比色，让对称环的自身旋转可见
  markMaterial = new MeshBasicMaterial({ color: palette.mark })

  // Yaw 组（最外，绕垂直轴 Y 水平旋转）
  yawGroup = new Group()
  scene.add(yawGroup)

  yawRingMaterial = new MeshBasicMaterial({ color: palette.yawRing })
  const yawRingGeometry = new TorusGeometry(1.15, 0.025, 12, 72)
  const yawRing = new Mesh(yawRingGeometry, yawRingMaterial)
  yawRing.rotation.x = Math.PI / 2 // XZ 平面（水平环）
  yawGroup.add(yawRing)
  addRingMark(yawGroup, markMaterial, 1.15, 'x')

  // Pitch 组（中层，绕视线轴 Z 旋转）
  pitchGroup = new Group()
  yawGroup.add(pitchGroup)

  pitchRingMaterial = new MeshBasicMaterial({ color: palette.pitchRing })
  const pitchRingGeometry = new TorusGeometry(0.85, 0.02, 12, 64)
  const pitchRing = new Mesh(pitchRingGeometry, pitchRingMaterial)
  pitchGroup.add(pitchRing)
  addRingMark(pitchGroup, markMaterial, 0.85, 'x')

  // Roll 组（最内，绕水平轴 X 旋转）
  rollGroup = new Group()
  pitchGroup.add(rollGroup)

  rollRingMaterial = new MeshBasicMaterial({ color: palette.rollRing })
  const rollRingGeometry = new TorusGeometry(0.55, 0.015, 12, 48)
  const rollRing = new Mesh(rollRingGeometry, rollRingMaterial)
  rollRing.rotation.y = Math.PI / 2 // YZ 平面（⊥X）
  rollGroup.add(rollRing)
  addRingMark(rollGroup, markMaterial, 0.55, 'y')

  // 中心载荷箱体（传感器/相机语义）：物理材质 + 环境反射，非对称带前向箭头与顶盘
  payloadMaterial = new MeshPhysicalMaterial({
    color: palette.payload,
    roughness: 0.4,
    metalness: 0.1,
    clearcoat: 0.4,
    clearcoatRoughness: 0.4,
    envMapIntensity: 0.7,
    transparent: true,
    opacity: dark ? 0.95 : 0.92
  })
  const payload = new Mesh(new BoxGeometry(0.45, 0.3, 0.5), payloadMaterial)
  rollGroup.add(payload)

  // 前端箭头（+Z 局部 = 云台前方，蓝）：箱体朝向的直观指示
  frontArrowMaterial = new MeshBasicMaterial({ color: palette.frontArrow })
  const frontArrow = new Mesh(new ConeGeometry(0.06, 0.18, 12), frontArrowMaterial)
  frontArrow.rotation.x = Math.PI / 2 // 尖端朝 +Z
  frontArrow.position.set(0, 0, 0.34)
  rollGroup.add(frontArrow)

  // 顶部标记盘（区分箱体顶面，roll 自转可见）
  const topPlate = new Mesh(new BoxGeometry(0.14, 0.02, 0.14), markMaterial)
  topPlate.position.set(0, 0.16, 0)
  rollGroup.add(topPlate)

  // ============ 固定底座（世界参照，不随姿态旋转） ============

  baseMaterial = new MeshBasicMaterial({
    color: palette.base,
    transparent: true,
    opacity: dark ? 0.55 : 0.6
  })
  const baseGeometry = new TorusGeometry(1.32, 0.012, 8, 72)
  const baseRing = new Mesh(baseGeometry, baseMaterial)
  baseRing.rotation.x = Math.PI / 2
  scene.add(baseRing)

  // 底座四向刻度：N（指北，yaw=0 初始方向）用琥珀强调，其余淡线色
  northMaterial = new MeshBasicMaterial({ color: palette.north })
  const tickGeometry = new BoxGeometry(0.035, 0.1, 0.035)
  const north = new Mesh(tickGeometry, northMaterial)
  north.position.set(0, 0, -1.32)
  scene.add(north)
  for (const [x, z] of [
    [1.32, 0],
    [-1.32, 0],
    [0, 1.32]
  ]) {
    const tick = new Mesh(tickGeometry, baseMaterial)
    tick.position.set(x, 0, z)
    scene.add(tick)
  }

  // ============ 光照与环境 ============
  hemiLight = new HemisphereLight(0xffffff, 0x1c2329, dark ? 0.55 : 0.7)
  scene.add(hemiLight)

  directionalLight = new DirectionalLight(0xffffff, dark ? 0.85 : 0.9)
  directionalLight.position.set(5, 5, 5)
  scene.add(directionalLight)

  // ============ 观察视角（仅旋转相机，不改姿态语义） ============
  controls = new OrbitControls(camera, renderer.domElement)
  controls.enableDamping = true
  controls.dampingFactor = 0.08
  controls.enablePan = false
  controls.minDistance = 2.5
  controls.maxDistance = 9
  controls.maxPolarAngle = Math.PI * 0.85
  controls.update()

  timer = new Timer()

  // Watch theme changes
  themeObserver = new MutationObserver(() => applyThemeColors())
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })

  // 初始姿态：从当前值静止开始（不播放开场动画）
  cur.yaw = props.yaw
  cur.pitch = props.pitch
  cur.roll = props.roll
  tgt.yaw = props.yaw
  tgt.pitch = props.pitch
  tgt.roll = props.roll
  applyAttitude()

  animate()
}

const applyAttitude = () => {
  // 嵌套万向节：与旧球体 rotation.set(roll, yaw, -pitch, 'YZX') 等价的分解
  yawGroup.rotation.y = MathUtils.degToRad(cur.yaw)
  pitchGroup.rotation.z = -MathUtils.degToRad(cur.pitch)
  rollGroup.rotation.x = MathUtils.degToRad(cur.roll)
}

const animate = () => {
  animationId = requestAnimationFrame(animate)
  timer.update()
  const dt = Math.min(timer.getDelta(), 0.1)
  // 指数缓动：约 0.3s 收敛到目标，姿态变化平滑不跳变
  const k = 1 - Math.exp(-dt * 5)
  cur.yaw += (tgt.yaw - cur.yaw) * k
  cur.pitch += (tgt.pitch - cur.pitch) * k
  cur.roll += (tgt.roll - cur.roll) * k
  applyAttitude()
  controls.update()
  renderer.render(scene, camera)
}

const updateTargets = () => {
  tgt.yaw = props.yaw
  tgt.pitch = props.pitch
  tgt.roll = props.roll
}

const resetView = () => {
  if (!camera || !controls) return
  camera.position.set(0, 0, 5)
  controls.target.set(0, 0, 0)
  controls.update()
}

const handleResize = () => {
  if (!containerRef.value || !camera || !renderer) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight

  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)
  controls.update()
}

onMounted(() => {
  initThree()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  if (themeObserver) {
    themeObserver.disconnect()
    themeObserver = null
  }
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  controls?.dispose()
  pmrem?.dispose()
  renderer?.dispose()
})

watch([() => props.yaw, () => props.pitch, () => props.roll], updateTargets, { immediate: true })
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;

.attitude-ball {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 300px;
  border-radius: var(--radius);
  overflow: hidden;

  canvas {
    display: block;
    width: 100%;
    height: 100%;
  }
}

/* 重置视角按钮：幽灵样式，悬浮于球左上角，不遮挡数值 overlay */
.reset-view {
  position: absolute;
  top: var(--space-3);
  left: var(--space-3);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 30px;
  height: 30px;
  border: 1px solid var(--line);
  border-radius: var(--radius-xs);
  background: var(--surface-card);
  color: var(--text-soft);
  cursor: pointer;
  transition:
    transform var(--duration-fast) ease,
    border-color var(--duration-fast) ease,
    background var(--duration-fast) ease;

  &:hover {
    transform: translateY(-1px);
    border-color: var(--line-strong);
    color: var(--text);
  }

  &:active {
    transform: translateY(1px) scale(0.975);
  }
}

.attitude-overlay {
  position: absolute;
  top: var(--space-3);
  right: var(--space-3);
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-2);
  pointer-events: none;
}

.attitude-label {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  min-width: 140px;
  padding: var(--space-2) var(--space-3);
  background: var(--surface-card);
  border: 1px solid var(--line);
  border-radius: var(--radius-sm);

  .label {
    color: var(--text-faint);
    font-family: var(--mono);
    font-size: var(--text-sm);
    font-weight: var(--weight-medium);
    text-transform: uppercase;
    letter-spacing: 0;
  }

  strong {
    color: var(--text);
    font-family: var(--mono);
    font-size: var(--text-base);
    font-weight: var(--weight-semibold);
  }

  &.yaw {
    border-left: 3px solid var(--signal-blue);
  }

  &.pitch {
    border-left: 3px solid var(--signal-green);
  }

  &.roll {
    border-left: 3px solid var(--signal-amber);
  }
}

@media (max-width: 768px) {
  .attitude-overlay {
    left: var(--space-3);
    right: var(--space-3);
    top: var(--space-3);
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .attitude-label {
    min-width: 0;
    flex-direction: column;
    align-items: flex-start;
    gap: var(--space-1);
    padding: var(--space-2);

    strong {
      font-size: var(--text-sm);
    }
  }
}
</style>
