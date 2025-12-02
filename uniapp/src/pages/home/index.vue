<template>
  <view class="home-page">
    <!-- 宠物状态卡片 -->
    <view class="pet-card card" v-if="currentPet">
      <view class="pet-header">
        <view class="pet-avatar">{{ currentPet.name?.charAt(0) || '🐾' }}</view>
        <view class="pet-info">
          <text class="pet-name">{{ currentPet.name }}</text>
          <text class="pet-breed">{{ formatSpecies(currentPet.species) }} · {{ currentPet.breed || '未知品种' }}</text>
        </view>
        <view class="health-score">
          <text class="score">{{ healthScore }}</text>
          <text class="label">健康指数</text>
        </view>
      </view>
    </view>
    
    <!-- 无宠物提示 -->
    <view class="card" v-else>
      <view class="empty-state">
        <text class="icon">🐾</text>
        <text class="text">还没有添加宠物</text>
        <button class="btn-add" @click="showAddPet = true">添加宠物</button>
      </view>
    </view>
    
    <!-- AI预警 -->
    <view class="section">
      <text class="section-title">AI预警</text>
      <view class="card alert-card" v-if="alerts.length > 0">
        <view class="alert-item" v-for="alert in alerts" :key="alert.id">
          <view class="alert-icon">⚠️</view>
          <view class="alert-content">
            <text class="alert-title">{{ alert.title }}</text>
            <text class="alert-desc">{{ alert.description }}</text>
          </view>
        </view>
      </view>
      <view class="card" v-else>
        <view class="empty-state small">
          <text class="icon">✅</text>
          <text class="text">状态良好，没有需要关注的预警</text>
        </view>
      </view>
    </view>
    
    <!-- 今日任务 -->
    <view class="section">
      <view class="section-header">
        <text class="section-title">今日任务</text>
        <text class="task-count" v-if="tasks.length">{{ completedCount }}/{{ tasks.length }}</text>
      </view>
      
      <view class="card" v-if="tasks.length > 0">
        <view 
          class="task-item" 
          v-for="task in tasks" 
          :key="task.id"
          @click="toggleTask(task)"
        >
          <view :class="['checkbox', { checked: task.is_completed }]">
            <text v-if="task.is_completed">✓</text>
          </view>
          <view class="task-content">
            <text :class="['task-title', { completed: task.is_completed }]">{{ task.title }}</text>
            <text class="task-time" v-if="task.scheduled_time">{{ task.scheduled_time }}</text>
          </view>
          <view class="task-type">{{ formatTaskType(task.type) }}</view>
        </view>
      </view>
      
      <view class="card" v-else>
        <view class="empty-state small">
          <text class="icon">📋</text>
          <text class="text">暂无今日任务</text>
        </view>
      </view>
      
      <button class="btn-add-task" @click="showAddTask = true" v-if="currentPet">
        + 添加任务
      </button>
    </view>
    
    <!-- AI管家入口 -->
    <view class="ai-entry card" @click="showAIChat = true" v-if="currentPet">
      <view class="ai-icon">🤖</view>
      <view class="ai-content">
        <text class="ai-title">AI管家</text>
        <text class="ai-desc">有问题随时问我~</text>
      </view>
      <view class="ai-arrow">›</view>
    </view>
    
    <!-- 添加任务弹窗 -->
    <uni-popup ref="taskPopup" type="bottom" v-if="showAddTask">
      <view class="popup-content">
        <view class="popup-header">
          <text class="popup-title">添加任务</text>
          <text class="popup-close" @click="showAddTask = false">×</text>
        </view>
        <view class="popup-body">
          <view class="form-item">
            <text class="label">任务类型</text>
            <picker :range="taskTypes" range-key="label" @change="onTaskTypeChange">
              <view class="picker">{{ taskTypes[newTask.typeIndex].label }}</view>
            </picker>
          </view>
          <view class="form-item">
            <text class="label">任务内容</text>
            <input v-model="newTask.title" placeholder="请输入任务内容" class="input" />
          </view>
          <view class="form-item">
            <text class="label">提醒时间（选填）</text>
            <picker mode="time" @change="onTimeChange">
              <view class="picker">{{ newTask.time || '点击选择时间' }}</view>
            </picker>
          </view>
          <button class="btn-primary" @click="addTask">确定添加</button>
        </view>
      </view>
    </uni-popup>
    
    <!-- AI对话弹窗 -->
    <view class="chat-modal" v-if="showAIChat">
      <view class="chat-header">
        <text class="chat-title">AI管家</text>
        <text class="chat-close" @click="showAIChat = false">×</text>
      </view>
      <scroll-view class="chat-messages" scroll-y :scroll-top="scrollTop">
        <view 
          v-for="msg in chatMessages" 
          :key="msg.id"
          :class="['message', msg.role]"
        >
          <text class="message-text">{{ msg.content }}</text>
        </view>
        <view class="message assistant" v-if="chatLoading">
          <text class="message-text">思考中...</text>
        </view>
      </scroll-view>
      <view class="chat-input">
        <input v-model="chatInput" placeholder="输入你的问题..." class="input" />
        <button class="btn-send" @click="sendMessage" :disabled="chatLoading">发送</button>
      </view>
    </view>
  </view>
</template>

<script>
import { mapState, mapGetters } from 'vuex'
import { getTodayTasks, createTask, toggleTask as apiToggleTask } from '@/api/tasks.js'
import { sendChatMessage } from '@/api/ai.js'
import { getPets } from '@/api/pets.js'

export default {
  data() {
    return {
      tasks: [],
      alerts: [],
      healthScore: 85,
      showAddTask: false,
      showAIChat: false,
      showAddPet: false,
      chatMessages: [],
      chatInput: '',
      chatLoading: false,
      scrollTop: 0,
      taskTypes: [
        { value: 'checkin', label: '打卡签到' },
        { value: 'training', label: '训练任务' },
        { value: 'medication', label: '用药提醒' },
        { value: 'other', label: '其他' }
      ],
      newTask: {
        typeIndex: 0,
        title: '',
        time: ''
      }
    }
  },
  computed: {
    ...mapState(['currentPet']),
    ...mapGetters(['currentPetId']),
    completedCount() {
      return this.tasks.filter(t => t.is_completed).length
    }
  },
  onShow() {
    this.loadData()
  },
  methods: {
    async loadData() {
      if (!this.currentPetId) {
        await this.loadPets()
      }
      if (this.currentPetId) {
        await this.loadTasks()
      }
    },
    
    async loadPets() {
      try {
        const res = await getPets()
        this.$store.dispatch('setPets', res.pets || [])
      } catch (e) {
        console.error(e)
      }
    },
    
    async loadTasks() {
      try {
        const res = await getTodayTasks(this.currentPetId)
        this.tasks = res.tasks || []
      } catch (e) {
        console.error(e)
      }
    },
    
    formatSpecies(species) {
      const map = { dog: '狗狗', cat: '猫咪', other: '其他' }
      return map[species] || '宠物'
    },
    
    formatTaskType(type) {
      const map = { checkin: '打卡', training: '训练', medication: '用药', other: '其他' }
      return map[type] || type
    },
    
    onTaskTypeChange(e) {
      this.newTask.typeIndex = e.detail.value
    },
    
    onTimeChange(e) {
      this.newTask.time = e.detail.value
    },
    
    async addTask() {
      if (!this.newTask.title) {
        uni.showToast({ title: '请输入任务内容', icon: 'none' })
        return
      }
      
      try {
        await createTask(this.currentPetId, {
          type: this.taskTypes[this.newTask.typeIndex].value,
          title: this.newTask.title,
          scheduled_time: this.newTask.time || null
        })
        uni.showToast({ title: '添加成功', icon: 'success' })
        this.showAddTask = false
        this.newTask = { typeIndex: 0, title: '', time: '' }
        this.loadTasks()
      } catch (e) {
        console.error(e)
      }
    },
    
    async toggleTask(task) {
      try {
        await apiToggleTask(this.currentPetId, task.id)
        task.is_completed = !task.is_completed
      } catch (e) {
        console.error(e)
      }
    },
    
    async sendMessage() {
      if (!this.chatInput.trim()) return
      
      const userMsg = {
        id: Date.now(),
        role: 'user',
        content: this.chatInput
      }
      this.chatMessages.push(userMsg)
      const input = this.chatInput
      this.chatInput = ''
      this.chatLoading = true
      this.scrollTop = 9999
      
      try {
        const res = await sendChatMessage(this.currentPetId, input)
        this.chatMessages.push({
          id: Date.now() + 1,
          role: 'assistant',
          content: res.reply
        })
      } catch (e) {
        this.chatMessages.push({
          id: Date.now() + 1,
          role: 'assistant',
          content: '抱歉，我现在有点忙，请稍后再试~'
        })
      } finally {
        this.chatLoading = false
        this.scrollTop = 9999
      }
    }
  }
}
</script>

<style scoped>
.home-page {
  padding: 24rpx;
  padding-bottom: 120rpx;
}

.pet-card {
  background: linear-gradient(135deg, #FF8C00, #FFB347);
  color: #FFFFFF;
}

.pet-header {
  display: flex;
  align-items: center;
}

.pet-avatar {
  width: 100rpx;
  height: 100rpx;
  border-radius: 50%;
  background: rgba(255, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 48rpx;
  margin-right: 24rpx;
}

.pet-info {
  flex: 1;
}

.pet-name {
  font-size: 36rpx;
  font-weight: bold;
  display: block;
}

.pet-breed {
  font-size: 24rpx;
  opacity: 0.8;
  margin-top: 8rpx;
}

.health-score {
  text-align: center;
}

.health-score .score {
  font-size: 48rpx;
  font-weight: bold;
  display: block;
}

.health-score .label {
  font-size: 22rpx;
  opacity: 0.8;
}

.section {
  margin-top: 32rpx;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24rpx;
}

.task-count {
  color: #FF8C00;
  font-size: 28rpx;
}

.task-item {
  display: flex;
  align-items: center;
  padding: 24rpx 0;
  border-bottom: 1rpx solid #EEEEEE;
}

.task-item:last-child {
  border-bottom: none;
}

.checkbox {
  width: 44rpx;
  height: 44rpx;
  border: 2rpx solid #DDDDDD;
  border-radius: 50%;
  margin-right: 24rpx;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #FFFFFF;
  font-size: 24rpx;
}

.checkbox.checked {
  background-color: #4CD964;
  border-color: #4CD964;
}

.task-content {
  flex: 1;
}

.task-title {
  font-size: 30rpx;
  color: #333333;
  display: block;
}

.task-title.completed {
  color: #999999;
  text-decoration: line-through;
}

.task-time {
  font-size: 24rpx;
  color: #999999;
  margin-top: 8rpx;
}

.task-type {
  font-size: 24rpx;
  color: #FF8C00;
  background: rgba(255, 140, 0, 0.1);
  padding: 8rpx 16rpx;
  border-radius: 8rpx;
}

.btn-add-task {
  margin-top: 24rpx;
  background: transparent;
  color: #FF8C00;
  border: 2rpx dashed #FF8C00;
  border-radius: 16rpx;
  height: 80rpx;
  line-height: 80rpx;
  font-size: 28rpx;
}

.ai-entry {
  display: flex;
  align-items: center;
  margin-top: 32rpx;
}

.ai-icon {
  font-size: 48rpx;
  margin-right: 24rpx;
}

.ai-content {
  flex: 1;
}

.ai-title {
  font-size: 32rpx;
  font-weight: 600;
  color: #333333;
  display: block;
}

.ai-desc {
  font-size: 26rpx;
  color: #999999;
  margin-top: 4rpx;
}

.ai-arrow {
  font-size: 40rpx;
  color: #CCCCCC;
}

.empty-state.small {
  padding: 40rpx;
}

.empty-state .icon {
  font-size: 48rpx;
}

.btn-add {
  margin-top: 24rpx;
  background-color: #FF8C00;
  color: #FFFFFF;
  border-radius: 32rpx;
  padding: 16rpx 48rpx;
  font-size: 28rpx;
  border: none;
}

.alert-item {
  display: flex;
  align-items: flex-start;
  padding: 16rpx 0;
}

.alert-icon {
  margin-right: 16rpx;
  font-size: 32rpx;
}

.alert-title {
  font-size: 28rpx;
  color: #333333;
  font-weight: 500;
  display: block;
}

.alert-desc {
  font-size: 24rpx;
  color: #999999;
  margin-top: 8rpx;
}

.popup-content {
  background: #FFFFFF;
  border-radius: 24rpx 24rpx 0 0;
  padding: 32rpx;
}

.popup-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 32rpx;
}

.popup-title {
  font-size: 36rpx;
  font-weight: 600;
}

.popup-close {
  font-size: 48rpx;
  color: #999999;
}

.form-item {
  margin-bottom: 32rpx;
}

.form-item .label {
  font-size: 28rpx;
  color: #666666;
  margin-bottom: 16rpx;
  display: block;
}

.picker, .input {
  height: 88rpx;
  background: #F5F5F5;
  border-radius: 12rpx;
  padding: 0 24rpx;
  line-height: 88rpx;
  font-size: 28rpx;
}

.chat-modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: #FFFFFF;
  z-index: 999;
  display: flex;
  flex-direction: column;
}

.chat-header {
  height: 88rpx;
  background: #FF8C00;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.chat-title {
  color: #FFFFFF;
  font-size: 34rpx;
  font-weight: 600;
}

.chat-close {
  position: absolute;
  right: 32rpx;
  color: #FFFFFF;
  font-size: 48rpx;
}

.chat-messages {
  flex: 1;
  padding: 24rpx;
}

.message {
  margin-bottom: 24rpx;
  max-width: 80%;
}

.message.user {
  margin-left: auto;
}

.message.assistant {
  margin-right: auto;
}

.message-text {
  padding: 20rpx 28rpx;
  border-radius: 20rpx;
  font-size: 28rpx;
  line-height: 1.5;
  display: inline-block;
}

.message.user .message-text {
  background: #FF8C00;
  color: #FFFFFF;
}

.message.assistant .message-text {
  background: #F5F5F5;
  color: #333333;
}

.chat-input {
  display: flex;
  padding: 24rpx;
  border-top: 1rpx solid #EEEEEE;
  background: #FFFFFF;
}

.chat-input .input {
  flex: 1;
  margin-right: 16rpx;
}

.btn-send {
  background: #FF8C00;
  color: #FFFFFF;
  border-radius: 12rpx;
  padding: 0 32rpx;
  height: 88rpx;
  line-height: 88rpx;
  font-size: 28rpx;
  border: none;
}
</style>
