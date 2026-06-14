<template>
  <div class="app">
    <header class="top-nav">
      <div class="nav-container">
        <div class="brand-area">
          <div class="brand-icon">SW</div>

          <div class="logo">
            <h1>Smart Warehouse Intelligence</h1>
            <span class="subtitle">Inventory, Orders & Operations Analytics</span>
          </div>
        </div>

        <nav class="nav-tabs">
          <router-link to="/" :class="{ active: $route.path === '/' }">
            Command Center
          </router-link>

          <router-link to="/inventory" :class="{ active: $route.path === '/inventory' }">
            Stock Intelligence
          </router-link>

          <router-link to="/orders" :class="{ active: $route.path === '/orders' }">
            Order Pipeline
          </router-link>

          <router-link to="/spending" :class="{ active: $route.path === '/spending' }">
            Cost Analytics
          </router-link>

          <router-link to="/demand" :class="{ active: $route.path === '/demand' }">
            Forecasting
          </router-link>

          <router-link to="/reports" :class="{ active: $route.path === '/reports' }">
            Reports
          </router-link>
        </nav>

        <div class="api-status" :class="apiStatus">
          <span class="status-dot"></span>
          {{ apiStatusLabel }}
        </div>

        <LanguageSwitcher />

        <ProfileMenu
          @show-profile-details="showProfileDetails = true"
          @show-tasks="showTasks = true"
        />
      </div>
    </header>

    <FilterBar />

    <main class="main-content">
      <router-view />
    </main>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import FilterBar from './components/FilterBar.vue'
import ProfileMenu from './components/ProfileMenu.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'
import LanguageSwitcher from './components/LanguageSwitcher.vue'

export default {
  name: 'App',

  components: {
    FilterBar,
    ProfileMenu,
    ProfileDetailsModal,
    TasksModal,
    LanguageSwitcher
  },

  setup() {
    const { currentUser } = useAuth()

    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])
    const apiStatus = ref('checking')

    const apiStatusLabel = computed(() => {
      if (apiStatus.value === 'online') return 'API Online'
      if (apiStatus.value === 'offline') return 'API Offline'
      return 'Checking API'
    })

    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const checkBackendStatus = async () => {
      const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8001'

      try {
        const response = await fetch(`${baseUrl}/api/health`)
        apiStatus.value = response.ok ? 'online' : 'offline'
      } catch (error) {
        apiStatus.value = 'offline'
      }
    }

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)

          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(() => {
      loadTasks()
      checkBackendStatus()
    })

    return {
      showProfileDetails,
      showTasks,
      tasks,
      apiStatus,
      apiStatusLabel,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>

:root {
  --primary: #7c3aed;
  --primary-dark: #4c1d95;
  --accent: #06b6d4;
  --nav-bg: #111827;
  --page-bg: #f5f3ff;
  --card-bg: #ffffff;
  --border: #ddd6fe;
  --text-main: #111827;
  --text-muted: #6b7280;
  --success: #10b981;
  --warning: #f59e0b;
  --danger: #ef4444;
  --info: #7c3aed;
}
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  background: var(--page-bg);
  color: var(--text-main);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

.app {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
}

.top-nav {
  background:
    radial-gradient(circle at top left, rgba(20, 184, 166, 0.25), transparent 30%),
    linear-gradient(135deg, #0f172a 0%, #111827 55%, #134e4a 100%);
  border-bottom: 1px solid rgba(148, 163, 184, 0.25);
  box-shadow: 0 10px 30px rgba(15, 23, 42, 0.2);
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-container {
  max-width: 1600px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  padding: 0 2rem;
  min-height: 78px;
  gap: 1rem;
}

.brand-area {
  display: flex;
  align-items: center;
  gap: 0.9rem;
  min-width: 360px;
}

.brand-icon {
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: linear-gradient(135deg, #14b8a6, #f59e0b);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 0.9rem;
  font-weight: 800;
  letter-spacing: 0.05em;
  box-shadow: 0 8px 18px rgba(20, 184, 166, 0.28);
}

.logo {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
}

.logo h1 {
  font-size: 1.25rem;
  font-weight: 800;
  color: #ffffff;
  letter-spacing: -0.025em;
}

.subtitle {
  font-size: 0.78rem;
  color: #cbd5e1;
  font-weight: 500;
}

.nav-tabs {
  display: flex;
  align-items: center;
  gap: 0.35rem;
  margin-left: auto;
}

.nav-tabs a {
  padding: 0.625rem 0.95rem;
  color: #cbd5e1;
  text-decoration: none;
  font-weight: 600;
  font-size: 0.875rem;
  border-radius: 999px;
  transition: all 0.2s ease;
  position: relative;
  white-space: nowrap;
}

.nav-tabs a:hover {
  color: #ffffff;
  background: rgba(255, 255, 255, 0.1);
}

.nav-tabs a.active {
  color: #0f172a;
  background: #ffffff;
  box-shadow: 0 8px 20px rgba(15, 23, 42, 0.15);
}

.api-status {
  display: flex;
  align-items: center;
  gap: 0.45rem;
  padding: 0.45rem 0.75rem;
  border-radius: 999px;
  font-size: 0.75rem;
  font-weight: 700;
  white-space: nowrap;
  background: rgba(255, 255, 255, 0.1);
  color: #e2e8f0;
  border: 1px solid rgba(255, 255, 255, 0.15);
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: #f59e0b;
}

.api-status.online .status-dot {
  background: #22c55e;
}

.api-status.offline .status-dot {
  background: #ef4444;
}

.api-status.checking .status-dot {
  background: #f59e0b;
}

.main-content {
  flex: 1;
  max-width: 1600px;
  width: 100%;
  margin: 0 auto;
  padding: 1.75rem 2rem;
}

.page-header {
  margin-bottom: 1.5rem;
}

.page-header h2 {
  font-size: 2rem;
  font-weight: 800;
  color: var(--text-main);
  margin-bottom: 0.375rem;
  letter-spacing: -0.035em;
}

.page-header p {
  color: var(--text-muted);
  font-size: 0.95rem;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 1.25rem;
  margin-bottom: 1.5rem;
}

.stat-card {
  background: var(--card-bg);
  padding: 1.35rem;
  border-radius: 18px;
  border: 1px solid var(--border);
  transition: all 0.2s ease;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.04);
  position: relative;
  overflow: hidden;
}

.stat-card::before {
  content: '';
  position: absolute;
  width: 5px;
  top: 0;
  bottom: 0;
  left: 0;
  background: linear-gradient(180deg, var(--primary), var(--accent));
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 16px 35px rgba(15, 23, 42, 0.09);
}

.stat-label {
  color: var(--text-muted);
  font-size: 0.78rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  margin-bottom: 0.7rem;
}

.stat-value {
  font-size: 2.35rem;
  font-weight: 850;
  color: var(--text-main);
  letter-spacing: -0.04em;
}

.stat-card.warning .stat-value {
  color: var(--warning);
}

.stat-card.success .stat-value {
  color: var(--success);
}

.stat-card.danger .stat-value {
  color: var(--danger);
}

.stat-card.info .stat-value {
  color: var(--primary);
}

.card {
  background: var(--card-bg);
  border-radius: 18px;
  padding: 1.35rem;
  border: 1px solid var(--border);
  margin-bottom: 1.25rem;
  box-shadow: 0 10px 25px rgba(15, 23, 42, 0.04);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
  padding-bottom: 0.9rem;
  border-bottom: 1px solid var(--border);
}

.card-title {
  font-size: 1.15rem;
  font-weight: 800;
  color: var(--text-main);
  letter-spacing: -0.025em;
}

.table-container {
  overflow-x: auto;
  border-radius: 14px;
  border: 1px solid #e5e7eb;
}

table {
  width: 100%;
  border-collapse: collapse;
  background: #ffffff;
}

thead {
  background: #f8fafc;
  border-bottom: 1px solid #e2e8f0;
}

th {
  text-align: left;
  padding: 0.75rem 0.9rem;
  font-weight: 800;
  color: #475569;
  font-size: 0.72rem;
  text-transform: uppercase;
  letter-spacing: 0.07em;
}

td {
  padding: 0.7rem 0.9rem;
  border-top: 1px solid #f1f5f9;
  color: #334155;
  font-size: 0.88rem;
}

tbody tr {
  transition: background-color 0.15s ease;
}

tbody tr:hover {
  background: #f0fdfa;
}

.badge {
  display: inline-block;
  padding: 0.35rem 0.75rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: 0.035em;
}

.badge.success,
.badge.increasing {
  background: #ccfbf1;
  color: #115e59;
}

.badge.warning,
.badge.medium {
  background: #fef3c7;
  color: #92400e;
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: #fee2e2;
  color: #991b1b;
}

.badge.info,
.badge.low {
  background: #dbeafe;
  color: #1e40af;
}

.badge.stable {
  background: #e0e7ff;
  color: #3730a3;
}

.loading {
  text-align: center;
  padding: 3rem;
  color: var(--text-muted);
  font-size: 0.95rem;
}

.error {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  padding: 1rem;
  border-radius: 12px;
  margin: 1rem 0;
  font-size: 0.95rem;
}

@media (max-width: 1100px) {
  .nav-container {
    flex-wrap: wrap;
    height: auto;
    padding: 1rem;
  }

  .brand-area {
    min-width: 100%;
  }

  .nav-tabs {
    margin-left: 0;
    flex-wrap: wrap;
  }

  .main-content {
    padding: 1rem;
  }
}
</style>