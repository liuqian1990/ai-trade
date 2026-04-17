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
import { LineChart as LineChartSeries } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  MarkAreaComponent,
} from 'echarts/components'

use([CanvasRenderer, LineChartSeries, GridComponent, TooltipComponent, MarkAreaComponent])

interface StrokeItem {
  index: number
  direction: string
  start_price: number
  end_price: number
}

const props = withDefaults(
  defineProps<{
    strokes: StrokeItem[]
    height?: string
  }>(),
  {
    height: '300px',
  }
)

const GREEN = '#02c076'
const RED = '#f6465d'
const GREEN_BG = 'rgba(2,192,118,0.06)'
const RED_BG = 'rgba(246,70,93,0.06)'

const chartOption = computed(() => {
  const strokes = props.strokes
  if (!strokes || strokes.length === 0) {
    return { backgroundColor: 'transparent' }
  }

  // Build zigzag series: each stroke is a 2-point line segment
  const series: any[] = []
  const allPrices: number[] = []

  strokes.forEach((s, i) => {
    const isUp = s.direction === 'up'
    const color = isUp ? GREEN : RED

    allPrices.push(s.start_price, s.end_price)

    series.push({
      type: 'line',
      data: [
        [i, s.start_price],
        [i + 1, s.end_price],
      ],
      lineStyle: { color, width: 3 },
      symbol: 'circle',
      symbolSize: 7,
      itemStyle: { color, borderColor: '#1a1d24', borderWidth: 2 },
      z: 10,
      // Tooltip for this segment
      tooltip: {
        show: true,
        backgroundColor: '#1e2329',
        borderColor: color,
        textStyle: { color: '#eaecef', fontSize: 12 },
        formatter: () => {
          const dir = isUp ? '▲ UP' : '▼ DOWN'
          const pct = (((s.end_price - s.start_price) / s.start_price) * 100).toFixed(2)
          const pctStr = isUp ? `+${pct}%` : `${pct}%`
          return `<div style="font-weight:700;color:${color};margin-bottom:4px">${dir} #${s.index}</div>`
            + `<div>Start: ${fmt(s.start_price)}</div>`
            + `<div>End: ${fmt(s.end_price)}</div>`
            + `<div style="color:${color};font-weight:600">${pctStr}</div>`
        },
      },
    })

    // Add a colored background band for each stroke
    series.push({
      type: 'line',
      data: [
        [i, s.start_price],
        [i, s.end_price],
      ],
      lineStyle: { width: 0 },
      symbol: 'none',
      areaStyle: { color: isUp ? GREEN_BG : RED_BG },
      z: 1,
      silent: true,
    })
  })

  const xLabels = Array.from({ length: strokes.length + 1 }, (_, i) => i)

  return {
    backgroundColor: 'transparent',
    grid: {
      left: 60,
      right: 20,
      top: 20,
      bottom: 40,
    },
    tooltip: {
      trigger: 'item',
      confine: true,
    },
    xAxis: {
      type: 'category',
      data: xLabels,
      axisLine: { lineStyle: { color: '#2b3139' } },
      axisTick: { show: false },
      axisLabel: {
        color: '#9aa4b2',
        fontSize: 10,
        interval: Math.max(0, Math.floor(strokes.length / 8) - 1),
        formatter: (val: number) => {
          if (val === 0) return ''
          return `#${val}`
        },
      },
    },
    yAxis: {
      type: 'value',
      min: (value: { min: number }) => value.min * 0.999,
      max: (value: { max: number }) => value.max * 1.001,
      splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
      axisLabel: { color: '#9aa4b2', fontSize: 11, formatter: fmt },
    },
    series,
  }
})

function fmt(v: number): string {
  return Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-height: 100px;
}
</style>
