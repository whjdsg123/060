import { createRouter, createWebHistory } from 'vue-router'
import Dashboard from '@/views/Dashboard.vue'
import Prediction from '@/views/Prediction.vue'
import Optimization from '@/views/Optimization.vue'
import Simulation from '@/views/Simulation.vue'
import DataManagement from '@/views/DataManagement.vue'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
    meta: {
      title: '仪表盘',
      icon: 'DataAnalysis'
    }
  },
  {
    path: '/prediction',
    name: 'Prediction',
    component: Prediction,
    meta: {
      title: '流量预测',
      icon: 'TrendCharts'
    }
  },
  {
    path: '/optimization',
    name: 'Optimization',
    component: Optimization,
    meta: {
      title: '配时优化',
      icon: 'SetUp'
    }
  },
  {
    path: '/simulation',
    name: 'Simulation',
    component: Simulation,
    meta: {
      title: '模拟仿真',
      icon: 'VideoPlay'
    }
  },
  {
    path: '/data',
    name: 'DataManagement',
    component: DataManagement,
    meta: {
      title: '数据管理',
      icon: 'FolderOpened'
    }
  }
]

const router = createRouter({
  history: createWebHistory(process.env.BASE_URL),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 交通流量优化系统` : '交通流量优化系统'
  next()
})

export default router
