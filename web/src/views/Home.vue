<template>
  <div class="home-page">
    <div class="header">
      <h1>🐾 宠物AI管家</h1>
      <button @click="logout" class="btn-logout">退出</button>
    </div>
    
    <div class="container">
      <div class="welcome card">
        <h2>欢迎，{{ userStore.userInfo.nickname || '用户' }}！</h2>
        <p>让AI帮你更好地照顾爱宠</p>
      </div>
      
      <div class="menu-grid">
        <router-link to="/pets" class="menu-item card">
          <div class="icon">🐕</div>
          <div class="label">我的宠物</div>
        </router-link>
        
        <router-link to="/tasks" class="menu-item card">
          <div class="icon">✅</div>
          <div class="label">今日任务</div>
        </router-link>
        
        <router-link to="/health" class="menu-item card">
          <div class="icon">💊</div>
          <div class="label">健康记录</div>
        </router-link>
        
        <router-link to="/ai-chat" class="menu-item card">
          <div class="icon">🤖</div>
          <div class="label">AI助手</div>
        </router-link>
        
        <router-link to="/food-analysis" class="menu-item card">
          <div class="icon">🍖</div>
          <div class="label">食物分析</div>
        </router-link>
        
        <router-link to="/discover" class="menu-item card">
          <div class="icon">📚</div>
          <div class="label">发现</div>
        </router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'

const router = useRouter()
const userStore = useUserStore()

const logout = () => {
  userStore.logout()
  router.push('/login')
}
</script>

<style scoped>
.home-page {
  min-height: 100vh;
  background: var(--bg-color);
}

.header {
  background: white;
  padding: 16px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header h1 {
  font-size: 20px;
  margin: 0;
}

.btn-logout {
  padding: 8px 16px;
  background: #f5f5f5;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.welcome {
  margin: 16px 0;
  text-align: center;
}

.welcome h2 {
  color: var(--primary-color);
  margin-bottom: 8px;
}

.menu-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
  padding-bottom: 32px;
}

.menu-item {
  text-align: center;
  padding: 32px 16px;
  text-decoration: none;
  color: var(--text-color);
  transition: transform 0.2s;
}

.menu-item:hover {
  transform: translateY(-4px);
}

.menu-item .icon {
  font-size: 48px;
  margin-bottom: 12px;
}

.menu-item .label {
  font-size: 16px;
  font-weight: 500;
}
</style>
