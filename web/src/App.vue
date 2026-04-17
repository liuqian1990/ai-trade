<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { DataLine, TrendCharts, Warning, Monitor, Expand, Fold } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const { locale, t } = useI18n()

const isCollapsed = ref(false)
const isMobile = ref(false)
const isTablet = ref(false)

const currentLocale = computed({
  get: () => locale.value,
  set: (val: string) => {
    locale.value = val
    localStorage.setItem('locale', val)
  },
})

const activeMenu = computed(() => route.path)

const menuItems = computed(() => [
  { index: '/', label: t('nav.overview'), icon: DataLine },
  { index: '/trade', label: t('nav.trade'), icon: TrendCharts },
  { index: '/risk', label: t('nav.risk'), icon: Warning },
  { index: '/live', label: t('nav.live'), icon: Monitor },
])

function handleMenuSelect(index: string) {
  router.push(index)
}

function toggleCollapse() {
  isCollapsed.value = !isCollapsed.value
}

function updateLayout() {
  const w = window.innerWidth
  isMobile.value = w <= 768
  isTablet.value = w <= 1200
  if (isMobile.value) {
    isCollapsed.value = false
  }
}

onMounted(() => {
  updateLayout()
  window.addEventListener('resize', updateLayout)
})

onUnmounted(() => {
  window.removeEventListener('resize', updateLayout)
})
</script>

<template>
  <div class="app-shell" :class="{ 'is-mobile': isMobile, 'is-tablet': isTablet && !isMobile }">
    <!-- Sidebar -->
    <aside class="sidebar" :class="{ collapsed: isCollapsed || isTablet, 'is-mobile': isMobile }">
      <div class="sidebar-logo">
        <span class="logo-text">CHAN</span>
      </div>

      <el-menu
        :default-active="activeMenu"
        :collapse="!isMobile && (isCollapsed || isTablet)"
        :collapse-transition="false"
        router
        @select="handleMenuSelect"
        class="sidebar-menu"
      >
        <el-menu-item v-for="item in menuItems" :key="item.index" :index="item.index">
          <el-icon><component :is="item.icon" /></el-icon>
          <template #title>{{ item.label }}</template>
        </el-menu-item>
      </el-menu>

      <div v-if="!isMobile" class="sidebar-footer">
        <button class="collapse-btn" @click="toggleCollapse">
          <el-icon :size="16">
            <Fold v-if="!isCollapsed" />
            <Expand v-else />
          </el-icon>
        </button>
      </div>
    </aside>

    <!-- Main area -->
    <div class="main-area">
      <!-- Top bar -->
      <header class="topbar">
        <div class="topbar-title">{{ t('app.title') }}</div>
        <div class="topbar-actions">
          <el-select
            v-model="currentLocale"
            size="small"
            class="locale-switch"
          >
            <el-option label="中文" value="zh-CN" />
            <el-option label="EN" value="en-US" />
          </el-select>
          <div class="topbar-status">
            <span class="status-dot"></span>
            <span class="status-text">{{ t('app.status') }}</span>
          </div>
        </div>
      </header>

      <!-- Content -->
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<style scoped>
.app-shell {
  display: flex;
  min-height: 100vh;
  background: var(--color-bg-page);
  width: 100%;
  flex: 1;
}

/* ---- Sidebar ---- */
.sidebar {
  width: var(--sidebar-width);
  background: var(--color-bg-card);
  border-right: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  transition: width var(--transition-normal);
  flex-shrink: 0;
  position: relative;
  z-index: 10;
}
.sidebar.collapsed {
  width: var(--sidebar-collapsed-width);
}

.sidebar-logo {
  height: var(--topbar-height);
  display: flex;
  align-items: center;
  justify-content: center;
  border-bottom: 1px solid var(--color-border);
  flex-shrink: 0;
}
.logo-text {
  font-size: 22px;
  font-weight: 900;
  letter-spacing: 0.12em;
  background: linear-gradient(135deg, #f0b90b, #f8d12f);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}
.collapsed .logo-text {
  font-size: 14px;
}

.sidebar-menu {
  flex: 1;
  padding-top: 8px;
  overflow-y: auto;
}

.sidebar-footer {
  border-top: 1px solid var(--color-border);
  padding: 8px;
  flex-shrink: 0;
}
.collapse-btn {
  width: 100%;
  height: 36px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: transparent;
  border: 1px solid var(--color-border);
  border-radius: var(--radius-sm);
  color: var(--color-text-tertiary);
  cursor: pointer;
  transition: all var(--transition-fast);
}
.collapse-btn:hover {
  background: var(--color-bg-elevated);
  color: var(--color-text-primary);
  border-color: var(--color-border-hover);
}

/* ---- Main area ---- */
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
}

.topbar {
  height: var(--topbar-height);
  background: var(--color-bg-card);
  border-bottom: 1px solid var(--color-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  flex-shrink: 0;
}
.topbar-title {
  font-size: 15px;
  font-weight: 600;
  color: var(--color-text-primary);
  letter-spacing: 0.02em;
}
.topbar-status {
  display: flex;
  align-items: center;
  gap: 6px;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.locale-switch {
  width: 90px;
}
.status-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--color-success);
  box-shadow: 0 0 6px rgba(2, 192, 118, 0.5);
}
.status-text {
  font-size: 12px;
  color: var(--color-text-tertiary);
  font-weight: 500;
}

.content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
}

/* ---- Responsive: Tablet (class-based via JS) ---- */
.app-shell.is-tablet .sidebar {
  width: var(--sidebar-collapsed-width);
}
.app-shell.is-tablet .sidebar .logo-text {
  font-size: 14px;
}
.app-shell.is-tablet .topbar-title {
  font-size: 14px;
}
.app-shell.is-tablet .content {
  padding: 16px;
}

/* ---- Responsive: Mobile (class-based via JS) ---- */
.app-shell.is-mobile {
  flex-direction: column;
}

.app-shell.is-mobile .sidebar {
  width: 100%;
  height: auto;
  flex-direction: row;
  border-right: none;
  border-bottom: 1px solid var(--color-border);
  overflow-x: auto;
  overflow-y: hidden;
}

.app-shell.is-mobile .sidebar-logo {
  height: 48px;
  padding: 0 12px;
  border-bottom: none;
  border-right: 1px solid var(--color-border);
  flex-shrink: 0;
}

.app-shell.is-mobile .sidebar-menu {
  flex-direction: row;
  display: flex;
  white-space: nowrap;
  padding: 0;
  overflow-x: auto;
  overflow-y: hidden;
}

.app-shell.is-mobile .sidebar-menu :deep(.el-menu-item) {
  height: 48px;
  line-height: 48px;
  margin: 0;
  padding: 0 12px;
  min-width: auto;
}

.app-shell.is-mobile .topbar {
  height: 44px;
  padding: 0 12px;
}

.app-shell.is-mobile .topbar-title {
  font-size: 13px;
}

.app-shell.is-mobile .content {
  padding: 12px;
}
</style>
