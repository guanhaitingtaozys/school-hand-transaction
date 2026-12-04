<template>
  <div class="max-w-6xl mx-auto px-4 sm:px-6 py-6 sm:py-8">
    <div class="bg-white rounded-3xl shadow-card overflow-hidden animate-fade-up">
      <div class="relative bg-gradient-to-br from-brand-600 via-brand-700 to-emerald-800 px-6 sm:px-8 pt-8 pb-8 sm:pb-6">
        <div class="flex items-center gap-4 sm:gap-5">
          <div class="relative group flex-shrink-0" :class="{ 'cursor-pointer': isSelf }" @click="isSelf && triggerAvatar()">
            <div class="w-16 h-16 sm:w-20 sm:h-20 rounded-full bg-white/15 backdrop-blur flex items-center justify-center overflow-hidden ring-2 ring-white/25">
              <img v-if="profile.avatar" :src="`http://localhost:5000/uploads/${profile.avatar}`" class="w-full h-full object-cover" />
              <svg v-else class="w-8 h-8 sm:w-10 sm:h-10 text-white/60" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z"/></svg>
            </div>
            <div v-if="isSelf" class="absolute -bottom-1 -right-1 w-6 h-6 rounded-full bg-white flex items-center justify-center shadow-md">
              <svg class="w-3.5 h-3.5 text-brand-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0018.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"/></svg>
            </div>
          </div>
          <input ref="avatarInput" type="file" accept="image/*" @change="uploadAvatar" class="hidden" />
          <div class="flex-1 min-w-0 text-white">
            <div class="flex items-center gap-2 mb-1">
              <h1 class="font-bold text-xl sm:text-2xl truncate">{{ profile.username || '—' }}</h1>
              <span class="text-white/35 text-xs sm:text-sm flex-shrink-0">ID: {{ profile.id }}</span>
            </div>
            <div class="flex flex-wrap items-center gap-x-4 gap-y-1 text-white/60 text-xs sm:text-sm">
              <span v-if="profile.student_id">{{ profile.student_id }}</span>
              <span v-if="profile.phone">{{ profile.phone }}</span>
              <span v-if="profile.email">{{ profile.email }}</span>
            </div>
            <p v-if="profile.signature" class="text-white/50 text-xs mt-1 italic">"{{ profile.signature }}"</p>
            <div class="flex items-center gap-2 mt-2">
              <span class="inline-flex items-center gap-1 bg-white/15 backdrop-blur px-2.5 py-1 rounded-lg text-xs font-medium">
                <svg class="w-3.5 h-3.5 text-yellow-300" fill="currentColor" viewBox="0 0 20 20"><path d="M9.049 2.927c.3-.921 1.603-.921 1.902 0l1.07 3.292a1 1 0 00.95.69h3.462c.969 0 1.371 1.24.588 1.81l-2.8 2.034a1 1 0 00-.364 1.118l1.07 3.292c.3.921-.755 1.688-1.54 1.118l-2.8-2.034a1 1 0 00-1.175 0l-2.8 2.034c-.784.57-1.838-.197-1.539-1.118l1.07-3.292a1 1 0 00-.364-1.118L2.98 8.72c-.783-.57-.38-1.81.588-1.81h3.461a1 1 0 00.951-.69l1.07-3.292z"/></svg>
                信用 {{ profile.credit_score || 100 }}
              </span>
              <span class="bg-white/15 backdrop-blur px-2.5 py-1 rounded-lg text-xs font-medium">
                {{ profile.role === 'admin' ? '管理员' : '普通用户' }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div class="flex flex-col sm:flex-row min-h-[420px]">
        <nav v-if="isSelf" class="sm:w-52 flex-shrink-0 border-b sm:border-b-0 sm:border-r border-gray-100 sm:py-4">
          <div class="flex sm:flex-col overflow-x-auto sm:overflow-visible px-3 sm:px-2 sm:space-y-0.5">
            <template v-for="group in navGroups" :key="group.label">
              <div class="px-3 pt-3 pb-1 first:pt-0 text-[11px] font-semibold text-gray-400 uppercase tracking-wider hidden sm:block">
                {{ group.label }}
              </div>
              <button
                v-for="item in group.items"
                :key="item.key"
                @click="activeNav = item.key"
                class="flex items-center gap-2.5 px-3 py-2.5 rounded-xl text-sm font-medium whitespace-nowrap transition-all duration-200 sm:w-full"
                :class="activeNav === item.key
                  ? 'bg-brand-50 text-brand-700 shadow-sm'
                  : 'text-gray-500 hover:bg-gray-50 hover:text-gray-700'"
              >
                <span class="text-base flex-shrink-0">{{ item.icon }}</span>
                <span class="truncate">{{ item.label }}</span>
                <span v-if="item.count !== undefined" class="ml-auto text-xs text-gray-300 font-normal">{{ item.count }}</span>
              </button>
            </template>
          </div>
        </nav>

        <div v-if="isSelf" class="flex-1 p-4 sm:p-6 min-w-0">
          <div v-if="loading" class="flex items-center justify-center py-20">
            <div class="w-7 h-7 border-[3px] border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
          </div>

          <template v-else>
            <div class="flex items-center justify-between mb-4">
              <h3 class="font-display font-bold text-base text-gray-900">
                {{ currentNavLabel }}
                <span class="text-sm font-normal text-gray-400 ml-1.5">({{ currentItems.length }})</span>
              </h3>
              <router-link v-if="activeNav === 'published'" to="/publish"
                class="text-xs bg-brand-600 text-white px-3.5 py-2 rounded-xl font-medium hover:bg-brand-700 transition active:scale-95 inline-flex items-center gap-1">
                <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4"/></svg>
                发布商品
              </router-link>
            </div>

            <div v-if="activeNav !== 'settings' && currentItems.length === 0" class="flex flex-col items-center justify-center py-16 bg-gray-50/50 rounded-2xl border border-dashed border-gray-200">
              <div class="w-16 h-16 rounded-2xl bg-gray-100 flex items-center justify-center mb-4">
                <svg class="w-8 h-8 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" :d="emptyIcon"/></svg>
              </div>
              <p class="text-gray-400 font-medium text-sm">{{ emptyText }}</p>
              <p class="text-gray-300 text-xs mt-1">{{ emptyHint }}</p>
            </div>

            <div v-else-if="activeNav === 'published'" class="space-y-2">
              <div v-for="p in currentItems" :key="p.id" @click="$router.push(`/product/${p.id}`)"
                class="flex items-center gap-3 p-3 rounded-xl hover:bg-brand-50/30 transition cursor-pointer group border border-transparent hover:border-brand-100"
              >
                <img v-if="p.image" :src="`http://localhost:5000/uploads/${p.image}`" class="w-14 h-14 object-cover rounded-xl flex-shrink-0 bg-gray-100" />
                <div v-else class="w-14 h-14 rounded-xl bg-gray-100 flex items-center justify-center flex-shrink-0">
                  <svg class="w-6 h-6 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M4 16l4.586-4.586a2 2 0 012.828 0L16 16m-2-2l1.586-1.586a2 2 0 012.828 0L20 14m-6-6h.01M6 20h12a2 2 0 002-2V6a2 2 0 00-2-2H6a2 2 0 00-2 2v12a2 2 0 002 2z"/></svg>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-semibold text-gray-800 group-hover:text-brand-600 transition truncate">{{ p.title }}</div>
                  <div class="text-xs text-gray-400 flex items-center gap-2 mt-1">
                    <span class="text-brand-600 font-bold">¥{{ p.price }}</span>
                    <span class="tag text-xs" :class="pStatusTag(p.status)">{{ pStatusLabel(p.status) }}</span>
                    <span>{{ p.view_count }} 浏览</span>
                  </div>
                </div>
                <div class="flex items-center gap-1 flex-shrink-0" v-if="p.status === 'active'">
                  <button @click.stop="startEdit(p)"
                    class="text-xs text-brand-600 hover:text-brand-700 px-2 py-1 rounded-lg hover:bg-brand-50 transition">编辑</button>
                  <button @click.stop="deleteProduct(p.id)"
                    class="text-xs text-gray-400 hover:text-red-500 px-2.5 py-1.5 rounded-lg hover:bg-red-50 transition">下架</button>
                </div>
                <svg v-else class="w-4 h-4 text-gray-300 group-hover:text-brand-400 transition flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
              </div>
            </div>

            <div v-else-if="activeNav === 'sold' || activeNav === 'bought'" class="space-y-2">
              <div v-for="o in currentItems" :key="o.id"
                class="flex items-center gap-3 p-3 rounded-xl hover:bg-brand-50/30 transition group border border-transparent hover:border-brand-100"
              >
                <img v-if="o.image" :src="`http://localhost:5000/uploads/${o.image}`" class="w-14 h-14 object-cover rounded-xl flex-shrink-0 bg-gray-100" />
                <div v-else class="w-14 h-14 rounded-xl flex items-center justify-center flex-shrink-0"
                  :class="activeNav === 'sold' ? 'bg-amber-50' : 'bg-blue-50'">
                  <svg v-if="activeNav === 'sold'" class="w-6 h-6 text-amber-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                  <svg v-else class="w-7 h-7 text-blue-500" fill="none" stroke="currentColor" viewBox="0 0 24 24" stroke-width="1.3"><path stroke-linecap="round" stroke-linejoin="round" d="M3 3h2l.4 2M7 13h10l4-8H5.4"/><circle cx="9" cy="19" r="2"/><circle cx="18" cy="19" r="2"/><path stroke-linecap="round" stroke-linejoin="round" d="M7 13l-1.6-8"/></svg>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-semibold text-gray-800 truncate">{{ o.product_title }}</div>
                  <div class="text-xs text-gray-400 mt-1">
                    {{ activeNav === 'sold' ? '买家' : '卖家' }}:
                    <router-link v-if="o.counterpart_id" :to="`/profile/${o.counterpart_id}`" class="text-brand-600 font-medium hover:underline">{{ o.counterpart_name }}</router-link>
                    <span v-else>{{ o.counterpart_name }}</span>
                    <span class="mx-1.5">·</span> ¥{{ o.total_price }}
                    <span class="mx-1.5">·</span> {{ formatDate(o.created_at) }}
                  </div>
                </div>
                <div class="flex flex-col items-end gap-1 flex-shrink-0">
                  <span class="tag text-xs" :class="oStatusClass(o.status)">{{ oStatusLabel(o.status) }}</span>
                  <div class="flex gap-1">
                    <button v-if="activeNav === 'sold' && o.status === 'pending'"
                      @click.stop="updateOrderStatus(o.id, 'confirmed')"
                      class="text-[11px] text-white bg-brand-600 px-2 py-0.5 rounded-lg font-medium hover:bg-brand-700 transition">确认</button>
                    <button v-if="activeNav === 'bought' && o.status === 'confirmed'"
                      @click.stop="goPay(o.id)"
                      class="text-[11px] text-white bg-brand-600 px-2 py-0.5 rounded-lg font-medium hover:bg-brand-700 transition">去支付 💳</button>
                    <button v-if="activeNav === 'bought' && o.status === 'paid'"
                      @click.stop="updateOrderStatus(o.id, 'completed')"
                      class="text-[11px] text-white bg-brand-600 px-2 py-0.5 rounded-lg font-medium hover:bg-brand-700 transition">确认收货</button>
                    <button v-if="o.status === 'pending'"
                      @click.stop="updateOrderStatus(o.id, 'cancelled')"
                      class="text-[11px] text-red-500 px-2 py-0.5 rounded-lg font-medium hover:bg-red-50 transition">取消</button>
                    <button v-if="o.status === 'completed' && !o.has_reviewed"
                      @click.stop="showReview(o)"
                      class="text-[11px] text-accent-500 px-2 py-0.5 rounded-lg font-medium hover:bg-accent-50 transition">⭐ 评价</button>
                    <button v-if="o.status === 'completed' && o.has_reviewed"
                      @click.stop="viewMyReview(o)"
                      class="text-[11px] text-gray-500 px-2 py-0.5 rounded-lg font-medium hover:bg-gray-100 transition">查看评价</button>
                  </div>
                </div>
              </div>
            </div>

            <div v-else-if="activeNav === 'favorites'" class="grid grid-cols-2 sm:grid-cols-3 gap-4">
              <ProductCard v-for="p in currentItems" :key="p.id" :product="p" />
            </div>

            <div v-else-if="activeNav === 'consultations'" class="space-y-2">
              <div v-for="c in currentItems" :key="c.id" @click="$router.push(`/chat/${c.id}`)"
                class="flex items-center gap-3 p-3 rounded-xl hover:bg-brand-50/30 transition cursor-pointer group border border-transparent hover:border-brand-100"
              >
                <img v-if="c.product_image" :src="`http://localhost:5000/uploads/${c.product_image}`" class="w-14 h-14 object-cover rounded-xl flex-shrink-0 bg-gray-100" />
                <div v-else class="w-14 h-14 rounded-xl bg-brand-50 flex items-center justify-center flex-shrink-0">
                  <svg class="w-6 h-6 text-brand-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"/></svg>
                </div>
                <div class="flex-1 min-w-0">
                  <div class="text-sm font-semibold text-gray-800 group-hover:text-brand-600 transition truncate">{{ c.product_title }}</div>
                  <div class="text-xs text-gray-400 mt-1">
                    {{ c.my_role === 'buyer' ? '卖家' : '买家' }}: {{ c.seller_name || c.buyer_name }}
                    <span class="mx-1.5">·</span> ¥{{ c.product_price }}
                  </div>
                  <div v-if="c.last_message" class="text-xs text-gray-300 truncate mt-0.5">{{ c.last_message }}</div>
                </div>
                <svg class="w-4 h-4 text-gray-300 group-hover:text-brand-400 transition flex-shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7"/></svg>
              </div>
            </div>

            <div v-else-if="activeNav === 'settings'" class="max-w-2xl divide-y divide-gray-100">
              <div class="pb-5">
                <h4 class="text-sm font-semibold text-gray-800 mb-3">基本资料</h4>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">昵称</label>
                    <input v-model="editForm.username" class="w-full input-field text-sm py-2.5" placeholder="你的昵称" />
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">性别</label>
                    <div class="flex gap-2">
                      <button v-for="g in genders" :key="g.value" @click="editForm.gender = g.value"
                        class="flex-1 py-2.5 rounded-xl text-sm font-medium border-2 transition-all"
                        :class="editForm.gender === g.value ? 'border-brand-400 bg-brand-50 text-brand-700' : 'border-gray-100 text-gray-400 hover:border-gray-200'"
                      >{{ g.emoji }} {{ g.label }}</button>
                    </div>
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">生日</label>
                    <input v-model="editForm.birthday" type="date" class="w-full input-field text-sm py-2.5" />
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">手机号</label>
                    <input v-model="editForm.phone" class="w-full input-field text-sm py-2.5" placeholder="输入手机号" />
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">邮箱</label>
                    <input v-model="editForm.email" class="w-full input-field text-sm py-2.5" placeholder="输入邮箱" />
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">学号</label>
                    <input v-model="editForm.student_id" class="w-full input-field text-sm py-2.5" placeholder="输入学号" />
                  </div>
                </div>
                <div class="mt-3">
                  <label class="text-xs font-medium text-gray-500 block mb-1">个性签名</label>
                  <div class="relative">
                    <textarea v-model="editForm.signature" rows="2" maxlength="100"
                      class="w-full input-field text-sm py-2.5 resize-none" placeholder="说点什么吧，让大家更了解你..."></textarea>
                    <span class="absolute bottom-2 right-3 text-[10px] text-gray-300">{{ (editForm.signature || '').length }}/100</span>
                  </div>
                </div>
                <div class="mt-3">
                  <label class="text-xs font-medium text-gray-500 block mb-1">收货地址</label>
                  <input v-model="editForm.address" class="w-full input-field text-sm py-2.5" placeholder="例如：XX大学XX校区X号楼" />
                </div>
                <button @click="saveProfile" class="btn-primary text-sm px-8 py-2.5 mt-4" :disabled="saving">
                  {{ saving ? '保存中...' : '保存修改' }}
                </button>
              </div>

              <div class="py-5">
                <h4 class="text-sm font-semibold text-gray-800 mb-3 flex items-center gap-2">
                  <svg class="w-4 h-4 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 7a2 2 0 012 2m4 0a6 6 0 01-7.743 5.743L11 17H9v2H7v2H4a1 1 0 01-1-1v-2.586a1 1 0 01.293-.707l5.964-5.964A6 6 0 1121 9z"/></svg>
                  修改密码
                </h4>
                <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">旧密码</label>
                    <input v-model="pwForm.old_password" type="password" class="w-full input-field text-sm py-2.5" placeholder="输入旧密码" />
                  </div>
                  <div>
                    <label class="text-xs font-medium text-gray-500 block mb-1">新密码</label>
                    <input v-model="pwForm.new_password" type="password" class="w-full input-field text-sm py-2.5" placeholder="至少6位新密码" />
                  </div>
                </div>
                <p v-if="pwError" class="text-xs text-red-500 mt-2">{{ pwError }}</p>
                <p v-if="pwSuccess" class="text-xs text-brand-600 mt-2">{{ pwSuccess }}</p>
                <button @click="changePassword" class="mt-3 px-5 py-2 rounded-xl text-sm font-medium bg-gray-100 text-gray-600 hover:bg-gray-200 transition active:scale-95" :disabled="changingPw">
                  {{ changingPw ? '修改中...' : '修改密码' }}
                </button>
              </div>

              <div class="py-5">
                <h4 class="text-sm font-semibold text-red-500 mb-2 flex items-center gap-2">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-2.5L13.732 4c-.77-.833-1.964-.833-2.732 0L4.082 16.5c-.77.833.192 2.5 1.732 2.5z"/></svg>
                  危险操作
                </h4>
                <p class="text-xs text-gray-400 mb-3">注销账号将删除所有数据且不可恢复</p>
                <button @click="deactivateAccount" class="px-5 py-2 rounded-xl text-sm font-medium border-2 border-red-200 text-red-500 hover:bg-red-50 transition active:scale-95">
                  注销账号
                </button>
              </div>
            </div>
          </template>
        </div>

        <div v-else class="flex-1 p-4 sm:p-6 min-w-0">
          <div v-if="loading" class="flex items-center justify-center py-20">
            <div class="w-7 h-7 border-[3px] border-brand-200 border-t-brand-600 rounded-full animate-spin"></div>
          </div>
          <template v-else>
            <h3 class="font-display font-bold text-base text-gray-900 mb-4">📋 用户资料</h3>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 mb-6">
              <div class="bg-gray-50 rounded-2xl p-4">
                <span class="text-xs text-gray-400 block mb-1">性别</span>
                <span class="text-sm font-medium text-gray-700">{{ genderLabel(profile.gender) }}</span>
              </div>
              <div class="bg-gray-50 rounded-2xl p-4">
                <span class="text-xs text-gray-400 block mb-1">生日</span>
                <span class="text-sm font-medium text-gray-700">{{ profile.birthday || '未设置' }}</span>
              </div>
              <div class="bg-gray-50 rounded-2xl p-4">
                <span class="text-xs text-gray-400 block mb-1">地址</span>
                <span class="text-sm font-medium text-gray-700">{{ profile.address || '未设置' }}</span>
              </div>
              <div class="bg-gray-50 rounded-2xl p-4">
                <span class="text-xs text-gray-400 block mb-1">注册时间</span>
                <span class="text-sm font-medium text-gray-700">{{ formatDate(profile.created_at) }}</span>
              </div>
            </div>

            <h3 class="font-display font-bold text-base text-gray-900 mb-4">⭐ 收到的评价</h3>
            <div v-if="userReviews.length" class="space-y-3">
              <div v-for="r in userReviews" :key="r.id" class="bg-gray-50 rounded-2xl p-4">
                <div class="flex items-center gap-2 mb-1.5">
                  <span class="text-sm font-semibold text-gray-700">{{ r.reviewer_name }}</span>
                  <div class="flex gap-0.5">
                    <span v-for="i in 5" :key="i" class="text-xs" :class="i <= r.rating ? '' : 'opacity-20 grayscale'">⭐</span>
                  </div>
                </div>
                <p class="text-sm text-gray-500">{{ r.content || '用户未留下文字评价' }}</p>
                <span class="text-xs text-gray-300 mt-1 block">{{ formatDate(r.created_at) }}</span>
              </div>
            </div>
            <div v-else class="text-center py-12 text-gray-400">
              <div class="text-4xl mb-3">📭</div>
              <p class="text-sm">暂无评价</p>
            </div>
          </template>
        </div>
      </div>
    </div>

    <div v-if="showEdit" class="fixed inset-0 z-50 flex items-center justify-center bg-black/30 backdrop-blur-sm" @click.self="showEdit = false">
      <div class="bg-white rounded-2xl shadow-2xl p-6 w-full max-w-lg mx-4 max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-bold text-gray-800">编辑商品</h3>
          <button @click="showEdit = false" class="p-1 rounded-lg hover:bg-gray-100 transition">&times;</button>
        </div>
        <div class="space-y-3">
          <div>
             <label class="text-xs font-medium text-gray-500 mb-1 block">商品标题</label>
             <input v-model="editProductForm.title" class="w-full px-3 py-2 text-sm border border-gray-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition" placeholder="请输入商品标题" />
           </div>
           <div>
             <label class="text-xs font-medium text-gray-500 mb-1 block">价格 ¥</label>
             <input v-model.number="editProductForm.price" type="number" step="0.01" min="0" class="w-full px-3 py-2 text-sm border border-gray-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition" placeholder="0.00" />
           </div>
           <div>
             <label class="text-xs font-medium text-gray-500 mb-1 block">交易地点</label>
             <input v-model="editProductForm.location" class="w-full px-3 py-2 text-sm border border-gray-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition" placeholder="如：勤-212" />
           </div>
           <div>
             <label class="text-xs font-medium text-gray-500 mb-1 block">商品描述</label>
             <textarea v-model="editProductForm.description" rows="3" class="w-full px-3 py-2 text-sm border border-gray-200 rounded-xl focus:ring-2 focus:ring-brand-500/20 focus:border-brand-500 outline-none transition resize-none" placeholder="描述商品的成色、使用情况等"></textarea>
           </div>
        </div>
        <div class="flex gap-2 mt-5">
          <button @click="showEdit = false" class="flex-1 px-4 py-2.5 text-sm font-medium text-gray-500 bg-gray-100 rounded-xl hover:bg-gray-200 transition">取消</button>
          <button @click="saveEdit" :disabled="savingEdit" class="flex-1 px-4 py-2.5 text-sm font-medium text-white bg-brand-600 rounded-xl hover:bg-brand-700 transition active:scale-95 disabled:opacity-50">
            {{ savingEdit ? '保存中...' : '保存修改' }}
          </button>
        </div>
      </div>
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

    <div v-if="toast" class="fixed top-6 left-1/2 -translate-x-1/2 z-[9999] px-4 py-2.5 rounded-xl text-sm font-semibold shadow-glass animate-fade-up"
      :class="toast.type === 'success' ? 'bg-brand-600 text-white' : 'bg-red-500 text-white'">
      {{ toast.msg }}
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'
import ProductCard from '../components/ProductCard.vue'

const route = useRoute()
const API = 'http://localhost:5000/api'
const profile = ref({})
const myProducts = ref([])
const soldOrders = ref([])
const boughtOrders = ref([])
const myFavorites = ref([])
const myConsultations = ref([])
const userReviews = ref([])
const loading = ref(false)
const activeNav = ref('published')
const saving = ref(false)
const avatarInput = ref(null)
const toast = ref(null)
const reviewOrder = ref(null)
const reviewRating = ref(5)
const reviewContent = ref('')
const reviewViewOnly = ref(false)
const editForm = reactive({ username: '', phone: '', email: '', student_id: '', signature: '', gender: '', birthday: '', address: '' })
const pwForm = reactive({ old_password: '', new_password: '' })
const pwError = ref('')
const pwSuccess = ref('')
const changingPw = ref(false)
const showEdit = ref(false)
const savingEdit = ref(false)
const editingId = ref(null)
const editProductForm = reactive({ title: '', price: 0, location: '', description: '' })

const currentUserId = computed(() => {
  const user = JSON.parse(localStorage.getItem('user') || '{}')
  return String(user.id || '')
})

const isSelf = computed(() => {
  const paramId = route.params.id
  if (!paramId) return true
  return String(paramId) === currentUserId.value
})

function genderLabel(g) { return { male: '男', female: '女', other: '保密' }[g] || '未设置' }

const genders = [
  { value: 'male', label: '男', emoji: '👦' },
  { value: 'female', label: '女', emoji: '👧' },
  { value: 'other', label: '保密', emoji: '🤫' },
]

const navGroups = computed(() => [
  {
    label: '我的交易',
    items: [
      { key: 'published', label: '我发布的', icon: '📦', count: myProducts.value.length },
      { key: 'sold', label: '我卖出的', icon: '💰', count: soldOrders.value.length },
      { key: 'bought', label: '我买到的', icon: '�', count: boughtOrders.value.length },
    ]
  },
  {
    label: '其他',
    items: [
      { key: 'favorites', label: '我的收藏', icon: '❤️', count: myFavorites.value.length },
      { key: 'consultations', label: '咨询记录', icon: '💬', count: myConsultations.value.length },
    ]
  },
  {
    label: '账户',
    items: [
      { key: 'settings', label: '账号设置', icon: '⚙️' },
    ]
  },
])

const currentNavLabel = computed(() => {
  for (const g of navGroups.value) {
    const item = g.items.find(i => i.key === activeNav.value)
    if (item) return item.label
  }
  return ''
})

const currentItems = computed(() => {
  switch (activeNav.value) {
    case 'published': return myProducts.value
    case 'sold': return soldOrders.value
    case 'bought': return boughtOrders.value
    case 'favorites': return myFavorites.value
    case 'consultations': return myConsultations.value
    default: return []
  }
})

const emptyIcon = computed(() => {
  const icons = {
    published: 'M20 7l-8-4-8 4m16 0l-8 4m8-4v10l-8 4m0-10L4 7m8 4v10M4 7v10l8 4',
    sold: 'M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z',
    bought: 'M16 11V7a4 4 0 00-8 0v4M5 9h14l1 12H4L5 9z',
    favorites: 'M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z',
    consultations: 'M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z',
  }
  return icons[activeNav.value] || icons.published
})

const emptyText = computed(() => {
  const texts = {
    published: '还没有发布商品', sold: '还没有卖出的商品',
    bought: '还没有买到的商品', favorites: '暂无收藏商品',
    consultations: '暂无咨询记录',
  }
  return texts[activeNav.value] || '暂无数据'
})

const emptyHint = computed(() => {
  const hints = {
    published: '点击右上角「发布商品」开始', sold: '商品被购买后将显示在这里',
    bought: '购买商品后将显示在这里', favorites: '浏览商品时点击❤️收藏',
    consultations: '浏览商品时点击「咨询卖家」开始交流',
  }
  return hints[activeNav.value] || ''
})

function showToast(msg, type = 'success') {
  toast.value = { msg, type }
  setTimeout(() => toast.value = null, 2500)
}

function pStatusLabel(s) { return { active:'在售',reserved:'已预定',sold:'已售出',removed:'已下架' }[s]||s }
function pStatusTag(s) { return { active:'tag-green',reserved:'tag-orange',sold:'tag-gray',removed:'tag-gray' }[s]||'tag-gray' }
function oStatusLabel(s) { return { pending:'待确认',confirmed:'待付款',paid:'待收货',completed:'已完成',cancelled:'已取消' }[s]||s }
function oStatusClass(s) { return { pending:'tag-orange',confirmed:'tag-blue',paid:'tag-blue',completed:'tag-green',cancelled:'tag-gray' }[s]||'tag-gray' }
function formatDate(d) { return d ? new Date(d).toLocaleDateString('zh-CN') : '' }

async function loadAll() {
  if (isSelf.value) {
    await loadSelfProfile()
  } else {
    await loadOtherProfile()
  }
}

async function loadSelfProfile() {
  loading.value = true
  const token = localStorage.getItem('token')
  try {
    const [pRes, prodRes, favRes, consultRes, orderBuyer, orderSeller] = await Promise.all([
      axios.get(`${API}/user/profile`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API}/my-products`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API}/favorites`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API}/user/consultations`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API}/orders?role=buyer`, { headers: { Authorization: `Bearer ${token}` } }),
      axios.get(`${API}/orders?role=seller`, { headers: { Authorization: `Bearer ${token}` } }),
    ])
    profile.value = pRes.data
    myProducts.value = prodRes.data
    myFavorites.value = favRes.data
    myConsultations.value = consultRes.data
    soldOrders.value = orderSeller.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    boughtOrders.value = orderBuyer.data.sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    editForm.username = pRes.data.username || ''
    editForm.phone = pRes.data.phone || ''
    editForm.email = pRes.data.email || ''
    editForm.student_id = pRes.data.student_id || ''
    editForm.signature = pRes.data.signature || ''
    editForm.gender = pRes.data.gender || ''
    editForm.birthday = pRes.data.birthday || ''
    editForm.address = pRes.data.address || ''
  } catch (e) { console.error(e) } finally { loading.value = false }
}

async function updateOrderStatus(id, status) {
  const token = localStorage.getItem('token')
  try {
    await axios.put(`${API}/orders/${id}/status`, { status }, { headers: { Authorization: `Bearer ${token}` } })
    showToast(status === 'cancelled' ? '订单已取消' : '操作成功')
    loadAll()
  } catch (e) {
    showToast(e.response?.data?.error || '操作失败', 'error')
  }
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
    showToast('支付链接已复制，请在系统浏览器中打开')
  } catch (e) {
    showToast(e.response?.data?.error || '发起支付失败', 'error')
  }
}

function triggerAvatar() { avatarInput.value?.click() }

async function uploadAvatar(e) {
  const file = e.target.files[0]
  if (!file) return
  const token = localStorage.getItem('token')
  const fd = new FormData(); fd.append('avatar', file)
  try {
    const res = await axios.put(`${API}/user/profile`, fd, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'multipart/form-data' }
    })
    profile.value = res.data
    showToast('头像已更新')
  } catch (e) { showToast(e.response?.data?.error || '上传失败', 'error') }
}

async function saveProfile() {
  saving.value = true
  const token = localStorage.getItem('token')
  try {
    const fd = new FormData()
    fd.append('username', editForm.username)
    fd.append('phone', editForm.phone)
    fd.append('email', editForm.email)
    fd.append('student_id', editForm.student_id)
    fd.append('signature', editForm.signature)
    fd.append('gender', editForm.gender)
    fd.append('birthday', editForm.birthday)
    fd.append('address', editForm.address)
    const res = await axios.put(`${API}/user/profile`, fd, {
      headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'multipart/form-data' }
    })
    profile.value = res.data
    const stored = JSON.parse(localStorage.getItem('user') || '{}')
    stored.username = res.data.username
    stored.credit_score = res.data.credit_score
    localStorage.setItem('user', JSON.stringify(stored))
    showToast('资料已保存')
  } catch (e) { showToast(e.response?.data?.error || '保存失败', 'error') } finally { saving.value = false }
}

async function deleteProduct(id) {
  if (!confirm('确定要下架该商品吗？')) return
  const token = localStorage.getItem('token')
  try {
    await axios.delete(`${API}/products/${id}`, { headers: { Authorization: `Bearer ${token}` } })
    showToast('已下架')
    loadAll()
  } catch (e) { showToast(e.response?.data?.error || '操作失败', 'error') }
}

function startEdit(p) {
  editingId.value = p.id
  editProductForm.title = p.title
  editProductForm.price = p.price
  editProductForm.location = p.location || ''
  editProductForm.description = p.description || ''
  showEdit.value = true
}

async function saveEdit() {
  if (!editProductForm.title.trim()) { showToast('请输入商品标题', 'error'); return }
  if (!editProductForm.price || editProductForm.price <= 0) { showToast('请输入有效价格', 'error'); return }
  savingEdit.value = true
  const token = localStorage.getItem('token')
  try {
    await axios.put(`${API}/products/${editingId.value}`, {
      title: editProductForm.title,
      price: editProductForm.price,
      location: editProductForm.location,
      description: editProductForm.description,
    }, { headers: { Authorization: `Bearer ${token}` } })
    showToast('商品已更新')
    showEdit.value = false
    loadAll()
  } catch (e) { showToast(e.response?.data?.error || '保存失败', 'error') } finally { savingEdit.value = false }
}

async function changePassword() {
  pwError.value = ''
  pwSuccess.value = ''
  if (!pwForm.old_password || !pwForm.new_password) {
    pwError.value = '请填写旧密码和新密码'
    return
  }
  if (pwForm.new_password.length < 6) {
    pwError.value = '新密码至少6位'
    return
  }
  changingPw.value = true
  const token = localStorage.getItem('token')
  try {
    await axios.put(`${API}/user/change-password`, {
      old_password: pwForm.old_password,
      new_password: pwForm.new_password,
    }, { headers: { Authorization: `Bearer ${token}` } })
    pwSuccess.value = '密码修改成功'
    pwForm.old_password = ''
    pwForm.new_password = ''
  } catch (e) {
    pwError.value = e.response?.data?.error || '修改失败'
  } finally { changingPw.value = false }
}

async function deactivateAccount() {
  if (!confirm('确定要注销账号吗？这将永久删除所有数据且不可恢复！')) return
  if (!confirm('再次确认：真的要注销账号吗？')) return
  showToast('请联系管理员处理注销申请', 'success')
}

async function loadOtherProfile() {
  loading.value = true
  const userId = route.params.id
  try {
    const [pRes, reviewsRes] = await Promise.all([
      axios.get(`${API}/users/${userId}/profile`),
      axios.get(`${API}/users/${userId}/reviews`),
    ])
    profile.value = pRes.data
    userReviews.value = reviewsRes.data
  } catch (e) {
    showToast(e.response?.data?.error || '加载失败', 'error')
  } finally { loading.value = false }
}

function showReview(o) { reviewOrder.value = o; reviewRating.value = 5; reviewContent.value = ''; reviewViewOnly.value = false }

function viewMyReview(o) {
  reviewOrder.value = o
  reviewRating.value = o.my_review?.rating || 5
  reviewContent.value = o.my_review?.content || ''
  reviewViewOnly.value = true
}

async function submitReview() {
  const token = localStorage.getItem('token')
  try {
    await axios.post(`${API}/reviews`, { order_id: reviewOrder.value.id, rating: reviewRating.value, content: reviewContent.value }, { headers: { Authorization: `Bearer ${token}` } })
    showToast('评价成功')
    reviewOrder.value = null
    loadAll()
  } catch (e) {
    showToast(e.response?.data?.error || '评价失败', 'error')
  }
}

watch(() => route.params.id, () => {
  loadAll()
})

onMounted(loadAll)
</script>
