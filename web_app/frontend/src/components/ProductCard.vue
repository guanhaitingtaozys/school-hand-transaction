<template>
  <router-link :to="`/product/${product.id}`" class="block group">
    <div class="bg-white rounded-2xl overflow-hidden shadow-card card-hover h-full flex flex-col">
      <div class="relative aspect-square bg-gray-50 overflow-hidden">
        <img
          v-if="product.image"
          :src="`http://localhost:5000/uploads/${product.image}`"
          :alt="product.title"
          class="w-full h-full object-cover transition-transform duration-500 group-hover:scale-110"
          loading="lazy"
        />
        <div v-else class="w-full h-full flex items-center justify-center">
          <span class="text-5xl opacity-20">{{ product.title?.charAt(0) || '📦' }}</span>
        </div>
        <div class="absolute top-2.5 left-2.5">
          <span class="tag text-xs" :class="conditionTag(product.condition)">
            {{ product.condition || '成色' }}
          </span>
        </div>
        <div v-if="product.original_price && product.original_price > product.price" class="absolute top-2.5 right-2.5 bg-red-500 text-white text-xs font-bold px-2 py-0.5 rounded-lg">
          {{ Math.round((1 - product.price/product.original_price) * 100) }}% OFF
        </div>
      </div>
      <div class="p-3.5 flex-1 flex flex-col gap-1.5">
        <h3 class="font-medium text-sm text-gray-800 line-clamp-2 leading-snug group-hover:text-brand-700 transition-colors">
          {{ product.title }}
        </h3>
        <div class="flex items-baseline gap-1.5 mt-auto">
          <span class="text-brand-700 font-bold text-lg leading-none">¥{{ product.price }}</span>
          <span v-if="product.original_price" class="text-gray-300 text-xs line-through leading-none">¥{{ product.original_price }}</span>
        </div>
        <div class="flex items-center justify-between text-xs text-gray-400 pt-0.5">
          <span class="flex items-center gap-1">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 16.657L13.414 20.9a1.998 1.998 0 01-2.827 0l-4.244-4.243a8 8 0 1111.314 0z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 11a3 3 0 11-6 0 3 3 0 016 0z"/></svg>
            {{ product.location || '校内' }}
          </span>
          <span class="flex items-center gap-1">
            <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z"/></svg>
            {{ product.view_count || 0 }}
          </span>
        </div>
      </div>
    </div>
  </router-link>
</template>

<script setup>
defineProps({ product: Object })

function conditionTag(c) {
  if (!c) return 'tag-gray'
  if (c.includes('全新')) return 'tag-green'
  if (c.includes('九')) return 'tag-blue'
  if (c.includes('七')) return 'tag-orange'
  return 'tag-gray'
}
</script>
