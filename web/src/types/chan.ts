export interface KLineUnit {
  timestamp: number
  open: number
  high: number
  low: number
  close: number
  volume: number
}

export interface MergedKLine {
  timestamp_start: number
  timestamp_end: number
  high: number
  low: number
  open: number
  close: number
  volume: number
  merged_count: number
}

export interface Fractal {
  fractal_type: string
  kline_idx: number
  price: number
}

export interface Stroke {
  direction: string
  start_price: number
  end_price: number
  index: number
}

export interface Segment {
  direction: string
  start_price: number
  end_price: number
  index: number
}

export interface Pivot {
  zg: number
  zd: number
  gg: number
  dd: number
  is_confirmed: boolean
  index: number
}

export interface BSPoint {
  bsp_type: string
  price: number
  index: number
  kline_idx?: number
}

export interface Trend {
  trend_type: string
}

export interface Divergence {
  divergence_type: string
  ratio: number
  area1: number
  area2: number
}

export interface ChanAnalysis {
  merged_klines: MergedKLine[]
  fractals: Fractal[]
  strokes: Stroke[]
  segments: Segment[]
  pivots: Pivot[]
  bs_points: BSPoint[]
  trend: Trend | null
  divergences: Divergence[]
  close_prices: number[]
}
