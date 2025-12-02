<template>
  <div class="tasks-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>今日任务</h1>
      <button @click="showAddDialog = true" class="btn-add">+ 添加</button>
    </div>
    
    <div class="container">
      <div v-if="!currentPet" class="empty">
        <p>请先添加宠物</p>
        <router-link to="/pets" class="btn btn-primary">去添加</router-link>
      </div>
      
      <div v-else>
        <div class="date-selector card">
          <input v-model="selectedDate" type="date" class="input" @change="loadTasks" />
        </div>
        
        <div v-if="tasks.length === 0" class="empty">
          <p>今天还没有任务</p>
        </div>
        
        <div v-for="task in tasks" :key="task.id" class="task-card card" :class="{ completed: task.is_completed }">
          <div class="task-info">
            <input type="checkbox" :checked="task.is_completed" @change="toggleTask(task.id)" />
            <div class="task-details">
              <h3>{{ task.title }}</h3>
              <p v-if="task.scheduled_time">⏰ {{ task.scheduled_time }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 添加任务对话框 -->
    <div v-if="showAddDialog" class="dialog-overlay" @click="showAddDialog = false">
      <div class="dialog card" @click.stop>
        <h2>添加任务</h2>
        <form @submit.prevent="addTask">
          <input v-model="newTask.title" class="input" placeholder="任务标题" required />
          <select v-model="newTask.type" class="input" required>
            <option value="">选择类型</option>
            <option value="checkin">打卡</option>
            <option value="training">训练</option>
            <option value="medication">用药</option>
            <option value="other">其他</option>
          </select>
          <input v-model="newTask.scheduled_time" type="time" class="input" placeholder="计划时间" />
          <div class="dialog-actions">
            <button type="button" @click="showAddDialog = false" class="btn">取消</button>
            <button type="submit" class="btn btn-primary">添加</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { petsAPI, tasksAPI } from '../api'

const pets = ref([])
const tasks = ref([])
const showAddDialog = ref(false)
const selectedDate = ref(new Date().toISOString().split('T')[0])
const newTask = ref({
  title: '',
  type: '',
  scheduled_time: ''
})

const currentPet = computed(() => pets.value.find(p => p.is_primary) || pets.value[0])

const loadPets = async () => {
  try {
    const result = await petsAPI.list()
    pets.value = result.pets || result || []
    if (currentPet.value) {
      loadTasks()
    }
  } catch (error) {
    console.error('加载宠物列表失败:', error)
  }
}

const loadTasks = async () => {
  if (!currentPet.value) return
  try {
    const result = await tasksAPI.list(currentPet.value.id, selectedDate.value)
    tasks.value = result.tasks || result || []
  } catch (error) {
    console.error('加载任务列表失败:', error)
  }
}

const addTask = async () => {
  if (!currentPet.value) return
  try {
    await tasksAPI.create(currentPet.value.id, newTask.value)
    showAddDialog.value = false
    newTask.value = { title: '', type: '', scheduled_time: '' }
    alert('添加任务成功！')
    await loadTasks()
  } catch (error) {
    console.error('添加任务失败:', error)
    alert('添加任务失败，请重试')
  }
}

const toggleTask = async (taskId) => {
  if (!currentPet.value) return
  try {
    await tasksAPI.toggle(currentPet.value.id, taskId)
    await loadTasks()
  } catch (error) {
    console.error('切换任务状态失败:', error)
    alert('操作失败，请重试')
  }
}

onMounted(() => {
  loadPets()
})
</script>

<style scoped>
.tasks-page {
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

.btn-back, .btn-add {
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

.date-selector {
  margin-bottom: 16px;
}

.task-card {
  margin-bottom: 12px;
}

.task-card.completed {
  opacity: 0.6;
}

.task-card.completed h3 {
  text-decoration: line-through;
}

.task-info {
  display: flex;
  gap: 16px;
  align-items: center;
}

.task-info input[type="checkbox"] {
  width: 24px;
  height: 24px;
  cursor: pointer;
}

.task-details h3 {
  margin: 0 0 4px 0;
}

.task-details p {
  margin: 0;
  color: #666;
  font-size: 14px;
}

.dialog-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.dialog {
  width: 90%;
  max-width: 400px;
}

.dialog h2 {
  margin-bottom: 16px;
}

.dialog-actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}

.dialog-actions button {
  flex: 1;
}
</style>
