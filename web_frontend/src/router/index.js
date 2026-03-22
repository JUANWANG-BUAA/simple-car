import { createRouter, createWebHistory } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import GimbalView from '../views/GimbalView.vue'
import LiftView from '../views/LiftView.vue'
import ChassisView from '../views/ChassisView.vue'
import SequenceView from '../views/SequenceView.vue'
import SequenceEditorView from '../views/SequenceEditorView.vue'
import LogsView from '../views/LogsView.vue'
import SensorView from '../views/SensorView.vue'
import LogStreamView from '../views/LogStreamView.vue'

const routes = [
  {
    path: '/',
    name: 'dashboard',
    component: DashboardView,
    meta: { title: '总览', icon: '📊' }
  },
  {
    path: '/gimbal',
    name: 'gimbal',
    component: GimbalView,
    meta: { title: '云台控制', icon: '🎥' }
  },
  {
    path: '/lift',
    name: 'lift',
    component: LiftView,
    meta: { title: '升降控制', icon: '⬆️' }
  },
  {
    path: '/chassis',
    name: 'chassis',
    component: ChassisView,
    meta: { title: '底盘控制', icon: '🚗' }
  },
  {
    path: '/sensors',
    name: 'sensors',
    component: SensorView,
    meta: { title: '传感器', icon: '📡' }
  },
  {
    path: '/sequence',
    name: 'sequence',
    component: SequenceView,
    meta: { title: '序列执行', icon: '▶️' }
  },
  {
    path: '/sequence-editor',
    name: 'sequence-editor',
    component: SequenceEditorView,
    meta: { title: '序列编辑', icon: '📝' }
  },
  {
    path: '/logs',
    name: 'logs',
    component: LogsView,
    meta: { title: '日志查看', icon: '📜' }
  },
  {
    path: '/log-stream',
    name: 'log-stream',
    component: LogStreamView,
    meta: { title: '实时日志', icon: '📺' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
