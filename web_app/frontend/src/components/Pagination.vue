<template>
  <div class="flex justify-center items-center gap-1.5 mt-8">
    <button :disabled="page <= 1" @click="$emit('change', page - 1)"
      class="w-9 h-9 rounded-xl flex items-center justify-center text-sm font-medium transition-all"
      :class="page <= 1 ? 'text-gray-300 cursor-not-allowed' : 'text-gray-600 hover:bg-white hover:shadow-sm'">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7"/></svg>
    </button>
    <button v-for="p in pages" :key="p" @click="$emit('change', p)"
      class="w-9 h-9 rounded-xl text-sm font-medium transition-all"
      :class="p === page
        ? 'bg-brand-600 text-white shadow-button'
        : p === '...'
          ? 'text-gray-400 cursor-default'
          : 'text-gray-600 hover:bg-white hover:shadow-sm'"
    >{{ p }}</button>
    <button :disabled="page >= totalPages" @click="$emit('change', page + 1)"
      class="w-9 h-9 rounded-xl flex items-center justify-center text-sm font-medium transition-all"
      :class="page >= totalPages ? 'text-gray-300 cursor-not-allowed' : 'text-gray-600 hover:bg-white hover:shadow-sm'">
      <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
    </button>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({ page: Number, totalPages: Number })
defineEmits(['change'])

const pages = computed(() => {
  const p = props.page
  const t = props.totalPages
  const r = []
  if (t <= 7) {
    for (let i = 1; i <= t; i++) r.push(i)
    return r
  }
  r.push(1)
  if (p > 3) r.push('...')
  for (let i = Math.max(2, p - 1); i <= Math.min(t - 1, p + 1); i++) r.push(i)
  if (p < t - 2) r.push('...')
  r.push(t)
  return r
})
</script>
