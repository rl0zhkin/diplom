<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { http } from './api/client'
import type { User } from './api/types'
import LoginView from './views/LoginView.vue'
import ProductsView from './views/ProductsView.vue'
import ReviewsView from './views/ReviewsView.vue'
import UsersView from './views/UsersView.vue'

type Tab = 'reviews' | 'products' | 'users'

const user = ref<User | null>(null)
const ready = ref(false)
const tab = ref<Tab>('reviews')

const isAdmin = computed(() => user.value?.role === 'admin')
const roleLabel = computed(() => (isAdmin.value ? 'Администратор' : 'Пользователь'))

onMounted(async () => {
  if (localStorage.getItem('access_token')) {
    try {
      user.value = await http.get<User>('/auth/me')
    } catch {
      localStorage.removeItem('access_token')
    }
  }
  ready.value = true
})

function onLoggedIn(loggedIn: User) {
  user.value = loggedIn
  tab.value = 'reviews'
}

async function logout() {
  try {
    await http.post('/auth/logout')
  } catch {
    // Session may already be expired.
  }
  localStorage.removeItem('access_token')
  user.value = null
  tab.value = 'reviews'
}
</script>

<template>
  <div v-if="!ready" class="center">Загрузка…</div>
  <LoginView v-else-if="!user" @logged-in="onLoggedIn" />
  <div v-else class="app">
    <header>
      <strong>Мониторинг отзывов и конкурентов</strong>
      <div class="account">
        <span>{{ user.login }} · {{ roleLabel }}</span>
        <button class="ghost" @click="logout">Выйти</button>
      </div>
    </header>
    <nav>
      <button :class="{ active: tab === 'reviews' }" @click="tab = 'reviews'">Отзывы и вопросы</button>
      <button :class="{ active: tab === 'products' }" @click="tab = 'products'">Мои товары</button>
      <button v-if="isAdmin" :class="{ active: tab === 'users' }" @click="tab = 'users'">Пользователи</button>
    </nav>
    <main>
      <ReviewsView v-if="tab === 'reviews'" />
      <ProductsView v-else-if="tab === 'products'" />
      <UsersView v-else-if="isAdmin && tab === 'users'" :current-user-id="user.id" />
    </main>
  </div>
</template>

<style>
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  font-family: system-ui, -apple-system, 'Segoe UI', Roboto, Arial, sans-serif;
  background: #f3f5f8;
  color: #111827;
}
</style>

<style scoped>
.center {
  padding: 40px;
  text-align: center;
}
.app {
  max-width: 1100px;
  margin: 0 auto;
  padding: 16px;
}
header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 12px;
}
.account {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 14px;
  color: #374151;
}
nav {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  border-bottom: 1px solid #d9dee5;
}
nav button {
  padding: 8px 14px;
  border: none;
  border-bottom: 2px solid transparent;
  background: none;
  font-size: 14px;
  cursor: pointer;
  color: #4b5563;
}
nav button.active {
  border-bottom-color: #2563eb;
  color: #1d4ed8;
  font-weight: 600;
}
button.ghost {
  padding: 6px 12px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
  font-size: 13px;
}
</style>
