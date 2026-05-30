<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  modelValue: { type: String, default: '' },
})

const emit = defineEmits(['update:modelValue'])

const inputVal = ref(props.modelValue)

watch(() => props.modelValue, (v) => { inputVal.value = v })
watch(inputVal, (v) => emit('update:modelValue', v))
</script>

<template>
  <div class="stock-input">
    <label class="label">Stock Code</label>
    <div class="input-row">
      <input
        v-model="inputVal"
        type="text"
        class="input"
        placeholder="e.g. 300418"
        maxlength="6"
        autocomplete="off"
      />
    </div>
  </div>
</template>

<style scoped>
.stock-input {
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

.input-row {
  position: relative;
}

.input {
  width: 100%;
  height: 44px;
  padding: 0 14px;
  background: var(--color-bg);
  border: 1.5px solid var(--color-border);
  border-radius: var(--radius-md);
  font-family: var(--font-mono);
  font-size: 16px;
  color: var(--color-text);
  letter-spacing: 0.04em;
  outline: none;
  transition: all var(--duration-fast) var(--ease-out);
}

.input::placeholder {
  color: var(--color-text-muted);
  font-family: var(--font-body);
  letter-spacing: 0;
}

.input:focus {
  border-color: var(--color-gold);
  box-shadow: 0 0 0 3px var(--color-gold-pale);
}
</style>
