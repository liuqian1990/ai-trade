export interface BacktestRequest {
  n_bars?: number
  initial_capital?: number
  seed?: number
  price?: number
  exchange?: string
  pair?: string
  interval?: string
}

export interface Trade {
  symbol: string
  side: string
  entry: number
  exit: number
  amount: number
  pnl: number
}

export interface BacktestResult {
  initial_capital: number
  final_equity: number
  total_pnl: number
  max_drawdown: number
  total_trades: number
  trades: Trade[]
  equity_curve: number[]
}
