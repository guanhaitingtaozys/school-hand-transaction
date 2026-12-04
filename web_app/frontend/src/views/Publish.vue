<template>
  <div class="max-w-2xl mx-auto px-4 py-8">
    <div class="bg-white rounded-3xl shadow-card p-6 sm:p-8 animate-fade-up">
      <h2 class="font-display font-bold text-xl text-gray-900 mb-6 flex items-center gap-2">
        <span class="w-9 h-9 rounded-xl bg-brand-50 flex items-center justify-center text-brand-600">
          <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
        </span>
        发布商品
      </h2>
      <form @submit.prevent="doPublish" class="space-y-4">
        <div class="grid sm:grid-cols-2 gap-4">
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">商品名称 *</label>
            <input v-model="form.title" required class="input-field" placeholder="例如：高等数学第七版教材" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">类别 *</label>
            <div class="flex gap-2">
              <select v-model="form.category_id" class="input-field flex-1">
                <option value="">请选择</option>
                <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
              </select>
              <button type="button" @click="aiClassify" :disabled="aiLoading"
                class="px-4 py-2.5 rounded-xl bg-indigo-50 text-indigo-600 text-sm font-semibold hover:bg-indigo-100 transition disabled:opacity-50 whitespace-nowrap flex items-center gap-1">
                <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5"/></svg>
                {{ aiLoading ? '识别中' : 'AI分类' }}
              </button>
            </div>
            <div v-if="aiResult" class="mt-1.5 text-xs font-medium text-indigo-600 bg-indigo-50 rounded-lg px-3 py-1.5">
              🤖 AI推荐：{{ aiResult.category }} · 置信度 {{ aiResult.confidence }}%
            </div>
          </div>
        </div>
        <div class="grid sm:grid-cols-3 gap-4">
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">价格 *</label>
            <input v-model="form.price" type="number" step="0.01" required class="input-field" placeholder="0.00" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">原价</label>
            <input v-model="form.original_price" type="number" step="0.01" class="input-field" placeholder="可选" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">成色</label>
            <select v-model="form.condition" class="input-field">
              <option value="">请选择</option>
              <option value="全新">全新</option>
              <option value="九成新">九成新</option>
              <option value="七成新">七成新</option>
              <option value="五成新">五成新</option>
            </select>
          </div>
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">交易地点</label>
          <input v-model="form.location" class="input-field" placeholder="如：东区食堂门口" />
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">商品描述</label>
          <textarea v-model="form.description" rows="4" class="input-field resize-none" placeholder="描述商品的使用情况、特点等..."></textarea>
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">商品图片</label>
          <div class="relative">
            <label class="flex flex-col items-center gap-2 p-6 border-2 border-dashed border-gray-200 rounded-2xl cursor-pointer hover:border-brand-300 hover:bg-brand-50/30 transition group">
              <svg class="w-8 h-8 text-gray-300 group-hover:text-brand-400 transition" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
              <span class="text-sm text-gray-400 group-hover:text-brand-600 transition">点击或拖拽上传图片</span>
              <input type="file" multiple accept="image/*" @change="onFileChange" class="hidden" />
            </label>
          </div>
          <div v-if="previews.length" class="flex gap-2 mt-3 overflow-x-auto">
            <img v-for="(p,i) in previews" :key="i" :src="p" class="w-20 h-20 object-cover rounded-xl flex-shrink-0 ring-2 ring-gray-100" />
          </div>
        </div>
        <div v-if="error" class="p-3 bg-red-50 text-red-600 text-sm rounded-xl font-medium">{{ error }}</div>
        <button type="submit" :disabled="submitting" class="btn-primary w-full py-3 text-base">
          {{ submitting ? '发布中...' : '🚀 发布商品' }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const router = useRouter()
const categories = ref([])
const form = reactive({ title: '', category_id: '', price: '', original_price: '', condition: '', description: '', location: '' })
const files = ref([])
const previews = ref([])
const error = ref('')
const submitting = ref(false)
const aiLoading = ref(false)
const aiResult = ref(null)

onMounted(async () => { const res = await axios.get(`${API}/categories`); categories.value = res.data })

function onFileChange(e) { files.value = Array.from(e.target.files); previews.value = files.value.map(f => URL.createObjectURL(f)) }

async function aiClassify() {
  if (!form.title && !form.description) { error.value = '请先输入商品名称或描述'; return }
  aiLoading.value = true; error.value = ''
  try {
    const res = await axios.post(`${API}/ai-classify`, { title: form.title, description: form.description })
    aiResult.value = res.data
    if (res.data.category_id) form.category_id = res.data.category_id
  } catch (e) { error.value = 'AI分类失败' } finally { aiLoading.value = false }
}

async function doPublish() {
  error.value = ''; submitting.value = true
  try {
    const token = localStorage.getItem('token')
    const fd = new FormData()
    Object.keys(form).forEach(k => fd.append(k, form[k]))
    files.value.forEach(f => fd.append('images', f))
    await axios.post(`${API}/products`, fd, { headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'multipart/form-data' } })
    alert('🎉 发布成功！')
    router.push('/')
  } catch (e) { error.value = e.response?.data?.error || '发布失败' } finally { submitting.value = false }
}
</script>
