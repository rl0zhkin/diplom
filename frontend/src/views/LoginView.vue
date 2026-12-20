<script setup lang="ts">
import { ref } from 'vue'
import { ApiError, http } from '../api/client'
import type { TokenResponse, User } from '../api/types'

const emit = defineEmits<{ (e: 'logged-in', user: User): void }>()

const login = ref('')
const password = ref('')
const error = ref<string | null>(null)
const loading = ref(false)

async function submit() {
  error.value = null
  if (!login.value.trim() || !password.value) {
    error.value = 'Введите логин и пароль.'
    return
  }
  loading.value = true
  try {
    const token = await http.post<TokenResponse>('/auth/login', {
      login: login.value.trim(),
      password: password.value,
    })
    localStorage.setItem('access_token', token.access_token)
    const user = await http.get<User>('/auth/me')
    emit('logged-in', user)
  } catch (e) {
    localStorage.removeItem('access_token')
    error.value = e instanceof ApiError ? e.message : 'Не удалось выполнить вход. Попробуйте ещё раз.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <section class="login">
    <h1>Мониторинг отзывов и конкурентов</h1>
    <form class="card" @submit.prevent="submit">
      <h2>Вход в систему</h2>
      <label>
        Логин
        <input v-model="login" type="text" autocomplete="username" />
      </label>
      <label>
        Пароль
        <input v-model="password" type="password" autocomplete="current-password" />
      </label>
      <p v-if="error" class="error" role="alert">{{ error }}</p>
      <button type="submit" :disabled="loading">{{ loading ? 'Вход…' : 'Войти' }}</button>
      <p class="hint">Демо-доступ: admin / admin12345 (администратор), manager / manager12345 (пользователь).</p>
    </form>
  </section>
</template>

<style scoped>
.login {
  max-width: 380px;
  margin: 60px auto;
  padding: 0 16px;
}
.card {
  display: flex;
  flex-direction: column;
  gap: 12px;
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  padding: 20px;
}
label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 14px;
}
input,
select {
  padding: 8px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  font-size: 14px;
}
button {
  padding: 9px 14px;
  border: none;
  border-radius: 6px;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}
button:disabled {
  opacity: 0.6;
  cursor: default;
}
.error {
  color: #b91c1c;
  margin: 0;
  font-size: 14px;
}
.hint {
  color: #6b7280;
  font-size: 12px;
  margin: 0;
}
</style>
