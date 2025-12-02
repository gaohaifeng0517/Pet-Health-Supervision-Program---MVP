<template>
  <div class="register-page">
    <div class="container">
      <div class="register-card card">
        <h1 class="title">🐾 注册账号</h1>
        
        <form @submit.prevent="handleRegister">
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
            placeholder="密码（至少6位）"
            minlength="6"
            required
          />
          <input 
            v-model="form.nickname" 
            type="text" 
            class="input" 
            placeholder="昵称（选填）"
          />
          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            {{ loading ? '注册中...' : '注册' }}
          </button>
        </form>
        
        <div class="footer">
          <span>已有账号？</span>
          <router-link to="/login" class="link">立即登录</router-link>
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
  password: '',
  nickname: ''
})

const loading = ref(false)

const handleRegister = async () => {
  loading.value = true
  try {
    const res = await authAPI.register(form.value)
    userStore.setToken(res.token)
    userStore.setUserInfo(res.user)
    router.push('/home')
  } catch (error) {
    console.error('注册失败:', error)
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.register-card {
  width: 100%;
  max-width: 400px;
}

.title {
  text-align: center;
  font-size: 32px;
  margin-bottom: 32px;
  color: var(--primary-color);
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
