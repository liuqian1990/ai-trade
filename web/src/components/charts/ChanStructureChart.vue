<template>
  <div class="chart-wrapper" :style="{ height: height }">
    <VChart :option="chartOption" :autoresize="true" style="width: 100%; height: 100%;" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart as LineChartSeries, CandlestickChart as CandlestickSeries, ScatterChart as ScatterSeries } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  MarkPointComponent,
  MarkAreaComponent,
  DataZoomComponent,
  LegendComponent,
} from 'echarts/components'

use([CanvasRenderer, LineChartSeries, CandlestickSeries, ScatterSeries, GridComponent, TooltipComponent, MarkPointComponent, MarkAreaComponent, DataZoomComponent, LegendComponent])

interface MergedKLine {
  timestamp_start: number
  open: number
  high: number
  low: number
  close: number
  volume: number
}

interface Fractal {
  fractal_type: string
  kline_idx: number
  price: number
}

interface Pivot {
  zg: number
  zd: number
  gg: number
  dd: number
  is_confirmed: boolean
  index: number
}

interface BSPoint {
  bsp_type: string
  price: number
  index: number
}

const GREEN = '#02c076'
const RED = '#f6465d'
const GOLD = '#f0b90b'

const props = withDefaults(
  defineProps<{
    klines: MergedKLine[]
    fractals: Fractal[]
    pivots: Pivot[]
    bsPoints: BSPoint[]
    height?: string
  }>(),
  {
    height: '500px',
  }
)

const chartOption = computed(() => {
  const klines = props.klines
  if (!klines || klines.length === 0) return { backgroundColor: 'transparent' }

  const len = klines.length

  // Show last 150 candles by default, with zoom to see more
  const showCount = Math.min(150, len)
  const startIdx = Math.max(0, len - showCount)
  const startPercent = (startIdx / len) * 100

  // ---- 1. Candlestick ----
  const candleData = klines.map(k => [k.open, k.close, k.low, k.high])

  // ---- 2. Fractal zigzag ----
  const sortedFractals = [...(props.fractals ?? [])].sort((a, b) => a.kline_idx - b.kline_idx)
  const zigzagData = sortedFractals.map(f => [f.kline_idx, f.price])

  // ---- 3. Pivot zones ----
  const pivotZones: any[] = []
  ;(props.pivots ?? []).forEach(p => {
    const color = p.is_confirmed ? GREEN : GOLD
    pivotZones.push(
      [
        { yAxis: p.zd, itemStyle: { color: color + '20' } },
        { yAxis: p.zg },
      ],
    )
  })

  // ---- 4. Buy/Sell markers ----
  const bsMarks: any[] = []
  ;(props.bsPoints ?? []).forEach(bp => {
    const klinePos = bp.kline_idx != null ? bp.kline_idx : len - 1
    const isBuy = bp.bsp_type.toLowerCase().includes('b')
    const color = isBuy ? GREEN : RED

    bsMarks.push({
      coord: [klinePos, bp.price],
      symbol: isBuy ? 'triangle' : 'path://M0,0L12,0L6,10Z',
      symbolSize: 22,
      symbolRotate: isBuy ? 0 : 180,
      symbolOffset: isBuy ? [0, '-60%'] : [0, '60%'],
      itemStyle: {
        color: color,
        borderColor: '#fff',
        borderWidth: 2,
        shadowColor: color,
        shadowBlur: 6,
      },
      label: {
        show: true,
        formatter: isBuy ? 'B' : 'S',
        fontSize: 11,
        fontWeight: 900,
        color: '#fff',
        position: 'inside',
      },
    })
  })

  return {
    backgroundColor: 'transparent',
    grid: {
      left: 65,
      right: 30,
      top: 35,
      bottom: 65,
    },
    legend: {
      show: true,
      top: 5,
      right: 30,
      textStyle: { color: '#9aa4b2', fontSize: 11 },
      data: [
        { name: 'K线', icon: 'roundRect', itemStyle: { color: GREEN } },
        { name: '笔结构', icon: 'line', itemStyle: { color: GOLD } },
      ],
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross', crossStyle: { color: '#555' } },
      backgroundColor: 'rgba(26,29,36,0.95)',
      borderColor: '#2b3139',
      textStyle: { color: '#eaecef', fontSize: 12 },
      formatter: (params: any) => {
        const barParam = params.find((p: any) => p.seriesName === 'K线')
        if (!barParam) return ''
        const i = barParam.dataIndex
        const k = klines[i]
        if (!k) return ''
        const isUp = k.close >= k.open
        const pct = ((k.close - k.open) / k.open * 100).toFixed(2)
        const color = isUp ? GREEN : RED
        const arrow = isUp ? '▲' : '▼'
        return `<div style="font-weight:700;margin-bottom:4px">Kline #${i + 1}</div>`
          + `<div>O: ${fmt(k.open)}  H: ${fmt(k.high)}</div>`
          + `<div>L: ${fmt(k.low)}  C: <b style="color:${color}">${fmt(k.close)}</b></div>`
          + `<div style="color:${color};font-weight:600;margin-top:2px">${arrow} ${isUp ? '+' : ''}${pct}%</div>`
      },
    },
    dataZoom: [
      {
        type: 'inside',
        start: startPercent,
        end: 100,
        zoomLock: false,
      },
      {
        type: 'slider',
        start: startPercent,
        end: 100,
        height: 20,
        bottom: 10,
        borderColor: '#2b3139',
        backgroundColor: '#1a1d24',
        fillerColor: 'rgba(240,185,11,0.15)',
        handleStyle: { color: GOLD, borderColor: GOLD },
        textStyle: { color: '#9aa4b2' },
        dataBackground: {
          lineStyle: { color: '#2b3139' },
          areaStyle: { color: '#1e2329' },
        },
      },
    ],
    xAxis: {
      type: 'category',
      data: klines.map(k => formatTime(k.timestamp_start)),
      axisLine: { lineStyle: { color: '#2b3139' } },
      axisTick: { show: false },
      axisLabel: {
        color: '#9aa4b2',
        fontSize: 10,
        rotate: 0,
        formatter: (val: string) => val,
      },
    },
    yAxis: {
      type: 'value',
      scale: true,
      splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
      axisLabel: { color: '#9aa4b2', fontSize: 11, formatter: fmt },
    },
    series: [
      // Candlestick
      {
        name: 'K线',
        type: 'candlestick',
        data: candleData,
        itemStyle: {
          color: GREEN,
          color0: RED,
          borderColor: GREEN,
          borderColor0: RED,
        },
        z: 5,
        markArea: pivotZones.length > 0 ? {
          silent: true,
          data: pivotZones,
          z: 1,
        } : undefined,
        markPoint: bsMarks.length > 0 ? {
          data: bsMarks,
          animation: false,
          z: 20,
        } : undefined,
      },
      // Zigzag
      {
        name: '笔结构',
        type: 'line',
        data: zigzagData,
        lineStyle: { color: GOLD, width: 3 },
        symbol: 'diamond',
        symbolSize: 8,
        itemStyle: {
          color: (params: any) => {
            const f = sortedFractals[params.dataIndex]
            return f && (f.fractal_type === 'TOP' || f.fractal_type === 'top') ? RED : GREEN
          },
          borderColor: '#1a1d24',
          borderWidth: 2,
        },
        z: 15,
        tooltip: {
          show: true,
          backgroundColor: 'rgba(26,29,36,0.95)',
          borderColor: '#2b3139',
          textStyle: { color: '#eaecef', fontSize: 12 },
          formatter: (params: any) => {
            const f = sortedFractals[params.dataIndex]
            if (!f) return ''
            const isTop = f.fractal_type === 'TOP' || f.fractal_type === 'top'
            return `<span style="color:${isTop ? RED : GREEN};font-weight:700">${isTop ? '▼ 顶分型' : '▲ 底分型'}</span>`
              + `<br/>价格: ${fmt(f.price)}`
              + `<br/>位置: #${f.kline_idx + 1}`
          },
        },
      },
    ],
  }
})

function fmt(v: number): string {
  if (v == null) return 'N/A'
  return Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function formatTime(ts: number): string {
  if (!ts) return ''
  const d = new Date(ts * 1000)
  const mo = String(d.getMonth() + 1).padStart(2, '0')
  const da = String(d.getDate()).padStart(2, '0')
  const hh = String(d.getHours()).padStart(2, '0')
  const mm = String(d.getMinutes()).padStart(2, '0')
  return `${mo}/${da} ${hh}:${mm}`
}
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-height: 100px;
}
</style>
