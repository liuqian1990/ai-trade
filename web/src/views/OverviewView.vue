<template>
  <div class="overview-view fade-in-up">
    <!-- Exchange Selector Bar -->
    <div class="section-card control-bar">
      <div class="control-group">
        <label class="control-label">{{ $t('common.simulated') }} / {{ $t('common.realData') }}</label>
        <el-switch
          v-model="isRealMode"
          active-text=""
          inactive-text=""
          style="margin-right: 12px;"
        />
      </div>
      <template v-if="isRealMode">
        <div class="control-group">
          <label class="control-label">{{ $t('exchange.source') }}</label>
          <el-select v-model="analysisStore.selectedExchange" size="small" style="width: 120px" @change="onExchangeChange">
            <el-option v-for="ex in analysisStore.exchanges" :key="ex" :label="ex.toUpperCase()" :value="ex" />
          </el-select>
        </div>
        <div class="control-group">
          <label class="control-label">{{ $t('exchange.pair') }}</label>
          <el-select v-model="analysisStore.selectedPair" size="small" style="width: 130px" @change="onExchangeChange">
            <el-option v-for="p in analysisStore.pairs" :key="p" :label="p" :value="p" />
          </el-select>
        </div>
        <div class="control-group">
          <label class="control-label">{{ $t('exchange.interval') }}</label>
          <el-select v-model="analysisStore.selectedInterval" size="small" style="width: 80px" @change="onExchangeChange">
            <el-option v-for="iv in analysisStore.intervals" :key="iv" :label="iv" :value="iv" />
          </el-select>
        </div>
      </template>
      <el-button type="primary" :loading="analysisStore.loading" @click="analysisStore.refresh()" class="refresh-btn">
        {{ $t('common.refresh') }}
      </el-button>
    </div>

    <el-skeleton :loading="analysisStore.loading" animated :rows="5">
      <template #default>

        <!-- ========== Action Signal Panel ========== -->
        <div v-if="analysisStore.analysis" class="action-panel" :class="actionSignal.panelClass">
          <!-- Left: Big signal -->
          <div class="action-main">
            <div class="action-icon">{{ actionSignal.icon }}</div>
            <div class="action-core">
              <div class="action-label">{{ actionSignal.label }}</div>
              <div class="action-desc">{{ actionSignal.description }}</div>
            </div>
          </div>
          <!-- Right: Details -->
          <div class="action-details">
            <!-- Confidence -->
            <div class="action-detail-item">
              <span class="detail-key">{{ $t('signal.confidence') }}</span>
              <span class="detail-val" :class="'confidence-' + actionSignal.confidenceClass">
                {{ actionSignal.confidenceLabel }}
              </span>
            </div>
            <!-- Key prices -->
            <div class="action-detail-item">
              <span class="detail-key">{{ $t('signal.entryPrice') }}</span>
              <span class="detail-val">{{ actionSignal.entry }}</span>
            </div>
            <div class="action-detail-item">
              <span class="detail-key">{{ $t('signal.stopLoss') }}</span>
              <span class="detail-val loss">{{ actionSignal.stopLoss }}</span>
            </div>
            <div class="action-detail-item">
              <span class="detail-key">{{ $t('signal.targetPrice') }}</span>
              <span class="detail-val profit">{{ actionSignal.target }}</span>
            </div>
          </div>
          <!-- Reasoning -->
          <div class="action-reasons">
            <div class="reasons-title">{{ $t('signal.reason') }}</div>
            <div class="reason-tags">
              <el-tag
                v-for="(r, i) in actionSignal.reasons"
                :key="i"
                :type="r.type"
                effect="dark"
                size="small"
                class="reason-tag"
              >
                {{ r.text }}
              </el-tag>
            </div>
          </div>
        </div>

        <!-- ========== Key metrics ========== -->
        <el-row :gutter="16" class="metric-row">
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.latestPrice')"
              :value="latestPrice"
              :change="priceChange"
              accent="green"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.volume24h')"
              :value="volume24h"
              accent="blue"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.mergedKlines')"
              :value="analysisStore.analysis?.merged_klines.length ?? 0"
              accent="gold"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.fractals')"
              :value="analysisStore.analysis?.fractals.length ?? 0"
              accent="red"
            />
          </el-col>
        </el-row>

        <!-- Chan Theory metrics -->
        <el-row :gutter="16" class="metric-row">
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.strokes')"
              :value="analysisStore.strokeCount"
              accent="green"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.segments')"
              :value="analysisStore.segmentCount"
              accent="blue"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.pivots')"
              :value="analysisStore.pivotCount"
              accent="gold"
            />
          </el-col>
          <el-col :xs="12" :sm="12" :md="6">
            <MetricCard
              :label="$t('overview.buySellPoints')"
              :value="analysisStore.bsPointCount"
              accent="red"
            />
          </el-col>
        </el-row>

        <!-- Chan Theory Structure Chart (Price + Strokes + Pivots + BS Points) -->
        <div v-if="analysisStore.analysis?.merged_klines.length" class="section-card chart-section">
          <h3 class="section-heading">{{ $t('overview.priceChart') }}</h3>
          <ChanStructureChart
            :klines="analysisStore.analysis.merged_klines"
            :fractals="analysisStore.analysis.fractals"
            :pivots="analysisStore.analysis.pivots"
            :bs-points="analysisStore.analysis.bs_points"
            height="450px"
          />
        </div>

        <!-- Technical Indicators -->
        <div class="section-card chart-section">
          <h3 class="section-heading">{{ $t('overview.technicalIndicators') }}</h3>
          <el-tabs v-model="activeIndicatorTab" class="dark-tabs">
            <el-tab-pane label="EMA" name="ema">
              <el-skeleton :loading="indicatorsLoading" animated :rows="4">
                <LineChart
                  v-if="emaData.length"
                  :data="emaData"
                  name="EMA 20"
                  color="#f0b90b"
                  height="250px"
                />
                <div v-else class="no-data">{{ $t('overview.noEmaData') }}</div>
              </el-skeleton>
            </el-tab-pane>
            <el-tab-pane label="RSI" name="rsi">
              <el-skeleton :loading="indicatorsLoading" animated :rows="4">
                <RSIChart
                  v-if="rsiData.length"
                  :data="rsiData"
                  height="250px"
                />
                <div v-else class="no-data">{{ $t('overview.noRsiData') }}</div>
              </el-skeleton>
            </el-tab-pane>
            <el-tab-pane label="MACD" name="macd">
              <el-skeleton :loading="indicatorsLoading" animated :rows="4">
                <MACDChart
                  v-if="macdDif.length"
                  :dif="macdDif"
                  :dea="macdDea"
                  :histogram="macdHistogram"
                  height="250px"
                />
                <div v-else class="no-data">{{ $t('overview.noMacdData') }}</div>
              </el-skeleton>
            </el-tab-pane>
          </el-tabs>
        </div>
      </template>
    </el-skeleton>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useAnalysisStore } from '@/stores/analysis'
import MetricCard from '@/components/common/MetricCard.vue'
import LineChart from '@/components/charts/LineChart.vue'
import RSIChart from '@/components/charts/RSIChart.vue'
import MACDChart from '@/components/charts/MACDChart.vue'
import StrokeChart from '@/components/charts/StrokeChart.vue'
import PivotZoneChart from '@/components/charts/PivotZoneChart.vue'
import ChanStructureChart from '@/components/charts/ChanStructureChart.vue'
import api from '@/api/client'

const { t } = useI18n()
const analysisStore = useAnalysisStore()

const isRealMode = computed({
  get: () => analysisStore.dataMode === 'real',
  set: (val: boolean) => {
    analysisStore.dataMode = val ? 'real' : 'simulated'
    analysisStore.refresh()
  },
})

const activeIndicatorTab = ref('ema')
const emaData = ref<number[]>([])
const rsiData = ref<number[]>([])
const macdDif = ref<number[]>([])
const macdDea = ref<number[]>([])
const macdHistogram = ref<number[]>([])
const indicatorsLoading = ref(false)

const closePrices = computed(() => analysisStore.analysis?.close_prices ?? [])

const latestPriceNum = computed(() => {
  const prices = closePrices.value
  return prices.length > 0 ? prices[prices.length - 1] : 0
})

const latestPrice = computed(() => {
  const prices = closePrices.value
  if (prices.length === 0) return 'N/A'
  return Number(prices[prices.length - 1]).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
})

const priceChange = computed(() => {
  const prices = closePrices.value
  if (prices.length < 2) return null
  const prev = prices[prices.length - 2]
  const curr = prices[prices.length - 1]
  const pct = ((curr - prev) / prev * 100).toFixed(2)
  return pct.startsWith('-') ? `${pct}%` : `+${pct}%`
})

const volume24h = computed(() => {
  const klines = analysisStore.analysis?.merged_klines ?? []
  if (klines.length === 0) return 'N/A'
  const total = klines.reduce((sum, k) => sum + (k.volume ?? 0), 0)
  if (total >= 1_000_000) return `${(total / 1_000_000).toFixed(2)}M`
  if (total >= 1_000) return `${(total / 1_000).toFixed(2)}K`
  return total.toFixed(2)
})

// ===================== Action Signal Computation =====================

interface ReasonTag {
  text: string
  type: '' | 'success' | 'danger' | 'warning' | 'info'
}

const actionSignal = computed(() => {
  const analysis = analysisStore.analysis
  if (!analysis) {
    return {
      label: t('signal.wait'),
      description: t('signal.noAction'),
      icon: '—',
      panelClass: 'wait',
      confidenceLabel: t('signal.weak'),
      confidenceClass: 'weak',
      entry: 'N/A',
      stopLoss: 'N/A',
      target: 'N/A',
      reasons: [] as ReasonTag[],
    }
  }

  const prices = closePrices.value
  const currentPrice = prices.length > 0 ? prices[prices.length - 1] : 0
  const trend = analysisStore.trendType
  const signal = analysisStore.latestSignal
  const pivots = analysis.pivots ?? []
  const lastPivot = pivots.length > 0 ? pivots[pivots.length - 1] : null

  // Scoring system
  let score = 0
  const reasons: ReasonTag[] = []

  // 1. Trend contribution (+/- 1.5)
  if (trend === 'up') {
    score += 1.5
    reasons.push({ text: t('signal.reasonTrendUp'), type: 'success' })
  } else if (trend === 'down') {
    score -= 1.5
    reasons.push({ text: t('signal.reasonTrendDown'), type: 'danger' })
  } else {
    reasons.push({ text: t('signal.reasonTrendSideways'), type: 'info' })
  }

  // 2. Latest BS point contribution (+/- 1.5)
  if (signal) {
    if (signal.type === 'buy') {
      score += 1.5
      reasons.push({ text: t('signal.reasonLastBuy'), type: 'success' })
    } else {
      score -= 1.5
      reasons.push({ text: t('signal.reasonLastSell'), type: 'danger' })
    }
  } else {
    reasons.push({ text: t('signal.reasonNoSignal'), type: 'info' })
  }

  // 3. Price vs Pivot position (+/- 1)
  if (lastPivot && currentPrice > 0) {
    if (currentPrice > lastPivot.zg) {
      score += 1
      reasons.push({ text: t('signal.reasonAbovePivot'), type: 'success' })
    } else if (currentPrice < lastPivot.zd) {
      score -= 1
      reasons.push({ text: t('signal.reasonBelowPivot'), type: 'danger' })
    } else {
      reasons.push({ text: t('signal.reasonInPivot'), type: 'warning' })
    }
    // 4. Pivot confirmation (+0.5)
    if (lastPivot.is_confirmed) {
      reasons.push({ text: t('signal.reasonConfirmedPivot'), type: 'success' })
    } else {
      reasons.push({ text: t('signal.reasonUnconfirmedPivot'), type: 'warning' })
    }
  }

  // Determine action
  let label: string, description: string, icon: string, panelClass: string
  let confidenceLabel: string, confidenceClass: string
  let entry: string, stopLoss: string, target: string

  if (score >= 2) {
    label = t('signal.goLong')
    description = t('signal.longDesc')
    icon = '\u25B2' // ▲
    panelClass = 'long'
    // Confidence
    if (score >= 3.5) {
      confidenceLabel = t('signal.strong')
      confidenceClass = 'strong'
    } else if (score >= 2.5) {
      confidenceLabel = t('signal.medium')
      confidenceClass = 'medium'
    } else {
      confidenceLabel = t('signal.weak')
      confidenceClass = 'weak'
    }
    // Key levels
    entry = formatPrice(currentPrice)
    const sl = lastPivot ? lastPivot.zd * 0.995 : currentPrice * 0.97
    stopLoss = formatPrice(sl)
    target = formatPrice(currentPrice + (currentPrice - sl) * 2)
  } else if (score <= -2) {
    label = t('signal.goShort')
    description = t('signal.shortDesc')
    icon = '\u25BC' // ▼
    panelClass = 'short'
    if (score <= -3.5) {
      confidenceLabel = t('signal.strong')
      confidenceClass = 'strong'
    } else if (score <= -2.5) {
      confidenceLabel = t('signal.medium')
      confidenceClass = 'medium'
    } else {
      confidenceLabel = t('signal.weak')
      confidenceClass = 'weak'
    }
    entry = formatPrice(currentPrice)
    const sl = lastPivot ? lastPivot.zg * 1.005 : currentPrice * 1.03
    stopLoss = formatPrice(sl)
    target = formatPrice(currentPrice - (sl - currentPrice) * 2)
  } else {
    label = t('signal.wait')
    description = t('signal.waitDesc')
    icon = '\u25CF' // ●
    panelClass = 'wait'
    confidenceLabel = t('signal.weak')
    confidenceClass = 'weak'
    entry = formatPrice(currentPrice)
    stopLoss = '—'
    target = '—'
  }

  return {
    label,
    description,
    icon,
    panelClass,
    confidenceLabel,
    confidenceClass,
    entry,
    stopLoss,
    target,
    reasons,
  }
})

function formatPrice(value: number): string {
  if (value == null || value === 0) return 'N/A'
  return Number(value).toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

function isBuyType(bspType: string): boolean {
  return bspType.includes('b')
}

function onExchangeChange() {
  if (analysisStore.dataMode === 'real') {
    analysisStore.fetchRealData()
  }
}

async function fetchIndicators(prices: number[]) {
  if (prices.length === 0) return
  indicatorsLoading.value = true
  try {
    const [emaRes, rsiRes, macdRes] = await Promise.all([
      api.post('/indicators/ema', { data: prices, period: 20 }),
      api.post('/indicators/rsi', { data: prices, period: 14 }),
      api.post('/indicators/macd', {
        data: prices,
        fast_period: 12,
        slow_period: 26,
        signal_period: 9,
      }),
    ])
    const emaPayload = emaRes.data ?? {}
    emaData.value = emaPayload.values ?? emaPayload.data ?? (Array.isArray(emaPayload) ? emaPayload : [])
    const rsiPayload = rsiRes.data ?? {}
    rsiData.value = rsiPayload.values ?? rsiPayload.data ?? (Array.isArray(rsiPayload) ? rsiPayload : [])
    const macdPayload = macdRes.data ?? {}
    macdDif.value = macdPayload.dif ?? macdPayload.macd ?? macdPayload.values ?? []
    macdDea.value = macdPayload.dea ?? macdPayload.signal ?? []
    macdHistogram.value = macdPayload.histogram ?? macdPayload.macd_hist ?? []
  } catch {
    // Indicators may not be available yet
  } finally {
    indicatorsLoading.value = false
  }
}

watch(closePrices, (prices) => {
  if (prices.length > 0) {
    fetchIndicators(prices)
  }
})

onMounted(async () => {
  await analysisStore.fetchExchangeConfig()
  analysisStore.refresh()
})
</script>

<style scoped>
.overview-view {
  animation: fadeInUp 0.35s ease both;
}

.control-bar {
  display: flex;
  align-items: center;
  gap: 1rem;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.control-group {
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.control-label {
  font-size: 11px;
  color: var(--color-text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  white-space: nowrap;
  font-weight: 600;
}

.refresh-btn {
  margin-left: auto;
}

/* ========== Action Signal Panel ========== */
.action-panel {
  display: grid;
  grid-template-columns: auto 1fr;
  grid-template-rows: auto auto;
  gap: 0 24px;
  padding: 24px;
  border-radius: var(--radius-lg);
  margin-bottom: 20px;
  border: 2px solid transparent;
}

.action-panel.long {
  background: linear-gradient(135deg, rgba(2, 192, 118, 0.10) 0%, rgba(2, 192, 118, 0.03) 100%);
  border-color: rgba(2, 192, 118, 0.4);
}

.action-panel.short {
  background: linear-gradient(135deg, rgba(246, 70, 93, 0.10) 0%, rgba(246, 70, 93, 0.03) 100%);
  border-color: rgba(246, 70, 93, 0.4);
}

.action-panel.wait {
  background: linear-gradient(135deg, rgba(154, 164, 178, 0.08) 0%, rgba(154, 164, 178, 0.02) 100%);
  border-color: rgba(154, 164, 178, 0.25);
}

.action-main {
  display: flex;
  align-items: center;
  gap: 16px;
}

.action-icon {
  font-size: 42px;
  font-weight: 900;
  line-height: 1;
}

.action-panel.long .action-icon { color: var(--color-success); }
.action-panel.short .action-icon { color: var(--color-error); }
.action-panel.wait .action-icon { color: var(--color-text-tertiary); font-size: 32px; }

.action-core {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.action-label {
  font-size: 32px;
  font-weight: 900;
  letter-spacing: 0.03em;
}

.action-panel.long .action-label { color: var(--color-success); }
.action-panel.short .action-label { color: var(--color-error); }
.action-panel.wait .action-label { color: var(--color-text-secondary); font-size: 28px; }

.action-desc {
  font-size: 13px;
  color: var(--color-text-secondary);
  max-width: 320px;
}

/* Details grid */
.action-details {
  display: flex;
  align-items: center;
  gap: 20px;
  justify-self: end;
}

.action-detail-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2px;
}

.detail-key {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--color-text-tertiary);
  font-weight: 600;
}

.detail-val {
  font-size: 16px;
  font-weight: 700;
  color: var(--color-text-primary);
  font-variant-numeric: tabular-nums;
}

.detail-val.profit { color: var(--color-success); }
.detail-val.loss { color: var(--color-error); }

.confidence-strong { color: var(--color-success); }
.confidence-medium { color: var(--color-primary, #f0b90b); }
.confidence-weak { color: var(--color-text-tertiary); }

/* Reasoning */
.action-reasons {
  grid-column: 1 / -1;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.06);
}

.reasons-title {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--color-text-tertiary);
  font-weight: 600;
  margin-bottom: 8px;
}

.reason-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.reason-tag {
  font-size: 12px;
}

/* ========== Metrics & Charts ========== */
.metric-row {
  margin-bottom: 16px;
}

.chart-section {
  margin-bottom: 16px;
}

.table-section {
  margin-bottom: 16px;
}

.no-data {
  color: var(--color-text-tertiary);
  text-align: center;
  padding: 2rem 0;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .control-bar {
    flex-direction: column;
    align-items: stretch;
    gap: 0.75rem;
  }
  .control-group {
    width: 100%;
    justify-content: space-between;
  }
  .control-group :deep(.el-select) {
    flex: 1;
    margin-left: 8px;
  }
  .refresh-btn {
    margin-left: 0;
    width: 100%;
  }
  .action-panel {
    grid-template-columns: 1fr;
    gap: 16px;
    padding: 16px;
  }
  .action-details {
    justify-self: start;
    flex-wrap: wrap;
    gap: 16px;
  }
  .action-label {
    font-size: 26px;
  }
}
</style>
