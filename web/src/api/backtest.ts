import api from './client'
import type { BacktestRequest, BacktestResult } from '@/types/backtest'

export const runBacktest = (data: BacktestRequest) =>
  api.post<BacktestResult>('/backtest/run', data).then((r) => r.data)
