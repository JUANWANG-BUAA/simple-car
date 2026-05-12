<template>
  <div class="attitude-ball" ref="containerRef">
    <canvas ref="canvasRef"></canvas>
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
  AmbientLight,
  Color,
  ConeGeometry,
  CylinderGeometry,
  Group,
  MathUtils,
  Mesh,
  MeshBasicMaterial,
  MeshPhongMaterial,
  PerspectiveCamera,
  Scene,
  SphereGeometry,
  WebGLRenderer,
  DirectionalLight
} from 'three'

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
let sphere: Mesh
let sphereMaterial: MeshPhongMaterial
let wireframeMaterial: MeshBasicMaterial
let axesGroup: Group
let ambientLight: AmbientLight
let directionalLight: DirectionalLight
let animationId: number

const lightBg = 0xfafafa
const darkBg = 0x111827
const lightSphere = 0x374151
const darkSphere = 0xe5e7eb
const lightWire = 0x9ca3af
const darkWire = 0x4b5563

const formatAngle = (angle: number) => angle.toFixed(1)

const isDarkTheme = () => document.documentElement.dataset.theme === 'dark'

const applyThemeColors = () => {
  if (!scene) return
  const dark = isDarkTheme()

  scene.background = new Color(dark ? darkBg : lightBg)

  if (sphereMaterial) {
    sphereMaterial.color.set(dark ? darkSphere : lightSphere)
    sphereMaterial.opacity = dark ? 0.78 : 0.72
  }

  if (wireframeMaterial) {
    wireframeMaterial.color.set(dark ? darkWire : lightWire)
    wireframeMaterial.opacity = dark ? 0.22 : 0.18
  }

  if (ambientLight) {
    ambientLight.intensity = dark ? 0.35 : 0.6
  }

  if (directionalLight) {
    directionalLight.intensity = dark ? 0.5 : 0.8
  }
}

let themeObserver: MutationObserver | null = null

const initThree = () => {
  if (!canvasRef.value || !containerRef.value) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight
  const dark = isDarkTheme()

  // Scene
  scene = new Scene()
  scene.background = new Color(dark ? darkBg : lightBg)

  // Camera - viewer looking at the sphere from front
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

  // Low-noise attitude reference body.
  const sphereGeometry = new SphereGeometry(1, 40, 28)
  sphereMaterial = new MeshPhongMaterial({
    color: dark ? darkSphere : lightSphere,
    shininess: 18,
    transparent: true,
    opacity: dark ? 0.78 : 0.72
  })
  sphere = new Mesh(sphereGeometry, sphereMaterial)
  scene.add(sphere)

  // Wireframe overlay
  const wireframeGeometry = new SphereGeometry(1.01, 16, 16)
  wireframeMaterial = new MeshBasicMaterial({
    color: dark ? darkWire : lightWire,
    wireframe: true,
    transparent: true,
    opacity: dark ? 0.22 : 0.18
  })
  const wireframe = new Mesh(wireframeGeometry, wireframeMaterial)
  sphere.add(wireframe)

  // Axes group attached to sphere
  axesGroup = new Group()
  sphere.add(axesGroup)

  // Roll axis (X) - warning amber, horizontal left-right
  const rollAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const rollAxisMaterial = new MeshBasicMaterial({ color: 0xb98543 })
  const rollAxis = new Mesh(rollAxisGeometry, rollAxisMaterial)
  rollAxis.rotation.z = Math.PI / 2
  axesGroup.add(rollAxis)

  const rollArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const rollArrow = new Mesh(rollArrowGeometry, rollAxisMaterial)
  rollArrow.position.x = 1.35
  rollArrow.rotation.z = -Math.PI / 2
  axesGroup.add(rollArrow)

  // Yaw axis (Y) - signal blue, vertical up-down
  const yawAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const yawAxisMaterial = new MeshBasicMaterial({ color: 0x657f9d })
  const yawAxis = new Mesh(yawAxisGeometry, yawAxisMaterial)
  axesGroup.add(yawAxis)

  const yawArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const yawArrow = new Mesh(yawArrowGeometry, yawAxisMaterial)
  yawArrow.position.y = 1.35
  axesGroup.add(yawArrow)

  // Pitch axis (Z) - signal green, pointing into screen
  const pitchAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const pitchAxisMaterial = new MeshBasicMaterial({ color: 0x6f7d59 })
  const pitchAxis = new Mesh(pitchAxisGeometry, pitchAxisMaterial)
  pitchAxis.rotation.x = Math.PI / 2
  axesGroup.add(pitchAxis)

  const pitchArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const pitchArrow = new Mesh(pitchArrowGeometry, pitchAxisMaterial)
  pitchArrow.position.z = 1.35
  pitchArrow.rotation.x = -Math.PI / 2
  axesGroup.add(pitchArrow)

  // Lights
  ambientLight = new AmbientLight(0xffffff, dark ? 0.35 : 0.6)
  scene.add(ambientLight)

  directionalLight = new DirectionalLight(0xffffff, dark ? 0.5 : 0.8)
  directionalLight.position.set(5, 5, 5)
  scene.add(directionalLight)

  // Watch theme changes
  themeObserver = new MutationObserver(() => applyThemeColors())
  themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] })

  // Apply initial rotation immediately so the sphere doesn't flash at (0,0,0)
  updateAttitude()

  // Start animation
  animate()
}

const animate = () => {
  animationId = requestAnimationFrame(animate)
  renderer.render(scene, camera)
}

const updateAttitude = () => {
  if (!sphere) return

  // Convert degrees to radians
  const yawRad = MathUtils.degToRad(props.yaw)
  const pitchRad = MathUtils.degToRad(props.pitch)
  const rollRad = MathUtils.degToRad(props.roll)

  // Coordinate system from viewer perspective:
  // - X axis (Red): Roll, horizontal left-right
  // - Y axis (Blue): Yaw, vertical up-down
  // - Z axis (Green): Pitch, pointing into screen (away from viewer)
  //
  // Rotation convention:
  // - Yaw: rotation around Y axis (vertical)
  // - Pitch: rotation around Z axis, positive = nose down
  // - Roll: rotation around X axis (horizontal)
  //
  // Apply rotations in order: Yaw -> Pitch -> Roll
  sphere.rotation.set(rollRad, yawRad, -pitchRad, 'YZX')
}

const handleResize = () => {
  if (!containerRef.value || !camera || !renderer) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight

  camera.aspect = width / height
  camera.updateProjectionMatrix()
  renderer.setSize(width, height)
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
  if (renderer) {
    renderer.dispose()
  }
})

watch([() => props.yaw, () => props.pitch, () => props.roll], updateAttitude, { immediate: true })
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
    font-size: 11px;
    font-weight: var(--weight-medium);
    text-transform: uppercase;
    letter-spacing: 0.08em;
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
