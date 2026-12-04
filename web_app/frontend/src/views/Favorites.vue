<template>
  <div class="max-w-6xl mx-auto px-4 py-8">
    <h2 class="font-display font-bold text-xl text-gray-900 mb-6 flex items-center gap-2">
      <span class="w-9 h-9 rounded-xl bg-accent-50 flex items-center justify-center text-accent-500">❤️</span>
      我的收藏
    </h2>
    <div v-if="favorites.length" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
      <ProductCard v-for="p in favorites" :key="p.id" :product="p" />
    </div>
    <div v-else class="text-center py-24 text-gray-400">
      <div class="text-5xl mb-4 animate-float">🤍</div>
      <p class="font-medium">暂无收藏</p>
      <p class="text-sm mt-1">浏览商品时点击收藏即可</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import ProductCard from '../components/ProductCard.vue'

const API = 'http://localhost:5000/api'
const favorites = ref([])

onMounted(async () => {
  const token = localStorage.getItem('token')
  const res = await axios.get(`${API}/favorites`, { headers: { Authorization: `Bearer ${token}` } })
  favorites.value = res.data
})
</script>
