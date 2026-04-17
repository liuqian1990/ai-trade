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
import { LineChart as LineChartSeries, BarChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
} from 'echarts/components'

use([CanvasRenderer, LineChartSeries, BarChart, GridComponent, TooltipComponent, LegendComponent])

const props = withDefaults(
  defineProps<{
    dif: number[]
    dea: number[]
    histogram: number[]
    height?: string
  }>(),
  {
    height: '250px',
  }
)

const chartOption = computed(() => ({
  backgroundColor: 'transparent',
  grid: {
    left: 50,
    right: 20,
    top: 30,
    bottom: 30,
  },
  tooltip: {
    trigger: 'axis',
    backgroundColor: '#1e2329',
    borderColor: '#2b3139',
    textStyle: { color: '#eaecef', fontSize: 12 },
  },
  legend: {
    data: ['DIF', 'DEA', 'MACD'],
    textStyle: { color: '#9aa4b2', fontSize: 11 },
    top: 4,
    right: 10,
  },
  xAxis: {
    type: 'category',
    data: props.dif.map((_, i) => i),
    show: false,
  },
  yAxis: {
    type: 'value',
    splitLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11 },
  },
  series: [
    {
      name: 'DIF',
      type: 'line',
      data: props.dif,
      smooth: true,
      showSymbol: false,
      lineStyle: { color: '#f0b90b', width: 2 },
      itemStyle: { color: '#f0b90b' },
    },
    {
      name: 'DEA',
      type: 'line',
      data: props.dea,
      smooth: true,
      showSymbol: false,
      lineStyle: { color: '#f6465d', width: 2 },
      itemStyle: { color: '#f6465d' },
    },
    {
      name: 'MACD',
      type: 'bar',
      data: props.histogram.map((v) => ({
        value: v,
        itemStyle: { color: v >= 0 ? '#02c076' : '#f6465d' },
      })),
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
