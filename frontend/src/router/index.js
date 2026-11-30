import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import DashboardView from '../views/DashboardView.vue'
import SimulatorView from '../views/SimulatorView.vue'
import { authState, initSession } from '../services/api.js'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', component: LoginView, meta: { guestOnly: true } },
    { path: '/dashboard', component: DashboardView, meta: { requiresAuth: true } },
    { path: '/simulator', component: SimulatorView, meta: { requiresAuth: true } },
    { path: '/:pathMatch(.*)*', redirect: '/login' },
  ],
})

// Penjagaan rute privat dan publik berdasarkan status sesi backend
router.beforeEach(async (to, from, next) => {
  if (!authState.isReady) {
    await initSession().catch(() => {})
  }

  if (to.meta.requiresAuth && !authState.authenticated) {
    next('/login')
  } else if (to.meta.guestOnly && authState.authenticated) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
