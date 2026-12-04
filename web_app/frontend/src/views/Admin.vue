<template>
  <div class="max-w-7xl mx-auto px-4 sm:px-6 py-8">
    <div class="flex items-center gap-3 mb-6 animate-fade-up">
      <div class="w-10 h-10 rounded-2xl bg-gradient-to-br from-red-400 to-red-600 flex items-center justify-center text-white shadow-button">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.066 2.573c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.573 1.066c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.066-2.573c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
      </div>
      <div>
        <h2 class="font-display font-bold text-2xl text-gray-900">后台管理</h2>
        <p class="text-sm text-gray-400">平台数据概览 · 用户管理 · 商品管理 · 订单管理</p>
      </div>
    </div>

    <div class="flex gap-2 mb-6 overflow-x-auto">
      <button v-for="tab in tabs" :key="tab.key" @click="activeTab = tab.key"
        class="px-4 py-2 rounded-xl text-sm font-medium whitespace-nowrap transition-all"
        :class="activeTab === tab.key ? 'bg-brand-600 text-white shadow-button' : 'bg-white text-gray-600 shadow-card hover:shadow-card-hover'"
      >{{ tab.icon }} {{ tab.label }}</button>
    </div>

    <template v-if="activeTab === 'overview'">
      <div class="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-8">
        <div v-for="card in statCards" :key="card.label" class="bg-white rounded-2xl shadow-card p-5 hover:shadow-card-hover transition-all duration-300 animate-fade-up">
          <div class="flex items-center justify-between mb-2">
            <span class="text-sm text-gray-500">{{ card.label }}</span>
            <span class="w-8 h-8 rounded-xl flex items-center justify-center text-lg" :class="card.bg">{{ card.icon }}</span>
          </div>
          <div class="text-2xl font-extrabold" :class="card.color">{{ card.value }}</div>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <div class="bg-white rounded-2xl shadow-card p-6 animate-fade-up">
          <h3 class="font-display font-bold text-sm text-gray-900 mb-4">📊 商品分类占比</h3>
          <v-chart :option="categoryChart" style="height:280px" autoresize />
        </div>
        <div class="bg-white rounded-2xl shadow-card p-6 animate-fade-up" style="animation-delay:0.1s">
          <h3 class="font-display font-bold text-sm text-gray-900 mb-4">📈 交易量趋势</h3>
          <v-chart :option="trendChart" style="height:280px" autoresize />
        </div>
      </div>

      <div class="bg-white rounded-2xl shadow-card p-6 mb-8 animate-fade-up" style="animation-delay:0.2s">
        <h3 class="font-display font-bold text-sm text-gray-900 mb-4">👥 用户信用分布</h3>
        <v-chart :option="creditChart" style="height:220px" autoresize />
      </div>
    </template>

    <template v-if="activeTab === 'users'">
      <div class="bg-white rounded-2xl shadow-card p-6 animate-fade-up">
        <h3 class="font-display font-bold text-sm text-gray-900 mb-4">👥 用户管理</h3>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead><tr class="border-b-2 border-gray-100 text-left text-xs text-gray-400 uppercase tracking-wider">
              <th class="py-3 px-3 font-semibold">#</th><th class="py-3 px-3 font-semibold">用户名</th>
              <th class="py-3 px-3 font-semibold hidden sm:table-cell">学号</th><th class="py-3 px-3 font-semibold hidden md:table-cell">邮箱</th>
              <th class="py-3 px-3 font-semibold">角色</th><th class="py-3 px-3 font-semibold">信用</th><th class="py-3 px-3 font-semibold">状态</th>
              <th class="py-3 px-3 font-semibold">操作</th>
            </tr></thead>
            <tbody>
              <tr v-for="u in users" :key="u.id" class="border-b border-gray-50 hover:bg-brand-50/30 transition-colors" :class="u.is_banned ? 'bg-red-50/30' : ''">
                <td class="py-3 px-3 text-gray-400 text-xs">{{ u.id }}</td>
                <td class="py-3 px-3 font-medium" :class="u.is_banned ? 'text-red-500 line-through' : 'text-gray-800'">{{ u.username }}</td>
                <td class="py-3 px-3 text-gray-500 hidden sm:table-cell">{{ u.student_id || '-' }}</td>
                <td class="py-3 px-3 text-gray-500 hidden md:table-cell">{{ u.email || '-' }}</td>
                <td class="py-3 px-3">
                  <select @change="updateRole(u.id, $event.target.value)" class="text-xs border-0 bg-gray-50 rounded-lg px-2 py-1 font-medium" :class="u.role === 'admin' ? 'text-accent-600' : 'text-gray-600'">
                    <option value="user" :selected="u.role === 'user'">用户</option>
                    <option value="admin" :selected="u.role === 'admin'">管理员</option>
                  </select>
                </td>
                <td class="py-3 px-3 font-medium" :class="u.credit_score >= 120 ? 'text-brand-600' : u.credit_score < 80 ? 'text-red-500' : 'text-gray-600'">{{ u.credit_score }}</td>
                <td class="py-3 px-3">
                  <span v-if="u.is_banned" class="text-xs bg-red-100 text-red-600 px-2 py-0.5 rounded-full font-medium">已封禁</span>
                  <span v-else class="text-xs bg-green-100 text-green-600 px-2 py-0.5 rounded-full font-medium">正常</span>
                </td>
                <td class="py-3 px-3">
                  <div class="flex gap-1.5">
                    <button v-if="!u.is_banned && u.username !== 'admin'" @click="banUser(u.id, 'ban')" class="text-xs bg-red-50 text-red-600 px-2.5 py-1 rounded-lg font-medium hover:bg-red-100 transition">封禁</button>
                    <button v-if="u.is_banned" @click="banUser(u.id, 'unban')" class="text-xs bg-green-50 text-green-600 px-2.5 py-1 rounded-lg font-medium hover:bg-green-100 transition">解封</button>
                    <button v-if="u.username !== 'admin'" @click="deleteUser(u.id)" class="text-xs bg-gray-50 text-gray-500 px-2.5 py-1 rounded-lg font-medium hover:bg-gray-100 transition">删除</button>
                  </div>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <template v-if="activeTab === 'products'">
      <div class="bg-white rounded-2xl shadow-card p-6 animate-fade-up">
        <div class="flex items-center justify-between mb-4">
          <h3 class="font-display font-bold text-sm text-gray-900">📦 商品管理</h3>
          <select v-model="productFilter" @change="loadProducts" class="text-xs border border-gray-200 rounded-lg px-3 py-1.5 text-gray-600">
            <option value="">全部商品</option>
            <option value="active">在售</option>
            <option value="removed">已下架</option>
            <option value="sold">已售出</option>
          </select>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead><tr class="border-b-2 border-gray-100 text-left text-xs text-gray-400 uppercase tracking-wider">
              <th class="py-3 px-3 font-semibold">#</th><th class="py-3 px-3 font-semibold">商品</th>
              <th class="py-3 px-3 font-semibold hidden sm:table-cell">卖家</th><th class="py-3 px-3 font-semibold hidden md:table-cell">分类</th>
              <th class="py-3 px-3 font-semibold">价格</th><th class="py-3 px-3 font-semibold">浏览量</th>
              <th class="py-3 px-3 font-semibold">状态</th><th class="py-3 px-3 font-semibold">操作</th>
            </tr></thead>
            <tbody>
              <tr v-for="p in adminProds" :key="p.id" class="border-b border-gray-50 hover:bg-brand-50/30 transition-colors">
                <td class="py-3 px-3 text-gray-400 text-xs">{{ p.id }}</td>
                <td class="py-3 px-3 text-gray-800 max-w-[160px] truncate">{{ p.title }}</td>
                <td class="py-3 px-3 text-gray-600 hidden sm:table-cell">{{ p.seller_name }}</td>
                <td class="py-3 px-3 text-gray-500 hidden md:table-cell">{{ p.category_name || '-' }}</td>
                <td class="py-3 px-3 font-medium">¥{{ p.price }}</td>
                <td class="py-3 px-3 text-gray-400">{{ p.view_count }}</td>
                <td class="py-3 px-3">
                  <span class="tag text-xs" :class="pStatusC(p.status)">{{ pStatusL(p.status) }}</span>
                </td>
                <td class="py-3 px-3">
                  <button v-if="p.status === 'active'" @click="violateProduct(p.id)" class="text-xs bg-red-50 text-red-600 px-2.5 py-1 rounded-lg font-medium hover:bg-red-100 transition">违规下架</button>
                  <span v-else class="text-xs text-gray-400">-</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <template v-if="activeTab === 'orders'">
      <div class="bg-white rounded-2xl shadow-card p-6 animate-fade-up">
        <h3 class="font-display font-bold text-sm text-gray-900 mb-4">📋 订单管理</h3>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead><tr class="border-b-2 border-gray-100 text-left text-xs text-gray-400 uppercase tracking-wider">
              <th class="py-3 px-3 font-semibold">订单</th><th class="py-3 px-3 font-semibold">商品</th>
              <th class="py-3 px-3 font-semibold hidden sm:table-cell">买家</th><th class="py-3 px-3 font-semibold hidden sm:table-cell">卖家</th>
              <th class="py-3 px-3 font-semibold">金额</th><th class="py-3 px-3 font-semibold">状态</th>
            </tr></thead>
            <tbody>
              <tr v-for="o in adminOrders" :key="o.id" class="border-b border-gray-50 hover:bg-brand-50/30 transition-colors">
                <td class="py-3 px-3 text-gray-400 text-xs">#{{ o.id }}</td>
                <td class="py-3 px-3 text-gray-800 max-w-[140px] truncate">{{ o.product_title }}</td>
                <td class="py-3 px-3 text-gray-600 hidden sm:table-cell">{{ o.buyer_name }}</td>
                <td class="py-3 px-3 text-gray-600 hidden sm:table-cell">{{ o.seller_name }}</td>
                <td class="py-3 px-3 font-medium">¥{{ o.total_price }}</td>
                <td class="py-3 px-3"><span class="tag text-xs" :class="oStatusC(o.status)">{{ oStatusL(o.status) }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import axios from 'axios'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { PieChart, BarChart, LineChart } from 'echarts/charts'
import { TitleComponent, TooltipComponent, LegendComponent, GridComponent } from 'echarts/components'

use([CanvasRenderer, PieChart, BarChart, LineChart, TitleComponent, TooltipComponent, LegendComponent, GridComponent])

const API = 'http://localhost:5000/api'
const activeTab = ref('overview')
const stats = reactive({ total_users: 0, total_products: 0, total_orders: 0, total_revenue: 0, category_distribution: [], order_trend: [], credit_distribution: [] })
const users = ref([])
const adminOrders = ref([])
const adminProds = ref([])
const productFilter = ref('')

const tabs = [
  { key: 'overview', label: '数据概览', icon: '📊' },
  { key: 'users', label: '用户管理', icon: '👥' },
  { key: 'products', label: '商品管理', icon: '📦' },
  { key: 'orders', label: '订单管理', icon: '📋' },
]

const statCards = computed(() => [
  { label: '总用户', value: stats.total_users, icon: '👥', bg: 'bg-blue-50', color: 'text-blue-600' },
  { label: '在售商品', value: stats.total_products, icon: '📦', bg: 'bg-brand-50', color: 'text-brand-600' },
  { label: '总订单', value: stats.total_orders, icon: '📋', bg: 'bg-accent-50', color: 'text-accent-600' },
  { label: '交易总额', value: `¥${stats.total_revenue}`, icon: '💰', bg: 'bg-red-50', color: 'text-red-500' },
])

const palette = ['#159857', '#24b86e', '#48d28e', '#f59e0b', '#3b82f6']

const categoryChart = computed(() => ({
  tooltip: { trigger: 'item', formatter: '{b}: {c} 件 ({d}%)' },
  series: [{
    type: 'pie', radius: ['45%', '75%'], center: ['50%', '50%'],
    data: (stats.category_distribution || []).map(c => ({ name: c.name, value: c.count })),
    label: { formatter: '{b}\n{d}%', fontSize: 12 },
    itemStyle: { borderRadius: 4, borderColor: '#fff', borderWidth: 2 },
    color: palette,
  }]
}))

const trendChart = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 40, right: 20, top: 20, bottom: 30 },
  xAxis: { type: 'category', data: (stats.order_trend || []).map(t => t.month), axisLine: { lineStyle: { color: '#e5e7eb' } } },
  yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f3f4f6' } } },
  series: [{
    type: 'line', data: (stats.order_trend || []).map(t => t.count), smooth: true,
    lineStyle: { color: '#159857', width: 2 },
    itemStyle: { color: '#159857' },
    areaStyle: { color: { type: 'linear', x: 0, y: 0, x2: 0, y2: 1, colorStops: [{ offset: 0, color: 'rgba(21,152,87,0.2)' }, { offset: 1, color: 'rgba(21,152,87,0)' }] } }
  }]
}))

const creditChart = computed(() => ({
  tooltip: { trigger: 'axis' },
  grid: { left: 40, right: 20, top: 20, bottom: 30 },
  xAxis: { type: 'category', data: (stats.credit_distribution || []).map(c => c.name), axisLine: { lineStyle: { color: '#e5e7eb' } } },
  yAxis: { type: 'value', splitLine: { lineStyle: { color: '#f3f4f6' } } },
  series: [{
    type: 'bar', data: (stats.credit_distribution || []).map(c => ({
      value: c.count,
      itemStyle: {
        color: c.name.includes('低') ? '#ef4444' : c.name.includes('高') ? '#22c55e' : '#f59e0b',
        borderRadius: [6, 6, 0, 0]
      }
    })),
    barWidth: '40%',
  }]
}))

function oStatusL(s) { return { pending:'待确认',confirmed:'待付款',paid:'待收货',completed:'已完成',cancelled:'已取消' }[s]||s }
function oStatusC(s) { return { pending:'tag-orange',confirmed:'tag-blue',paid:'tag-blue',completed:'tag-green',cancelled:'tag-gray' }[s]||'tag-gray' }
function pStatusL(s) { return { active:'在售',removed:'已下架',sold:'已售出',reserved:'已预留' }[s]||s }
function pStatusC(s) { return { active:'tag-green',removed:'tag-gray',sold:'tag-blue',reserved:'tag-orange' }[s]||'tag-gray' }

const token = () => localStorage.getItem('token')
const auth = () => ({ headers: { Authorization: `Bearer ${token()}` } })

async function updateRole(uid, role) {
  try { await axios.put(`${API}/admin/users/${uid}`, { role }, auth()) } catch (e) { alert('操作失败') }
}

async function banUser(uid, action) {
  try {
    await axios.put(`${API}/admin/users/${uid}/ban`, { action }, auth())
    await loadUsers()
  } catch (e) { alert('操作失败') }
}

async function deleteUser(uid) {
  if (!confirm('确定要删除该用户吗？此操作不可恢复！')) return
  try {
    await axios.delete(`${API}/admin/users/${uid}`, auth())
    await loadUsers()
    await loadStats()
  } catch (e) { alert(e.response?.data?.error || '删除失败') }
}

async function violateProduct(pid) {
  if (!confirm('确定标记为违规并下架该商品？')) return
  try {
    await axios.put(`${API}/admin/products/${pid}/violate`, {}, auth())
    await loadProducts()
    await loadStats()
  } catch (e) { alert('操作失败') }
}

async function loadUsers() {
  const res = await axios.get(`${API}/admin/users`, auth())
  users.value = res.data
}

async function loadProducts() {
  const params = productFilter.value ? { status: productFilter.value } : {}
  const res = await axios.get(`${API}/admin/products`, { ...auth(), params })
  adminProds.value = res.data
}

async function loadStats() {
  const res = await axios.get(`${API}/admin/stats`, auth())
  Object.assign(stats, res.data)
}

onMounted(async () => {
  try {
    const [s, u, o, p] = await Promise.all([
      axios.get(`${API}/admin/stats`, auth()),
      axios.get(`${API}/admin/users`, auth()),
      axios.get(`${API}/admin/orders`, auth()),
      axios.get(`${API}/admin/products`, auth()),
    ])
    Object.assign(stats, s.data); users.value = u.data; adminOrders.value = o.data; adminProds.value = p.data
  } catch (e) { console.error(e) }
})
</script>
