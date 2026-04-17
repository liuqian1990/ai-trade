import api from './client'
import type { RiskMetrics } from '@/types/risk'

export const getRiskMetrics = (params: {
  n_bars?: number
  seed?: number
  capital?: number
  exchange?: string
  pair?: string
  interval?: string
}) => api.get<RiskMetrics>('/risk/metrics', { params }).then((r) => r.data)
