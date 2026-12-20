<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { ApiError, http } from '../api/client'
import type { ProductAnalytics, Sentiment } from '../api/types'

const props = defineProps<{ productId: number }>()
const emit = defineEmits<{ back: [] }>()

function isoDate(date: Date): string {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

const defaultEnd = new Date()
const defaultStart = new Date(defaultEnd.getTime() - 89 * 24 * 3600 * 1000)

const dateFrom = ref(isoDate(defaultStart))
const dateTo = ref(isoDate(defaultEnd))

const analytics = ref<ProductAnalytics | null>(null)
const loading = ref(false)
const error = ref<string | null>(null)

const sentimentLabels: Record<Sentiment, string> = {
  positive: 'Положительный',
  neutral: 'Нейтральный',
  negative: 'Отрицательный',
}

const maxDynamicsCount = computed(() => {
  const counts = analytics.value?.dynamics.map((p) => p.reviews_count) ?? []
  return counts.length ? Math.max(...counts) : 1
})

async function load() {
  loading.value = true
  error.value = null
  try {
    const params = new URLSearchParams()
    if (dateFrom.value) params.set('date_from', `${dateFrom.value}T00:00:00`)
    if (dateTo.value) params.set('date_to', `${dateTo.value}T23:59:59`)
    analytics.value = await http.get<ProductAnalytics>(
      `/products/${props.productId}/analytics?${params.toString()}`,
    )
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось загрузить аналитику товара.'
  } finally {
    loading.value = false
  }
}

function percent(value: number): string {
  return `${Math.round(value * 100)}%`
}

function formatDate(value: string): string {
  return new Date(value).toLocaleDateString('ru-RU')
}

function formatDateTime(value: string): string {
  return new Date(value).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })
}

function formatRating(value: number | null | undefined): string {
  return value == null ? '—' : value.toFixed(2)
}

watch(() => props.productId, load)
onMounted(load)
</script>

<template>
  <section class="analytics">
    <div class="toolbar">
      <div>
        <h2>{{ analytics?.product.name ?? 'Подробная аналитика товара' }}</h2>
        <p v-if="analytics" class="muted">
          {{ analytics.product.marketplace }}
          <span v-if="analytics.product.url"> · {{ analytics.product.url }}</span>
        </p>
      </div>
      <button class="ghost" @click="emit('back')">← К списку товаров</button>
    </div>

    <form class="period" @submit.prevent="load">
      <label>
        С даты
        <input v-model="dateFrom" type="date" @change="load" />
      </label>
      <label>
        По даты
        <input v-model="dateTo" type="date" @change="load" />
      </label>
      <button type="submit">Показать</button>
    </form>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-else-if="loading" class="muted">Загрузка…</p>

    <template v-else-if="analytics">
      <div class="cards">
        <div class="card">
          <span class="muted">Отзывов за период</span>
          <strong>{{ analytics.total_reviews }}</strong>
        </div>
        <div class="card">
          <span class="muted">Средний рейтинг за период</span>
          <strong>★ {{ formatRating(analytics.average_rating) }}</strong>
        </div>
        <div class="card">
          <span class="muted">Рейтинг за всё время</span>
          <strong>★ {{ formatRating(analytics.product.rating) }}</strong>
        </div>
        <div class="card">
          <span class="muted">Всего отзывов</span>
          <strong>{{ analytics.product.reviews_count }}</strong>
        </div>
      </div>

      <p v-if="analytics.total_reviews === 0" class="empty">
        Отзывов за выбранный период нет. Измените период.
      </p>

      <template v-else>
        <h3>Доли тональностей</h3>
        <div class="sentiments">
          <div v-for="item in analytics.sentiments" :key="item.sentiment" class="sentiment-row">
            <span class="sentiment-label">{{ sentimentLabels[item.sentiment] }}</span>
            <div class="bar">
              <div class="bar-fill" :class="item.sentiment" :style="{ width: percent(item.share) }"></div>
            </div>
            <span class="sentiment-value">{{ item.count }} · {{ percent(item.share) }}</span>
          </div>
        </div>

        <h3>Частые темы</h3>
        <p v-if="analytics.themes.length === 0" class="muted">Темы не найдены.</p>
        <table v-else class="table">
          <thead>
            <tr>
              <th>Тема</th>
              <th>Отзывов</th>
              <th>Доля</th>
              <th>Доля негатива</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="theme in analytics.themes" :key="theme.theme">
              <td>{{ theme.theme }}</td>
              <td>{{ theme.count }}</td>
              <td>{{ percent(theme.share) }}</td>
              <td>
                <div class="inline-bar">
                  <div class="bar">
                    <div class="bar-fill negative" :style="{ width: percent(theme.negative_share) }"></div>
                  </div>
                  <span>{{ percent(theme.negative_share) }}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>

        <h3>Динамика по неделям</h3>
        <table class="table">
          <thead>
            <tr>
              <th>Неделя с</th>
              <th>Отзывов</th>
              <th>Средний рейтинг</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="point in analytics.dynamics" :key="point.period_start">
              <td>{{ formatDate(point.period_start) }}</td>
              <td>
                <div class="inline-bar">
                  <div class="bar">
                    <div
                      class="bar-fill neutral"
                      :style="{ width: `${Math.round((point.reviews_count / maxDynamicsCount) * 100)}%` }"
                    ></div>
                  </div>
                  <span>{{ point.reviews_count }}</span>
                </div>
              </td>
              <td>{{ formatRating(point.average_rating) }}</td>
            </tr>
          </tbody>
        </table>

        <h3>Примеры отзывов по темам</h3>
        <p v-if="analytics.examples.length === 0" class="muted">Примеров нет.</p>
        <div v-for="group in analytics.examples" :key="group.theme" class="examples">
          <h4>{{ group.theme }}</h4>
          <ul class="list">
            <li v-for="review in group.reviews" :key="review.id" class="item">
              <div class="item-head">
                <span v-if="review.rating" class="rating">★ {{ review.rating }}</span>
                <span class="date">{{ formatDateTime(review.published_at) }}</span>
              </div>
              <p class="text">{{ review.text }}</p>
              <span class="muted">{{ review.author ?? 'Аноним' }}</span>
            </li>
          </ul>
        </div>
      </template>
    </template>
  </section>
</template>

<style scoped>
.analytics {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.toolbar {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}
.toolbar h2 {
  margin: 0 0 4px;
}
.period {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 200px));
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
input {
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
.cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px;
}
.card {
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.card strong {
  font-size: 22px;
}
.sentiments {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  padding: 12px;
}
.sentiment-row {
  display: grid;
  grid-template-columns: 140px 1fr 110px;
  gap: 10px;
  align-items: center;
  font-size: 14px;
}
.sentiment-value {
  text-align: right;
  color: #374151;
}
.bar {
  background: #e5e7eb;
  border-radius: 4px;
  height: 12px;
  overflow: hidden;
  flex: 1;
  min-width: 60px;
}
.bar-fill {
  height: 100%;
}
.bar-fill.positive {
  background: #16a34a;
}
.bar-fill.neutral {
  background: #6b7280;
}
.bar-fill.negative {
  background: #dc2626;
}
.inline-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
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
.examples h4 {
  margin: 8px 0;
}
.list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.item {
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  padding: 12px;
}
.item-head {
  display: flex;
  gap: 8px;
  font-size: 13px;
}
.rating {
  color: #b45309;
  font-weight: 600;
}
.date {
  color: #6b7280;
}
.text {
  margin: 6px 0;
}
.error {
  color: #b91c1c;
}
.muted {
  color: #6b7280;
  font-size: 14px;
}
.empty {
  background: #fff;
  border: 1px dashed #c3cad4;
  border-radius: 8px;
  padding: 24px;
  text-align: center;
  color: #4b5563;
}
</style>
