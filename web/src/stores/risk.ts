import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getRiskMetrics } from '@/api/risk'
import type { RiskMetrics } from '@/types/risk'
import { useAnalysisStore } from './analysis'

export const useRiskStore = defineStore('risk', () => {
  const metrics = ref<RiskMetrics | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchMetrics(params: {
    n_bars?: number
    seed?: number
    capital?: number
  }) {
    loading.value = true
    error.value = null
    try {
      const analysisStore = useAnalysisStore()
      const req: any = { ...params }

      if (analysisStore.dataMode === 'real') {
        req.exchange = analysisStore.selectedExchange
        req.pair = analysisStore.selectedPair
        req.interval = analysisStore.selectedInterval
      }

      metrics.value = await getRiskMetrics(req)
    } catch (e: any) {
      error.value = e.message ?? 'Failed to fetch risk metrics'
    } finally {
      loading.value = false
    }
  }

  return {
    metrics,
    loading,
    error,
    fetchMetrics,
  }
})
