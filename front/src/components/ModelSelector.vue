<script setup>
defineProps({
  modelValue: { type: String, default: 'small' },
})

defineEmits(['update:modelValue'])
</script>

<template>
  <div class="model-selector">
    <label class="label">Model</label>
    <div class="options">
      <button
        v-for="opt in [
          { value: 'small', label: 'Kronos-small', desc: 'Fast' },
          { value: 'base', label: 'Kronos-base', desc: 'Accurate' },
        ]"
        :key="opt.value"
        class="option"
        :class="{ selected: modelValue === opt.value }"
        @click="$emit('update:modelValue', opt.value)"
      >
        <span class="option-label">{{ opt.label }}</span>
        <span class="option-desc">{{ opt.desc }}</span>
      </button>
    </div>
  </div>
</template>

<style scoped>
.model-selector {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.label {
  font-size: 12px;
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.options {
  display: flex;
  gap: 8px;
}

.option {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 2px;
  padding: 10px 14px;
  background: var(--color-bg);
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--duration-fast) var(--ease-out);
  font-family: inherit;
}

.option:hover {
  border-color: var(--color-gold-light);
  background: var(--color-surface);
}

.option.selected {
  border-color: var(--color-gold);
  background: var(--color-gold-pale);
}

.option-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--color-text);
}

.option-desc {
  font-size: 11px;
  color: var(--color-text-muted);
}
</style>
