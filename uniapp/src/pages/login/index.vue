<template>
  <view class="login-page">
    <view class="logo-section">
      <view class="logo">🐾</view>
      <text class="title">宠物AI管家</text>
      <text class="subtitle">智能守护，用心陪伴</text>
    </view>
    
    <view class="form-section">
      <view class="input-group">
        <input 
          v-model="form.phone" 
          type="number" 
          placeholder="请输入手机号"
          maxlength="11"
          class="input"
        />
      </view>
      
      <view class="input-group">
        <input 
          v-model="form.password" 
          type="password" 
          placeholder="请输入密码"
          class="input"
        />
      </view>
      
      <view v-if="isRegister" class="input-group">
        <input 
          v-model="form.nickname" 
          type="text" 
          placeholder="请输入昵称（选填）"
          class="input"
        />
      </view>
      
      <button 
        class="btn-primary" 
        :loading="loading"
        @click="handleSubmit"
      >
        {{ isRegister ? '注册' : '登录' }}
      </button>
      
      <view class="switch-mode" @click="isRegister = !isRegister">
        <text>{{ isRegister ? '已有账号？去登录' : '没有账号？去注册' }}</text>
      </view>
    </view>
  </view>
</template>

<script>
import { login, register } from '@/api/auth.js'
import { mapActions } from 'vuex'

export default {
  data() {
    return {
      isRegister: false,
      loading: false,
      form: {
        phone: '',
        password: '',
        nickname: ''
      }
    }
  },
  methods: {
    ...mapActions(['login']),
    
    async handleSubmit() {
      if (!this.form.phone || this.form.phone.length !== 11) {
        uni.showToast({ title: '请输入正确的手机号', icon: 'none' })
        return
      }
      if (!this.form.password || this.form.password.length < 6) {
        uni.showToast({ title: '密码不能少于6位', icon: 'none' })
        return
      }
      
      this.loading = true
      try {
        let res
        if (this.isRegister) {
          res = await register(this.form.phone, this.form.password, this.form.nickname)
        } else {
          res = await login(this.form.phone, this.form.password)
        }
        
        this.$store.dispatch('login', { token: res.token, user: res.user })
        uni.showToast({ title: this.isRegister ? '注册成功' : '登录成功', icon: 'success' })
        
        setTimeout(() => {
          uni.switchTab({ url: '/pages/home/index' })
        }, 1000)
      } catch (e) {
        console.error(e)
      } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
.login-page {
  min-height: 100vh;
  background: linear-gradient(180deg, #FF8C00 0%, #FFB347 100%);
  padding: 120rpx 48rpx;
}

.logo-section {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 80rpx;
}

.logo {
  font-size: 120rpx;
  margin-bottom: 24rpx;
}

.title {
  font-size: 48rpx;
  font-weight: bold;
  color: #FFFFFF;
  margin-bottom: 16rpx;
}

.subtitle {
  font-size: 28rpx;
  color: rgba(255, 255, 255, 0.8);
}

.form-section {
  background: #FFFFFF;
  border-radius: 24rpx;
  padding: 48rpx;
}

.input-group {
  margin-bottom: 32rpx;
}

.input {
  height: 96rpx;
  background: #F5F5F5;
  border-radius: 16rpx;
  padding: 0 32rpx;
  font-size: 30rpx;
}

.btn-primary {
  margin-top: 24rpx;
  background-color: #FF8C00;
  color: #FFFFFF;
  border-radius: 48rpx;
  height: 96rpx;
  line-height: 96rpx;
  font-size: 32rpx;
  border: none;
}

.switch-mode {
  text-align: center;
  margin-top: 32rpx;
  color: #FF8C00;
  font-size: 28rpx;
}
</style>
