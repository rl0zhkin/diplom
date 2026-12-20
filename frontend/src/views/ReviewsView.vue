<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { ApiError, http } from '../api/client'
import type { Review, ReviewAnalysis, ReviewFilterOptions, ReviewPage, Sentiment } from '../api/types'

const options = ref<ReviewFilterOptions | null>(null)
const reviews = ref<Review[]>([])
const total = ref(0)
const loading = ref(false)
const error = ref<string | null>(null)

const selected = ref<Review | null>(null)
const analysis = ref<ReviewAnalysis | null>(null)
const detailError = ref<string | null>(null)

const filters = reactive({
  product_id: '',
  competitor_id: '',
  marketplace: '',
  kind: '',
  sentiment: '',
  theme: '',
  suspicious: '',
  date_from: '',
  date_to: '',
  q: '',
  sort: '-published_at',
  page: 1,
  size: 10,
})

const pages = computed(() => Math.max(1, Math.ceil(total.value / filters.size)))

const ownProducts = computed(() => options.value?.products.filter((p) => p.own) ?? [])
const competitorProducts = computed(() => options.value?.products.filter((p) => !p.own) ?? [])

const sentimentLabels: Record<Sentiment, string> = {
  positive: 'Положительный',
  neutral: 'Нейтральный',
  negative: 'Отрицательный',
}

let searchTimer: ReturnType<typeof setTimeout> | undefined

function onSearchInput() {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(applyFilters, 300)
}

function applyFilters() {
  if (filters.date_from && filters.date_to && filters.date_from > filters.date_to) {
    error.value = 'Дата начала периода позже даты окончания. Измените даты.'
    return
  }
  filters.page = 1
  void load()
}

function resetFilters() {
  Object.assign(filters, {
    product_id: '',
    competitor_id: '',
    marketplace: '',
    kind: '',
    sentiment: '',
    theme: '',
    suspicious: '',
    date_from: '',
    date_to: '',
    q: '',
    sort: '-published_at',
    page: 1,
  })
  void load()
}

function buildQuery(): string {
  const params = new URLSearchParams()
  for (const key of [
    'product_id',
    'competitor_id',
    'marketplace',
    'kind',
    'sentiment',
    'theme',
    'suspicious',
    'q',
    'sort',
  ] as const) {
    const value = filters[key].trim()
    if (value !== '') {
      params.set(key, value)
    }
  }
  if (filters.date_from) {
    params.set('date_from', `${filters.date_from}T00:00:00`)
  }
  if (filters.date_to) {
    params.set('date_to', `${filters.date_to}T23:59:59`)
  }
  params.set('page', String(filters.page))
  params.set('size', String(filters.size))
  return params.toString()
}

async function load() {
  loading.value = true
  error.value = null
  try {
    const page = await http.get<ReviewPage>(`/reviews?${buildQuery()}`)
    reviews.value = page.items
    total.value = page.total
    if (filters.page > 1 && page.items.length === 0 && page.total > 0) {
      filters.page = pages.value
      await load()
    }
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось загрузить отзывы.'
  } finally {
    loading.value = false
  }
}

async function openReview(review: Review) {
  selected.value = review
  analysis.value = null
  detailError.value = null
  try {
    analysis.value = await http.get<ReviewAnalysis>(`/reviews/${review.id}/analysis`)
  } catch (e) {
    detailError.value = e instanceof ApiError ? e.message : 'Не удалось загрузить анализ отзыва.'
  }
}

function closeReview() {
  selected.value = null
  analysis.value = null
}

function goToPage(page: number) {
  if (page < 1 || page > pages.value) return
  filters.page = page
  void load()
}

function formatDate(value: string): string {
  return new Date(value).toLocaleString('ru-RU', { dateStyle: 'short', timeStyle: 'short' })
}

onMounted(async () => {
  try {
    options.value = await http.get<ReviewFilterOptions>('/reviews/options')
  } catch {
    // Filters still work without the option lists.
  }
  await load()
})
</script>

<template>
  <section class="reviews">
    <div class="toolbar">
      <h2>Отзывы и вопросы</h2>
      <button class="ghost" @click="resetFilters">Сбросить фильтры</button>
    </div>

    <form class="filters" @submit.prevent="applyFilters">
      <label>
        Поиск по тексту
        <input v-model="filters.q" type="search" placeholder="Текст, автор, товар" @input="onSearchInput" />
      </label>
      <label>
        Товар продавца
        <select v-model="filters.product_id" @change="applyFilters">
          <option value="">Все</option>
          <option v-for="p in ownProducts" :key="p.id" :value="String(p.id)">{{ p.name }}</option>
        </select>
      </label>
      <label>
        Конкурент
        <select v-model="filters.competitor_id" @change="applyFilters">
          <option value="">Все</option>
          <option v-for="p in competitorProducts" :key="p.id" :value="String(p.id)">{{ p.name }}</option>
        </select>
      </label>
      <label>
        Маркетплейс
        <select v-model="filters.marketplace" @change="applyFilters">
          <option value="">Все</option>
          <option v-for="m in options?.marketplaces ?? []" :key="m" :value="m">{{ m }}</option>
        </select>
      </label>
      <label>
        Тип
        <select v-model="filters.kind" @change="applyFilters">
          <option value="">Все</option>
          <option value="review">Отзыв</option>
          <option value="question">Вопрос</option>
        </select>
      </label>
      <label>
        Тональность
        <select v-model="filters.sentiment" @change="applyFilters">
          <option value="">Все</option>
          <option value="positive">Положительный</option>
          <option value="neutral">Нейтральный</option>
          <option value="negative">Отрицательный</option>
        </select>
      </label>
      <label>
        Тема
        <select v-model="filters.theme" @change="applyFilters">
          <option value="">Все</option>
          <option v-for="t in options?.themes ?? []" :key="t" :value="t">{{ t }}</option>
        </select>
      </label>
      <label>
        С даты
        <input v-model="filters.date_from" type="date" @change="applyFilters" />
      </label>
      <label>
        По даты
        <input v-model="filters.date_to" type="date" @change="applyFilters" />
      </label>
      <label>
        Подозрительные
        <select v-model="filters.suspicious" @change="applyFilters">
          <option value="">Все</option>
          <option value="true">Только подозрительные</option>
          <option value="false">Без подозрительных</option>
        </select>
      </label>
      <label>
        Сортировка
        <select v-model="filters.sort" @change="applyFilters">
          <option value="-published_at">Сначала новые</option>
          <option value="published_at">Сначала старые</option>
          <option value="-rating">Сначала с высокой оценкой</option>
          <option value="rating">Сначала с низкой оценкой</option>
        </select>
      </label>
    </form>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-else-if="loading" class="muted">Загрузка…</p>
    <p v-else-if="reviews.length === 0" class="empty">Ничего не найдено. Измените фильтры или очистите поиск.</p>

    <ul v-else class="list">
      <li
        v-for="review in reviews"
        :key="review.id"
        class="item"
        :class="{ active: selected?.id === review.id }"
        tabindex="0"
        @click="openReview(review)"
        @keydown.enter="openReview(review)"
      >
        <div class="item-head">
          <span class="badge kind">{{ review.kind === 'question' ? 'Вопрос' : 'Отзыв' }}</span>
          <span v-if="review.sentiment" class="badge" :class="review.sentiment">{{ sentimentLabels[review.sentiment] }}</span>
          <span v-if="review.rating" class="rating">★ {{ review.rating }}</span>
          <span v-if="review.suspicious" class="badge suspicious">Подозрительный</span>
          <span class="date">{{ formatDate(review.published_at) }}</span>
        </div>
        <p class="text">{{ review.text }}</p>
        <div class="meta">
          <span>{{ review.author ?? 'Аноним' }}</span>
          <span>{{ review.marketplace }} · {{ review.product_name }}</span>
          <span v-for="theme in review.themes" :key="theme" class="tag">{{ theme }}</span>
        </div>
      </li>
    </ul>

    <div v-if="total > 0" class="pager">
      <button class="ghost" :disabled="filters.page <= 1" @click="goToPage(filters.page - 1)">← Назад</button>
      <span>Страница {{ filters.page }} из {{ pages }} · всего {{ total }}</span>
      <button class="ghost" :disabled="filters.page >= pages" @click="goToPage(filters.page + 1)">Вперёд →</button>
    </div>

    <div v-if="selected" class="overlay" @click.self="closeReview">
      <aside class="dialog" role="dialog" aria-modal="true" aria-label="Карточка отзыва">
        <div class="toolbar">
          <h3>Отзыв №{{ selected.id }}</h3>
          <button class="ghost" @click="closeReview">Закрыть</button>
        </div>
        <p class="muted">
          {{ selected.author ?? 'Аноним' }} · {{ formatDate(selected.published_at) }} ·
          {{ selected.marketplace }} · {{ selected.product_name }}
        </p>
        <p v-if="selected.rating" class="rating">Оценка: ★ {{ selected.rating }}</p>
        <p class="text">{{ selected.text }}</p>
        <p v-if="selected.competitor" class="muted">Товар конкурента: {{ selected.competitor }}</p>
        <div v-if="analysis" class="analysis">
          <p>
            Тональность: <strong>{{ sentimentLabels[analysis.sentiment] }}</strong>
            (уверенность {{ Math.round(analysis.confidence * 100) }}%)
          </p>
          <p>Темы: {{ analysis.themes.length ? analysis.themes.join(', ') : 'не найдены' }}</p>
          <p v-if="analysis.suspicious" class="error">Отзыв помечен как подозрительный (спам или шаблон).</p>
        </div>
        <p v-else-if="detailError" class="error">{{ detailError }}</p>
        <p v-else class="muted">Загрузка анализа…</p>
      </aside>
    </div>
  </section>
</template>

<style scoped>
.reviews {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.filters {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(190px, 1fr));
  gap: 10px;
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
  cursor: pointer;
}
.item:hover,
.item.active {
  border-color: #2563eb;
}
.item-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: 13px;
}
.badge {
  border-radius: 10px;
  padding: 2px 8px;
  background: #e5e7eb;
  color: #374151;
  font-size: 12px;
}
.badge.positive {
  background: #dcfce7;
  color: #166534;
}
.badge.neutral {
  background: #e5e7eb;
  color: #374151;
}
.badge.negative {
  background: #fee2e2;
  color: #991b1b;
}
.badge.kind {
  background: #dbeafe;
  color: #1e40af;
}
.badge.suspicious {
  background: #fef3c7;
  color: #92400e;
}
.rating {
  color: #b45309;
  font-weight: 600;
}
.date {
  margin-left: auto;
  color: #6b7280;
}
.text {
  margin: 8px 0;
}
.meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
}
.tag {
  background: #f3f4f6;
  border-radius: 4px;
  padding: 1px 6px;
}
.pager {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  font-size: 14px;
}
button.ghost {
  padding: 6px 12px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
}
button.ghost:disabled {
  opacity: 0.5;
  cursor: default;
}
.overlay {
  position: fixed;
  inset: 0;
  z-index: 50;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
.dialog {
  background: #fff;
  border: 2px solid #2563eb;
  border-radius: 8px;
  padding: 14px;
  width: min(560px, 100%);
  max-height: 85vh;
  overflow-y: auto;
  box-sizing: border-box;
}
.analysis {
  background: #f8fafc;
  border-radius: 6px;
  padding: 10px;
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
