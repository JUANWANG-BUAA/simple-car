<template>
  <div class="attitude-ball" ref="containerRef">
    <canvas ref="canvasRef"></canvas>
    <div class="attitude-overlay">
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
  roll: { type: Number, default: 0 }
})

const containerRef = ref<HTMLDivElement>()
const canvasRef = ref<HTMLCanvasElement>()

let scene: Scene
let camera: PerspectiveCamera
let renderer: WebGLRenderer
let sphere: Mesh
let axesGroup: Group
let animationId: number

const formatAngle = (angle: number) => angle.toFixed(1)

const initThree = () => {
  if (!canvasRef.value || !containerRef.value) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight

  // Scene
  scene = new Scene()
  scene.background = new Color(0xfaf9f5)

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
  const sphereMaterial = new MeshPhongMaterial({
    color: 0xc56a4a,
    shininess: 18,
    transparent: true,
    opacity: 0.72
  })
  sphere = new Mesh(sphereGeometry, sphereMaterial)
  scene.add(sphere)

  // Wireframe overlay
  const wireframeGeometry = new SphereGeometry(1.01, 16, 16)
  const wireframeMaterial = new MeshBasicMaterial({
    color: 0x8a8880,
    wireframe: true,
    transparent: true,
    opacity: 0.18
  })
  const wireframe = new Mesh(wireframeGeometry, wireframeMaterial)
  sphere.add(wireframe)

  // Axes group attached to sphere
  axesGroup = new Group()
  sphere.add(axesGroup)

  // Roll axis (X) - warning amber, horizontal left-right
  const rollAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const rollAxisMaterial = new MeshBasicMaterial({ color: 0xc27a2d })
  const rollAxis = new Mesh(rollAxisGeometry, rollAxisMaterial)
  rollAxis.rotation.z = Math.PI / 2
  axesGroup.add(rollAxis)

  const rollArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const rollArrow = new Mesh(rollArrowGeometry, rollAxisMaterial)
  rollArrow.position.x = 1.35
  rollArrow.rotation.z = -Math.PI / 2
  axesGroup.add(rollArrow)

  // Yaw axis (Y) - muted blue, vertical up-down
  const yawAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const yawAxisMaterial = new MeshBasicMaterial({ color: 0x5a8fb5 })
  const yawAxis = new Mesh(yawAxisGeometry, yawAxisMaterial)
  axesGroup.add(yawAxis)

  const yawArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const yawArrow = new Mesh(yawArrowGeometry, yawAxisMaterial)
  yawArrow.position.y = 1.35
  axesGroup.add(yawArrow)

  // Pitch axis (Z) - muted green, pointing into screen (away from viewer)
  const pitchAxisGeometry = new CylinderGeometry(0.02, 0.02, 2.5, 8)
  const pitchAxisMaterial = new MeshBasicMaterial({ color: 0x5c8a4a })
  const pitchAxis = new Mesh(pitchAxisGeometry, pitchAxisMaterial)
  pitchAxis.rotation.x = Math.PI / 2
  axesGroup.add(pitchAxis)

  const pitchArrowGeometry = new ConeGeometry(0.08, 0.2, 8)
  const pitchArrow = new Mesh(pitchArrowGeometry, pitchAxisMaterial)
  pitchArrow.position.z = 1.35
  pitchArrow.rotation.x = -Math.PI / 2
  axesGroup.add(pitchArrow)

  // Lights
  const ambientLight = new AmbientLight(0xffffff, 0.6)
  scene.add(ambientLight)

  const directionalLight = new DirectionalLight(0xffffff, 0.8)
  directionalLight.position.set(5, 5, 5)
  scene.add(directionalLight)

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
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  if (renderer) {
    renderer.dispose()
  }
})

watch([() => props.yaw, () => props.pitch, () => props.roll], updateAttitude)
</script>

<style scoped lang="scss">
@use '../../styles/design-system.scss' as *;

.attitude-ball {
  position: relative;
  width: 100%;
  height: 100%;
  min-height: 300px;
  border-radius: var(--radius-lg);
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
  background: var(--bg-primary);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);

  .label {
    color: var(--text-tertiary);
    font-family: var(--font-family);
    font-size: var(--text-xs);
    font-weight: var(--weight-semibold);
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  strong {
    color: var(--text-primary);
    font-family: var(--font-mono);
    font-size: var(--text-base);
    font-weight: var(--weight-bold);
  }

  &.yaw {
    border-left: 3px solid var(--accent-blue);
  }

  &.pitch {
    border-left: 3px solid var(--success);
  }

  &.roll {
    border-left: 3px solid var(--warning);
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
