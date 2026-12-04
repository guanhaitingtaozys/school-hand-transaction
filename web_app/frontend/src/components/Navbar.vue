<template>
  <nav class="sticky top-0 z-50 glass-strong">
    <div class="max-w-7xl mx-auto px-4 sm:px-6">
      <div class="flex items-center justify-between h-16">
        <router-link to="/" class="flex items-center gap-2.5 group">
          <div class="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center text-white font-bold text-lg shadow-button group-hover:shadow-button-hover transition-all duration-300">
            <span class="-mt-0.5">🎓</span>
          </div>
          <span class="font-display font-bold text-xl text-gray-900 tracking-tight">
            校园<span class="text-brand-600">二手</span>
          </span>
        </router-link>

        <div class="hidden md:flex items-center gap-1">
          <router-link v-for="link in navLinks" :key="link.to" :to="link.to"
            class="relative px-3.5 py-2 rounded-xl text-sm font-medium transition-all duration-200"
            :class="isActive(link.to)
              ? 'text-brand-700 bg-brand-50'
              : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'"
          >
            {{ link.label }}
            <span v-if="isActive(link.to)" class="absolute bottom-0 left-1/2 -translate-x-1/2 w-5 h-0.5 bg-brand-500 rounded-full" />
          </router-link>
        </div>

        <div class="flex items-center gap-3">
          <template v-if="user">
            <router-link to="/profile" class="btn-primary text-sm px-4 py-2 flex items-center gap-1.5">
              <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/></svg>
              我的
            </router-link>
            <button @click="logout" class="text-xs text-gray-400 hover:text-red-500 transition-colors px-2 py-1 ml-1">
              退出
            </button>
          </template>
          <template v-else>
            <router-link to="/login" class="text-sm font-medium text-gray-600 hover:text-gray-900 px-3 py-2 transition-colors">
              登录
            </router-link>
            <router-link to="/register" class="btn-primary text-sm px-5 py-2">
              注册
            </router-link>
          </template>

          <button @click="mobileOpen = !mobileOpen" class="md:hidden p-2 rounded-lg hover:bg-gray-100 transition-colors">
            <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" :d="mobileOpen ? 'M6 18L18 6M6 6l12 12' : 'M4 6h16M4 12h16M4 18h16'"/></svg>
          </button>
        </div>
      </div>

      <transition name="mobile-menu">
        <div v-if="mobileOpen" class="md:hidden pb-4 space-y-1">
          <router-link v-for="link in navLinks" :key="link.to" :to="link.to" @click="mobileOpen = false"
            class="block px-4 py-2.5 rounded-xl text-sm font-medium transition-colors"
            :class="isActive(link.to) ? 'bg-brand-50 text-brand-700' : 'text-gray-600 hover:bg-gray-50'"
          >{{ link.label }}</router-link>
        </div>
      </transition>
    </div>
  </nav>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter()
const route = useRoute()
const mobileOpen = ref(false)

const user = ref(null)
const isAdmin = ref(false)

watch(() => route.path, () => {
  const u = localStorage.getItem('user')
  user.value = u ? JSON.parse(u) : null
  isAdmin.value = user.value && (user.value.role === 'admin' || user.value.role === 'super_admin')
}, { immediate: true })

const navLinks = computed(() => {
  const base = [
    { to: '/', label: '首页' },
    { to: '/publish', label: '发布' },
  ]
  if (isAdmin.value) {
    base.push({ to: '/admin', label: '后台' })
  }
  return base
})

function isActive(path) {
  if (path === '/') return route.path === '/'
  return route.path.startsWith(path)
}

function logout() {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  user.value = null
  isAdmin.value = false
  mobileOpen.value = false
  router.push('/')
}
</script>

<style scoped>
.mobile-menu-enter-active {
  animation: slideDown 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}
.mobile-menu-leave-active {
  animation: slideDown 0.15s cubic-bezier(0.22, 1, 0.36, 1) reverse;
}
@keyframes slideDown {
  from { opacity: 0; transform: translateY(-8px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
