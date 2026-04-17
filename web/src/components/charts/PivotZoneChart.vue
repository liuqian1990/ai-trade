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
import { CustomChart as CustomChartSeries } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
} from 'echarts/components'

use([CanvasRenderer, CustomChartSeries, GridComponent, TooltipComponent])

interface PivotItem {
  index: number
  zg: number
  zd: number
  gg: number
  dd: number
  is_confirmed: boolean
}

const props = withDefaults(
  defineProps<{
    pivots: PivotItem[]
    currentPrice?: number
    height?: string
  }>(),
  {
    currentPrice: 0,
    height: '300px',
  }
)

const CONFIRMED_COLOR = '#02c076'
const UNCONFIRMED_COLOR = '#f0b90b'
const CORE_ALPHA = 0.35
const OUTER_ALPHA = 0.12

const chartOption = computed(() => {
  const pivots = props.pivots
  if (!pivots || pivots.length === 0) {
    return { backgroundColor: 'transparent' }
  }

  // Collect all prices for Y axis range
  const allPrices: number[] = []
  pivots.forEach(p => {
    allPrices.push(p.gg, p.dd)
  })
  if (props.currentPrice > 0) allPrices.push(props.currentPrice)

  const minP = Math.min(...allPrices)
  const maxP = Math.max(...allPrices)
  const padding = (maxP - minP) * 0.08

  const xLabels = pivots.map(p => `#${p.index + 1}`)

  return {
    backgroundColor: 'transparent',
    grid: {
      left: 65,
      right: 25,
      top: 25,
      bottom: 45,
    },
    tooltip: {
      trigger: 'item',
      backgroundColor: '#1e2329',
      borderColor: '#2b3139',
      textStyle: { color: '#eaecef', fontSize: 12 },
      formatter: (params: any) => {
        const p = pivots[params.dataIndex]
        if (!p) return ''
        const status = p.is_confirmed
          ? '<span style="color:#02c076">✓ Confirmed</span>'
          : '<span style="color:#f0b90b">○ Unconfirmed</span>'
        return `<div style="margin-bottom:4px;font-weight:700">Pivot #${p.index + 1} ${status}</div>`
          + `<div style="margin-top:4px">`
          + `  <span style="color:#9aa4b2">GG:</span> <b>${fmt(p.gg)}</b> (High extreme)<br/>`
          + `  <span style="color:#02c076">ZG:</span> <b>${fmt(p.zg)}</b> (Upper bound)<br/>`
          + `  <span style="color:#f6465d">ZD:</span> <b>${fmt(p.zd)}</b> (Lower bound)<br/>`
          + `  <span style="color:#9aa4b2">DD:</span> <b>${fmt(p.dd)}</b> (Low extreme)`
          + `</div>`
          + `<div style="margin-top:4px;color:#eaecef">Width: ${fmt(p.zg - p.zd)} (${(((p.zg - p.zd) / p.zd) * 100).toFixed(2)}%)</div>`
      },
    },
    xAxis: {
      type: 'category',
      data: xLabels,
      axisLine: { lineStyle: { color: '#2b3139' } },
      axisTick: { show: false },
      axisLabel: { color: '#9aa4b2', fontSize: 11 },
    },
    yAxis: {
      type: 'value',
      min: minP - padding,
      max: maxP + padding,
      splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
      axisLabel: { color: '#9aa4b2', fontSize: 11, formatter: fmt },
    },
    series: [
      // Draw pivot zones using custom renderItem
      {
        type: 'custom',
        renderItem: (_params: any, api: any) => {
          const idx = _params.dataIndex
          const p = pivots[idx]
          if (!p) return {}

          const x = api.coord([idx, 0])
          const categoryWidth = api.size([1, 0])[0]
          const boxWidth = Math.min(categoryWidth * 0.7, 80)
          const centerX = x[0]

          const color = p.is_confirmed ? CONFIRMED_COLOR : UNCONFIRMED_COLOR
          const borderType = p.is_confirmed ? 'solid' : [4, 3]

          const children: any[] = []

          // Outer zone (DD to GG)
          const ddY = api.coord([0, p.dd])[1]
          const ggY = api.coord([0, p.gg])[1]
          children.push({
            type: 'rect',
            shape: { x: centerX - boxWidth / 2 - 8, y: ggY, width: boxWidth + 16, height: ddY - ggY },
            style: {
              fill: color,
              opacity: OUTER_ALPHA,
              stroke: color,
              lineWidth: 1,
              lineDash: [3, 3],
            },
          })

          // Core zone (ZD to ZG)
          const zdY = api.coord([0, p.zd])[1]
          const zgY = api.coord([0, p.zg])[1]
          children.push({
            type: 'rect',
            shape: { x: centerX - boxWidth / 2, y: zgY, width: boxWidth, height: zdY - zgY },
            style: {
              fill: color,
              opacity: CORE_ALPHA,
              stroke: color,
              lineWidth: 2,
              lineDash: borderType,
            },
          })

          // ZG label line
          children.push({
            type: 'line',
            shape: { x1: centerX - boxWidth / 2, y1: zgY, x2: centerX + boxWidth / 2, y2: zgY },
            style: { stroke: color, lineWidth: 2 },
          })

          // ZD label line
          children.push({
            type: 'line',
            shape: { x1: centerX - boxWidth / 2, y1: zdY, x2: centerX + boxWidth / 2, y2: zdY },
            style: { stroke: color, lineWidth: 2 },
          })

          // Price labels
          children.push({
            type: 'text',
            style: {
              text: `ZG ${fmt(p.zg)}`,
              x: centerX + boxWidth / 2 + 6,
              y: zgY,
              fill: color,
              fontSize: 10,
              fontWeight: 600,
              textAlign: 'left',
              textVerticalAlign: 'middle',
            },
          })
          children.push({
            type: 'text',
            style: {
              text: `ZD ${fmt(p.zd)}`,
              x: centerX + boxWidth / 2 + 6,
              y: zdY,
              fill: color,
              fontSize: 10,
              fontWeight: 600,
              textAlign: 'left',
              textVerticalAlign: 'middle',
            },
          })

          // Status icon at top
          children.push({
            type: 'text',
            style: {
              text: p.is_confirmed ? '✓' : '○',
              x: centerX,
              y: ggY - 14,
              fill: color,
              fontSize: 13,
              fontWeight: 700,
              textAlign: 'center',
            },
          })

          return { type: 'group', children }
        },
        data: pivots.map(() => 0),
        z: 10,
      },
    ],
  }
})

function fmt(v: number): string {
  if (v == null) return 'N/A'
  return Number(v).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-height: 100px;
}
</style>
