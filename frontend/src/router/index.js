import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/', redirect: '/resume' },
  { path: '/resume', component: () => import('../views/ResumeManager.vue'), meta: { title: '简历管理' } },
  { path: '/jd', component: () => import('../views/JDManager.vue'), meta: { title: 'JD管理' } },
  { path: '/matching', component: () => import('../views/MatchingBoard.vue'), meta: { title: '人岗匹配' } },
  { path: '/matching/:id', component: () => import('../views/MatchingDetail.vue'), meta: { title: '匹配详情' } },
  { path: '/interview', component: () => import('../views/InterviewBoard.vue'), meta: { title: '面试题生成' } },
  { path: '/interview/:id', component: () => import('../views/InterviewDetail.vue'), meta: { title: '面试方案详情' } },
  { path: '/settings', component: () => import('../views/Settings.vue'), meta: { title: '系统设置' } },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.afterEach((to) => {
  document.title = `${to.meta.title || ''} - 招聘助手`
})

export default router
