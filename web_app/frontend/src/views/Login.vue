<template>
  <div class="min-h-[80vh] flex items-center justify-center px-4 py-12">
    <div class="bg-white rounded-3xl shadow-card p-8 w-full max-w-md animate-scale-in">
      <div class="text-center mb-6">
        <div class="w-14 h-14 mx-auto rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center text-white font-bold text-2xl shadow-button mb-3">🎓</div>
        <h2 class="font-display font-extrabold text-2xl text-gray-900">欢迎回来</h2>
        <p class="text-gray-400 text-sm mt-1">登录校园二手交易平台</p>
      </div>
      <form @submit.prevent="doLogin" class="space-y-4">
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">登录凭据</label>
          <input v-model="credential" required class="input-field" placeholder="ID号 / 用户名 / 手机号 / 邮箱 / 学号" autocomplete="username" />
          <p class="text-xs text-gray-400 mt-1">可使用 ID号、用户名、手机号、邮箱、学号 登录</p>
        </div>
        <div>
          <label class="block text-sm font-semibold text-gray-700 mb-1.5">密码</label>
          <input v-model="password" type="password" required class="input-field" placeholder="请输入密码" autocomplete="current-password" />
        </div>
        <div v-if="error" class="p-3 bg-red-50 text-red-600 text-sm rounded-xl font-medium text-center">{{ error }}</div>
        <button :disabled="loading" class="btn-primary w-full py-3 text-base">
          {{ loading ? '登录中...' : '登录' }}
        </button>
      </form>
      <p class="text-center text-sm text-gray-500 mt-5">
        还没有账号？<router-link to="/register" class="text-brand-600 font-semibold hover:underline">立即注册</router-link>
      </p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const router = useRouter()
const credential = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

async function doLogin() {
  error.value = ''; loading.value = true
  try {
    const res = await axios.post(`${API}/login`, { credential: credential.value, password: password.value }, { timeout: 10000 })
    localStorage.setItem('token', res.data.token)
    localStorage.setItem('user', JSON.stringify(res.data.user))
    router.push('/')
  } catch (e) {
    if (e.code === 'ECONNABORTED') {
      error.value = '请求超时，请检查网络后重试'
    } else {
      error.value = e.response?.data?.error || '登录失败'
    }
  } finally { loading.value = false }
}
</script>
