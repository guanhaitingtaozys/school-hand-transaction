<template>
  <div class="max-w-3xl mx-auto px-4 py-6">
    <div v-if="loading" class="text-center py-20">
      <div class="w-8 h-8 border-3 border-brand-200 border-t-brand-600 rounded-full animate-spin mx-auto"></div>
    </div>

    <div v-else-if="consultation" class="bg-white rounded-3xl shadow-card overflow-hidden flex flex-col" style="min-height: calc(100vh - 160px)">
      <div class="bg-gradient-to-r from-brand-600 to-brand-700 px-5 py-4 text-white flex items-center gap-3">
        <button @click="$router.back()" class="flex-shrink-0 text-white/70 hover:text-white transition">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
        </button>
        <div class="flex items-center gap-3 flex-1 min-w-0">
          <img v-if="consultation.product_image" :src="`http://localhost:5000/uploads/${consultation.product_image}`" class="w-10 h-10 object-cover rounded-xl flex-shrink-0" />
          <div v-else class="w-10 h-10 rounded-xl bg-white/20 flex items-center justify-center text-lg flex-shrink-0">📦</div>
          <div class="min-w-0">
            <div class="font-display font-bold text-sm truncate">{{ consultation.product_title }}</div>
            <div class="text-white/70 text-xs">
              {{ consultation.my_role === 'buyer' ? `与卖家 ${consultation.seller_name} 对话` : `与买家 ${consultation.buyer_name} 对话` }}
              <span class="mx-1">·</span> ¥{{ consultation.product_price }}
            </div>
          </div>
        </div>
        <span v-if="consultation.is_closed" class="tag text-xs bg-white/20 text-white/90">已关闭</span>
      </div>

      <div ref="msgContainer" class="flex-1 overflow-y-auto p-4 sm:p-5 space-y-3 bg-warm-50/50">
        <div v-if="messages.length === 0" class="text-center py-12 text-gray-400">
          <div class="text-4xl mb-3">💬</div>
          <p class="font-medium">开始对话吧</p>
          <p class="text-xs mt-1">发送第一条消息与对方交流</p>
        </div>
        <div v-for="m in messages" :key="m.id" class="flex gap-2.5"
          :class="m.sender_id === myUserId ? 'flex-row-reverse' : ''">
          <div class="w-8 h-8 rounded-xl flex items-center justify-center text-xs font-bold flex-shrink-0"
            :class="m.sender_id === myUserId ? 'bg-gradient-to-br from-brand-400 to-brand-600 text-white' : 'bg-gray-200 text-gray-600'">
            {{ m.sender_name?.charAt(0) }}
          </div>
          <div class="max-w-[75%]">
            <div class="text-xs mb-1 px-1"
              :class="m.sender_id === myUserId ? 'text-right text-gray-400' : 'text-left text-gray-500'">
              {{ m.sender_name }} · {{ formatTime(m.created_at) }}
            </div>
            <div class="rounded-2xl px-4 py-2.5 text-sm leading-relaxed whitespace-pre-wrap"
              :class="m.sender_id === myUserId
                ? 'bg-brand-600 text-white rounded-tr-md'
                : 'bg-white text-gray-700 rounded-tl-md shadow-sm'">
              {{ m.content }}
            </div>
          </div>
        </div>
        <div ref="bottomRef"></div>
      </div>

      <div class="border-t border-gray-100 p-3 sm:p-4 bg-white">
        <div v-if="consultation.is_closed" class="text-center text-gray-400 text-sm py-2">
          ⚠️ 该商品已关闭，无法发送新消息
        </div>
        <div v-else class="flex gap-2">
          <input v-model="newMsg" @keyup.enter="sendMsg"
            placeholder="输入消息..."
            class="flex-1 input-field text-sm py-2.5" />
          <button @click="sendMsg" :disabled="!newMsg.trim() || sending"
            class="btn-primary text-sm px-5 py-2.5 flex-shrink-0">
            {{ sending ? '发送中' : '发送' }}
          </button>
        </div>
      </div>
    </div>

    <div v-else class="text-center py-20 text-gray-400">
      <div class="text-5xl mb-4">🔍</div>
      <p>咨询不存在或已被删除</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const route = useRoute()
const consultation = ref(null)
const messages = ref([])
const loading = ref(true)
const newMsg = ref('')
const sending = ref(false)
const msgContainer = ref(null)
const bottomRef = ref(null)
let pollingTimer = null

const myUserId = computed(() => {
  const u = JSON.parse(localStorage.getItem('user') || '{}')
  return u.id || 0
})

async function loadMessages() {
  try {
    const token = localStorage.getItem('token')
    const res = await axios.get(`${API}/consultations/${route.params.id}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    consultation.value = res.data
    messages.value = res.data.messages || []
    await nextTick()
    scrollBottom()
  } catch (e) {
    consultation.value = null
  } finally {
    loading.value = false
  }
}

function scrollBottom() {
  bottomRef.value?.scrollIntoView({ behavior: 'smooth' })
}

async function sendMsg() {
  if (!newMsg.value.trim()) return
  sending.value = true
  try {
    const token = localStorage.getItem('token')
    await axios.post(`${API}/consultations/${route.params.id}/messages`,
      { content: newMsg.value },
      { headers: { Authorization: `Bearer ${token}` } }
    )
    newMsg.value = ''
    await loadMessages()
  } catch (e) {
    alert(e.response?.data?.error || '发送失败')
  } finally {
    sending.value = false
  }
}

function formatTime(d) {
  if (!d) return ''
  const t = new Date(d)
  const now = new Date()
  if (t.toDateString() === now.toDateString()) {
    return t.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
  }
  return t.toLocaleDateString('zh-CN') + ' ' + t.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

onMounted(() => {
  loadMessages()
  pollingTimer = setInterval(() => {
    if (document.visibilityState === 'visible') loadMessages()
  }, 5000)
})

onUnmounted(() => {
  clearInterval(pollingTimer)
})
</script>
