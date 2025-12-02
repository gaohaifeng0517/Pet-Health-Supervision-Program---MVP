<template>
  <div class="chat-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>🤖 AI助手</h1>
      <div class="header-actions">
        <button @click="showHistory = !showHistory" class="btn-history">历史</button>
        <button @click="startNewSession" class="btn-new">新对话</button>
      </div>
    </div>
    
    <div class="chat-container">
      <!-- 历史会话面板 -->
      <div v-if="showHistory" class="history-panel">
        <div class="history-header">
          <h3>会话历史</h3>
          <button @click="showHistory = false" class="btn-close">×</button>
        </div>
        <div class="history-list">
          <div v-if="conversationHistory.length === 0" class="empty-history">
            <p>暂无历史会话</p>
          </div>
          <div v-for="conversation in conversationHistory" :key="conversation.id" class="history-item">
            <div class="history-content" @click="loadHistoryConversation(conversation)">
              <div class="history-title">{{ conversation.title }}</div>
              <div class="history-date">{{ new Date(conversation.createdAt).toLocaleDateString() }}</div>
            </div>
            <button @click="deleteHistoryConversation(conversation.id)" class="btn-delete-history">删除</button>
          </div>
        </div>
      </div>
      
      <div v-if="!currentPet" class="empty">
        <p>请先添加宠物</p>
        <router-link to="/pets" class="btn btn-primary">去添加</router-link>
      </div>
      
      <div v-else class="messages">
        <div v-for="(msg, index) in messages" :key="index" class="message" :class="msg.role">
          <div class="message-content">{{ msg.content }}</div>
        </div>
        <div v-if="loading" class="message assistant">
          <div class="message-content">思考中...</div>
        </div>
      </div>
    </div>
    
    <div v-if="currentPet" class="input-area">
      <input 
        v-model="inputMessage" 
        class="input" 
        placeholder="问我关于宠物的任何问题..."
        @keyup.enter="sendMessage"
      />
      <button @click="sendMessage" class="btn btn-primary" :disabled="loading || !inputMessage.trim()">
        发送
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import { petsAPI, aiAPI } from '../api'

const pets = ref([])
const messages = ref([])
const inputMessage = ref('')
const loading = ref(false)
const sessionId = ref(null)
const showHistory = ref(false)
const conversationHistory = ref([])

const currentPet = computed(() => pets.value.find(p => p.is_primary) || pets.value[0])

const loadPets = async () => {
  try {
    const result = await petsAPI.list()
    pets.value = result.pets || result || []
    if (currentPet.value) {
      await loadConversationHistory()
      await startNewSession()
    }
  } catch (error) {
    console.error('加载宠物列表失败:', error)
  }
}

const startNewSession = async () => {
  sessionId.value = 'session_' + Date.now() + '_' + Math.random().toString(36).substr(2, 9)
  messages.value = [
    { role: 'assistant', content: '你好！我是AI宠物助手，有什么可以帮助你的吗？' }
  ]
}

const loadConversationHistory = async () => {
  if (!currentPet.value) return
  try {
    const stored = localStorage.getItem(`chat_history_${currentPet.value.id}`)
    if (stored) {
      conversationHistory.value = JSON.parse(stored)
    }
  } catch (error) {
    console.error('加载会话历史失败:', error)
  }
}

const saveConversationHistory = () => {
  if (!currentPet.value || messages.value.length <= 1) return
  
  const conversation = {
    id: sessionId.value,
    petId: currentPet.value.id,
    petName: currentPet.value.name,
    messages: [...messages.value],
    createdAt: new Date().toISOString(),
    title: messages.value[1]?.content?.substring(0, 20) + '...' || '新对话'
  }
  
  const history = [...conversationHistory.value]
  const existingIndex = history.findIndex(h => h.id === sessionId.value)
  
  if (existingIndex >= 0) {
    history[existingIndex] = conversation
  } else {
    history.unshift(conversation)
  }
  
  if (history.length > 20) {
    history.splice(20)
  }
  
  conversationHistory.value = history
  localStorage.setItem(`chat_history_${currentPet.value.id}`, JSON.stringify(history))
}

const loadHistoryConversation = (conversation) => {
  sessionId.value = conversation.id
  messages.value = [...conversation.messages]
  showHistory.value = false
  scrollToBottom()
}

const deleteHistoryConversation = (conversationId) => {
  if (confirm('确定要删除这个会话吗？')) {
    conversationHistory.value = conversationHistory.value.filter(c => c.id !== conversationId)
    if (currentPet.value) {
      localStorage.setItem(`chat_history_${currentPet.value.id}`, JSON.stringify(conversationHistory.value))
    }
  }
}

const sendMessage = async () => {
  if (!inputMessage.value.trim() || !currentPet.value) return
  
  const userMessage = inputMessage.value
  messages.value.push({ role: 'user', content: userMessage })
  inputMessage.value = ''
  loading.value = true
  
  try {
    const res = await aiAPI.chat(currentPet.value.id, userMessage)
    messages.value.push({ role: 'assistant', content: res.reply })
    
    saveConversationHistory()
  } catch (error) {
    console.error('发送消息失败:', error)
    messages.value.push({ role: 'assistant', content: '抱歉，我遇到了一些问题，请稍后再试。' })
  } finally {
    loading.value = false
    await nextTick()
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  const container = document.querySelector('.messages')
  if (container) {
    container.scrollTop = container.scrollHeight
  }
}

onMounted(() => {
  loadPets()
})
</script>

<style scoped>
.chat-page {
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-color);
}

.header {
  background: white;
  padding: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.header-actions {
  display: flex;
  gap: 8px;
}

.btn-history, .btn-new {
  padding: 8px 12px;
  background: var(--primary-color);
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 14px;
}

.btn-back {
  padding: 8px 16px;
  background: #f5f5f5;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.chat-container {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  position: relative;
}

.history-panel {
  position: absolute;
  top: 0;
  right: 0;
  width: 300px;
  height: 100%;
  background: white;
  border-left: 1px solid var(--border-color);
  z-index: 100;
  display: flex;
  flex-direction: column;
}

.history-header {
  padding: 16px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.btn-close {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #999;
}

.history-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.empty-history {
  text-align: center;
  padding: 32px 16px;
  color: #999;
}

.history-item {
  display: flex;
  align-items: center;
  margin-bottom: 8px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  overflow: hidden;
}

.history-content {
  flex: 1;
  padding: 12px;
  cursor: pointer;
  transition: background-color 0.2s;
}

.history-content:hover {
  background-color: #f5f5f5;
}

.history-title {
  font-weight: 500;
  margin-bottom: 4px;
  font-size: 14px;
}

.history-date {
  font-size: 12px;
  color: #999;
}

.btn-delete-history {
  padding: 8px;
  background: #FF6B6B;
  color: white;
  border: none;
  cursor: pointer;
  font-size: 12px;
}

.empty {
  text-align: center;
  padding: 64px 16px;
}

.messages {
  max-width: 750px;
  margin: 0 auto;
}

.message {
  margin-bottom: 16px;
  display: flex;
}

.message.user {
  justify-content: flex-end;
}

.message.assistant {
  justify-content: flex-start;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  word-wrap: break-word;
}

.message.user .message-content {
  background: var(--primary-color);
  color: white;
}

.message.assistant .message-content {
  background: white;
  color: var(--text-color);
}

.input-area {
  background: white;
  padding: 16px;
  display: flex;
  gap: 12px;
  box-shadow: 0 -2px 4px rgba(0,0,0,0.1);
}

.input-area .input {
  flex: 1;
  margin: 0;
}

.input-area .btn {
  white-space: nowrap;
}
</style>
