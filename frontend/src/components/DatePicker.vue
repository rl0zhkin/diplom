<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'

const props = defineProps<{ modelValue: string }>()
const emit = defineEmits<{ 'update:modelValue': [value: string] }>()

const root = ref<HTMLElement | null>(null)
const open = ref(false)
const viewYear = ref(new Date().getFullYear())
const viewMonth = ref(new Date().getMonth())

const monthNames = [
  'Январь', 'Февраль', 'Март', 'Апрель', 'Май', 'Июнь',
  'Июль', 'Август', 'Сентябрь', 'Октябрь', 'Ноябрь', 'Декабрь',
]
const weekdays = ['Пн', 'Вт', 'Ср', 'Чт', 'Пт', 'Сб', 'Вс']

const display = computed(() => {
  if (!props.modelValue) return ''
  const [year, month, day] = props.modelValue.split('-')
  return `${day}/${month}/${year}`
})

const cells = computed<(number | null)[]>(() => {
  const firstDay = new Date(viewYear.value, viewMonth.value, 1)
  const offset = (firstDay.getDay() + 6) % 7
  const daysInMonth = new Date(viewYear.value, viewMonth.value + 1, 0).getDate()
  const result: (number | null)[] = Array(offset).fill(null)
  for (let day = 1; day <= daysInMonth; day += 1) result.push(day)
  return result
})

function toIso(year: number, month: number, day: number): string {
  const mm = String(month + 1).padStart(2, '0')
  const dd = String(day).padStart(2, '0')
  return `${year}-${mm}-${dd}`
}

function toggle() {
  if (!open.value) {
    if (props.modelValue) {
      const [year, month] = props.modelValue.split('-').map(Number)
      viewYear.value = year
      viewMonth.value = month - 1
    } else {
      const now = new Date()
      viewYear.value = now.getFullYear()
      viewMonth.value = now.getMonth()
    }
  }
  open.value = !open.value
}

function onDocumentClick(event: MouseEvent) {
  if (!open.value) return
  const target = event.target as Node | null
  if (root.value && target && !root.value.contains(target)) {
    open.value = false
  }
}

onMounted(() => document.addEventListener('mousedown', onDocumentClick))
onBeforeUnmount(() => document.removeEventListener('mousedown', onDocumentClick))

function prevMonth() {
  if (viewMonth.value === 0) {
    viewMonth.value = 11
    viewYear.value -= 1
  } else {
    viewMonth.value -= 1
  }
}

function nextMonth() {
  if (viewMonth.value === 11) {
    viewMonth.value = 0
    viewYear.value += 1
  } else {
    viewMonth.value += 1
  }
}

function selectDay(day: number) {
  emit('update:modelValue', toIso(viewYear.value, viewMonth.value, day))
  open.value = false
}

function selectToday() {
  const now = new Date()
  emit('update:modelValue', toIso(now.getFullYear(), now.getMonth(), now.getDate()))
  open.value = false
}

function clear() {
  emit('update:modelValue', '')
  open.value = false
}
</script>

<template>
  <div ref="root" class="date-picker">
    <button type="button" class="date-field" :class="{ placeholder: !modelValue }" @click="toggle">
      {{ display || 'ДД/ММ/ГГГГ' }}
      <span class="icon">📅</span>
    </button>

    <template v-if="open">
      <div class="popup">
        <div class="popup-head">
          <button type="button" class="nav" @click="prevMonth">‹</button>
          <span class="month">{{ monthNames[viewMonth] }} {{ viewYear }}</span>
          <button type="button" class="nav" @click="nextMonth">›</button>
        </div>
        <div class="grid weekdays">
          <span v-for="name in weekdays" :key="name">{{ name }}</span>
        </div>
        <div class="grid">
          <span v-for="(day, index) in cells" :key="index">
            <button
              v-if="day !== null"
              type="button"
              class="day"
              :class="{ selected: toIso(viewYear, viewMonth, day) === modelValue }"
              @click="selectDay(day)"
            >
              {{ day }}
            </button>
          </span>
        </div>
        <div class="popup-foot">
          <button type="button" class="link" @click="selectToday">Сегодня</button>
          <button type="button" class="link" @click="clear">Очистить</button>
        </div>
      </div>
    </template>
  </div>
</template>

<style scoped>
.date-picker {
  position: relative;
  display: flex;
}
.date-field {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  width: 100%;
  padding: 7px 10px;
  border: 1px solid #c3cad4;
  border-radius: 6px;
  background: #fff;
  color: #111827;
  font-size: 14px;
  cursor: pointer;
  text-align: left;
}
.date-field.placeholder {
  color: #9ca3af;
}
.icon {
  font-size: 13px;
  color: #6b7280;
}
.popup {
  position: absolute;
  top: calc(100% + 4px);
  left: 0;
  z-index: 11;
  width: 260px;
  background: #fff;
  border: 1px solid #d9dee5;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  padding: 10px;
}
.popup-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}
.month {
  font-size: 14px;
  font-weight: 600;
}
.nav {
  border: none;
  background: #f3f4f6;
  border-radius: 6px;
  width: 28px;
  height: 28px;
  font-size: 16px;
  cursor: pointer;
}
.grid {
  display: grid;
  grid-template-columns: repeat(7, 1fr);
  gap: 2px;
}
.weekdays {
  font-size: 12px;
  color: #6b7280;
  text-align: center;
  margin-bottom: 4px;
}
.day {
  width: 100%;
  border: none;
  background: transparent;
  border-radius: 6px;
  padding: 6px 0;
  font-size: 13px;
  cursor: pointer;
}
.day:hover {
  background: #eff6ff;
}
.day.selected {
  background: #2563eb;
  color: #fff;
}
.popup-foot {
  display: flex;
  justify-content: space-between;
  margin-top: 8px;
}
.link {
  border: none;
  background: transparent;
  color: #2563eb;
  font-size: 13px;
  cursor: pointer;
  padding: 0;
}
</style>
