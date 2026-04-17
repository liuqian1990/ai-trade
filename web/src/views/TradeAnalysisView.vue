<template>
  <div class="trade-analysis-view fade-in-up">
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
      <div class="control-group">
        <label class="control-label">{{ $t('common.bars') }}</label>
        <el-slider
          v-model="nBars"
          :min="100"
          :max="1000"
          :step="100"
          :show-tooltip="true"
          style="width: 160px"
        />
      </div>
      <div class="control-group">
        <label class="control-label">{{ $t('common.capital') }}</label>
        <el-input-number
          v-model="capital"
          :min="1000"
          :max="1000000"
          :step="1000"
          :controls="true"
        />
      </div>
      <el-button
        type="primary"
        :loading="backtestStore.loading"
        @click="runBacktest"
        class="run-btn"
      >
        {{ $t('common.runBacktest') }}
      </el-button>
    </div>

    <el-skeleton :loading="backtestStore.loading" animated :rows="5">
      <template #default>
        <template v-if="backtestStore.result">
          <!-- Metrics Row -->
          <el-row :gutter="16" class="metric-row">
            <el-col :xs="12" :sm="12" :md="6">
              <MetricCard
                :label="$t('trade.initialCapital')"
                :value="formatCurrency(backtestStore.result.initial_capital)"
                accent="blue"
              />
            </el-col>
            <el-col :xs="12" :sm="12" :md="6">
              <MetricCard
                :label="$t('trade.finalEquity')"
                :value="formatCurrency(backtestStore.result.final_equity)"
                :change="equityChange"
                :accent="backtestStore.result.total_pnl >= 0 ? 'green' : 'red'"
              />
            </el-col>
            <el-col :xs="12" :sm="12" :md="6">
              <MetricCard
                :label="$t('trade.totalPnl')"
                :value="formatCurrency(backtestStore.result.total_pnl)"
                :change="pnlChange"
                :accent="backtestStore.result.total_pnl >= 0 ? 'green' : 'red'"
              />
            </el-col>
            <el-col :xs="12" :sm="12" :md="6">
              <MetricCard
                :label="$t('trade.totalTrades')"
                :value="backtestStore.result.total_trades"
                accent="gold"
              />
            </el-col>
          </el-row>

          <!-- Equity Curve -->
          <div v-if="equityCurvePercent.length" class="section-card chart-section">
            <h3 class="section-heading">{{ $t('trade.equityCurve') }}</h3>
            <LineChart
              :data="equityCurvePercent"
              :name="$t('trade.returnPct')"
              color="#02c076"
              height="300px"
            />
          </div>

          <!-- Sidebar Stats -->
          <el-row :gutter="16" class="stats-row">
            <el-col :xs="24" :sm="12" :md="12">
              <div class="section-card stat-card">
                <span class="stat-label">{{ $t('trade.winningTrades') }}</span>
                <span class="stat-value green">{{ winningTrades }}</span>
              </div>
            </el-col>
            <el-col :xs="24" :sm="12" :md="12">
              <div class="section-card stat-card">
                <span class="stat-label">{{ $t('trade.losingTrades') }}</span>
                <span class="stat-value red">{{ losingTrades }}</span>
              </div>
            </el-col>
          </el-row>

          <!-- Trade History -->
          <div class="section-card table-section">
            <h3 class="section-heading">{{ $t('trade.tradeHistory') }}</h3>
            <el-table
              v-if="backtestStore.result.trades.length"
              :data="backtestStore.result.trades"
              stripe
              style="width: 100%"
            >
              <el-table-column :label="$t('overview.type')" width="60">
                <template #default="{ $index }">{{ $index + 1 }}</template>
              </el-table-column>
              <el-table-column :label="$t('trade.side')" width="100">
                <template #default="{ row }">
                  <el-tag
                    :type="row.side === 'long' || row.side === 'LONG' ? 'success' : 'danger'"
                    effect="dark"
                    size="small"
                  >
                    {{ (row.side || '').toUpperCase() }}
                  </el-tag>
                </template>
              </el-table-column>
              <el-table-column :label="$t('trade.entry')" width="140">
                <template #default="{ row }">
                  {{ formatPrice(row.entry) }}
                </template>
              </el-table-column>
              <el-table-column :label="$t('trade.exit')" width="140">
                <template #default="{ row }">
                  {{ formatPrice(row.exit) }}
                </template>
              </el-table-column>
              <el-table-column label="P&L" width="140">
                <template #default="{ row }">
                  <span :class="row.pnl >= 0 ? 'pnl-positive' : 'pnl-negative'">
                    {{ row.pnl >= 0 ? '+' : '' }}{{ formatCurrency(row.pnl) }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column :label="$t('trade.returnPct')" width="120">
                <template #default="{ row }">
                  <span :class="row.pnl >= 0 ? 'pnl-positive' : 'pnl-negative'">
                    {{ tradeReturnPercent(row) }}
                  </span>
                </template>
              </el-table-column>
            </el-table>
            <el-alert
              v-else
              :title="$t('trade.noTrades')"
              type="warning"
              show-icon
              :closable="false"
            />
          </div>
        </template>

        <div v-else class="empty-state">
          <p>{{ $t('trade.emptyState') }}</p>
        </div>
      </template>
    </el-skeleton>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useI18n } from 'vue-i18n'
import { useBacktestStore } from '@/stores/backtest'
import { useAnalysisStore } from '@/stores/analysis'
import MetricCard from '@/components/common/MetricCard.vue'
import LineChart from '@/components/charts/LineChart.vue'

const { t } = useI18n()
const backtestStore = useBacktestStore()
const analysisStore = useAnalysisStore()

const nBars = ref(500)
const capital = ref(100000)

const isRealMode = computed({
  get: () => analysisStore.dataMode === 'real',
  set: (val: boolean) => {
    analysisStore.dataMode = val ? 'real' : 'simulated'
  },
})

const equityCurvePercent = computed(() => {
  const curve = backtestStore.result?.equity_curve
  if (!curve || curve.length === 0) return []
  const initial = backtestStore.result?.initial_capital ?? capital.value
  return curve.map((v) => +((v / initial - 1) * 100).toFixed(2))
})

const equityChange = computed(() => {
  const r = backtestStore.result
  if (!r) return null
  const pct = ((r.final_equity - r.initial_capital) / r.initial_capital * 100).toFixed(2)
  return pct.startsWith('-') ? `${pct}%` : `+${pct}%`
})

const pnlChange = computed(() => {
  const r = backtestStore.result
  if (!r) return null
  const pct = (r.total_pnl / r.initial_capital * 100).toFixed(2)
  return pct.startsWith('-') ? `${pct}%` : `+${pct}%`
})

const winningTrades = computed(() => {
  const trades = backtestStore.result?.trades ?? []
  return trades.filter((t) => t.pnl > 0).length
})

const losingTrades = computed(() => {
  const trades = backtestStore.result?.trades ?? []
  return trades.filter((t) => t.pnl < 0).length
})

function formatCurrency(value: number): string {
  if (value == null) return '$0.00'
  return '$' + Number(value).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatPrice(value: number): string {
  if (value == null) return 'N/A'
  return Number(value).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function tradeReturnPercent(row: { entry: number; exit: number; pnl: number }): string {
  if (!row.entry || row.entry === 0) return 'N/A'
  const pct = ((row.exit - row.entry) / row.entry * 100).toFixed(2)
  return pct.startsWith('-') ? `${pct}%` : `+${pct}%`
}

function runBacktest() {
  backtestStore.executeBacktest({
    n_bars: nBars.value,
    initial_capital: capital.value,
    seed: 42,
  })
}
</script>

<style scoped>
.trade-analysis-view {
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

.run-btn {
  margin-left: auto;
}

.metric-row {
  margin-bottom: 16px;
}

.chart-section {
  margin-bottom: 16px;
}

.stats-row {
  margin: 16px 0;
}

.stat-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.stat-label {
  color: var(--color-text-tertiary);
  font-size: 13px;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
}

.stat-value.green {
  color: var(--color-success);
}

.stat-value.red {
  color: var(--color-error);
}

.table-section {
  margin-bottom: 16px;
}

.pnl-positive {
  color: var(--color-success);
  font-weight: 600;
}

.pnl-negative {
  color: var(--color-error);
  font-weight: 600;
}

.empty-state {
  text-align: center;
  color: var(--color-text-tertiary);
  padding: 3rem 0;
  font-size: 0.95rem;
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
  .control-group :deep(.el-slider) {
    width: 100% !important;
  }
  .control-group :deep(.el-select) {
    flex: 1;
    margin-left: 8px;
  }
  .run-btn {
    margin-left: 0;
    width: 100%;
  }
}
</style>
