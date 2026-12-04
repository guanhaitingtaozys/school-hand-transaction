<template>
  <div class="bg-white rounded-2xl shadow-card p-4 mb-4">
    <div class="flex flex-col gap-3">
      <div class="flex flex-col md:flex-row gap-2.5">
        <select v-model="filters.category_id" @change="$emit('search')" class="input-field text-sm py-2.5 w-12">
          <option value="">全部分类</option>
          <option v-for="cat in categories" :key="cat.id" :value="cat.id">{{ cat.name }}</option>
        </select>
        <select v-model="filters.condition" class="input-field text-sm py-2.5 w-12">
          <option value="">成色不限</option>
          <option value="全新">全新</option>
          <option value="九成新">九成新</option>
          <option value="七成新">七成新</option>
          <option value="五成新">五成新</option>
        </select>
        <div class="flex-1 relative min-w-[450px]">
          <svg class="absolute left-3.5 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          <input
            v-model="filters.keyword"
            @keyup.enter="$emit('search')"
            placeholder="搜索你想要的..."
            class="w-full pl-10 pr-4 py-2.5 border-2 border-gray-100 rounded-xl bg-gray-50 text-sm focus:border-brand-400 focus:bg-white focus:ring-4 focus:ring-brand-50 outline-none transition-all"
          />
        </div>
        <div class="flex items-center gap-1.5">
          <input v-model="filters.min_price" type="number" placeholder="最低价" class="w-[72px] input-field text-sm py-2.5" />
          <span class="text-gray-300 text-sm">—</span>
          <input v-model="filters.max_price" type="number" placeholder="最高价" class="w-[72px] input-field text-sm py-2.5" />
        </div>
        <button @click="$emit('search')" class="btn-primary text-sm px-5 py-2.5 flex items-center gap-1.5 whitespace-nowrap">
          <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"/></svg>
          筛选
        </button>
      </div>

      <div v-if="activeFilters.length > 0" class="flex items-center gap-2 flex-wrap">
        <span class="text-xs text-gray-400">已选条件:</span>
        <span v-for="f in activeFilters" :key="f.label"
          class="inline-flex items-center gap-1 text-xs bg-brand-50 text-brand-700 px-2.5 py-1 rounded-full font-medium cursor-pointer hover:bg-brand-100 transition"
          @click="removeFilter(f.key)"
        >
          {{ f.label }}
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg>
        </span>
        <button @click="clearAll" class="text-xs text-gray-400 hover:text-red-500 transition ml-1">清除全部</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, computed, watch } from 'vue'

const props = defineProps({
  modelValue: Object,
  categories: { type: Array, default: () => [] }
})
const emit = defineEmits(['update:modelValue', 'search'])

const filters = reactive({
  keyword: '',
  category_id: '',
  min_price: null,
  max_price: null,
  condition: '',
  ...props.modelValue
})

function syncToParent() {
  emit('update:modelValue', {
    keyword: filters.keyword,
    category_id: filters.category_id,
    min_price: filters.min_price,
    max_price: filters.max_price,
    condition: filters.condition,
  })
}
watch(filters, syncToParent, { deep: true })

const catMap = computed(() => {
  const m = {}
  props.categories.forEach(c => { m[c.id] = c.name })
  return m
})

const activeFilters = computed(() => {
  const result = []
  if (filters.keyword) result.push({ key: 'keyword', label: `🔍 "${filters.keyword}"` })
  if (filters.category_id) result.push({ key: 'category_id', label: `📁 ${catMap.value[filters.category_id] || '—'}` })
  if (filters.min_price) result.push({ key: 'min_price', label: `≥ ¥${filters.min_price}` })
  if (filters.max_price) result.push({ key: 'max_price', label: `≤ ¥${filters.max_price}` })
  if (filters.condition) result.push({ key: 'condition', label: `🏷 ${filters.condition}` })
  return result
})

function removeFilter(key) {
  if (key === 'keyword') filters.keyword = ''
  else if (key === 'category_id') filters.category_id = null
  else if (key === 'min_price') filters.min_price = null
  else if (key === 'max_price') filters.max_price = null
  else if (key === 'condition') filters.condition = ''
  emit('search')
}

function clearAll() {
  filters.keyword = ''
  filters.category_id = ''
  filters.min_price = null
  filters.max_price = null
  filters.condition = ''
  emit('search')
}
</script>
