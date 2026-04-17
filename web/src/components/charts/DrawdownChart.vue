<template>
  <div class="chart-wrapper" :style="{ height: height }">
    <v-chart :option="chartOption" :autoresize="true" style="width: 100%; height: 100%;" />
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import VChart from 'vue-echarts'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent])

const props = withDefaults(
  defineProps<{
    equityCurve: number[]
    height?: string
  }>(),
  {
    height: '300px',
  }
)

const drawdownData = computed(() => {
  if (!props.equityCurve.length) return []
  let peak = props.equityCurve[0]
  return props.equityCurve.map((val) => {
    if (val > peak) peak = val
    return peak > 0 ? -((peak - val) / peak) * 100 : 0
  })
})

const chartOption = computed(() => ({
  backgroundColor: 'transparent',
  tooltip: {
    trigger: 'axis',
    backgroundColor: '#1e2329',
    borderColor: '#2b3139',
    textStyle: { color: '#eaecef', fontSize: 12 },
    formatter: (params: any) => {
      const p = params[0]
      return `Index: ${p.dataIndex}<br/>Drawdown: ${p.value.toFixed(2)}%`
    },
  },
  grid: {
    left: 50,
    right: 20,
    top: 30,
    bottom: 30,
  },
  xAxis: {
    type: 'category',
    data: drawdownData.value.map((_, i) => i),
    axisLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11 },
    splitLine: { show: false },
  },
  yAxis: {
    type: 'value',
    axisLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11, formatter: '{value}%' },
    splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
  },
  series: [
    {
      type: 'line',
      data: drawdownData.value,
      smooth: true,
      symbol: 'none',
      lineStyle: { color: '#f6465d', width: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(246, 70, 93, 0.3)' },
            { offset: 1, color: 'rgba(246, 70, 93, 0.02)' },
          ],
        },
      },
    },
  ],
}))
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-height: 100px;
}
</style>
