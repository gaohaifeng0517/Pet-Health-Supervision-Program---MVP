<template>
  <view class="profile-page">
    <!-- 用户信息 -->
    <view class="user-card card">
      <view class="user-avatar">{{ userInfo?.nickname?.charAt(0) || '👤' }}</view>
      <view class="user-info">
        <text class="user-name">{{ userInfo?.nickname || '未设置昵称' }}</text>
        <text class="user-phone">{{ userInfo?.phone || '' }}</text>
      </view>
      <view class="user-arrow" @click="editProfile">›</view>
    </view>
    
    <!-- 统计数据 -->
    <view class="stats-card card">
      <view class="stat-item">
        <text class="stat-value">{{ pets.length }}</text>
        <text class="stat-label">我的宠物</text>
      </view>
      <view class="stat-item">
        <text class="stat-value">{{ taskCount }}</text>
        <text class="stat-label">完成任务</text>
      </view>
      <view class="stat-item">
        <text class="stat-value">{{ planCount }}</text>
        <text class="stat-label">执行计划</text>
      </view>
    </view>
    
    <!-- 功能列表 -->
    <view class="menu-section">
      <text class="menu-title">账户管理</text>
      <view class="menu-card card">
        <view class="menu-item" @click="goToPage('security')">
          <text class="menu-icon">🔐</text>
          <text class="menu-text">账号安全</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('privacy')">
          <text class="menu-icon">🔒</text>
          <text class="menu-text">隐私设置</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('notification')">
          <text class="menu-icon">🔔</text>
          <text class="menu-text">通知设置</text>
          <text class="menu-arrow">›</text>
        </view>
      </view>
    </view>
    
    <view class="menu-section">
      <text class="menu-title">增值服务</text>
      <view class="menu-card card">
        <view class="menu-item" @click="goToPage('member')">
          <text class="menu-icon">👑</text>
          <text class="menu-text">会员中心</text>
          <view class="menu-badge">VIP</view>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('orders')">
          <text class="menu-icon">📦</text>
          <text class="menu-text">我的订单</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('coupons')">
          <text class="menu-icon">🎫</text>
          <text class="menu-text">优惠券</text>
          <text class="menu-arrow">›</text>
        </view>
      </view>
    </view>
    
    <view class="menu-section">
      <text class="menu-title">服务中心</text>
      <view class="menu-card card">
        <view class="menu-item" @click="goToPage('help')">
          <text class="menu-icon">❓</text>
          <text class="menu-text">帮助中心</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('feedback')">
          <text class="menu-icon">💬</text>
          <text class="menu-text">意见反馈</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="goToPage('about')">
          <text class="menu-icon">ℹ️</text>
          <text class="menu-text">关于我们</text>
          <text class="menu-arrow">›</text>
        </view>
      </view>
    </view>
    
    <!-- 开发选项 -->
    <view class="menu-section" v-if="isDev">
      <text class="menu-title">开发选项</text>
      <view class="menu-card card">
        <view class="menu-item" @click="loadDemoData">
          <text class="menu-icon">📥</text>
          <text class="menu-text">加载演示数据</text>
          <text class="menu-arrow">›</text>
        </view>
        <view class="menu-item" @click="clearData">
          <text class="menu-icon">🗑️</text>
          <text class="menu-text">清除本地数据</text>
          <text class="menu-arrow">›</text>
        </view>
      </view>
    </view>
    
    <!-- 退出登录 -->
    <button class="btn-logout" @click="handleLogout">退出登录</button>
    
    <view class="version">版本 1.0.0</view>
  </view>
</template>

<script>
import { mapState, mapActions } from 'vuex'

export default {
  data() {
    return {
      taskCount: 0,
      planCount: 0,
      isDev: true
    }
  },
  computed: {
    ...mapState(['userInfo', 'pets'])
  },
  methods: {
    ...mapActions(['logout']),
    
    editProfile() {
      uni.showToast({ title: '编辑功能开发中', icon: 'none' })
    },
    
    goToPage(page) {
      uni.showToast({ title: `${page}功能开发中`, icon: 'none' })
    },
    
    loadDemoData() {
      uni.showModal({
        title: '加载演示数据',
        content: '这将加载示例宠物和任务数据，是否继续？',
        success: (res) => {
          if (res.confirm) {
            uni.showToast({ title: '演示数据加载成功', icon: 'success' })
          }
        }
      })
    },
    
    clearData() {
      uni.showModal({
        title: '清除数据',
        content: '这将清除所有本地缓存数据，是否继续？',
        success: (res) => {
          if (res.confirm) {
            uni.clearStorageSync()
            uni.showToast({ title: '数据已清除', icon: 'success' })
            setTimeout(() => {
              this.logout()
            }, 1000)
          }
        }
      })
    },
    
    handleLogout() {
      uni.showModal({
        title: '退出登录',
        content: '确定要退出登录吗？',
        success: (res) => {
          if (res.confirm) {
            this.logout()
          }
        }
      })
    }
  }
}
</script>

<style scoped>
.profile-page {
  padding: 24rpx;
  padding-bottom: 120rpx;
}

.user-card {
  display: flex;
  align-items: center;
}

.user-avatar {
  width: 120rpx;
  height: 120rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #FF8C00, #FFB347);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48rpx;
  color: #FFFFFF;
  margin-right: 24rpx;
}

.user-info {
  flex: 1;
}

.user-name {
  font-size: 36rpx;
  font-weight: 600;
  color: #333333;
  display: block;
}

.user-phone {
  font-size: 26rpx;
  color: #999999;
  margin-top: 8rpx;
}

.user-arrow {
  font-size: 40rpx;
  color: #CCCCCC;
}

.stats-card {
  display: flex;
  justify-content: space-around;
  margin-top: 24rpx;
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 40rpx;
  font-weight: bold;
  color: #FF8C00;
  display: block;
}

.stat-label {
  font-size: 24rpx;
  color: #999999;
  margin-top: 8rpx;
}

.menu-section {
  margin-top: 32rpx;
}

.menu-title {
  font-size: 26rpx;
  color: #999999;
  margin-bottom: 16rpx;
  padding-left: 8rpx;
}

.menu-item {
  display: flex;
  align-items: center;
  padding: 28rpx 0;
  border-bottom: 1rpx solid #EEEEEE;
}

.menu-item:last-child {
  border-bottom: none;
}

.menu-icon {
  font-size: 36rpx;
  margin-right: 24rpx;
}

.menu-text {
  flex: 1;
  font-size: 30rpx;
  color: #333333;
}

.menu-badge {
  background: linear-gradient(135deg, #FFD700, #FFA500);
  color: #FFFFFF;
  font-size: 20rpx;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  margin-right: 16rpx;
}

.menu-arrow {
  font-size: 36rpx;
  color: #CCCCCC;
}

.btn-logout {
  margin-top: 48rpx;
  background: transparent;
  color: #FF3B30;
  border: 1rpx solid #FF3B30;
  border-radius: 44rpx;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 32rpx;
}

.version {
  text-align: center;
  font-size: 24rpx;
  color: #CCCCCC;
  margin-top: 32rpx;
}
</style>
