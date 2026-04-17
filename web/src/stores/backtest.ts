import { defineStore } from 'pinia'
import { ref } from 'vue'
import { runBacktest } from '@/api/backtest'
import type { BacktestRequest, BacktestResult } from '@/types/backtest'
import { useAnalysisStore } from './analysis'

export const useBacktestStore = defineStore('backtest', () => {
  const result = ref<BacktestResult | null>(null)
  const params = ref<BacktestRequest>({
    n_bars: 500,
    initial_capital: 10000,
  })
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function executeBacktest(request?: BacktestRequest) {
    loading.value = true
    error.value = null
    try {
      const analysisStore = useAnalysisStore()
      const data = request ?? params.value

      // If real mode, inject exchange params
      if (analysisStore.dataMode === 'real') {
        data.exchange = analysisStore.selectedExchange
        data.pair = analysisStore.selectedPair
        data.interval = analysisStore.selectedInterval
      } else {
        data.exchange = undefined
        data.pair = undefined
        data.interval = undefined
      }

      result.value = await runBacktest(data)
      params.value = data
    } catch (e: any) {
      error.value = e.message ?? 'Backtest failed'
    } finally {
      loading.value = false
    }
  }

  return {
    result,
    params,
    loading,
    error,
    executeBacktest,
  }
})
