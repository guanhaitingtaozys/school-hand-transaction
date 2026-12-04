<template>
  <div class="min-h-screen flex flex-col bg-[#faf9f6]">
    <Navbar />
    <main class="flex-1 relative">
      <router-view v-slot="{ Component }">
        <transition name="page" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>
    <footer class="relative bg-white border-t border-gray-100">
      <div class="max-w-7xl mx-auto px-6 py-8">
        <div class="flex flex-col md:flex-row items-center justify-between gap-4">
          <div class="flex items-center gap-2 text-sm text-gray-500">
            <span class="w-8 h-8 rounded-lg bg-brand-50 flex items-center justify-center text-brand-600 font-bold">🎓</span>
            <span>© 2026 校园二手 · 让闲置流转</span>
          </div>
          <div class="flex items-center gap-6 text-xs text-gray-400">
            <span>Web 程序设计课程设计</span>
            <span>|</span>
            <span>校园二手交易平台</span>
          </div>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import Navbar from './components/Navbar.vue'
</script>

<style>
.page-enter-active {
  animation: fadeIn 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

.page-leave-active {
  animation: fadeIn 0.15s cubic-bezier(0.22, 1, 0.36, 1) reverse;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(8px); }
  to { opacity: 1; transform: translateY(0); }
}
</style>
