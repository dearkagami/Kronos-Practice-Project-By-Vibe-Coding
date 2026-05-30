<script setup>
import { ref, watch, onMounted, onUnmounted, nextTick } from 'vue'

const props = defineProps({
  prediction: { type: Array, default: () => [] },
})

const canvas = ref(null)
const chartWrap = ref(null)
const zoom = ref(0)
let resizeObserver = null

function draw() {
  const c = canvas.value
  const container = chartWrap.value
  if (!c || !container || !props.prediction.length) return

  const ctx = c.getContext('2d')
  const dpr = window.devicePixelRatio || 1

  const containerWidth = container.clientWidth
  const containerHeight = container.clientHeight
  const dataLen = props.prediction.length

  const basePxPerPoint = containerWidth / dataLen
  const pxPerPoint = basePxPerPoint + zoom.value
  const canvasWidth = Math.max(containerWidth, pxPerPoint * dataLen)

  // 动态设置 canvas 物理像素和 CSS 尺寸
  c.width = canvasWidth * dpr
  c.height = containerHeight * dpr
  c.style.width = canvasWidth + 'px'
  c.style.height = containerHeight + 'px'

  ctx.scale(dpr, dpr)

  const pad = { top: 20, right: 24, bottom: 36, left: 56 }
  const ph = containerHeight - pad.top - pad.bottom

  const data = props.prediction.map(d => d.close)
  const max = Math.max(...data) * 1.02
  const min = Math.min(...data) * 0.98
  const range = max - min || 1

  function x(i) { return pad.left + i * pxPerPoint }
  function y(v) { return pad.top + (1 - (v - min) / range) * ph }

  // 标签密度
  function labelStep() {
    if (pxPerPoint >= 60) return 1
    if (pxPerPoint >= 30) return 2
    if (pxPerPoint >= 15) return 4
    return Math.max(1, Math.floor(dataLen / 6))
  }

  // Clear
  ctx.clearRect(0, 0, canvasWidth, containerHeight)

  // Grid
  ctx.strokeStyle = '#F0EBE4'
  ctx.lineWidth = 1
  const gridLines = 5
  for (let i = 0; i <= gridLines; i++) {
    const gy = pad.top + (i / gridLines) * ph
    ctx.beginPath()
    ctx.moveTo(pad.left, gy)
    ctx.lineTo(canvasWidth - pad.right, gy)
    ctx.stroke()
  }

  // Y-axis labels
  ctx.fillStyle = '#B8A898'
  ctx.font = '11px -apple-system, BlinkMacSystemFont, sans-serif'
  ctx.textAlign = 'right'
  for (let i = 0; i <= gridLines; i++) {
    const val = max - (i / gridLines) * range
    const gy = pad.top + (i / gridLines) * ph
    ctx.fillText('¥' + val.toFixed(1), pad.left - 8, gy + 4)
  }

  // X-axis labels
  ctx.textAlign = 'center'
  const step = labelStep()
  for (let i = 0; i < dataLen; i += step) {
    const date = props.prediction[i]?.date || ''
    const display = date.slice(5)
    ctx.fillText(display, x(i), containerHeight - 8)
  }

  // Gradient fill
  const grad = ctx.createLinearGradient(0, pad.top, 0, pad.top + ph)
  grad.addColorStop(0, 'rgba(196, 162, 101, 0.25)')
  grad.addColorStop(1, 'rgba(196, 162, 101, 0.02)')

  // Area
  ctx.beginPath()
  ctx.moveTo(x(0), pad.top + ph)
  for (let i = 0; i < dataLen; i++) {
    ctx.lineTo(x(i), y(data[i]))
  }
  ctx.lineTo(x(dataLen - 1), pad.top + ph)
  ctx.closePath()
  ctx.fillStyle = grad
  ctx.fill()

  // Line
  ctx.beginPath()
  ctx.strokeStyle = '#C4A265'
  ctx.lineWidth = 2
  ctx.lineJoin = 'round'
  for (let i = 0; i < dataLen; i++) {
    const px = x(i)
    const py = y(data[i])
    if (i === 0) ctx.moveTo(px, py)
    else ctx.lineTo(px, py)
  }
  ctx.stroke()

  // Dots
  for (let i = 0; i < dataLen; i++) {
    const px = x(i)
    const py = y(data[i])
    ctx.beginPath()
    ctx.arc(px, py, 3, 0, Math.PI * 2)
    ctx.fillStyle = '#C4A265'
    ctx.fill()
    ctx.beginPath()
    ctx.arc(px, py, 3, 0, Math.PI * 2)
    ctx.strokeStyle = '#FFFFFF'
    ctx.lineWidth = 1.5
    ctx.stroke()
  }
}

function onWheel(e) {
  if (!e.ctrlKey) return
  e.preventDefault()
  const container = chartWrap.value
  if (!container || !props.prediction.length) return
  const containerWidth = container.clientWidth
  const dataLen = props.prediction.length
  const basePxPerPoint = containerWidth / dataLen
  const maxZoom = Math.max(0, 80 - basePxPerPoint)
  const delta = -e.deltaY * 0.5
  zoom.value = Math.max(0, Math.min(maxZoom, zoom.value + delta))
}

watch(zoom, () => nextTick(draw))

watch(() => props.prediction, () => {
  zoom.value = 0
  nextTick(() => {
    if (chartWrap.value) chartWrap.value.scrollLeft = 0
    draw()
  })
}, { deep: true })
onMounted(() => {
  nextTick(draw)
  resizeObserver = new ResizeObserver(() => draw())
  if (chartWrap.value) resizeObserver.observe(chartWrap.value)
  window.addEventListener('resize', draw)
  chartWrap.value?.addEventListener('wheel', onWheel, { passive: false })
})
onUnmounted(() => {
  if (resizeObserver) resizeObserver.disconnect()
  window.removeEventListener('resize', draw)
  chartWrap.value?.removeEventListener('wheel', onWheel)
})
</script>

<template>
  <div ref="chartWrap" class="chart-wrap">
    <canvas ref="canvas" class="chart-canvas" />
  </div>
</template>

<style scoped>
.chart-wrap {
  width: 100%;
  height: 360px;
  position: relative;
  overflow-x: auto;
  overflow-y: hidden;
}
.chart-canvas {
  height: 100%;
  display: block;
}
</style>
