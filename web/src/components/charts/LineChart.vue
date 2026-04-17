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
  LegendComponent,
} from 'echarts/components'

use([CanvasRenderer, LineChartSeries, GridComponent, TooltipComponent, LegendComponent])

const props = withDefaults(
  defineProps<{
    data: number[]
    name?: string
    color?: string
    height?: string
  }>(),
  {
    name: 'Value',
    color: '#02c076',
    height: '300px',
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
    splitLine: { lineStyle: { color: '#2b3139' } },
    axisLabel: { color: '#9aa4b2', fontSize: 11 },
  },
  series: [
    {
      name: props.name,
      type: 'line',
      data: props.data,
      smooth: true,
      showSymbol: false,
      lineStyle: { color: props.color, width: 2 },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: props.color + '30' },
            { offset: 1, color: props.color + '05' },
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
