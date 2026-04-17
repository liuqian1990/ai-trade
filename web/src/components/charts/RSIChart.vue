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
  MarkLineComponent,
} from 'echarts/components'

use([CanvasRenderer, LineChartSeries, GridComponent, TooltipComponent, MarkLineComponent])

const props = withDefaults(
  defineProps<{
    data: number[]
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
  xAxis: {
    type: 'category',
    data: props.data.map((_, i) => i),
    show: false,
  },
  yAxis: {
    type: 'value',
    min: 0,
    max: 100,
    splitLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11 },
  },
  series: [
    {
      name: 'RSI',
      type: 'line',
      data: props.data,
      smooth: true,
      showSymbol: false,
      lineStyle: { color: '#f0b90b', width: 2 },
      markLine: {
        silent: true,
        symbol: 'none',
        lineStyle: { type: 'dashed' },
        data: [
          {
            yAxis: 70,
            lineStyle: { color: '#f6465d', type: 'dashed' },
            label: {
              formatter: 'Overbought',
              color: '#f6465d',
              fontSize: 11,
            },
          },
          {
            yAxis: 30,
            lineStyle: { color: '#02c076', type: 'dashed' },
            label: {
              formatter: 'Oversold',
              color: '#02c076',
              fontSize: 11,
            },
          },
        ],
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
