<script setup>
defineProps({
  stats: { type: Object, default: () => ({}) },
  loading: { type: Boolean, default: false },
})

const cards = [
  { key: 'pred_high', label: 'Predicted High', format: 'price' },
  { key: 'pred_low', label: 'Predicted Low', format: 'price' },
  { key: 'pred_avg_close', label: 'Average Close', format: 'price' },
  { key: 'change_pct', label: 'Expected Change', format: 'pct' },
]
</script>

<template>
  <div class="stats-row">
    <div
      v-for="card in cards"
      :key="card.key"
      class="stat-card"
    >
      <div v-if="loading" class="skeleton-line skeleton-label" />
      <p v-else class="stat-label">{{ card.label }}</p>

      <div v-if="loading" class="skeleton-line skeleton-value" />
      <p v-else class="stat-value" :class="{ positive: stats.change_pct > 0, negative: stats.change_pct < 0 }">
        <template v-if="card.format === 'price'">¥{{ stats[card.key]?.toFixed(2) }}</template>
        <template v-else>{{ stats[card.key] > 0 ? '+' : '' }}{{ stats[card.key]?.toFixed(2) }}%</template>
      </p>
    </div>
  </div>
</template>

<style scoped>
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.stat-card {
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-lg);
  padding: 20px 24px;
  transition: all var(--duration-normal) var(--ease-out);
}

.stat-card:hover {
  border-color: var(--color-border);
  box-shadow: var(--shadow-md);
}

.stat-label {
  font-size: 12px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  margin-bottom: 4px;
}

.stat-value {
  font-family: var(--font-display);
  font-size: 28px;
  font-weight: 500;
  color: var(--color-text);
  line-height: 1.2;
}

.stat-value.positive { color: var(--color-success); }
.stat-value.negative { color: var(--color-danger); }

.skeleton-label { height: 12px; width: 60%; margin-bottom: 8px; }
.skeleton-value { height: 28px; width: 80%; }
.skeleton-line {
  background: linear-gradient(90deg, var(--color-border-light) 25%, var(--color-bg-warm) 50%, var(--color-border-light) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
</style>
