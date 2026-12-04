<template>
  <div class="max-w-5xl mx-auto px-4 py-8">
    <div v-if="loading" class="flex justify-center py-32">
      <div class="w-10 h-10 border-3 border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
    </div>

    <div v-else-if="product" class="animate-fade-up">
      <div class="bg-white rounded-3xl shadow-card overflow-hidden">
        <div class="grid md:grid-cols-2">
          <div class="bg-gray-50/50">
            <div class="aspect-square relative overflow-hidden">
              <img v-if="currentImage" :src="`http://localhost:5000/uploads/${currentImage}`"
                class="w-full h-full object-contain p-6" />
              <div v-else class="w-full h-full flex items-center justify-center text-gray-200 text-9xl select-none">🖼️</div>
            </div>
            <div v-if="product.images?.length > 1" class="flex gap-2 p-4 overflow-x-auto">
              <button v-for="img in product.images" :key="img.id" @click="currentImage = img.path"
                class="w-16 h-16 flex-shrink-0 rounded-xl overflow-hidden ring-offset-2 transition-all"
                :class="currentImage === img.path ? 'ring-2 ring-brand-500' : 'opacity-60 hover:opacity-100'"
              ><img :src="`http://localhost:5000/uploads/${img.path}`" class="w-full h-full object-cover" /></button>
            </div>
          </div>

          <div class="p-6 sm:p-8 flex flex-col">
            <div class="flex items-center gap-2 mb-3">
              <span class="tag tag-green text-xs">{{ product.category_name }}</span>
              <span class="tag" :class="conditionTag(product.condition)">{{ product.condition }}</span>
            </div>
            <h1 class="font-display font-bold text-xl sm:text-2xl text-gray-900 mb-4 leading-snug">{{ product.title }}</h1>

            <div class="flex items-baseline gap-3 mb-5">
              <span class="text-3xl font-extrabold text-brand-700">¥{{ product.price }}</span>
              <span v-if="product.original_price" class="text-gray-300 text-base line-through">¥{{ product.original_price }}</span>
            </div>

            <div class="grid grid-cols-2 gap-y-2.5 text-sm text-gray-500 mb-5">
              <div class="flex items-center gap-1.5"><span class="text-base">📍</span>{{ product.location || '校内' }}</div>
              <div class="flex items-center gap-1.5"><span class="text-base">👀</span>{{ product.view_count }} 次浏览</div>
              <div class="flex items-center gap-1.5"><span class="text-base">📅</span>{{ fmtDate(product.created_at) }}</div>
              <div class="flex items-center gap-1.5">
                <span class="text-base">⭐</span>
                <router-link :to="`/profile/${product.seller_id}`" class="text-brand-600 font-medium hover:underline">{{ product.seller_name }}</router-link>
                <span class="text-xs text-gray-400">信用 {{ product.seller_credit || 100 }}</span>
              </div>
            </div>

            <div class="bg-brand-50/50 rounded-2xl p-4 mb-5">
              <h3 class="font-display font-semibold text-sm text-gray-900 mb-2">📝 商品描述</h3>
              <p class="text-sm text-gray-600 whitespace-pre-wrap leading-relaxed">{{ product.description || '卖家很懒，没有留下描述~' }}</p>
            </div>

            <div class="mt-auto flex gap-3 flex-wrap">
              <button @click="toggleFavorite"
                class="flex items-center gap-1.5 px-4 py-3 rounded-2xl border-2 font-medium text-sm transition-all duration-200"
                :class="favorited ? 'border-accent-200 bg-accent-50 text-accent-600' : 'border-gray-200 text-gray-500 hover:border-gray-300'">
                <span class="text-base">{{ favorited ? '❤️' : '🤍' }}</span>{{ favorited ? '已收藏' : '收藏' }}
              </button>
              <button v-if="user && String(product.seller_id) !== String(user.id)"
                @click="startConsultation"
                class="flex items-center gap-1.5 px-4 py-3 rounded-2xl border-2 border-brand-200 text-brand-600 font-medium text-sm hover:bg-brand-50 transition-all duration-200">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>
                咨询卖家
              </button>
              <button v-if="user && String(product.seller_id) !== String(user.id) && product.status === 'active'"
                @click="buyNow" :disabled="ordering"
                class="flex-1 btn-primary text-sm py-3 flex items-center justify-center gap-2 min-w-[120px]">
                {{ ordering ? '处理中...' : '立即购买' }}
              </button>
              <span v-else-if="product.status !== 'active'"
                class="flex-1 flex items-center justify-center py-3 rounded-2xl bg-gray-100 text-gray-500 text-sm font-medium">
                {{ product.status === 'reserved' ? '已预定' : '已售出' }}
              </span>
            </div>
          </div>
        </div>

        <div class="border-t border-gray-100 p-6 sm:p-8">
          <h3 class="font-display font-bold text-gray-900 mb-4 flex items-center gap-2">
            <span class="w-8 h-8 rounded-xl bg-brand-50 flex items-center justify-center text-sm">💬</span>
            留言咨询 · {{ messages.length }}
          </h3>
          <div class="space-y-3 mb-5 max-h-64 overflow-y-auto">
            <div v-for="m in messages" :key="m.id" class="flex gap-3 group">
              <div class="w-8 h-8 rounded-xl bg-gradient-to-br from-gray-200 to-gray-300 flex items-center justify-center text-xs font-bold flex-shrink-0 text-gray-600">
                {{ m.username?.charAt(0) }}
              </div>
              <div class="flex-1">
                <div class="flex items-center gap-2 mb-1">
                  <span class="text-sm font-medium text-gray-700">{{ m.username }}</span>
                  <span class="text-xs text-gray-400">{{ fmtDate(m.created_at) }}</span>
                </div>
                <div class="text-sm text-gray-600 bg-gray-50 rounded-2xl rounded-tl-md px-4 py-2.5 leading-relaxed">{{ m.content }}</div>
              </div>
            </div>
          </div>
          <div v-if="user" class="flex gap-2">
            <input v-model="newMessage" @keyup.enter="sendMsg" placeholder="写下你的留言..."
              class="flex-1 input-field text-sm py-2.5" />
            <button @click="sendMsg" class="btn-primary text-sm px-5">发送</button>
          </div>
          <p v-else class="text-sm text-gray-400">
            请<router-link to="/login" class="text-brand-600 font-medium hover:underline">登录</router-link>后留言
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const route = useRoute()
const router = useRouter()
const user = computed(() => JSON.parse(localStorage.getItem('user') || 'null'))
const product = ref(null)
const messages = ref([])
const loading = ref(true)
const favorited = ref(false)
const currentImage = ref(null)
const newMessage = ref('')
const ordering = ref(false)

async function loadProduct() {
  loading.value = true
  try {
    const res = await axios.get(`${API}/products/${route.params.id}`)
    product.value = res.data
    messages.value = res.data.messages || []
    if (res.data.images?.length) currentImage.value = res.data.images[0].path
  } catch (e) { alert('商品不存在或已下架'); router.push('/') } finally { loading.value = false }
}

async function toggleFavorite() {
  if (!user.value) { router.push('/login'); return }
  const token = localStorage.getItem('token')
  const res = await axios.post(`${API}/products/${route.params.id}/favorite`, {}, { headers: { Authorization: `Bearer ${token}` } })
  favorited.value = res.data.favorited
}

async function buyNow() {
  if (!user.value) { router.push('/login'); return }
  ordering.value = true
  try {
    const token = localStorage.getItem('token')
    await axios.post(`${API}/orders`, { product_id: product.value.id }, { headers: { Authorization: `Bearer ${token}` } })
    alert('下单成功！')
    router.push('/orders')
  } catch (e) { alert(e.response?.data?.error || '下单失败') } finally { ordering.value = false }
}

async function startConsultation() {
  if (!user.value) { router.push('/login'); return }
  try {
    const token = localStorage.getItem('token')
    const res = await axios.post(`${API}/consultations`, { product_id: product.value.id }, { headers: { Authorization: `Bearer ${token}` } })
    router.push(`/chat/${res.data.consultation_id}`)
  } catch (e) { alert(e.response?.data?.error || '创建咨询失败') }
}

async function sendMsg() {
  if (!newMessage.value.trim()) return
  const token = localStorage.getItem('token')
  await axios.post(`${API}/products/${route.params.id}/messages`, { content: newMessage.value }, { headers: { Authorization: `Bearer ${token}` } })
  newMessage.value = ''
  const res = await axios.get(`${API}/products/${route.params.id}/messages`)
  messages.value = res.data
}

function conditionTag(c) {
  if (!c) return 'tag-gray'; if (c.includes('全新')) return 'tag-green'; if (c.includes('九')) return 'tag-blue'; return 'tag-gray'
}
function fmtDate(d) { return d ? new Date(d).toLocaleDateString('zh-CN') : '' }

onMounted(async () => {
  await loadProduct()
  if (user.value) {
    const token = localStorage.getItem('token')
    try { const res = await axios.get(`${API}/products/${route.params.id}/favorite`, { headers: { Authorization: `Bearer ${token}` } }); favorited.value = res.data.favorited } catch (e) {}
    axios.post(`${API}/browse`, { product_id: route.params.id }, { headers: { Authorization: `Bearer ${token}` } }).catch(() => {})
  }
})
</script>
