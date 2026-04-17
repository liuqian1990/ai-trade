import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/',
      name: 'overview',
      component: () => import('@/views/OverviewView.vue'),
    },
    {
      path: '/trade',
      name: 'trade',
      component: () => import('@/views/TradeAnalysisView.vue'),
    },
    {
      path: '/risk',
      name: 'risk',
      component: () => import('@/views/RiskAnalysisView.vue'),
    },
    {
      path: '/live',
      name: 'live',
      component: () => import('@/views/LiveMonitorView.vue'),
    },
  ],
})

export default router
