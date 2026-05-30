<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import StockInput from '../components/StockInput.vue'
import ModelSelector from '../components/ModelSelector.vue'
import ParamSlider from '../components/ParamSlider.vue'
import StatsCards from '../components/StatsCards.vue'
import PredictionChart from '../components/PredictionChart.vue'
import PredictionTable from '../components/PredictionTable.vue'

// Form state
const stockCode = ref('')
const stockName = ref('')
const selectedModel = ref('small')
const lookback = ref(200)
const predLen = ref(20)
const temperature = ref(1.0)
const topP = ref(0.9)
const sampleCount = ref(1)
const showAdvanced = ref(false)

// Prediction state
const loading = ref(false)
const prediction = ref([])
const stats = ref({})
const error = ref('')
const lastPrediction = ref(null)

const SESSION_KEY = 'kronos_session'

function saveSession() {
  localStorage.setItem(SESSION_KEY, JSON.stringify({
    stockCode: stockCode.value,
    stockName: stockName.value,
    selectedModel: selectedModel.value,
    lookback: lookback.value,
    predLen: predLen.value,
    temperature: temperature.value,
    topP: topP.value,
    sampleCount: sampleCount.value,
    prediction: prediction.value,
    stats: stats.value,
    lastPrediction: lastPrediction.value,
  }))
}

onMounted(() => {
  try {
    const saved = JSON.parse(localStorage.getItem(SESSION_KEY))
    if (saved) {
      stockCode.value = saved.stockCode || ''
      stockName.value = saved.stockName || ''
      selectedModel.value = saved.selectedModel || 'small'
      lookback.value = saved.lookback || 200
      predLen.value = saved.predLen || 20
      temperature.value = saved.temperature || 1.0
      topP.value = saved.topP || 0.9
      sampleCount.value = saved.sampleCount || 1
      prediction.value = saved.prediction || []
      stats.value = saved.stats || {}
      lastPrediction.value = saved.lastPrediction || null
    }
  } catch {}
})

// Persist form settings on change
watch([stockCode, selectedModel, lookback, predLen, temperature, topP, sampleCount], () => {
  if (prediction.value.length) saveSession()
})

async function runPrediction() {
  if (stockCode.value.length !== 6) return
  loading.value = true
  error.value = ''
  prediction.value = []
  stats.value = {}

  try {
    const res = await fetch('http://localhost:5000/api/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        stock_code: stockCode.value,
        model_size: selectedModel.value,
        lookback: lookback.value,
        pred_len: predLen.value,
        T: temperature.value,
        top_p: topP.value,
        sample_count: sampleCount.value,
      }),
    })

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}))
      throw new Error(errData.error || `Server error: ${res.status}`)
    }
    const data = await res.json()
    prediction.value = data.prediction
    stats.value = data.stats
    stockName.value = data.stock_name || stockCode.value
    lastPrediction.value = {
      id: Date.now(),
      stockCode: stockCode.value,
      stockName: stockName.value,
      model: selectedModel.value,
      date: new Date().toISOString(),
      prediction: data.prediction,
      stats: data.stats,
    }

    // Save to localStorage history
    const history = JSON.parse(localStorage.getItem('kronos_history') || '[]')
    history.unshift(lastPrediction.value)
    if (history.length > 50) history.length = 50
    localStorage.setItem('kronos_history', JSON.stringify(history))
    saveSession()
  } catch (e) {
    console.error('Prediction failed:', e)
    error.value = e.message || '无法连接后端 API，请先启动服务：python api_server.py'
  } finally {
    loading.value = false
  }
}

function exportCSV() {
  if (!prediction.value.length) return
  const header = 'Date,Open,High,Low,Close,Volume'
  const rows = prediction.value.map(d =>
    `${d.date},${d.open},${d.high},${d.low},${d.close},${d.volume}`
  )
  const csv = [header, ...rows].join('\n')
  const blob = new Blob([csv], { type: 'text/csv' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${stockCode.value}_prediction_${new Date().toISOString().split('T')[0]}.csv`
  a.click()
  URL.revokeObjectURL(url)
}

const canPredict = computed(() =>
  stockCode.value.length === 6 && !loading.value
)

</script>

<template>
  <div class="page">
    <div class="page-layout">
      <!-- Sidebar -->
      <aside class="sidebar">
        <div class="sidebar-inner">
          <div class="sidebar-section">
            <StockInput v-model="stockCode" />
          </div>

          <div class="sidebar-section">
            <ModelSelector v-model="selectedModel" />
          </div>

          <div class="sidebar-section">
            <ParamSlider label="Lookback" v-model="lookback" :min="60" :max="400" :step="20" />
          </div>

          <div class="sidebar-section">
            <ParamSlider label="Predict Days" v-model="predLen" :min="5" :max="60" :step="5" />
          </div>

          <button class="advanced-toggle" @click="showAdvanced = !showAdvanced">
            <span>Advanced Parameters</span>
            <span class="chevron" :class="{ open: showAdvanced }">▾</span>
          </button>

          <div v-if="showAdvanced" class="advanced-section">
            <div class="sidebar-section">
              <ParamSlider label="Temperature" v-model="temperature" :min="0.1" :max="2.0" :step="0.1" />
            </div>
            <div class="sidebar-section">
              <ParamSlider label="Top-P" v-model="topP" :min="0.1" :max="1.0" :step="0.05" />
            </div>
            <div class="sidebar-section">
              <ParamSlider label="Samples" v-model="sampleCount" :min="1" :max="5" :step="1" />
            </div>
          </div>

          <button
            class="predict-btn"
            :disabled="!canPredict"
            @click="runPrediction"
          >
            <template v-if="loading">
              <span class="spinner" />
              Predicting...
            </template>
            <template v-else>
              Start Prediction
            </template>
          </button>

          <p v-if="error" class="error">{{ error }}</p>
        </div>
      </aside>

      <!-- Main Content -->
      <section class="content">
        <!-- Empty state -->
        <div v-if="!prediction.length && !loading" class="empty-state">
          <div class="empty-icon">
            <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.2">
              <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
            </svg>
          </div>
          <h2 class="empty-title">Ready to Predict</h2>
          <p class="empty-desc">Enter a stock code and configure your parameters to generate market forecasts using the Kronos model.</p>
          <div class="empty-hints">
            <span @click="stockCode = '300418'">Try: 300418</span>
            <span @click="stockCode = '601857'">Try: 601857</span>
            <span @click="stockCode = '002050'">Try: 002050</span>
          </div>
        </div>

        <!-- Results -->
        <template v-if="prediction.length || loading">
          <StatsCards :stats="stats" :loading="loading" />

          <div class="card chart-card">
            <div class="card-header">
              <h3 class="card-title">Prediction Chart</h3>
              <button v-if="prediction.length" class="export-btn" @click="exportCSV">
                Export CSV
              </button>
            </div>
            <PredictionChart :prediction="prediction" />
          </div>

          <div class="card table-card">
            <div class="card-header">
              <h3 class="card-title">Prediction Data</h3>
            </div>
            <PredictionTable :prediction="prediction" :loading="loading" />
          </div>
        </template>
      </section>
    </div>
  </div>
</template>

<style scoped>
.page {
  min-height: calc(100vh - 64px);
}

.page-layout {
  max-width: 1400px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 40px;
  padding: 40px;
}

/* Sidebar */
.sidebar {
  position: sticky;
  top: 104px;
  align-self: start;
}

.sidebar-inner {
  display: flex;
  flex-direction: column;
  gap: 0;
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-xl);
  padding: 28px 24px;
  box-shadow: var(--shadow-sm);
}

.sidebar-section {
  margin-bottom: 20px;
}

.advanced-toggle {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 0;
  background: none;
  border: none;
  border-top: 1px solid var(--color-border-light);
  font-size: 12px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
  cursor: pointer;
  transition: color var(--duration-fast);
  font-family: inherit;
}

.advanced-toggle:hover {
  color: var(--color-text-secondary);
}

.chevron {
  font-size: 14px;
  transition: transform var(--duration-normal) var(--ease-out);
}
.chevron.open {
  transform: rotate(180deg);
}

.advanced-section {
  padding-top: 8px;
}

.predict-btn {
  width: 100%;
  height: 48px;
  margin-top: 8px;
  background: var(--color-gold);
  border: none;
  border-radius: var(--radius-md);
  font-family: inherit;
  font-size: 15px;
  font-weight: 550;
  color: #FFFFFF;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: all var(--duration-normal) var(--ease-out);
  box-shadow: 0 2px 8px rgba(196, 162, 101, 0.3);
}

.predict-btn:hover:not(:disabled) {
  background: var(--color-gold-dark);
  box-shadow: 0 4px 16px rgba(196, 162, 101, 0.4);
  transform: translateY(-1px);
}

.predict-btn:active:not(:disabled) {
  transform: translateY(0);
}

.predict-btn:disabled {
  background: var(--color-border);
  color: var(--color-text-muted);
  cursor: not-allowed;
  box-shadow: none;
}

.spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.3);
  border-top-color: #FFFFFF;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.error {
  margin-top: 12px;
  font-size: 12px;
  color: var(--color-danger);
  text-align: center;
}

/* Content */
.content {
  display: flex;
  flex-direction: column;
  gap: 24px;
  min-width: 0;
}

/* Empty State */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 40px;
  text-align: center;
}

.empty-icon {
  color: var(--color-gold);
  opacity: 0.6;
  margin-bottom: 20px;
}

.empty-title {
  font-family: var(--font-display);
  font-size: 32px;
  font-weight: 500;
  color: var(--color-text);
  margin-bottom: 8px;
}

.empty-desc {
  font-size: 15px;
  color: var(--color-text-secondary);
  max-width: 400px;
  line-height: 1.7;
  margin-bottom: 24px;
}

.empty-hints {
  display: flex;
  gap: 10px;
}

.empty-hints span {
  padding: 6px 16px;
  background: var(--color-bg-warm);
  border: 1px solid var(--color-border-light);
  border-radius: 20px;
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}

.empty-hints span:hover {
  border-color: var(--color-gold);
  color: var(--color-gold-dark);
}

/* Cards */
.card {
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-xl);
  padding: 28px;
  box-shadow: var(--shadow-sm);
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.card-title {
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 500;
  color: var(--color-text);
}

.export-btn {
  padding: 7px 16px;
  background: var(--color-bg-warm);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  font-family: inherit;
  font-size: 12px;
  color: var(--color-text-secondary);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
}

.export-btn:hover {
  border-color: var(--color-gold);
  color: var(--color-gold-dark);
}

@media (max-width: 1100px) {
  .page-layout {
    grid-template-columns: 1fr;
    gap: 24px;
    padding: 24px;
  }
  .sidebar {
    position: static;
  }
}
</style>
