<script setup>
defineProps({
  title: {
    type: String,
    default: '',
  },
  instanceName: {
    type: String,
    default: 'BankGuard-01',
  },
  username: {
    type: String,
    default: 'Petugas',
  },
})
</script>

<template>
  <header class="topbar">
    <div class="d-flex align-items-center gap-2">
      <h1 class="h4 mb-0 fw-bold">{{ title }}</h1>
      <span class="badge bg-white text-primary border shadow-sm px-2 py-1 small">{{ instanceName }}</span>
    </div>
    <div class="user-chip">
      <span class="avatar">{{ (username || 'P')[0].toUpperCase() }}</span>
      <span class="user-name">{{ username || 'Petugas' }}</span>
    </div>
  </header>
</template>
