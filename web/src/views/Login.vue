<template>
  <div class="login-page">
    <div class="container">
      <div class="login-card card">
        <h1 class="title">🐾 宠物AI管家</h1>
        <p class="subtitle">欢迎回来</p>
        
        <form @submit.prevent="handleLogin">
          <input 
            v-model="form.phone" 
            type="tel" 
            class="input" 
            placeholder="手机号"
            required
          />
          <input 
            v-model="form.password" 
            type="password" 
            class="input" 
            placeholder="密码"
            required
          />
          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            {{ loading ? '登录中...' : '登录' }}
          </button>
        </form>
        
        <div class="footer">
          <span>还没有账号？</span>
          <router-link to="/register" class="link">立即注册</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { authAPI } from '../api'

const router = useRouter()
const userStore = useUserStore()

const form = ref({
  phone: '',
  password: ''
})

const loading = ref(false)

const handleLogin = async () => {
  loading.value = true
  try {
    const res = await authAPI.login(form.value)
    userStore.setToken(res.token)
    userStore.setUserInfo(res.user)
    router.push('/home')
  } catch (error) {
    console.error('登录失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.login-card {
  width: 100%;
  max-width: 400px;
}

.title {
  text-align: center;
  font-size: 32px;
  margin-bottom: 8px;
  color: var(--primary-color);
}

.subtitle {
  text-align: center;
  color: #666;
  margin-bottom: 32px;
}

.btn-block {
  width: 100%;
  margin-top: 8px;
}

.footer {
  text-align: center;
  margin-top: 24px;
  color: #666;
}

.link {
  color: var(--primary-color);
  text-decoration: none;
  margin-left: 8px;
}
</style>
