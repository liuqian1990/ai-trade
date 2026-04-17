import api from './client'
import type { ChanAnalysis } from '@/types/chan'

export const getChanAnalysis = (params: {
  n_bars?: number
  seed?: number
  price?: number
}) => api.get<ChanAnalysis>('/analysis/chan', { params }).then((r) => r.data)

export const getExchangeList = () =>
  api.get<{ exchanges: string[]; pairs: string[]; intervals: string[] }>('/exchange/list').then((r) => r.data)

export const getExchangeKlines = (params: {
  exchange: string
  pair?: string
  interval?: string
  limit?: number
}) => api.get<ChanAnalysis>('/exchange/klines', { params }).then((r) => r.data)
