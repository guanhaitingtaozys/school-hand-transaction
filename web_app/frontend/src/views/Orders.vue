<template>
  <div class="max-w-3xl mx-auto px-4 py-8">
    <h2 class="font-display font-bold text-xl text-gray-900 mb-6 flex items-center gap-2">
      <span class="w-9 h-9 rounded-xl bg-brand-50 flex items-center justify-center text-brand-600">
        <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5H7a2 2 0 00-2 2v12a2 2 0 002 2h10a2 2 0 002-2V7a2 2 0 00-2-2h-2M9 5a2 2 0 002 2h2a2 2 0 002-2M9 5a2 2 0 012-2h2a2 2 0 012 2"/></svg>
      </span>
      我的订单
    </h2>

    <div class="flex gap-2 mb-5">
      <button v-for="r in ['buyer','seller']" :key="r" @click="role = r"
        class="px-4 py-2 rounded-xl text-sm font-medium transition-all"
        :class="role === r ? 'bg-brand-600 text-white shadow-button' : 'bg-white text-gray-600 shadow-card hover:shadow-card-hover'"
      >{{ r === 'buyer' ? '我买的' : '我卖的' }}</button>
    </div>

    <div v-if="orders.length" class="space-y-3">
      <div v-for="o in orders" :key="o.id" class="bg-white rounded-2xl shadow-card p-4 flex items-center gap-4 animate-fade-up">
        <div class="w-16 h-16 rounded-xl bg-gray-50 overflow-hidden flex-shrink-0">
          <img v-if="o.image" :src="`http://localhost:5000/uploads/${o.image}`" class="w-full h-full object-cover" />
          <div v-else class="w-full h-full flex items-center justify-center text-xl text-gray-300">📦</div>
        </div>
        <div class="flex-1 min-w-0">
          <router-link :to="`/product/${o.product_id}`" class="font-medium text-sm text-gray-800 hover:text-brand-600 truncate block transition">{{ o.product_title }}</router-link>
          <div class="flex items-center gap-3 mt-1 text-xs text-gray-400">
            <span>{{ role === 'buyer' ? '卖家' : '买家' }}: <router-link v-if="o.counterpart_id" :to="`/profile/${o.counterpart_id}`" class="text-brand-600 font-medium hover:underline">{{ o.counterpart_name }}</router-link><span v-else>{{ o.counterpart_name }}</span></span>
            <span>¥{{ o.total_price }}</span>
            <span>{{ fmtDate(o.created_at) }}</span>
          </div>
        </div>
        <div class="text-right flex-shrink-0">
          <span class="tag text-xs mb-2" :class="statusC(o.status)">{{ statusL(o.status) }}</span>
          <div class="flex flex-col gap-1 mt-1.5">
            <button v-if="role === 'seller' && o.status === 'pending'" @click="updateStatus(o.id,'confirmed')" class="text-xs text-brand-600 font-medium hover:underline">确认订单</button>
            <button v-if="role === 'buyer' && o.status === 'confirmed'" @click="goPay(o.id)" class="text-xs text-brand-600 font-medium hover:underline">去支付 💳</button>
            <button v-if="role === 'buyer' && o.status === 'paid'" @click="updateStatus(o.id,'completed')" class="text-xs text-brand-600 font-medium hover:underline">确认收货</button>
            <button v-if="o.status === 'pending'" @click="updateStatus(o.id,'cancelled')" class="text-xs text-red-500 hover:underline">取消</button>
            <button v-if="o.status === 'completed' && !o.has_reviewed" @click="showReview(o)" class="text-xs text-accent-500 font-medium hover:underline">⭐ 评价</button>
            <button v-if="o.status === 'completed' && o.has_reviewed" @click="viewMyReview(o)" class="text-xs text-gray-500 font-medium hover:underline">查看评价</button>
          </div>
        </div>
      </div>
    </div>
    <div v-else class="text-center py-24 text-gray-400">
      <div class="text-5xl mb-4">📭</div>
      <p class="font-medium">暂无订单</p>
    </div>

    <Teleport to="body">
      <div v-if="reviewOrder" class="fixed inset-0 bg-black/40 backdrop-blur-sm z-50 flex items-center justify-center p-4" @click.self="reviewOrder = null">
        <div class="bg-white rounded-3xl p-6 w-full max-w-sm shadow-glass animate-scale-in">
          <h3 class="font-display font-bold text-gray-900 mb-3 text-center">{{ reviewViewOnly ? '评价详情' : '评价订单' }}</h3>
          <div class="flex justify-center gap-1 mb-4">
            <button v-for="i in 5" :key="i"
              @click="!reviewViewOnly && (reviewRating = i)"
              class="text-3xl transition duration-150"
              :class="i <= reviewRating ? 'scale-110' : 'opacity-30 grayscale'"
              :disabled="reviewViewOnly"
            >⭐</button>
          </div>
          <template v-if="!reviewViewOnly">
            <textarea v-model="reviewContent" rows="2" placeholder="写下您的评价..." class="input-field text-sm mb-4"></textarea>
          </template>
          <template v-else>
            <div class="bg-gray-50 rounded-xl p-3 mb-3">
              <span class="text-xs text-gray-400 block mb-1">我的评价</span>
              <p class="text-sm text-gray-600">{{ reviewContent || '未留下文字评价' }}</p>
            </div>
            <div v-if="reviewOrder.counterpart_review" class="bg-brand-50 rounded-xl p-3 mb-4">
              <span class="text-xs text-brand-400 block mb-1">对方的评价</span>
              <div class="flex gap-0.5 mb-1">
                <span v-for="i in 5" :key="i" class="text-xs" :class="i <= reviewOrder.counterpart_review.rating ? '' : 'opacity-20 grayscale'">⭐</span>
              </div>
              <p class="text-sm text-gray-600">{{ reviewOrder.counterpart_review.content || '未留下文字评价' }}</p>
            </div>
          </template>
          <div class="flex gap-2">
            <button v-if="!reviewViewOnly" @click="submitReview" class="flex-1 btn-primary text-sm py-2.5">提交评价</button>
            <button @click="reviewOrder = null" class="flex-1 py-2.5 rounded-xl bg-gray-100 text-gray-600 text-sm font-medium hover:bg-gray-200 transition">{{ reviewViewOnly ? '关闭' : '取消' }}</button>
          </div>
        </div>
      </div>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const orders = ref([])
const role = ref('buyer')
const reviewOrder = ref(null)
const reviewRating = ref(5)
const reviewContent = ref('')
const reviewViewOnly = ref(false)

async function load() {
  const token = localStorage.getItem('token')
  const res = await axios.get(`${API}/orders?role=${role.value}`, { headers: { Authorization: `Bearer ${token}` } })
  orders.value = res.data
}
async function updateStatus(id, status) {
  const token = localStorage.getItem('token')
  await axios.put(`${API}/orders/${id}/status`, { status }, { headers: { Authorization: `Bearer ${token}` } })
  load()
}
async function goPay(orderId) {
  const token = localStorage.getItem('token')
  try {
    const res = await axios.get(`${API}/pay/${orderId}`, { headers: { Authorization: `Bearer ${token}` } })
    const payUrl = res.data.payment_url
    try {
      window.open(payUrl, '_blank')
    } catch {}
    await navigator.clipboard.writeText(payUrl)
    alert('✅ 支付链接已复制到剪贴板！\n\n请粘贴到 Chrome / Edge 等系统浏览器中打开完成支付。\n\nIDE 内置浏览器无法访问支付宝，请务必使用系统浏览器。')
  } catch (e) {
    alert(e.response?.data?.error || '发起支付失败')
  }
}
async function submitReview() {
  const token = localStorage.getItem('token')
  await axios.post(`${API}/reviews`, { order_id: reviewOrder.value.id, rating: reviewRating.value, content: reviewContent.value }, { headers: { Authorization: `Bearer ${token}` } })
  reviewOrder.value = null
  load()
}
function showReview(o) { reviewOrder.value = o; reviewRating.value = 5; reviewContent.value = ''; reviewViewOnly.value = false }
function viewMyReview(o) {
  reviewOrder.value = o
  reviewRating.value = o.my_review?.rating || 5
  reviewContent.value = o.my_review?.content || ''
  reviewViewOnly.value = true
}
function statusL(s) { return { pending:'待确认',confirmed:'待付款',paid:'待收货',completed:'已完成',cancelled:'已取消' }[s]||s }
function statusC(s) { return { pending:'tag-orange',confirmed:'tag-blue',paid:'tag-blue',completed:'tag-green',cancelled:'tag-gray' }[s]||'tag-gray' }
function fmtDate(d) { return d ? new Date(d).toLocaleDateString('zh-CN') : '' }
onMounted(load)
</script>
