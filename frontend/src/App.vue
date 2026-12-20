<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { http } from './api/client'
import type { Review, ReviewPage } from './api/types'

const sections = [
  'Dashboard',
  'Отзывы и вопросы',
  'Анализ отзывов',
  'Анализ конкурентов',
  'Тренды и аномалии',
  'Отчёты',
  'Администрирование',
]

const health = ref<'loading' | 'ok' | 'error'>('loading')
const reviews = ref<Review[]>([])
const error = ref<string | null>(null)

onMounted(async () => {
  try {
    await http.get<{ status: string }>('/health')
    health.value = 'ok'
  } catch {
    health.value = 'error'
  }
  try {
    const page = await http.get<ReviewPage>('/reviews?page=1&size=20')
    reviews.value = page.items
  } catch (e) {
    error.value = e instanceof Error ? e.message : 'Ошибка запроса'
  }
})
</script>

<template>
  <main>
    <h1>Мониторинг отзывов и конкурентов на маркетплейсах</h1>
    <p>API: {{ health }}</p>
    <nav>
      <ul>
        <li v-for="section in sections" :key="section">{{ section }}</li>
      </ul>
    </nav>
    <p v-if="error">Отзывы: {{ error }}</p>
    <p v-else>Загружено отзывов: {{ reviews.length }}</p>
  </main>
</template>
