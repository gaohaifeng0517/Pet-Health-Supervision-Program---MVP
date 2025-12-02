<template>
  <div class="discover-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>📚 发现</h1>
    </div>
    
    <div class="container">
      <div class="categories">
        <button 
          v-for="cat in categories" 
          :key="cat.value"
          @click="selectCategory(cat.value)"
          class="category-btn"
          :class="{ active: selectedCategory === cat.value }"
        >
          {{ cat.label }}
        </button>
      </div>
      
      <div v-if="articles.length === 0" class="empty">
        <p>暂无文章</p>
      </div>
      
      <div v-for="article in articles" :key="article.id" class="article-card card">
        <div v-if="article.cover_image" class="article-cover">
          <img :src="article.cover_image" :alt="article.title" />
        </div>
        <div class="article-content">
          <h3>{{ article.title }}</h3>
          <p class="article-summary">{{ article.summary }}</p>
          <div class="article-meta">
            <span class="category">{{ article.category }}</span>
            <span class="read-time">{{ article.read_time_minutes }}分钟阅读</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { discoverAPI } from '../api'

const categories = [
  { label: '全部', value: '' },
  { label: '健康护理', value: '健康护理' },
  { label: '饮食营养', value: '饮食营养' },
  { label: '行为训练', value: '行为训练' },
  { label: '新手指南', value: '新手指南' }
]

const articles = ref([])
const selectedCategory = ref('')

const selectCategory = (category) => {
  selectedCategory.value = category
  loadArticles()
}

const loadArticles = async () => {
  try {
    articles.value = await discoverAPI.articles(selectedCategory.value || undefined)
  } catch (error) {
    console.error('加载文章列表失败:', error)
  }
}

onMounted(() => {
  loadArticles()
})
</script>

<style scoped>
.discover-page {
  min-height: 100vh;
  background: var(--bg-color);
}

.header {
  background: white;
  padding: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.btn-back {
  padding: 8px 16px;
  background: #f5f5f5;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.categories {
  display: flex;
  gap: 8px;
  overflow-x: auto;
  padding: 16px 0;
  margin-bottom: 8px;
}

.category-btn {
  padding: 8px 16px;
  background: white;
  border: 1px solid var(--border-color);
  border-radius: 20px;
  cursor: pointer;
  white-space: nowrap;
  transition: all 0.3s;
}

.category-btn.active {
  background: var(--primary-color);
  color: white;
  border-color: var(--primary-color);
}

.empty {
  text-align: center;
  padding: 64px 16px;
}

.article-card {
  margin-bottom: 16px;
  cursor: pointer;
  transition: transform 0.2s;
}

.article-card:hover {
  transform: translateY(-2px);
}

.article-cover {
  width: 100%;
  height: 180px;
  overflow: hidden;
  border-radius: 8px;
  margin-bottom: 12px;
}

.article-cover img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.article-content h3 {
  margin: 0 0 8px 0;
  font-size: 18px;
}

.article-summary {
  color: #666;
  font-size: 14px;
  margin: 8px 0;
  line-height: 1.6;
}

.article-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  font-size: 14px;
}

.category {
  color: var(--primary-color);
  font-weight: 500;
}

.read-time {
  color: #999;
}
</style>
