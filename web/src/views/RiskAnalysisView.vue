<template>
  <div class="risk-analysis-view fade-in-up">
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
          <el-select v-model="analysisStore.selectedExchange" size="small" style="width: 120px">
            <el-option v-for="ex in analysisStore.exchanges" :key="ex" :label="ex.toUpperCase()" :value="ex" />
          </el-select>
        </div>
        <div class="control-group">
          <label class="control-label">{{ $t('exchange.pair') }}</label>
          <el-select v-model="analysisStore.selectedPair" size="small" style="width: 130px">
            <el-option v-for="p in analysisStore.pairs" :key="p" :label="p" :value="p" />
          </el-select>
        </div>
        <div class="control-group">
          <label class="control-label">{{ $t('exchange.interval') }}</label>
          <el-select v-model="analysisStore.selectedInterval" size="small" style="width: 80px">
            <el-option v-for="iv in analysisStore.intervals" :key="iv" :label="iv" :value="iv" />
          </el-select>
        </div>
      </template>
      <el-button
        type="primary"
        :loading="riskStore.loading"
        @click="fetchRisk"
        class="refresh-btn"
      >
        {{ $t('common.refresh') }}
      </el-button>
    </div>

    <!-- Loading state -->
    <div v-if="riskStore.loading" class="loading-container">
      <el-icon class="is-loading" :size="32"><Loading /></el-icon>
      <p>{{ t('risk.loadingMetrics') }}</p>
    </div>

    <!-- Error state -->
    <el-alert
      v-else-if="riskStore.error"
      :title="riskStore.error"
      type="error"
      show-icon
      :closable="false"
    />

    <template v-else-if="riskStore.metrics">
      <!-- Row 1: Key metrics -->
      <el-row :gutter="16" class="metric-row">
        <el-col :xs="12" :sm="12" :md="6">
          <MetricCard
            :label="t('risk.maxDrawdown')"
            :value="formatPercent(riskStore.metrics.max_drawdown)"
            :accent="maxDrawdownAccent"
          />
        </el-col>
        <el-col :xs="12" :sm="12" :md="6">
          <MetricCard
            :label="t('risk.winRate')"
            :value="formatPercent(riskStore.metrics.win_rate)"
            :accent="winRateAccent"
          />
        </el-col>
        <el-col :xs="12" :sm="12" :md="6">
          <MetricCard
            :label="t('risk.profitFactor')"
            :value="(riskStore.metrics.profit_factor ?? 0).toFixed(2)"
            :accent="profitFactorAccent"
          />
        </el-col>
        <el-col :xs="12" :sm="12" :md="6">
          <MetricCard
            :label="t('risk.totalTrades')"
            :value="String(riskStore.metrics.total_trades ?? 0)"
            accent="blue"
          />
        </el-col>
      </el-row>

      <!-- Row 2: Risk ratios -->
      <el-row :gutter="16" class="metric-row">
        <el-col :xs="24" :sm="12" :md="8">
          <MetricCard
            :label="t('risk.sharpeRatio')"
            :value="(riskStore.metrics.sharpe_ratio ?? 0).toFixed(3)"
            :accent="sharpeAccent"
          />
        </el-col>
        <el-col :xs="24" :sm="12" :md="8">
          <MetricCard
            :label="t('risk.sortinoRatio')"
            :value="(riskStore.metrics.sortino_ratio ?? 0).toFixed(3)"
            :accent="sortinoAccent"
          />
        </el-col>
        <el-col :xs="24" :sm="24" :md="8">
          <MetricCard
            :label="t('risk.initialCapital')"
            :value="formatCurrency(riskStore.metrics.initial_capital)"
            accent="gold"
          />
        </el-col>
      </el-row>

      <!-- Distribution + Equity curve charts -->
      <el-row :gutter="16">
        <el-col :xs="24" :sm="24" :md="12">
          <div class="section-card chart-section">
            <h3 class="section-heading">{{ t('risk.returnsDistribution') }}</h3>
            <DistributionChart :returns="returnsData" height="300px" />
          </div>
        </el-col>
        <el-col :xs="24" :sm="24" :md="12">
          <div class="section-card chart-section">
            <h3 class="section-heading">{{ t('risk.equityCurve') }}</h3>
            <LineChart v-if="equityCurveData.length" :data="equityCurveData" color="#02c076" height="300px" />
            <div v-else class="no-data">{{ t('risk.noEquityData') }}</div>
          </div>
        </el-col>
      </el-row>

      <!-- Drawdown chart -->
      <div v-if="equityCurveData.length" class="section-card chart-section">
        <h3 class="section-heading">{{ t('risk.drawdown') }}</h3>
        <DrawdownChart :equity-curve="equityCurveData" height="300px" />
      </div>

      <!-- Detailed Statistics -->
      <div class="section-card detail-section">
        <h3 class="section-heading">{{ t('risk.detailedStatistics') }}</h3>
        <el-row :gutter="16">
          <el-col v-for="item in detailedStats" :key="item.label" :xs="12" :sm="12" :md="6" class="stat-col">
            <div class="detail-stat-card">
              <div class="detail-stat-label">{{ item.label }}</div>
              <div class="detail-stat-value">{{ item.value }}</div>
              <div class="detail-stat-desc">{{ item.description }}</div>
            </div>
          </el-col>
        </el-row>
      </div>

      <!-- Risk Assessment -->
      <div class="section-card risk-assessment">
        <h3 class="section-heading">{{ t('risk.riskAssessment') }}</h3>
        <div class="risk-badge" :class="riskLevel.class">
          <span class="risk-icon">{{ riskLevel.icon }}</span>
          <span class="risk-text">{{ riskLevel.label }}</span>
          <span class="risk-score">{{ t('risk.riskScore', { score: riskScore }) }}</span>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { Loading } from '@element-plus/icons-vue'
import { useRiskStore } from '@/stores/risk'
import { useAnalysisStore } from '@/stores/analysis'
import MetricCard from '@/components/common/MetricCard.vue'
import DistributionChart from '@/components/charts/DistributionChart.vue'
import DrawdownChart from '@/components/charts/DrawdownChart.vue'
import LineChart from '@/components/charts/LineChart.vue'

const { t } = useI18n()
const riskStore = useRiskStore()
const analysisStore = useAnalysisStore()

const isRealMode = computed({
  get: () => analysisStore.dataMode === 'real',
  set: (val: boolean) => {
    analysisStore.dataMode = val ? 'real' : 'simulated'
  },
})

function fetchRisk() {
  riskStore.fetchMetrics({ n_bars: 500, seed: 42, capital: 100000 })
}

// Auto-fetch on mount
fetchRisk()

// Equity curve data
const equityCurveData = computed(() => {
  const m = riskStore.metrics
  if (!m) return []
  const anyMetrics = m as any
  if (anyMetrics.equity_curve && Array.isArray(anyMetrics.equity_curve) && anyMetrics.equity_curve.length > 0) {
    return anyMetrics.equity_curve as number[]
  }
  const n = m.total_trades > 0 ? Math.max(m.total_trades, 20) : 100
  const arr: number[] = []
  for (let i = 0; i <= n; i++) {
    const t = i / n
    arr.push(m.initial_capital + (m.final_equity - m.initial_capital) * t)
  }
  return arr
})

// Returns data
const returnsData = computed(() => {
  const prices = equityCurveData.value
  if (prices.length < 2) return []
  const returns: number[] = []
  for (let i = 1; i < prices.length; i++) {
    returns.push(((prices[i] - prices[i - 1]) / prices[i - 1]) * 100)
  }
  return returns
})

function formatPercent(val: number | undefined | null): string {
  if (val == null) return '0.00%'
  return (val * 100).toFixed(2) + '%'
}

function formatCurrency(val: number | undefined | null): string {
  if (val == null) return '$0'
  return '$' + Number(val).toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 })
}

const sharpeAccent = computed(() => {
  const v = riskStore.metrics?.sharpe_ratio ?? 0
  if (v > 1) return 'green'
  if (v > 0) return 'gold'
  return 'red'
})

const sortinoAccent = computed(() => {
  const v = riskStore.metrics?.sortino_ratio ?? 0
  if (v > 1) return 'green'
  if (v > 0) return 'gold'
  return 'red'
})

const maxDrawdownAccent = computed(() => {
  const v = (riskStore.metrics?.max_drawdown ?? 0) * 100
  if (v > 20) return 'red'
  if (v > 10) return 'gold'
  return 'green'
})

const winRateAccent = computed(() => {
  const v = (riskStore.metrics?.win_rate ?? 0) * 100
  return v >= 50 ? 'green' : 'red'
})

const profitFactorAccent = computed(() => {
  const v = riskStore.metrics?.profit_factor ?? 0
  if (v > 1.5) return 'green'
  if (v > 1) return 'gold'
  return 'red'
})

const detailedStats = computed(() => {
  const m = riskStore.metrics
  if (!m) return []
  return [
    { label: t('risk.sharpeRatio'), value: (m.sharpe_ratio ?? 0).toFixed(3), description: t('risk.riskAdjustedReturn') },
    { label: t('risk.sortinoRatio'), value: (m.sortino_ratio ?? 0).toFixed(3), description: t('risk.downsideRisk') },
    { label: t('risk.maxDrawdown'), value: formatPercent(m.max_drawdown), description: t('risk.largestDecline') },
    { label: t('risk.winRate'), value: formatPercent(m.win_rate), description: t('risk.profitableTrades') },
    { label: t('risk.profitFactor'), value: (m.profit_factor ?? 0).toFixed(2), description: t('risk.grossProfitLoss') },
    { label: t('risk.totalTrades'), value: String(m.total_trades ?? 0), description: t('risk.totalExecuted') },
    { label: t('risk.initialCapital'), value: formatCurrency(m.initial_capital), description: t('risk.startingValue') },
    { label: t('risk.currentValue'), value: formatCurrency(m.final_equity), description: t('risk.currentValue') },
  ]
})

const riskScore = computed(() => {
  const m = riskStore.metrics
  if (!m) return 0
  let score = 0
  if ((m.sharpe_ratio ?? 0) <= 0) score++
  if ((m.sortino_ratio ?? 0) <= 0) score++
  if ((m.max_drawdown ?? 0) > 0.10) score++
  if ((m.max_drawdown ?? 0) > 0.20) score++
  if ((m.win_rate ?? 0) < 0.50) score++
  if ((m.profit_factor ?? 0) <= 1) score++
  if ((m.profit_factor ?? 0) <= 1.5) score++
  if ((m.total_trades ?? 0) < 30) score++
  return score
})

const riskLevel = computed(() => {
  const s = riskScore.value
  if (s <= 2) return { label: t('risk.lowRisk'), class: 'risk-low', icon: '\u2713' }
  if (s <= 5) return { label: t('risk.mediumRisk'), class: 'risk-medium', icon: '!' }
  return { label: t('risk.highRisk'), class: 'risk-high', icon: '\u26A0' }
})
</script>

<style scoped>
.risk-analysis-view {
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
  font-weight: 600;
  white-space: nowrap;
}

.refresh-btn {
  margin-left: auto;
}

.loading-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 4rem;
  color: var(--color-text-tertiary);
  gap: 1rem;
}

.metric-row {
  margin-bottom: 16px;
}

.chart-section {
  margin-bottom: 16px;
}

.no-data {
  color: var(--color-text-tertiary);
  text-align: center;
  padding: 2rem 0;
  font-size: 0.9rem;
}

.detail-section {
  margin-bottom: 16px;
}

.stat-col {
  margin-bottom: 12px;
}

.detail-stat-card {
  background: linear-gradient(155deg, #1e2329 0%, #1a1d24 100%);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 12px;
}

.detail-stat-label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--color-text-tertiary);
}

.detail-stat-value {
  font-size: 18px;
  font-weight: 700;
  color: var(--color-text-primary);
  margin: 4px 0;
  font-variant-numeric: tabular-nums;
}

.detail-stat-desc {
  font-size: 11px;
  color: var(--color-text-tertiary);
}

.risk-assessment {
  margin-bottom: 16px;
}

.risk-badge {
  display: inline-flex;
  align-items: center;
  gap: 0.75rem;
  padding: 1rem 2rem;
  border-radius: var(--radius-md);
  font-size: 1.1rem;
  font-weight: 700;
}

.risk-badge.risk-low {
  background: rgba(2, 192, 118, 0.12);
  border: 1px solid rgba(2, 192, 118, 0.3);
  color: var(--color-success);
}

.risk-badge.risk-medium {
  background: rgba(240, 185, 11, 0.12);
  border: 1px solid rgba(240, 185, 11, 0.3);
  color: var(--color-primary);
}

.risk-badge.risk-high {
  background: rgba(246, 70, 93, 0.12);
  border: 1px solid rgba(246, 70, 93, 0.3);
  color: var(--color-error);
}

.risk-score {
  font-size: 0.85rem;
  font-weight: 400;
  opacity: 0.8;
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
  .risk-badge {
    width: 100%;
    justify-content: center;
    padding: 0.75rem 1rem;
    font-size: 0.95rem;
  }
  .chart-section {
    margin-bottom: 12px;
  }
}
</style>
