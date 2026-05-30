<script setup>
import { ref, onMounted, computed } from 'vue'

const history = ref([])
const selectedEntry = ref(null)
const selectedPrediction = ref([])
const selectedStats = ref({})

onMounted(() => {
  const raw = localStorage.getItem('kronos_history')
  if (raw) {
    try {
      history.value = JSON.parse(raw)
    } catch { history.value = [] }
  }
})

function viewDetails(entry) {
  selectedEntry.value = entry
  selectedPrediction.value = entry.prediction || []
  selectedStats.value = entry.stats || {}
}

function deleteEntry(id) {
  history.value = history.value.filter(e => e.id !== id)
  localStorage.setItem('kronos_history', JSON.stringify(history.value))
  if (selectedEntry.value?.id === id) {
    selectedEntry.value = null
    selectedPrediction.value = []
    selectedStats.value = {}
  }
}

function clearAll() {
  if (!confirm('Clear all prediction history?')) return
  history.value = []
  localStorage.removeItem('kronos_history')
  selectedEntry.value = null
  selectedPrediction.value = []
  selectedStats.value = {}
}

function formatDate(iso) {
  return new Date(iso).toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit',
  })
}
</script>

<template>
  <div class="page">
    <div class="page-inner">
      <div class="page-header">
        <h1 class="page-title">Prediction History</h1>
        <button v-if="history.length" class="clear-btn" @click="clearAll">
          Clear All
        </button>
      </div>

      <div v-if="!history.length" class="empty">
        <div class="empty-icon">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2">
            <circle cx="12" cy="12" r="10" />
            <path d="M12 6v6l4 2" />
          </svg>
        </div>
        <p class="empty-title">No History Yet</p>
        <p class="empty-desc">Your prediction results will appear here after you run predictions.</p>
      </div>

      <div v-else class="layout">
        <div class="list-panel">
          <div
            v-for="entry in history"
            :key="entry.id"
            class="history-item"
            :class="{ selected: selectedEntry?.id === entry.id }"
            @click="viewDetails(entry)"
          >
            <div class="item-top">
              <span class="item-code">{{ entry.stockCode }}</span>
              <span class="item-name">{{ entry.stockName }}</span>
              <span class="item-model">{{ entry.model }}</span>
            </div>
            <div class="item-bottom">
              <span class="item-date">{{ formatDate(entry.date) }}</span>
              <button
                class="item-delete"
                @click.stop="deleteEntry(entry.id)"
                title="Delete"
              >
                ×
              </button>
            </div>
          </div>
        </div>

        <div class="detail-panel">
          <template v-if="selectedEntry">
            <div class="detail-header">
              <h2>{{ selectedEntry.stockCode }} <span class="detail-name">{{ selectedEntry.stockName }}</span></h2>
              <span class="detail-meta">{{ selectedEntry.model }} · {{ formatDate(selectedEntry.date) }}</span>
            </div>

            <div class="detail-stats">
              <div class="mini-stat">
                <span class="mini-label">Predicted High</span>
                <span class="mini-value">¥{{ selectedStats.pred_high?.toFixed(2) }}</span>
              </div>
              <div class="mini-stat">
                <span class="mini-label">Predicted Low</span>
                <span class="mini-value">¥{{ selectedStats.pred_low?.toFixed(2) }}</span>
              </div>
              <div class="mini-stat">
                <span class="mini-label">Avg Close</span>
                <span class="mini-value">¥{{ selectedStats.pred_avg_close?.toFixed(2) }}</span>
              </div>
              <div class="mini-stat">
                <span class="mini-label">Change</span>
                <span
                  class="mini-value"
                  :class="{ positive: selectedStats.change_pct > 0, negative: selectedStats.change_pct < 0 }"
                >
                  {{ selectedStats.change_pct > 0 ? '+' : '' }}{{ selectedStats.change_pct?.toFixed(2) }}%
                </span>
              </div>
            </div>

            <div class="detail-table-wrap">
              <table class="detail-table">
                <thead>
                  <tr>
                    <th>Date</th>
                    <th>Open</th>
                    <th>High</th>
                    <th>Low</th>
                    <th>Close</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="row in selectedPrediction" :key="row.date">
                    <td class="d-date">{{ row.date }}</td>
                    <td class="d-num">¥{{ row.open?.toFixed(2) }}</td>
                    <td class="d-num">¥{{ row.high?.toFixed(2) }}</td>
                    <td class="d-num">¥{{ row.low?.toFixed(2) }}</td>
                    <td class="d-num d-close">¥{{ row.close?.toFixed(2) }}</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </template>
          <div v-else class="no-selection">
            <p>Select a prediction from the list to view details.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.page {
  min-height: calc(100vh - 64px);
}

.page-inner {
  max-width: 1400px;
  margin: 0 auto;
  padding: 40px;
}

.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
}

.page-title {
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 500;
  color: var(--color-text);
}

.clear-btn {
  padding: 8px 20px;
  background: none;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: 13px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}

.clear-btn:hover {
  border-color: var(--color-danger);
  color: var(--color-danger);
}

/* Empty */
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
  text-align: center;
}

.empty-icon { color: var(--color-text-muted); margin-bottom: 16px; }
.empty-title {
  font-family: var(--font-display);
  font-size: 24px;
  color: var(--color-text);
  margin-bottom: 8px;
}
.empty-desc { font-size: 14px; color: var(--color-text-secondary); }

/* Layout */
.layout {
  display: grid;
  grid-template-columns: 340px 1fr;
  gap: 32px;
}

/* List */
.list-panel {
  display: flex;
  flex-direction: column;
  gap: 8px;
  max-height: calc(100vh - 200px);
  overflow-y: auto;
}

.history-item {
  padding: 16px 20px;
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}

.history-item:hover {
  border-color: var(--color-gold-light);
  box-shadow: var(--shadow-sm);
}

.history-item.selected {
  border-color: var(--color-gold);
  background: var(--color-gold-pale);
}

.item-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 6px;
}

.item-code {
  font-family: var(--font-mono);
  font-size: 14px;
  font-weight: 600;
  color: var(--color-text);
}

.item-name {
  font-size: 13px;
  color: var(--color-text-secondary);
}

.item-model {
  margin-left: auto;
  font-size: 10px;
  padding: 2px 8px;
  background: var(--color-bg-warm);
  border-radius: 10px;
  color: var(--color-text-muted);
}

.item-bottom {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.item-date {
  font-size: 11px;
  color: var(--color-text-muted);
}

.item-delete {
  background: none;
  border: none;
  font-size: 18px;
  color: var(--color-text-muted);
  cursor: pointer;
  padding: 0 4px;
  line-height: 1;
  transition: color var(--duration-fast);
}

.item-delete:hover { color: var(--color-danger); }

/* Detail */
.detail-panel {
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-xl);
  padding: 28px;
  box-shadow: var(--shadow-sm);
}

.detail-header {
  margin-bottom: 20px;
}

.detail-header h2 {
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 500;
  color: var(--color-text);
  margin-bottom: 4px;
}

.detail-name { color: var(--color-text-secondary); }
.detail-meta { font-size: 12px; color: var(--color-text-muted); }

.detail-stats {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
  margin-bottom: 24px;
}

.mini-stat {
  padding: 14px;
  background: var(--color-bg);
  border-radius: var(--radius-md);
  text-align: center;
}

.mini-label {
  display: block;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  margin-bottom: 4px;
}

.mini-value {
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 500;
  color: var(--color-text);
}

.mini-value.positive { color: var(--color-success); }
.mini-value.negative { color: var(--color-danger); }

.detail-table-wrap { overflow-x: auto; }

.detail-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.detail-table th {
  text-align: left;
  padding: 10px 14px;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  border-bottom: 1.5px solid var(--color-border-light);
}

.detail-table td {
  padding: 10px 14px;
  border-bottom: 1px solid var(--color-border-light);
}

.d-date { font-family: var(--font-mono); font-size: 12px; color: var(--color-text-secondary); }
.d-num { font-family: var(--font-mono); font-size: 13px; }
.d-close { font-weight: 500; }

.no-selection {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 200px;
  color: var(--color-text-muted);
  font-size: 14px;
}

@media (max-width: 900px) {
  .layout {
    grid-template-columns: 1fr;
  }
  .detail-stats {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
