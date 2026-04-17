<template>
  <div class="mtf-container">
    <div class="mtf-grid">
      <div v-for="tf in timeframes" :key="tf.interval" class="mtf-card" :class="{ active: tf.isActive }">
        <div class="mtf-header">
          <span class="mtf-label">{{ tf.interval }}</span>
          <span v-if="tf.strokes.length" class="mtf-badge" :class="tf.lastDir">
            {{ tf.lastDir === 'up' ? '▲' : '▼' }} {{ tf.strokes.length }} 笔
          </span>
          <span v-else class="mtf-badge empty">—</span>
        </div>
        <div class="mtf-chart-area">
          <el-skeleton v-if="tf.loading" animated :rows="3" />
          <div v-else-if="tf.strokes.length === 0" class="mtf-no-data">无数据</div>
          <MiniStrokeChart v-else :strokes="tf.strokes" />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, watch, onMounted } from 'vue'
import { useAnalysisStore } from '@/stores/analysis'
import { getExchangeKlines } from '@/api/analysis'
import MiniStrokeChart from './MiniStrokeChart.vue'

const analysisStore = useAnalysisStore()

interface TimeframeData {
  interval: string
  strokes: any[]
  loading: boolean
  lastDir: string
  isActive: boolean
}

const INTERVALS = ['15m', '1h', '4h', '1d']

const timeframes = reactive<TimeframeData[]>(
  INTERVALS.map(iv => ({
    interval: iv,
    strokes: [],
    loading: false,
    lastDir: '',
    isActive: false,
  }))
)

async function fetchAll() {
  if (analysisStore.dataMode !== 'real') return

  const exchange = analysisStore.selectedExchange
  const pair = analysisStore.selectedPair

  timeframes.forEach(tf => {
    tf.loading = true
    tf.isActive = tf.interval === analysisStore.selectedInterval
  })

  const results = await Promise.allSettled(
    INTERVALS.map(iv =>
      getExchangeKlines({ exchange, pair, interval: iv, limit: 200 })
    )
  )

  results.forEach((result, i) => {
    timeframes[i].loading = false
    if (result.status === 'fulfilled' && result.value?.strokes) {
      const strokes = result.value.strokes ?? []
      timeframes[i].strokes = strokes
      if (strokes.length > 0) {
        timeframes[i].lastDir = strokes[strokes.length - 1].direction
      }
    }
  })
}

watch(
  () => [analysisStore.dataMode, analysisStore.selectedExchange, analysisStore.selectedPair, analysisStore.selectedInterval],
  () => fetchAll()
)

onMounted(() => fetchAll())
</script>

<style scoped>
.mtf-container {
  width: 100%;
}

.mtf-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.mtf-card {
  background: linear-gradient(155deg, #1e2329 0%, #1a1d24 100%);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 12px;
  transition: border-color 0.2s;
}

.mtf-card.active {
  border-color: var(--color-primary, #f0b90b);
}

.mtf-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.mtf-label {
  font-size: 13px;
  font-weight: 700;
  color: var(--color-text-primary);
}

.mtf-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 10px;
}

.mtf-badge.up {
  background: rgba(2, 192, 118, 0.15);
  color: var(--color-success);
}

.mtf-badge.down {
  background: rgba(246, 70, 93, 0.15);
  color: var(--color-error);
}

.mtf-badge.empty {
  color: var(--color-text-tertiary);
}

.mtf-chart-area {
  min-height: 100px;
}

.mtf-no-data {
  color: var(--color-text-tertiary);
  text-align: center;
  padding: 2rem 0;
  font-size: 0.85rem;
}

@media (max-width: 768px) {
  .mtf-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }
}
</style>
