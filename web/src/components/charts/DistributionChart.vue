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
import { BarChart } from 'echarts/charts'
import { GridComponent, TooltipComponent } from 'echarts/components'

use([CanvasRenderer, BarChart, GridComponent, TooltipComponent])

const props = withDefaults(
  defineProps<{
    returns: number[]
    height?: string
  }>(),
  {
    height: '300px',
  }
)

const buckets = computed(() => {
  if (!props.returns.length) return { labels: [] as string[], data: [] as number[], colors: [] as string[] }
  const min = Math.min(...props.returns)
  const max = Math.max(...props.returns)
  const bucketCount = 30
  const range = max - min || 1
  const step = range / bucketCount
  const counts = new Array(bucketCount).fill(0)
  const labels: string[] = []
  const colors: string[] = []

  for (const r of props.returns) {
    const idx = Math.min(Math.floor((r - min) / step), bucketCount - 1)
    counts[idx]++
  }

  for (let i = 0; i < bucketCount; i++) {
    const mid = min + step * (i + 0.5)
    labels.push(mid.toFixed(2) + '%')
    colors.push(mid >= 0 ? '#02c076' : '#f6465d')
  }

  return { labels, data: counts, colors }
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
      return `${p.name}<br/>Count: ${p.value}`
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
    data: buckets.value.labels,
    axisLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: {
      color: '#9aa4b2',
      rotate: 45,
      fontSize: 10,
      interval: 4,
    },
    splitLine: { show: false },
  },
  yAxis: {
    type: 'value',
    axisLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11 },
    splitLine: { lineStyle: { color: '#2b3139', type: 'dashed' } },
  },
  series: [
    {
      type: 'bar',
      data: buckets.value.data.map((val, i) => ({
        value: val,
        itemStyle: { color: buckets.value.colors[i] },
      })),
      barMaxWidth: 12,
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
