<script setup>
defineProps({
  prediction: { type: Array, default: () => [] },
  loading: { type: Boolean, default: false },
})
</script>

<template>
  <div class="table-wrap">
    <table class="table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Open</th>
          <th>High</th>
          <th>Low</th>
          <th>Close</th>
          <th>Volume</th>
        </tr>
      </thead>
      <tbody>
        <template v-if="loading">
          <tr v-for="i in 5" :key="i">
            <td v-for="j in 6" :key="j">
              <span class="skeleton-cell" />
            </td>
          </tr>
        </template>
        <tr v-for="row in prediction" :key="row.date" v-else>
          <td class="date-cell">{{ row.date }}</td>
          <td class="num-cell">¥{{ row.open?.toFixed(2) }}</td>
          <td class="num-cell">¥{{ row.high?.toFixed(2) }}</td>
          <td class="num-cell">¥{{ row.low?.toFixed(2) }}</td>
          <td class="num-cell close-cell">¥{{ row.close?.toFixed(2) }}</td>
          <td class="num-cell vol-cell">{{ (row.volume / 10000).toFixed(0) }}万</td>
        </tr>
      </tbody>
    </table>
    <div v-if="!loading && prediction.length === 0" class="empty-table">
      No prediction data yet. Configure parameters and run prediction.
    </div>
  </div>
</template>

<style scoped>
.table-wrap {
  overflow-x: auto;
}

.table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

th {
  text-align: left;
  padding: 12px 16px;
  font-size: 11px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  border-bottom: 1.5px solid var(--color-border-light);
}

td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--color-border-light);
  color: var(--color-text);
  white-space: nowrap;
}

.date-cell {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-secondary);
}

.num-cell {
  font-family: var(--font-mono);
  font-size: 13px;
}

.close-cell {
  font-weight: 500;
}

.vol-cell {
  color: var(--color-text-secondary);
}

tbody tr {
  transition: background var(--duration-fast) var(--ease-out);
}

tbody tr:hover {
  background: var(--color-bg-warm);
}

.skeleton-cell {
  display: block;
  height: 14px;
  background: linear-gradient(90deg, var(--color-border-light) 25%, var(--color-bg-warm) 50%, var(--color-border-light) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}

.empty-table {
  padding: 40px 0;
  text-align: center;
  color: var(--color-text-muted);
  font-size: 14px;
}
</style>
