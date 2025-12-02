<template>
  <view class="discover-page">
    <!-- 趣味测试 -->
    <view class="section">
      <text class="section-title">趣味测试</text>
      <scroll-view scroll-x class="fun-tests">
        <view class="fun-test-item" v-for="test in funTests" :key="test.id" @click="startTest(test)">
          <text class="test-icon">{{ test.icon }}</text>
          <text class="test-name">{{ test.name }}</text>
        </view>
      </scroll-view>
    </view>
    
    <!-- 分类导航 -->
    <view class="category-tabs">
      <view 
        v-for="cat in categories" 
        :key="cat.value"
        :class="['tab-item', { active: currentCategory === cat.value }]"
        @click="currentCategory = cat.value"
      >
        {{ cat.label }}
      </view>
    </view>
    
    <!-- 文章列表 -->
    <view class="article-list">
      <view 
        class="article-card card" 
        v-for="article in filteredArticles" 
        :key="article.id"
        @click="viewArticle(article)"
      >
        <view class="article-cover" v-if="article.cover_image">
          <image :src="article.cover_image" mode="aspectFill"></image>
        </view>
        <view class="article-content">
          <text class="article-title">{{ article.title }}</text>
          <text class="article-summary">{{ article.summary }}</text>
          <view class="article-meta">
            <text class="category-tag">{{ article.category }}</text>
            <text class="read-time">{{ article.read_time_minutes }} 分钟阅读</text>
          </view>
        </view>
      </view>
      
      <view class="card" v-if="filteredArticles.length === 0">
        <view class="empty-state small">
          <text class="icon">📚</text>
          <text class="text">暂无相关文章</text>
        </view>
      </view>
    </view>
    
    <!-- 本地服务 -->
    <view class="section">
      <text class="section-title">本地服务</text>
      <view class="service-grid">
        <view class="service-item card" v-for="service in localServices" :key="service.id" @click="openService(service)">
          <text class="service-icon">{{ service.icon }}</text>
          <text class="service-name">{{ service.name }}</text>
        </view>
      </view>
    </view>
    
    <!-- 文章详情弹窗 -->
    <view class="modal" v-if="showArticle">
      <view class="modal-mask" @click="showArticle = false"></view>
      <view class="modal-content article-detail">
        <view class="modal-header">
          <text class="modal-title">{{ selectedArticle.title }}</text>
          <text class="modal-close" @click="showArticle = false">×</text>
        </view>
        <scroll-view class="modal-body" scroll-y>
          <view class="article-meta detail">
            <text class="category-tag">{{ selectedArticle.category }}</text>
            <text class="read-time">{{ selectedArticle.read_time_minutes }} 分钟阅读</text>
          </view>
          <text class="article-content-text">{{ selectedArticle.content }}</text>
        </scroll-view>
      </view>
    </view>
  </view>
</template>

<script>
import { getArticles } from '@/api/discover.js'

export default {
  data() {
    return {
      articles: [],
      currentCategory: 'all',
      showArticle: false,
      selectedArticle: {},
      funTests: [
        { id: 1, icon: '🧠', name: '宠物MBTI' },
        { id: 2, icon: '📖', name: 'AI故事' },
        { id: 3, icon: '🔮', name: '今日运势' },
        { id: 4, icon: '💪', name: '健康评分' }
      ],
      categories: [
        { value: 'all', label: '全部' },
        { value: '健康护理', label: '健康护理' },
        { value: '饮食营养', label: '饮食营养' },
        { value: '行为训练', label: '行为训练' },
        { value: '新手指南', label: '新手指南' }
      ],
      localServices: [
        { id: 1, icon: '🏥', name: '宠物医院' },
        { id: 2, icon: '✂️', name: '美容洗护' },
        { id: 3, icon: '🏠', name: '寄养服务' },
        { id: 4, icon: '🛒', name: '宠物用品' }
      ]
    }
  },
  computed: {
    filteredArticles() {
      if (this.currentCategory === 'all') {
        return this.articles
      }
      return this.articles.filter(a => a.category === this.currentCategory)
    }
  },
  onShow() {
    this.loadArticles()
  },
  methods: {
    async loadArticles() {
      try {
        const res = await getArticles()
        this.articles = res.articles || []
      } catch (e) {
        console.error(e)
      }
    },
    
    startTest(test) {
      uni.showToast({ title: `${test.name}功能开发中`, icon: 'none' })
    },
    
    viewArticle(article) {
      this.selectedArticle = article
      this.showArticle = true
    },
    
    openService(service) {
      uni.showToast({ title: `${service.name}功能开发中`, icon: 'none' })
    }
  }
}
</script>

<style scoped>
.discover-page {
  padding: 24rpx;
  padding-bottom: 120rpx;
}

.section {
  margin-bottom: 32rpx;
}

.fun-tests {
  white-space: nowrap;
}

.fun-test-item {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  background: #FFFFFF;
  padding: 32rpx 40rpx;
  border-radius: 16rpx;
  margin-right: 24rpx;
  box-shadow: 0 2rpx 12rpx rgba(0, 0, 0, 0.05);
}

.test-icon {
  font-size: 48rpx;
  margin-bottom: 12rpx;
}

.test-name {
  font-size: 26rpx;
  color: #333333;
}

.category-tabs {
  display: flex;
  overflow-x: auto;
  margin-bottom: 24rpx;
  padding-bottom: 8rpx;
}

.tab-item {
  flex-shrink: 0;
  padding: 16rpx 32rpx;
  font-size: 28rpx;
  color: #666666;
  border-radius: 32rpx;
  margin-right: 16rpx;
  background: #FFFFFF;
}

.tab-item.active {
  background: #FF8C00;
  color: #FFFFFF;
}

.article-card {
  display: flex;
  margin-bottom: 24rpx;
}

.article-cover {
  width: 200rpx;
  height: 150rpx;
  border-radius: 12rpx;
  overflow: hidden;
  margin-right: 24rpx;
  flex-shrink: 0;
}

.article-cover image {
  width: 100%;
  height: 100%;
}

.article-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.article-title {
  font-size: 30rpx;
  font-weight: 500;
  color: #333333;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-summary {
  font-size: 26rpx;
  color: #999999;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  margin-top: 8rpx;
}

.article-meta {
  display: flex;
  align-items: center;
  margin-top: 12rpx;
}

.category-tag {
  background: rgba(255, 140, 0, 0.1);
  color: #FF8C00;
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
  font-size: 22rpx;
  margin-right: 16rpx;
}

.read-time {
  font-size: 22rpx;
  color: #999999;
}

.service-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 24rpx;
}

.service-item {
  width: calc(50% - 12rpx);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 32rpx;
}

.service-icon {
  font-size: 48rpx;
  margin-bottom: 16rpx;
}

.service-name {
  font-size: 28rpx;
  color: #333333;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  z-index: 999;
}

.modal-mask {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
}

.modal-content.article-detail {
  position: absolute;
  top: 10%;
  left: 5%;
  right: 5%;
  bottom: 10%;
  background: #FFFFFF;
  border-radius: 24rpx;
  display: flex;
  flex-direction: column;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 32rpx;
  border-bottom: 1rpx solid #EEEEEE;
}

.modal-title {
  font-size: 32rpx;
  font-weight: 600;
  flex: 1;
  padding-right: 24rpx;
}

.modal-close {
  font-size: 48rpx;
  color: #999999;
}

.modal-body {
  flex: 1;
  padding: 32rpx;
}

.article-meta.detail {
  margin-bottom: 24rpx;
}

.article-content-text {
  font-size: 30rpx;
  color: #333333;
  line-height: 1.8;
}

.empty-state.small {
  padding: 40rpx;
}
</style>
