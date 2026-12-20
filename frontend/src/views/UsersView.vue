<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ApiError, http } from '../api/client'
import type { Role, User, UserCreate, UserUpdate } from '../api/types'

const props = defineProps<{ currentUserId: number }>()

const users = ref<User[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const notice = ref<string | null>(null)

const form = reactive({
  login: '',
  password: '',
  role: 'user' as Role,
})

const roleLabels: Record<Role, string> = {
  admin: 'Администратор',
  user: 'Пользователь',
}

async function load() {
  loading.value = true
  error.value = null
  try {
    users.value = await http.get<User[]>('/admin/users')
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось загрузить пользователей.'
  } finally {
    loading.value = false
  }
}

async function createUser() {
  error.value = null
  notice.value = null
  if (!form.login.trim() || form.password.length < 8) {
    error.value = 'Укажите логин и пароль не короче 8 символов.'
    return
  }
  try {
    const payload: UserCreate = {
      login: form.login.trim(),
      password: form.password,
      role: form.role,
    }
    const created = await http.post<User>('/admin/users', payload)
    users.value = [...users.value, created].sort((a, b) => a.id - b.id)
    notice.value = `Пользователь «${created.login}» создан.`
    form.login = ''
    form.password = ''
    form.role = 'user'
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось создать пользователя.'
  }
}

async function changeRole(user: User, role: Role) {
  error.value = null
  notice.value = null
  try {
    const payload: UserUpdate = { role }
    const updated = await http.patch<User>(`/admin/users/${user.id}`, payload)
    replace(updated)
    notice.value = `Роль пользователя «${updated.login}» изменена.`
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось изменить роль.'
    await load()
  }
}

async function toggleActive(user: User) {
  error.value = null
  notice.value = null
  try {
    const payload: UserUpdate = { active: !user.active }
    const updated = await http.patch<User>(`/admin/users/${user.id}`, payload)
    replace(updated)
    notice.value = updated.active
      ? `Пользователь «${updated.login}» разблокирован.`
      : `Пользователь «${updated.login}» заблокирован.`
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось изменить доступ.'
  }
}

async function removeUser(user: User) {
  if (!window.confirm(`Удалить пользователя «${user.login}»?`)) return
  error.value = null
  notice.value = null
  try {
    await http.delete<void>(`/admin/users/${user.id}`)
    users.value = users.value.filter((u) => u.id !== user.id)
    notice.value = `Пользователь «${user.login}» удалён.`
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось удалить пользователя.'
  }
}

function replace(updated: User) {
  users.value = users.value.map((u) => (u.id === updated.id ? updated : u))
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('ru-RU')
}

onMounted(load)
</script>

<template>
  <section class="users">
    <h2>Пользователи и права доступа</h2>

    <form class="create" @submit.prevent="createUser">
      <label>
        Логин
        <input v-model="form.login" type="text" maxlength="64" autocomplete="off" />
      </label>
      <label>
        Пароль
        <input v-model="form.password" type="password" minlength="8" maxlength="128" autocomplete="new-password" />
      </label>
      <label>
        Роль
        <select v-model="form.role">
          <option value="user">Пользователь</option>
          <option value="admin">Администратор</option>
        </select>
      </label>
      <button type="submit">Создать пользователя</button>
    </form>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="notice" class="notice">{{ notice }}</p>
    <p v-if="loading" class="muted">Загрузка…</p>

    <table v-else class="table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Логин</th>
          <th>Роль</th>
          <th>Статус</th>
          <th>Создан</th>
          <th>Действия</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="user in users" :key="user.id">
          <td>{{ user.id }}</td>
          <td>{{ user.login }}<span v-if="user.id === props.currentUserId" class="muted"> (вы)</span></td>
          <td>
            <select
              :value="user.role"
              :disabled="user.id === props.currentUserId"
              @change="changeRole(user, ($event.target as HTMLSelectElement).value as Role)"
            >
              <option value="user">Пользователь</option>
              <option value="admin">Администратор</option>
            </select>
          </td>
          <td>
            <span class="badge" :class="{ blocked: !user.active }">
              {{ user.active ? 'Активен' : 'Заблокирован' }}
            </span>
          </td>
          <td>{{ formatDate(user.created_at) }}</td>
          <td class="actions">
            <button
              class="ghost"
              :disabled="user.id === props.currentUserId"
              @click="toggleActive(user)"
            >
              {{ user.active ? 'Заблокировать' : 'Разблокировать' }}
            </button>
            <button
              class="ghost danger"
              :disabled="user.id === props.currentUserId"
              @click="removeUser(user)"
            >
              Удалить
            </button>
          </td>
        </tr>
      </tbody>
    </table>
    <p class="muted">Роли: {{ roleLabels.admin }}, {{ roleLabels.user }}. Свою учётную запись изменить или удалить нельзя.</p>
  </section>
</template>

<style scoped>
.users {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.create {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 10px;
  align-items: end;
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  padding: 12px;
}
label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 13px;
  color: #374151;
}
input,
select {
  padding: 7px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  font-size: 14px;
}
button {
  padding: 8px 12px;
  border: none;
  border-radius: 6px;
  background: #2563eb;
  color: #fff;
  font-size: 14px;
  cursor: pointer;
}
button.ghost {
  background: #fff;
  border: 1px solid #c3cad4;
  color: #111827;
  font-size: 13px;
}
button.ghost.danger {
  color: #b91c1c;
  border-color: #fca5a5;
}
button:disabled {
  opacity: 0.5;
  cursor: default;
}
.table {
  width: 100%;
  border-collapse: collapse;
  background: #fff;
  border: 1px solid #d9dee5;
  font-size: 14px;
}
.table th,
.table td {
  text-align: left;
  padding: 8px 10px;
  border-bottom: 1px solid #e5e7eb;
}
.actions {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}
.badge {
  border-radius: 10px;
  padding: 2px 8px;
  background: #dcfce7;
  color: #166534;
  font-size: 12px;
}
.badge.blocked {
  background: #fee2e2;
  color: #991b1b;
}
.error {
  color: #b91c1c;
}
.notice {
  color: #166534;
}
.muted {
  color: #6b7280;
  font-size: 13px;
}
</style>
