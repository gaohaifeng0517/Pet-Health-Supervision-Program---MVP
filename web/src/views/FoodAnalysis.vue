<template>
  <div class="food-analysis-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>🍖 食物分析</h1>
    </div>
    
    <div class="container">
      <div v-if="!currentPet" class="empty">
        <p>请先添加宠物</p>
        <router-link to="/pets" class="btn btn-primary">去添加</router-link>
      </div>
      
      <div v-else>
        <!-- 上传区域 -->
        <div class="upload-section card">
          <h2>📸 上传配料表图片</h2>
          <p class="tip">拍摄或上传宠物食品包装上的配料表，AI将为您分析营养成分</p>
          <div class="tips-box">
            <p class="tips-title">📝 拍摄建议：</p>
            <ul class="tips-list">
              <li>✓ 确保光线充足，文字清晰</li>
              <li>✓ 对准配料表，避免模糊</li>
              <li>✓ 使用JPG或PNG格式</li>
              <li>✓ 分析需要30-60秒，请耐心等待</li>
            </ul>
          </div>
          
          <div class="upload-area" @click="triggerFileInput" @dragover.prevent @drop.prevent="handleDrop">
            <input 
              ref="fileInput" 
              type="file" 
              accept="image/*" 
              @change="handleFileSelect" 
              style="display: none"
            />
            
            <div v-if="!previewImage" class="upload-placeholder">
              <div class="upload-icon">📷</div>
              <p>点击或拖拽图片到这里</p>
              <p class="upload-hint">支持 JPG、PNG 格式</p>
            </div>
            
            <div v-else class="preview-container">
              <img :src="previewImage" alt="预览" class="preview-image" />
              <button @click.stop="clearImage" class="btn-clear">✕ 重新选择</button>
            </div>
          </div>
          
          <button 
            v-if="selectedFile" 
            @click="analyzeFood" 
            :disabled="analyzing"
            class="btn btn-primary btn-analyze"
          >
            {{ analyzing ? '分析中...' : '🔍 开始分析' }}
          </button>
        </div>
        
        <!-- 分析结果 -->
        <div v-if="analysisResult" class="result-section">
          <div class="card result-card">
            <div class="result-header">
              <h2>📊 分析结果</h2>
              <div class="rating">{{ analysisResult.overall_rating }}</div>
            </div>
            
            <!-- 配料列表 -->
            <div class="section">
              <h3>🥩 配料成分</h3>
              <div class="tags">
                <span v-for="(ingredient, index) in analysisResult.ingredients" :key="index" class="tag">
                  {{ ingredient }}
                </span>
              </div>
            </div>
            
            <!-- 适用年龄 -->
            <div class="section">
              <h3>🎂 适用年龄段</h3>
              <p class="highlight">{{ analysisResult.suitable_age }}</p>
            </div>
            
            <!-- 营养亮点 -->
            <div class="section">
              <h3>✨ 营养亮点</h3>
              <ul class="list positive">
                <li v-for="(item, index) in analysisResult.nutritional_highlights" :key="index">
                  {{ item }}
                </li>
              </ul>
            </div>
            
            <!-- 营养缺陷 -->
            <div v-if="analysisResult.deficiencies.length > 0" class="section">
              <h3>⚠️ 可能的营养缺陷</h3>
              <ul class="list warning">
                <li v-for="(item, index) in analysisResult.deficiencies" :key="index">
                  {{ item }}
                </li>
              </ul>
            </div>
            
            <!-- 建议补充 -->
            <div v-if="analysisResult.supplements_needed.length > 0" class="section">
              <h3>💊 建议补充</h3>
              <ul class="list info">
                <li v-for="(item, index) in analysisResult.supplements_needed" :key="index">
                  {{ item }}
                </li>
              </ul>
            </div>
            
            <!-- 注意事项 -->
            <div class="section">
              <h3>📝 注意事项</h3>
              <ul class="list">
                <li v-for="(item, index) in analysisResult.precautions" :key="index">
                  {{ item }}
                </li>
              </ul>
            </div>
            
            <!-- 总体推荐 -->
            <div class="section recommendation">
              <h3>💡 总体推荐</h3>
              <p>{{ analysisResult.recommendation }}</p>
            </div>
          </div>
        </div>
        
        <!-- 历史记录 -->
        <div v-if="analysisHistory.length > 0" class="history-section">
          <h2>📜 历史分析</h2>
          <div v-for="(item, index) in analysisHistory" :key="index" class="history-item card">
            <div class="history-header">
              <span class="history-date">{{ formatDate(item.date) }}</span>
              <span class="history-rating">{{ item.result.overall_rating }}</span>
            </div>
            <p class="history-summary">{{ item.result.recommendation.substring(0, 50) }}...</p>
            <button @click="viewHistory(item)" class="btn-small">查看详情</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { petsAPI, foodAnalysisAPI } from '../api'

const pets = ref([])
const selectedFile = ref(null)
const previewImage = ref(null)
const analyzing = ref(false)
const analysisResult = ref(null)
const analysisHistory = ref([])
const fileInput = ref(null)

const currentPet = computed(() => pets.value.find(p => p.is_primary) || pets.value[0])

const loadPets = async () => {
  try {
    const result = await petsAPI.list()
    pets.value = result.pets || result || []
    if (currentPet.value) {
      loadHistory()
    }
  } catch (error) {
    console.error('加载宠物列表失败:', error)
  }
}

const loadHistory = () => {
  if (!currentPet.value) return
  const stored = localStorage.getItem(`food_analysis_${currentPet.value.id}`)
  if (stored) {
    analysisHistory.value = JSON.parse(stored)
  }
}

const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file) {
    processFile(file)
  }
}

const handleDrop = (event) => {
  const file = event.dataTransfer.files[0]
  if (file && file.type.startsWith('image/')) {
    processFile(file)
  }
}

const processFile = (file) => {
  selectedFile.value = file
  
  const reader = new FileReader()
  reader.onload = (e) => {
    previewImage.value = e.target.result
  }
  reader.readAsDataURL(file)
}

const clearImage = () => {
  selectedFile.value = null
  previewImage.value = null
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

const analyzeFood = async () => {
  if (!selectedFile.value || !currentPet.value) return
  
  // 验证文件类型
  if (!selectedFile.value.type.startsWith('image/')) {
    alert('请上传图片文件（JPG、PNG等格式）')
    return
  }
  
  // 验证文件大小（最大10MB）
  if (selectedFile.value.size > 10 * 1024 * 1024) {
    alert('图片文件太大，请选择小于10MB的图片')
    return
  }
  
  analyzing.value = true
  
  try {
    const result = await foodAnalysisAPI.analyze(currentPet.value.id, selectedFile.value)
    analysisResult.value = result
    
    // 保存到历史
    const historyItem = {
      date: new Date().toISOString(),
      result: result,
      image: previewImage.value
    }
    
    analysisHistory.value.unshift(historyItem)
    if (analysisHistory.value.length > 10) {
      analysisHistory.value.pop()
    }
    
    localStorage.setItem(
      `food_analysis_${currentPet.value.id}`,
      JSON.stringify(analysisHistory.value)
    )
    
    alert('分析完成！')
  } catch (error) {
    console.error('分析失败:', error)
    const errorMsg = error.response?.data?.detail || error.message || '分析失败，请重试'
    alert(`分析失败：${errorMsg}`)
  } finally {
    analyzing.value = false
  }
}

const viewHistory = (item) => {
  analysisResult.value = item.result
  previewImage.value = item.image
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadPets()
})
</script>

<style scoped>
.food-analysis-page {
  min-height: 100vh;
  background: var(--bg-color);
  padding-bottom: 80px;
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

.empty {
  text-align: center;
  padding: 64px 16px;
}

.upload-section {
  margin-bottom: 24px;
}

.upload-section h2 {
  margin-bottom: 8px;
}

.tip {
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
}

.tips-box {
  background: #f8f9fa;
  border-left: 4px solid var(--primary-color);
  padding: 12px 16px;
  margin-bottom: 16px;
  border-radius: 4px;
}

.tips-title {
  font-weight: 500;
  margin-bottom: 8px;
  color: #333;
}

.tips-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.tips-list li {
  font-size: 13px;
  color: #666;
  margin-bottom: 4px;
  padding-left: 4px;
}

.upload-area {
  border: 2px dashed var(--border-color);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 16px;
}

.upload-area:hover {
  border-color: var(--primary-color);
  background: #fff5f5;
}

.upload-placeholder {
  color: #999;
}

.upload-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.upload-hint {
  font-size: 12px;
  color: #999;
  margin-top: 8px;
}

.preview-container {
  position: relative;
}

.preview-image {
  max-width: 100%;
  max-height: 400px;
  border-radius: 8px;
}

.btn-clear {
  position: absolute;
  top: 8px;
  right: 8px;
  padding: 8px 16px;
  background: rgba(0,0,0,0.6);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.btn-analyze {
  width: 100%;
  padding: 16px;
  font-size: 16px;
  font-weight: 500;
}

.result-section {
  margin-bottom: 24px;
}

.result-card {
  padding: 24px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 2px solid var(--border-color);
}

.rating {
  font-size: 24px;
  font-weight: bold;
  color: var(--primary-color);
}

.section {
  margin-bottom: 24px;
}

.section h3 {
  margin-bottom: 12px;
  color: #333;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tag {
  padding: 6px 12px;
  background: #f0f0f0;
  border-radius: 16px;
  font-size: 14px;
}

.highlight {
  padding: 12px;
  background: #fff3cd;
  border-left: 4px solid #ffc107;
  border-radius: 4px;
  font-weight: 500;
}

.list {
  list-style: none;
  padding: 0;
}

.list li {
  padding: 8px 12px;
  margin-bottom: 8px;
  border-radius: 6px;
  background: #f8f9fa;
}

.list.positive li {
  background: #d4edda;
  border-left: 4px solid #28a745;
}

.list.warning li {
  background: #fff3cd;
  border-left: 4px solid #ffc107;
}

.list.info li {
  background: #d1ecf1;
  border-left: 4px solid #17a2b8;
}

.recommendation {
  padding: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 12px;
}

.recommendation h3 {
  color: white;
}

.history-section h2 {
  margin-bottom: 16px;
}

.history-item {
  margin-bottom: 12px;
  padding: 16px;
}

.history-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
}

.history-date {
  font-size: 14px;
  color: #666;
}

.history-rating {
  font-weight: bold;
  color: var(--primary-color);
}

.history-summary {
  margin-bottom: 12px;
  color: #666;
  font-size: 14px;
}

.btn-small {
  padding: 6px 12px;
  background: var(--primary-color);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}
</style>
