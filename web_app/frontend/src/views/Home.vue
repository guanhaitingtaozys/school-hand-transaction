<template>
  <div>
    <section class="relative overflow-hidden bg-gradient-to-b from-brand-50/80 via-warm-50/50 to-[#faf9f6] pb-12">
      <div class="absolute inset-0 overflow-hidden pointer-events-none">
        <div class="absolute -top-40 -right-40 w-[600px] h-[600px] rounded-full bg-brand-200/20 blur-3xl animate-float" style="animation-delay:0s" />
        <div class="absolute -bottom-20 -left-20 w-[400px] h-[400px] rounded-full bg-accent-200/15 blur-3xl animate-float" style="animation-delay:3s" />
        <div class="absolute top-1/2 left-1/3 w-[300px] h-[300px] rounded-full bg-warm-300/15 blur-3xl animate-float" style="animation-delay:5s" />
      </div>

      <div class="relative max-w-7xl mx-auto px-4 sm:px-6 pt-10 sm:pt-16 pb-6">
        <div class="text-center max-w-2xl mx-auto">
          <div class="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/80 backdrop-blur border border-brand-100 text-brand-700 text-sm font-medium mb-6 animate-fade-in">
            <span class="w-2 h-2 rounded-full bg-brand-500 animate-pulse-soft"></span>
            安全 · 便捷 · 校园专属
          </div>
          <h1 class="font-display text-4xl sm:text-5xl lg:text-6xl font-extrabold text-gray-900 tracking-tight leading-tight mb-4">
            让每一件<span class="relative inline-block">
              <span class="relative z-10 text-brand-600">二手好物</span>
              <span class="absolute -bottom-1 left-0 right-0 h-3 bg-brand-200/60 -skew-x-2 rounded-full -z-0"></span>
            </span><br />找到新的归宿
          </h1>
          <p class="text-gray-500 text-lg mb-8 max-w-lg mx-auto animate-fade-in" style="animation-delay:0.15s">
            校园二手物品交易平台 · 买卖闲置，让资源流转
          </p>

          <WeatherInline class="animate-fade-in" style="animation-delay:0.3s" />
        </div>
      </div>
    </section>

    <div class="max-w-7xl mx-auto px-4 sm:px-6 -mt-4 pb-8">
      <SearchFilter v-model="filters" :categories="categories" @search="doSearch" />

      <div class="flex flex-col lg:flex-row gap-6">
        <aside class="hidden lg:block w-56 flex-shrink-0">
          <div class="sticky top-24 space-y-5">
            <div class="bg-white rounded-2xl shadow-card p-4">
              <h3 class="font-display font-bold text-sm text-gray-900 mb-3 flex items-center gap-2">
                <svg class="w-4 h-4 text-brand-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 10h16M4 14h16M4 18h16"/></svg>
                商品分类
              </h3>
              <div class="space-y-0.5">
                <button v-for="cat in categories" :key="cat.id" @click="selectCategory(cat.id)"
                  class="w-full flex items-center justify-between px-3 py-2.5 rounded-xl text-sm font-medium transition-all duration-200"
                  :class="filters.category_id === cat.id ? 'bg-brand-50 text-brand-700 shadow-sm' : 'text-gray-600 hover:bg-gray-50 hover:text-gray-900'"
                >
                  <span class="flex items-center gap-2.5">
                    <span class="text-base">{{ catIcons[cat.id] || '📦' }}</span>
                    {{ cat.name }}
                  </span>
                  <span v-if="filters.category_id === cat.id" class="w-1.5 h-1.5 rounded-full bg-brand-500"></span>
                </button>
              </div>
            </div>

            <div class="bg-white rounded-2xl shadow-card p-4">
              <h3 class="font-display font-bold text-sm text-gray-900 mb-3 flex items-center gap-2">
                <svg class="w-4 h-4 text-brand-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 4h13M3 8h9m-9 4h9m5-4v12m0 0l-4-4m4 4l4-4"/></svg>
                排序
              </h3>
              <select v-model="filters.sort_by" @change="doSearch"
                class="w-full input-field text-sm py-2.5">
                <option value="created_at">🕐 最新发布</option>
                <option value="price">💰 价格排序</option>
                <option value="view_count">🔥 最热门</option>
                <option value="credit_score">⭐ 信用优先</option>
              </select>
            </div>
          </div>
        </aside>

        <div class="flex-1 min-w-0">
          <section v-if="user" class="mb-8 animate-fade-up">
            <div class="flex items-center justify-between mb-4">
              <h2 class="font-display font-bold text-lg text-gray-900 flex items-center gap-2">
                <span class="w-8 h-8 rounded-xl bg-accent-50 flex items-center justify-center text-sm">🎯</span>
                猜你喜欢
              </h2>
            </div>
            <div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
              <ProductCard v-for="p in recommendations" :key="'rec-'+p.id" :product="p" />
            </div>
          </section>

          <div class="flex items-center justify-between mb-4">
            <h2 class="font-display font-bold text-lg text-gray-900">
              {{ filters.keyword ? `"${filters.keyword}" 的搜索结果` : '全部商品' }}
              <span class="text-sm font-normal text-gray-400 ml-2">共 {{ total }} 件</span>
            </h2>
            <div class="flex items-center gap-1 text-xs text-gray-400">
              <button @click="filters.order = 'desc'; doSearch()" :class="filters.order === 'desc' ? 'text-brand-600' : ''" class="px-2 py-1 rounded-md hover:bg-gray-100 transition">↓</button>
              <button @click="filters.order = 'asc'; doSearch()" :class="filters.order === 'asc' ? 'text-brand-600' : ''" class="px-2 py-1 rounded-md hover:bg-gray-100 transition">↑</button>
            </div>
          </div>

          <div v-if="loading" class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <div v-for="i in 8" :key="i" class="bg-white rounded-2xl overflow-hidden shadow-card">
              <div class="aspect-square skeleton"></div>
              <div class="p-4 space-y-2">
                <div class="h-4 w-3/4 skeleton"></div>
                <div class="h-5 w-1/3 skeleton"></div>
                <div class="h-3 w-1/2 skeleton"></div>
              </div>
            </div>
          </div>

          <div v-else-if="products.length === 0" class="text-center py-24">
            <div class="w-20 h-20 mx-auto mb-5 rounded-full bg-gray-50 flex items-center justify-center text-4xl animate-float">📦</div>
            <p class="text-gray-400 text-lg font-medium">还没有相关商品</p>
            <p class="text-gray-300 text-sm mt-1">去发布第一个商品吧</p>
          </div>

          <div v-else class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4">
            <ProductCard v-for="(p, i) in products" :key="p.id" :product="p" :style="{ animationDelay: `${i * 0.04}s` }" class="animate-fade-up" />
          </div>

          <Pagination v-if="totalPages > 1" :page="filters.page" :totalPages="totalPages" @change="(p) => { filters.page = p; doSearch() }" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import axios from 'axios'
import ProductCard from '../components/ProductCard.vue'
import SearchFilter from '../components/SearchFilter.vue'
import WeatherInline from '../components/WeatherInline.vue'
import Pagination from '../components/Pagination.vue'

const API = 'http://localhost:5000/api'
const user = computed(() => JSON.parse(localStorage.getItem('user') || 'null'))

const categories = ref([])
const products = ref([])
const recommendations = ref([])
const loading = ref(false)
const total = ref(0)

const catIcons = { 1: '📚', 2: '💻', 3: '🏠', 4: '👕', 5: '⚽' }

const filters = reactive({
  category_id: '', keyword: '', min_price: null, max_price: null,
  condition: '', sort_by: 'created_at', order: 'desc', page: 1, page_size: 12
})

const totalPages = computed(() => Math.ceil(total.value / filters.page_size) || 1)

function selectCategory(id) {
  filters.category_id = filters.category_id === id ? '' : id
  filters.page = 1
  doSearch()
}

async function doSearch() {
  loading.value = true
  try {
    const params = { ...filters }
    Object.keys(params).forEach(k => { if (params[k] === null || params[k] === '') delete params[k] })
    const res = await axios.get(`${API}/products`, { params })
    products.value = res.data.products
    total.value = res.data.total
  } catch (e) { console.error(e) } finally { loading.value = false }
}

onMounted(async () => {
  try {
    const catRes = await axios.get(`${API}/categories`)
    categories.value = catRes.data
  } catch (e) { console.error(e) }
  doSearch()
  if (user.value) {
    try {
      const token = localStorage.getItem('token')
      const res = await axios.get(`${API}/recommend`, { headers: { Authorization: `Bearer ${token}` } })
      recommendations.value = res.data
    } catch (e) { console.error(e) }
  }
})
</script>
