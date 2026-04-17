<template>
  <div class="metric-card" :class="accent">
    <div class="label">{{ label }}</div>
    <div class="value">{{ value }}</div>
    <div
      v-if="change !== undefined && change !== null"
      class="change"
      :class="changeClass"
    >
      {{ change }}
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = withDefaults(
  defineProps<{
    label: string
    value: string | number
    change?: string | null
    accent?: 'gold' | 'green' | 'red' | 'blue'
  }>(),
  {
    change: null,
    accent: 'gold',
  }
)

const changeClass = computed(() => {
  if (!props.change) return ''
  return props.change.startsWith('-') || props.change.startsWith('\u2212')
    ? 'negative'
    : 'positive'
})
</script>

<style scoped>
.metric-card {
  background: linear-gradient(155deg, #1e2329 0%, #1a1d24 100%);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-lg);
  padding: 20px;
  transition: all var(--transition-normal);
}
.metric-card:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.4);
}

.metric-card .label {
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-tertiary);
  margin-bottom: 6px;
}
.metric-card .value {
  font-size: 28px;
  font-weight: 800;
  color: var(--color-text-primary);
  font-variant-numeric: tabular-nums;
  line-height: 1.2;
}
.metric-card .change {
  font-size: 13px;
  font-weight: 600;
  margin-top: 4px;
}
.metric-card .change.positive {
  color: var(--color-success);
}
.metric-card .change.negative {
  color: var(--color-error);
}

/* Accent borders */
.metric-card.gold {
  border-left: 3px solid var(--color-primary);
}
.metric-card.green {
  border-left: 3px solid var(--color-success);
}
.metric-card.red {
  border-left: 3px solid var(--color-error);
}
.metric-card.blue {
  border-left: 3px solid var(--color-info);
}
</style>
