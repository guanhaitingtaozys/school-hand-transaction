<template>
  <div class="min-h-[80vh] flex items-center justify-center px-4 py-12">
    <div class="bg-white rounded-3xl shadow-card p-8 w-full max-w-md animate-scale-in">
      <div class="text-center mb-6">
        <div class="w-14 h-14 mx-auto rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center text-white font-bold text-2xl shadow-button mb-3">🎓</div>
        <h2 class="font-display font-extrabold text-2xl text-gray-900">创建账号</h2>
        <p class="text-gray-400 text-sm mt-1">加入校园二手交易社区</p>
      </div>
      <form @submit.prevent="doRegister" class="space-y-3.5">
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">用户名 *</label>
          <input v-model="form.username" required class="input-field" placeholder="取个好名字" />
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">密码 *</label>
          <input v-model="form.password" type="password" required class="input-field" placeholder="至少6位" autocomplete="new-password" />
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">学号</label>
            <input v-model="form.student_id" class="input-field" placeholder="选填" />
          </div>
          <div>
            <label class="block text-sm font-semibold text-gray-700 mb-1.5">手机号</label>
            <input v-model="form.phone" class="input-field" placeholder="选填" />
          </div>
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">邮箱</label>
          <input v-model="form.email" type="email" class="input-field" placeholder="选填" />
        </div>
        <div v-if="error" class="p-3 bg-red-50 text-red-600 text-sm rounded-xl font-medium text-center">{{ error }}</div>
        <div v-if="success" class="p-3 bg-brand-50 text-brand-700 text-sm rounded-xl font-medium text-center">{{ success }}</div>
        <button :disabled="loading" class="btn-primary w-full py-3 text-base">
          {{ loading ? '注册中...' : '注册' }}
        </button>
      </form>
      <p class="text-center text-sm text-gray-500 mt-5">
        已有账号？<router-link to="/login" class="text-brand-600 font-semibold hover:underline">立即登录</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const router = useRouter()
const form = reactive({ username: '', password: '', student_id: '', phone: '', email: '' })
const error = ref('')
const success = ref('')
const loading = ref(false)

async function doRegister() {
  error.value = ''; success.value = ''; loading.value = true
  try {
    const res = await axios.post(`${API}/register`, form, { timeout: 10000 })
    const uid = res.data.id
    success.value = `🎉 注册成功！您的ID号是 ${uid}，正在跳转...`
    setTimeout(() => router.push('/login'), 2000)
  } catch (e) {
    if (e.code === 'ECONNABORTED') {
      error.value = '请求超时，请检查网络后重试'
    } else {
      error.value = e.response?.data?.error || '注册失败，请稍后重试'
    }
  } finally { loading.value = false }
}
</script>
