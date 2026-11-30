<script setup>
defineEmits(['logout'])
</script>

<template>
  <aside class="sidebar">
    <div class="brand">
      <div class="logo">B</div>
      <span class="brand-name">BankGuard</span>
    </div>

    <router-link to="/dashboard" class="nav-item">
      <span class="nav-ico">▦</span><span class="nav-text">Dashboard</span>
    </router-link>
    <router-link to="/simulator" class="nav-item">
      <span class="nav-ico">⇄</span><span class="nav-text">Simulator</span>
    </router-link>

    <div class="spacer"></div>

    <button type="button" class="nav-item nav-btn" @click="$emit('logout')">
      <span class="nav-ico">⎋</span><span class="nav-text">Logout</span>
    </button>
  </aside>
</template>
