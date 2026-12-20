<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ApiError, http } from '../api/client'
import type { OwnProductSummary } from '../api/types'
import ProductAnalyticsView from './ProductAnalyticsView.vue'

const products = ref<OwnProductSummary[]>([])
const loading = ref(false)
const error = ref<string | null>(null)
const selectedId = ref<number | null>(null)

async function load() {
  loading.value = true
  error.value = null
  try {
    products.value = await http.get<OwnProductSummary[]>('/products')
  } catch (e) {
    error.value = e instanceof ApiError ? e.message : 'Не удалось загрузить товары.'
  } finally {
    loading.value = false
  }
}

function openAnalytics(productId: number) {
  selectedId.value = productId
}

function backToList() {
  selectedId.value = null
}

function formatDate(value: string | null | undefined): string {
  if (!value) return '—'
  return new Date(value).toLocaleDateString('ru-RU')
}

function formatRating(value: number | null | undefined): string {
  return value == null ? '—' : value.toFixed(2)
}

onMounted(load)
</script>

<template>
  <ProductAnalyticsView v-if="selectedId !== null" :product-id="selectedId" @back="backToList" />
  <section v-else class="products">
    <div class="toolbar">
      <h2>Мои товары</h2>
      <button class="ghost" @click="load">Обновить</button>
    </div>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-else-if="loading" class="muted">Загрузка…</p>
    <p v-else-if="products.length === 0" class="empty">
      Отслеживаемых товаров пока нет. Товары добавляет Администратор.
    </p>

    <table v-else class="table">
      <thead>
        <tr>
          <th>Товар</th>
          <th>Маркетплейс</th>
          <th>Рейтинг</th>
          <th>Отзывы</th>
          <th>Вопросы</th>
          <th>Последний отзыв</th>
          <th></th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="product in products" :key="product.id">
          <td>{{ product.name }}</td>
          <td>{{ product.marketplace }}</td>
          <td>{{ formatRating(product.rating) }}</td>
          <td>{{ product.reviews_count }}</td>
          <td>{{ product.questions_count }}</td>
          <td>{{ formatDate(product.last_review_at) }}</td>
          <td>
            <button class="ghost" @click="openAnalytics(product.id)">Подробная аналитика</button>
          </td>
        </tr>
      </tbody>
    </table>
  </section>
</template>

<style scoped>
.products {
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
button.ghost {
  padding: 6px 12px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  background: #fff;
  cursor: pointer;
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
