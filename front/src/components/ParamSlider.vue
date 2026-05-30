<script setup>
defineProps({
  label: { type: String, required: true },
  modelValue: { type: Number, required: true },
  min: { type: Number, default: 0 },
  max: { type: Number, default: 100 },
  step: { type: Number, default: 1 },
  unit: { type: String, default: '' },
})

defineEmits(['update:modelValue'])

function pct(val, min, max) {
  return ((val - min) / (max - min)) * 100
}
</script>

<template>
  <div class="param-slider">
    <div class="slider-header">
      <label class="label">{{ label }}</label>
      <span class="value">{{ modelValue }}{{ unit }}</span>
    </div>
    <div class="slider-track">
      <div
        class="slider-fill"
        :style="{ width: pct(modelValue, min, max) + '%' }"
      />
      <input
        type="range"
        :min="min"
        :max="max"
        :step="step"
        :value="modelValue"
        class="slider-input"
        @input="$emit('update:modelValue', Number($event.target.value))"
      />
    </div>
    <div class="slider-range">
      <span>{{ min }}{{ unit }}</span>
      <span>{{ max }}{{ unit }}</span>
    </div>
  </div>
</template>

<style scoped>
.param-slider {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.slider-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.label {
  font-size: 12px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.value {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--color-text);
  font-weight: 500;
}

.slider-track {
  position: relative;
  height: 6px;
}

.slider-fill {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  background: var(--color-gold);
  border-radius: 3px;
  pointer-events: none;
  transition: width 0.1s ease;
}

.slider-input {
  position: absolute;
  top: 50%;
  left: 0;
  width: 100%;
  height: 24px;
  transform: translateY(-50%);
  -webkit-appearance: none;
  appearance: none;
  background: transparent;
  outline: none;
  cursor: pointer;
  margin: 0;
}

.slider-input::-webkit-slider-thumb {
  -webkit-appearance: none;
  appearance: none;
  width: 16px;
  height: 16px;
  background: var(--color-surface);
  border: 2px solid var(--color-gold);
  border-radius: 50%;
  box-shadow: var(--shadow-sm);
  cursor: pointer;
  transition: box-shadow var(--duration-fast) var(--ease-out);
}

.slider-input::-webkit-slider-thumb:hover {
  box-shadow: 0 0 0 6px var(--color-gold-pale);
}

.slider-input::-webkit-slider-runnable-track {
  height: 6px;
  border-radius: 3px;
  background: var(--color-border-light);
}

.slider-range {
  display: flex;
  justify-content: space-between;
  font-size: 10px;
  color: var(--color-text-muted);
}
</style>
