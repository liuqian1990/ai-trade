<template>
  <div class="live-monitor-view fade-in-up">
    <!-- Simulation banner -->
    <el-alert
      :title="$t('live.simulationBanner')"
      type="info"
      :closable="false"
      show-icon
      class="sim-banner"
    />

    <!-- Control bar -->
    <div class="section-card control-bar">
      <div class="speed-control">
        <span class="control-label">{{ $t('common.speed') }}</span>
        <el-slider
          v-model="speed"
          :min="200"
          :max="5000"
          :step="100"
          :show-tooltip="true"
          :format-tooltip="(v: number) => v + 'ms'"
          style="width: 200px; margin: 0 1rem;"
        />
      </div>
      <el-button
        :type="liveStore.connected ? 'danger' : 'success'"
        @click="toggleConnection"
      >
        {{ liveStore.connected ? $t('common.disconnect') : $t('common.connect') }}
      </el-button>
      <span class="klines-count">{{ $t('common.klinesCount', { count: klinesCount }) }}</span>
    </div>

    <!-- Price metrics row -->
    <el-row :gutter="16" class="metric-row">
      <el-col :xs="12" :sm="12" :md="6">
        <MetricCard
          :label="$t('live.latestPrice')"
          :value="latestPrice"
          :change="priceChange"
          :accent="priceChangeAccent"
        />
      </el-col>
      <el-col :xs="12" :sm="12" :md="6">
        <MetricCard
          :label="$t('live.high24h')"
          :value="high24h"
          accent="green"
        />
      </el-col>
      <el-col :xs="12" :sm="12" :md="6">
        <MetricCard
          :label="$t('live.low24h')"
          :value="low24h"
          accent="red"
        />
      </el-col>
      <el-col :xs="12" :sm="12" :md="6">
        <MetricCard
          :label="$t('live.klinesCount')"
          :value="String(klinesCount)"
          accent="blue"
        />
      </el-col>
    </el-row>

    <!-- Live price chart -->
    <div class="section-card chart-section">
      <h3 class="section-heading">{{ $t('live.livePrice') }}</h3>
      <LivePriceChart
        :prices="priceHistory"
        :ema-data="emaHistory"
        height="350px"
      />
    </div>

    <!-- RSI + Chan Structure -->
    <el-row :gutter="16">
      <el-col :xs="24" :sm="24" :md="12">
        <div class="section-card chart-section">
          <h3 class="section-heading">{{ $t('live.rsi') }}</h3>
          <RSIChart :data="rsiData" height="200px" />
          <div class="rsi-status" :class="rsiStatus.class">
            <span class="status-dot"></span>
            {{ rsiStatus.label }}
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12">
        <div class="section-card chart-section">
          <h3 class="section-heading">{{ $t('live.chanStructure') }}</h3>
          <el-row :gutter="8">
            <el-col v-for="item in chanMetrics" :key="item.label" :span="8" class="mini-metric-col">
              <div class="mini-metric-card">
                <div class="mini-label">{{ item.label }}</div>
                <div class="mini-value">{{ item.value }}</div>
              </div>
            </el-col>
          </el-row>
        </div>
      </el-col>
    </el-row>

    <!-- Fractals + Buy/Sell tables -->
    <el-row :gutter="16" class="table-row">
      <el-col :xs="24" :sm="24" :md="12">
        <div class="section-card table-section">
          <h3 class="section-heading">{{ $t('live.recentFractals') }}</h3>
          <el-table :data="recentFractals" size="small" stripe max-height="250">
            <el-table-column :label="$t('overview.type')" width="100">
              <template #default="{ row }">
                <el-tag :type="row.fractal_type === 'TOP' ? 'danger' : 'success'" size="small">
                  {{ row.fractal_type }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="price" :label="$t('overview.price')">
              <template #default="{ row }">
                {{ formatPrice(row.price) }}
              </template>
            </el-table-column>
            <el-table-column prop="kline_idx" :label="$t('live.klineIndex')" width="120" />
          </el-table>
        </div>
      </el-col>
      <el-col :xs="24" :sm="24" :md="12">
        <div class="section-card table-section">
          <h3 class="section-heading">{{ $t('live.recentBuySell') }}</h3>
          <el-table :data="recentBSPoints" size="small" stripe max-height="250">
            <el-table-column :label="$t('overview.type')" width="120">
              <template #default="{ row }">
                <el-tag
                  :type="row.bsp_type.toLowerCase().includes('buy') ? 'success' : 'danger'"
                  size="small"
                >
                  {{ row.bsp_type }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="price" :label="$t('overview.price')">
              <template #default="{ row }">
                {{ formatPrice(row.price) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useLiveStore } from '@/stores/live'
import MetricCard from '@/components/common/MetricCard.vue'
import LivePriceChart from '@/components/charts/LivePriceChart.vue'
import RSIChart from '@/components/charts/RSIChart.vue'

const { t } = useI18n()
const liveStore = useLiveStore()

const speed = ref(1000)

function toggleConnection() {
  if (liveStore.connected) {
    liveStore.disconnect()
  } else {
    liveStore.connect()
  }
}

function formatPrice(value: number): string {
  if (value == null) return 'N/A'
  return Number(value).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

// Extract kline data from ticks
const klines = computed(() => {
  return liveStore.ticks.map((t) => t.kline || t).filter((k) => k.close !== undefined)
})

const klinesCount = computed(() => klines.value.length)

// Price data
const priceHistory = computed(() => {
  return klines.value.map((k) => k.close)
})

const emaHistory = computed<number[] | null>(() => {
  const ema = liveStore.indicators?.ema
  if (!ema || !Array.isArray(ema)) return null
  return ema as number[]
})

const rsiData = computed<number[]>(() => {
  const rsi = liveStore.indicators?.rsi
  if (!rsi || !Array.isArray(rsi)) return []
  return rsi as number[]
})

// Latest price and change
const latestPrice = computed(() => {
  const prices = priceHistory.value
  if (!prices.length) return '--'
  return Number(prices[prices.length - 1]).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
})

const priceChange = computed(() => {
  const prices = priceHistory.value
  if (prices.length < 2) return null
  const prev = prices[prices.length - 2]
  const curr = prices[prices.length - 1]
  const pct = ((curr - prev) / prev) * 100
  return (pct >= 0 ? '+' : '') + pct.toFixed(2) + '%'
})

const priceChangeAccent = computed(() => {
  if (!priceChange.value) return 'blue'
  return priceChange.value.startsWith('+') ? 'green' : 'red'
})

// 24h high/low
const high24h = computed(() => {
  const prices = priceHistory.value
  if (!prices.length) return '--'
  return Number(Math.max(...prices)).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
})

const low24h = computed(() => {
  const prices = priceHistory.value
  if (!prices.length) return '--'
  return Number(Math.min(...prices)).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
})

// RSI status
const rsiStatus = computed(() => {
  const rsi = rsiData.value
  if (!rsi.length) return { label: t('live.noData'), class: 'neutral' }
  const latest = rsi[rsi.length - 1]
  if (latest >= 70) return { label: t('live.overbought'), class: 'overbought' }
  if (latest <= 30) return { label: t('live.oversold'), class: 'oversold' }
  return { label: t('live.neutral'), class: 'neutral' }
})

// Chan structure metrics
const chanMetrics = computed(() => {
  const a = liveStore.analysis
  return [
    { label: t('live.mergedKlines'), value: a?.merged_klines?.length ?? 0 },
    { label: t('overview.fractals'), value: a?.fractals?.length ?? 0 },
    { label: t('overview.strokes'), value: a?.strokes?.length ?? 0 },
    { label: t('overview.segments'), value: a?.segments?.length ?? 0 },
    { label: t('overview.pivots'), value: a?.pivots?.length ?? 0 },
    { label: t('live.buySellPts'), value: a?.bs_points?.length ?? 0 },
  ]
})

// Recent fractals (last 10)
const recentFractals = computed(() => {
  const fractals = liveStore.analysis?.fractals
  if (!fractals) return []
  return fractals.slice(-10).reverse()
})

// Recent buy/sell points (last 10)
const recentBSPoints = computed(() => {
  const pts = liveStore.analysis?.bs_points
  if (!pts) return []
  return pts.slice(-10).reverse()
})
</script>

<style scoped>
.live-monitor-view {
  animation: fadeInUp 0.35s ease both;
}

.sim-banner {
  margin-bottom: 16px;
}

.control-bar {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  margin-bottom: 16px;
}

.speed-control {
  display: flex;
  align-items: center;
}

.control-label {
  font-size: 11px;
  color: var(--color-text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  white-space: nowrap;
  font-weight: 600;
}

.klines-count {
  font-size: 13px;
  color: var(--color-text-tertiary);
  margin-left: auto;
}

.metric-row {
  margin-bottom: 16px;
}

.chart-section {
  margin-bottom: 16px;
}

.rsi-status {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  margin-top: 0.75rem;
  padding: 0.5rem 1rem;
  border-radius: var(--radius-sm);
  font-size: 13px;
  font-weight: 600;
}

.rsi-status .status-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
}

.rsi-status.overbought {
  color: var(--color-error);
  background: rgba(246, 70, 93, 0.1);
}
.rsi-status.overbought .status-dot {
  background: var(--color-error);
}

.rsi-status.oversold {
  color: var(--color-success);
  background: rgba(2, 192, 118, 0.1);
}
.rsi-status.oversold .status-dot {
  background: var(--color-success);
}

.rsi-status.neutral {
  color: var(--color-text-tertiary);
  background: rgba(154, 164, 178, 0.1);
}
.rsi-status.neutral .status-dot {
  background: var(--color-text-tertiary);
}

.mini-metric-col {
  margin-bottom: 8px;
}

.mini-metric-card {
  background: linear-gradient(155deg, #1e2329 0%, #1a1d24 100%);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  padding: 10px;
  text-align: center;
}

.mini-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-tertiary);
}

.mini-value {
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text-primary);
  margin-top: 4px;
}

.table-row {
  margin-top: 16px;
}

.table-section {
  margin-bottom: 16px;
}

@media (max-width: 768px) {
  .control-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 1rem;
  }
  .speed-control {
    width: 100%;
  }
  .speed-control :deep(.el-slider) {
    width: 100% !important;
  }
  .klines-count {
    margin-left: 0;
    text-align: center;
  }
}
</style>
