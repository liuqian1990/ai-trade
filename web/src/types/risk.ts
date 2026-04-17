export interface MonteCarloResult {
  ruin_prob: number
  p95_max_dd: number
  p50_final_equity: number
}

export interface RiskMetrics {
  sharpe_ratio: number
  sortino_ratio: number
  max_drawdown: number
  win_rate: number
  profit_factor: number
  total_trades: number
  total_pnl: number
  initial_capital: number
  final_equity: number
  monte_carlo: MonteCarloResult
}
