<template>
  <div class="inline-flex items-center gap-2 px-4 py-2 rounded-2xl bg-white/60 backdrop-blur border border-gray-100 text-sm">
    <span class="text-lg">{{ weatherIcon }}</span>
    <span v-if="weather" class="text-gray-600">
      <span class="font-semibold">{{ weather.temp }}°C</span>
      <span class="text-gray-400 ml-1">{{ weather.description }}</span>
      <span class="text-gray-300 text-xs ml-1">{{ weather.city }}</span>
    </span>
    <span v-else class="text-gray-400">定位中...</span>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import axios from 'axios'

const API = 'http://localhost:5000/api'
const weather = ref(null)

const weatherIcon = computed(() => {
  if (!weather.value) return '☁️'
  const d = weather.value.description
  if (d.includes('晴')) return '☀️'
  if (d.includes('云') || d.includes('阴')) return '⛅'
  if (d.includes('雨')) return '🌧️'
  if (d.includes('雪')) return '❄️'
  return '🌤️'
})

const HANGZHOU = { lat: 30.2741, lon: 120.1551, name: '杭州' }

function fetchWeather(lat, lon, city) {
  axios.get(`${API}/weather`, { params: { lat, lon } }).then(res => {
    const data = res.data
    if (data.main) {
      weather.value = {
        temp: Math.round(data.main.temp),
        description: data.weather?.[0]?.description || '晴',
        city: data.name || city || '杭州'
      }
    } else {
      weather.value = { ...data, city: city || data.name || '杭州' }
    }
  }).catch(() => {
    weather.value = { temp: 22, description: '多云', city: city || '杭州' }
  })
}

onMounted(() => {
  if (navigator.geolocation) {
    navigator.geolocation.getCurrentPosition(
      (pos) => {
        fetchWeather(pos.coords.latitude, pos.coords.longitude, '当前位置')
      },
      () => {
        fetchWeather(HANGZHOU.lat, HANGZHOU.lon, HANGZHOU.name)
      },
      { timeout: 5000, enableHighAccuracy: false }
    )
  } else {
    fetchWeather(HANGZHOU.lat, HANGZHOU.lon, HANGZHOU.name)
  }
})
</script>
