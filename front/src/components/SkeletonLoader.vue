<script setup>
</script>

<template>
  <div class="skeleton-card">
    <div class="shimmer header-line" />
    <div class="shimmer body-line" v-for="i in 4" :key="i" :style="{ width: (90 - i * 10) + '%' }" />
  </div>
</template>

<style scoped>
.skeleton-card {
  padding: 24px;
  background: var(--color-surface);
  border: 1px solid var(--color-border-light);
  border-radius: var(--radius-lg);
}

.shimmer {
  height: 14px;
  background: linear-gradient(90deg, var(--color-border-light) 25%, var(--color-bg-warm) 50%, var(--color-border-light) 75%);
  background-size: 200% 100%;
  animation: shimmer 1.5s infinite;
  border-radius: 4px;
  margin-bottom: 12px;
}

.header-line {
  height: 20px;
  width: 40%;
  margin-bottom: 20px;
}

@keyframes shimmer {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
</style>
