import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { getChanAnalysis, getExchangeKlines, getExchangeList } from '@/api/analysis'
import type { ChanAnalysis } from '@/types/chan'

export const useAnalysisStore = defineStore('analysis', () => {
  const analysis = ref<ChanAnalysis | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  // Exchange config
  const exchanges = ref<string[]>([])
  const pairs = ref<string[]>([])
  const intervals = ref<string[]>([])
  const selectedExchange = ref('binance')
  const selectedPair = ref('BTC/USDT')
  const selectedInterval = ref('1h')
  const dataMode = ref<'simulated' | 'real'>('real')

  const strokeCount = computed(() => analysis.value?.strokes.length ?? 0)
  const segmentCount = computed(() => analysis.value?.segments.length ?? 0)
  const pivotCount = computed(() => analysis.value?.pivots.length ?? 0)
  const bsPointCount = computed(() => analysis.value?.bs_points.length ?? 0)
  const divergenceCount = computed(() => analysis.value?.divergences.length ?? 0)
  const trendType = computed(() => analysis.value?.trend?.trend_type ?? 'N/A')

  // Latest buy/sell signal
  const latestSignal = computed(() => {
    const pts = analysis.value?.bs_points
    if (!pts || pts.length === 0) return null
    const last = pts[pts.length - 1]
    return {
      type: last.bsp_type.includes('b') ? 'buy' as const : 'sell' as const,
      rawType: last.bsp_type,
      price: last.price,
    }
  })

  async function fetchExchangeConfig() {
    try {
      const config = await getExchangeList()
      exchanges.value = config.exchanges
      pairs.value = config.pairs
      intervals.value = config.intervals
    } catch {
      // fallback defaults
      exchanges.value = ['binance', 'okx']
      pairs.value = ['BTC/USDT', 'ETH/USDT', 'SOL/USDT']
      intervals.value = ['1m', '5m', '15m', '1h', '4h', '1d']
    }
  }

  async function fetchAnalysis(params: {
    n_bars?: number
    seed?: number
    price?: number
  }) {
    loading.value = true
    error.value = null
    try {
      analysis.value = await getChanAnalysis(params)
    } catch (e: any) {
      error.value = e.message ?? 'Failed to fetch analysis'
    } finally {
      loading.value = false
    }
  }

  async function fetchRealData(limit = 300) {
    loading.value = true
    error.value = null
    try {
      analysis.value = await getExchangeKlines({
        exchange: selectedExchange.value,
        pair: selectedPair.value,
        interval: selectedInterval.value,
        limit,
      })
    } catch (e: any) {
      error.value = e.message ?? 'Failed to fetch exchange data'
    } finally {
      loading.value = false
    }
  }

  async function refresh() {
    if (dataMode.value === 'real') {
      await fetchRealData()
    } else {
      await fetchAnalysis({ n_bars: 300, seed: 42 })
    }
  }

  return {
    analysis,
    loading,
    error,
    exchanges,
    pairs,
    intervals,
    selectedExchange,
    selectedPair,
    selectedInterval,
    dataMode,
    strokeCount,
    segmentCount,
    pivotCount,
    bsPointCount,
    divergenceCount,
    trendType,
    latestSignal,
    fetchExchangeConfig,
    fetchAnalysis,
    fetchRealData,
    refresh,
  }
})
