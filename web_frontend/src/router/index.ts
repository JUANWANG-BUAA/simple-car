import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'
import DashboardView from '../views/DashboardView.vue'
import GimbalView from '../views/GimbalView.vue'
import LiftView from '../views/LiftView.vue'
import ChassisView from '../views/ChassisView.vue'
import SensorView from '../views/SensorView.vue'
import SequenceManageView from '../views/SequenceManageView.vue'
import LogsView from '../views/LogsView.vue'
import LogStreamView from '../views/LogStreamView.vue'

interface RouteMeta {
  title: string
  shortTitle?: string
  icon: string
}

const routes: Array<RouteRecordRaw & { meta: RouteMeta }> = [
  {
    path: '/',
    name: 'dashboard',
    component: DashboardView,
    meta: { title: '总览', shortTitle: '总览', icon: '📊' }
  },
  {
    path: '/gimbal',
    name: 'gimbal',
    component: GimbalView,
    meta: { title: '云台控制', shortTitle: '云台', icon: '🎥' }
  },
  {
    path: '/lift',
    name: 'lift',
    component: LiftView,
    meta: { title: '升降控制', shortTitle: '升降', icon: '⬆️' }
  },
  {
    path: '/chassis',
    name: 'chassis',
    component: ChassisView,
    meta: { title: '底盘控制', shortTitle: '底盘', icon: '🚗' }
  },
  {
    path: '/sensors',
    name: 'sensors',
    component: SensorView,
    meta: { title: '传感器', shortTitle: '传感器', icon: '📡' }
  },
  {
    path: '/sequence',
    name: 'sequence',
    component: SequenceManageView,
    meta: { title: '序列管理', shortTitle: '序列', icon: '▶️' }
  },
  {
    path: '/logs',
    name: 'logs',
    component: LogsView,
    meta: { title: '日志浏览', shortTitle: '日志', icon: '📜' }
  },
  {
    path: '/log-stream',
    name: 'log-stream',
    component: LogStreamView,
    meta: { title: '实时日志', shortTitle: '终端', icon: '📺' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

export default router
