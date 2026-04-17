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
import { GridComponent, TooltipComponent, LegendComponent } from 'echarts/components'

use([CanvasRenderer, LineChart, GridComponent, TooltipComponent, LegendComponent])

const props = withDefaults(
  defineProps<{
    prices: number[]
    emaData: number[] | null
    height?: string
  }>(),
  {
    height: '350px',
  }
)

const chartOption = computed(() => {
  const indices = props.prices.map((_, i) => i)

  const series: any[] = [
    {
      name: 'Price',
      type: 'line',
      data: props.prices,
      smooth: true,
      symbol: 'none',
      lineStyle: { color: '#02c076', width: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0, y: 0, x2: 0, y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(2, 192, 118, 0.3)' },
            { offset: 1, color: 'rgba(2, 192, 118, 0.02)' },
          ],
        },
      },
    },
  ]

  if (props.emaData && props.emaData.length) {
    series.push({
      name: 'EMA',
      type: 'line',
      data: props.emaData,
      smooth: true,
      symbol: 'none',
      lineStyle: { color: '#f0b90b', width: 1.5, type: 'dashed' },
    })
  }

  return {
    backgroundColor: 'transparent',
    tooltip: {
      trigger: 'axis',
      backgroundColor: '#1e2329',
      borderColor: '#2b3139',
      textStyle: { color: '#eaecef', fontSize: 12 },
    },
    legend: {
      data: props.emaData ? ['Price', 'EMA'] : ['Price'],
      textStyle: { color: '#9aa4b2', fontSize: 11 },
      top: 4,
      right: 10,
    },
    grid: {
      left: 50,
      right: 20,
      top: 30,
      bottom: 30,
    },
    xAxis: {
      type: 'category',
      data: indices,
      axisLine: { lineStyle: { color: '#2b3139' } },
      axisLabel: { color: '#9aa4b2', fontSize: 11 },
      splitLine: { show: false },
    },
    yAxis: {
      type: 'value',
      scale: true,
      axisLine: { lineStyle: { color: '#2b3139' } },
      axisLabel: { color: '#9aa4b2', fontSize: 11 },
      splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
    },
    series,
  }
})
</script>

<style scoped>
.chart-wrapper {
  width: 100%;
  min-height: 100px;
}
</style>
