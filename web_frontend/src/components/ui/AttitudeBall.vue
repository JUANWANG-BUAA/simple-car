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
import * as THREE from 'three'

const props = defineProps({
  yaw: { type: Number, default: 0 },
  pitch: { type: Number, default: 0 },
  roll: { type: Number, default: 0 }
})

const containerRef = ref<HTMLDivElement>()
const canvasRef = ref<HTMLCanvasElement>()

let scene: THREE.Scene
let camera: THREE.PerspectiveCamera
let renderer: THREE.WebGLRenderer
let sphere: THREE.Mesh
let axesGroup: THREE.Group
let animationId: number

const formatAngle = (angle: number) => angle.toFixed(1)

const initThree = () => {
  if (!canvasRef.value || !containerRef.value) return

  const width = containerRef.value.clientWidth
  const height = containerRef.value.clientHeight

  // Scene
  scene = new THREE.Scene()
  scene.background = new THREE.Color(0xfaf9f5)

  // Camera - viewer looking at the sphere from front
  camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 1000)
  camera.position.set(0, 0, 5)
  camera.lookAt(0, 0, 0)

  // Renderer
  renderer = new THREE.WebGLRenderer({
    canvas: canvasRef.value,
    antialias: true,
    alpha: true
  })
  renderer.setSize(width, height)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))

  // Sphere (vehicle body)
  const sphereGeometry = new THREE.SphereGeometry(1, 32, 32)
  const sphereMaterial = new THREE.MeshPhongMaterial({
    color: 0xc56a4a,
    shininess: 30,
    transparent: true,
    opacity: 0.8
  })
  sphere = new THREE.Mesh(sphereGeometry, sphereMaterial)
  scene.add(sphere)

  // Wireframe overlay
  const wireframeGeometry = new THREE.SphereGeometry(1.01, 16, 16)
  const wireframeMaterial = new THREE.MeshBasicMaterial({
    color: 0x8a8880,
    wireframe: true,
    transparent: true,
    opacity: 0.3
  })
  const wireframe = new THREE.Mesh(wireframeGeometry, wireframeMaterial)
  sphere.add(wireframe)

  // Axes group attached to sphere
  axesGroup = new THREE.Group()
  sphere.add(axesGroup)

  // Roll axis (X) - Red, horizontal left-right
  const rollAxisGeometry = new THREE.CylinderGeometry(0.02, 0.02, 2.5, 8)
  const rollAxisMaterial = new THREE.MeshBasicMaterial({ color: 0xe74c3c })
  const rollAxis = new THREE.Mesh(rollAxisGeometry, rollAxisMaterial)
  rollAxis.rotation.z = Math.PI / 2
  axesGroup.add(rollAxis)

  const rollArrowGeometry = new THREE.ConeGeometry(0.08, 0.2, 8)
  const rollArrow = new THREE.Mesh(rollArrowGeometry, rollAxisMaterial)
  rollArrow.position.x = 1.35
  rollArrow.rotation.z = -Math.PI / 2
  axesGroup.add(rollArrow)

  // Yaw axis (Y) - Blue, vertical up-down
  const yawAxisGeometry = new THREE.CylinderGeometry(0.02, 0.02, 2.5, 8)
  const yawAxisMaterial = new THREE.MeshBasicMaterial({ color: 0x3498db })
  const yawAxis = new THREE.Mesh(yawAxisGeometry, yawAxisMaterial)
  axesGroup.add(yawAxis)

  const yawArrowGeometry = new THREE.ConeGeometry(0.08, 0.2, 8)
  const yawArrow = new THREE.Mesh(yawArrowGeometry, yawAxisMaterial)
  yawArrow.position.y = 1.35
  axesGroup.add(yawArrow)

  // Pitch axis (Z) - Green, pointing into screen (away from viewer)
  const pitchAxisGeometry = new THREE.CylinderGeometry(0.02, 0.02, 2.5, 8)
  const pitchAxisMaterial = new THREE.MeshBasicMaterial({ color: 0x27ae60 })
  const pitchAxis = new THREE.Mesh(pitchAxisGeometry, pitchAxisMaterial)
  pitchAxis.rotation.x = Math.PI / 2
  axesGroup.add(pitchAxis)

  const pitchArrowGeometry = new THREE.ConeGeometry(0.08, 0.2, 8)
  const pitchArrow = new THREE.Mesh(pitchArrowGeometry, pitchAxisMaterial)
  pitchArrow.position.z = 1.35
  pitchArrow.rotation.x = -Math.PI / 2
  axesGroup.add(pitchArrow)

  // Lights
  const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
  scene.add(ambientLight)

  const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8)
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
  const yawRad = THREE.MathUtils.degToRad(props.yaw)
  const pitchRad = THREE.MathUtils.degToRad(props.pitch)
  const rollRad = THREE.MathUtils.degToRad(props.roll)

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
  display: flex;
  flex-direction: column;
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
  background: rgba(250, 249, 245, 0.95);
  border: 1px solid var(--separator);
  border-radius: var(--radius-md);
  backdrop-filter: blur(8px);

  .label {
    color: var(--text-tertiary);
    font-family: var(--font-sans);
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
    border-left: 3px solid #3498db;
  }

  &.pitch {
    border-left: 3px solid #27ae60;
  }

  &.roll {
    border-left: 3px solid #e74c3c;
  }
}
</style>
