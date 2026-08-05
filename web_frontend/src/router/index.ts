import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

interface RouteMeta {
  title: string
  shortTitle?: string
  icon: string
}

const viewLoaders = {
  DashboardView: () => import('../views/DashboardView.vue'),
  GimbalView: () => import('../views/GimbalView.vue'),
  LiftView: () => import('../views/LiftView.vue'),
  ChassisView: () => import('../views/ChassisView.vue'),
  SensorView: () => import('../views/SensorView.vue'),
  SequenceManageView: () => import('../views/SequenceManageView.vue'),
  LogsView: () => import('../views/LogsView.vue'),
  LogStreamView: () => import('../views/LogStreamView.vue')
}

const routes: Array<RouteRecordRaw & { meta: RouteMeta }> = [
  {
    path: '/',
    name: 'dashboard',
    component: viewLoaders.DashboardView,
    meta: { title: '总览', shortTitle: '总览', icon: 'dashboard' }
  },
  {
    path: '/gimbal',
    name: 'gimbal',
    component: viewLoaders.GimbalView,
    meta: { title: '云台控制', shortTitle: '云台', icon: 'gimbal' }
  },
  {
    path: '/lift',
    name: 'lift',
    component: viewLoaders.LiftView,
    meta: { title: '升降控制', shortTitle: '升降', icon: 'lift' }
  },
  {
    path: '/chassis',
    name: 'chassis',
    component: viewLoaders.ChassisView,
    meta: { title: '底盘控制', shortTitle: '底盘', icon: 'chassis' }
  },
  {
    path: '/sensors',
    name: 'sensors',
    component: viewLoaders.SensorView,
    meta: { title: '传感器', shortTitle: '传感器', icon: 'sensors' }
  },
  {
    path: '/sequence',
    name: 'sequence',
    component: viewLoaders.SequenceManageView,
    meta: { title: '序列管理', shortTitle: '序列', icon: 'sequence' }
  },
  {
    path: '/logs',
    name: 'logs',
    component: viewLoaders.LogsView,
    meta: { title: '日志浏览', shortTitle: '日志', icon: 'logs' }
  },
  {
    path: '/log-stream',
    name: 'log-stream',
    component: viewLoaders.LogStreamView,
    meta: { title: '实时日志', shortTitle: '终端', icon: 'terminal' }
  },
  {
    // 未匹配路径回退到总览页，避免渲染空白 main
    path: '/:pathMatch(.*)*',
    redirect: '/',
    meta: { title: '总览', shortTitle: '总览', icon: 'dashboard' }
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
