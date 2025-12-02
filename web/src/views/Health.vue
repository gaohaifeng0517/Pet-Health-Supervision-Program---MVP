<template>
  <div class="health-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>健康记录</h1>
      <button @click="showAddDialog = true" class="btn-add">+ 添加</button>
    </div>
    
    <div class="container">
      <div v-if="!currentPet" class="empty">
        <p>请先添加宠物</p>
        <router-link to="/pets" class="btn btn-primary">去添加</router-link>
      </div>
      
      <div v-else>
        <div v-if="records.length === 0" class="empty">
          <p>还没有健康记录</p>
        </div>
        
        <div v-for="record in records" :key="record.id" class="record-card card">
          <div class="record-header">
            <div>
              <span class="record-type">{{ getTypeLabel(record.type) }}</span>
              <span class="record-date">{{ record.record_date }}</span>
            </div>
            <button @click="deleteRecord(record.id, record.title)" class="btn-delete-small">删除</button>
          </div>
          <h3>{{ record.title }}</h3>
          <p v-if="record.hospital_name">🏥 {{ record.hospital_name }}</p>
          <p v-if="record.doctor_name">👨‍⚕️ {{ record.doctor_name }}</p>
          <p v-if="record.notes">{{ record.notes }}</p>
          <p v-if="record.next_visit_date" class="next-visit">下次复查: {{ record.next_visit_date }}</p>
        </div>
      </div>
    </div>
    
    <!-- 添加记录对话框 -->
    <div v-if="showAddDialog" class="dialog-overlay" @click="showAddDialog = false">
      <div class="dialog card" @click.stop>
        <h2>添加健康记录</h2>
        <form @submit.prevent="addRecord">
          <select v-model="newRecord.type" class="input" required>
            <option value="">选择类型</option>
            <option value="vaccine">疫苗</option>
            <option value="checkup">体检</option>
            <option value="illness">疾病</option>
            <option value="surgery">手术</option>
          </select>
          <input v-model="newRecord.title" class="input" placeholder="记录标题" required />
          <input v-model="newRecord.record_date" type="date" class="input" required />
          <input v-model="newRecord.hospital_name" class="input" placeholder="医院名称（选填）" />
          <input v-model="newRecord.doctor_name" class="input" placeholder="医生姓名（选填）" />
          <textarea v-model="newRecord.notes" class="input" placeholder="详细描述（选填）" rows="3"></textarea>
          <input v-model="newRecord.next_visit_date" type="date" class="input" placeholder="下次复查日期（选填）" />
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
import { petsAPI, healthAPI } from '../api'

const pets = ref([])
const records = ref([])
const showAddDialog = ref(false)
const newRecord = ref({
  type: '',
  title: '',
  record_date: new Date().toISOString().split('T')[0],
  hospital_name: '',
  doctor_name: '',
  notes: '',
  next_visit_date: ''
})

const currentPet = computed(() => pets.value.find(p => p.is_primary) || pets.value[0])

const typeLabels = {
  vaccine: '💉 疫苗',
  checkup: '🔍 体检',
  illness: '🤒 疾病',
  surgery: '🏥 手术'
}

const getTypeLabel = (type) => typeLabels[type] || type

const loadPets = async () => {
  try {
    const result = await petsAPI.list()
    pets.value = result.pets || result || []
    if (currentPet.value) {
      loadRecords()
    }
  } catch (error) {
    console.error('加载宠物列表失败:', error)
  }
}

const loadRecords = async () => {
  if (!currentPet.value) return
  try {
    const res = await healthAPI.list(currentPet.value.id)
    records.value = res.records || res
  } catch (error) {
    console.error('加载健康记录失败:', error)
  }
}

const addRecord = async () => {
  if (!currentPet.value) return
  try {
    await healthAPI.create(currentPet.value.id, newRecord.value)
    showAddDialog.value = false
    newRecord.value = {
      type: '',
      title: '',
      record_date: new Date().toISOString().split('T')[0],
      hospital_name: '',
      doctor_name: '',
      notes: '',
      next_visit_date: ''
    }
    alert('添加健康记录成功！')
    await loadRecords()
  } catch (error) {
    console.error('添加健康记录失败:', error)
    alert('添加健康记录失败，请重试')
  }
}

const deleteRecord = async (recordId, title) => {
  if (confirm(`确定要删除健康记录 "${title}" 吗？`)) {
    try {
      await healthAPI.delete(currentPet.value.id, recordId)
      alert('删除健康记录成功！')
      await loadRecords()
    } catch (error) {
      console.error('删除健康记录失败:', error)
      alert('删除健康记录失败，请重试')
    }
  }
}

onMounted(() => {
  loadPets()
})
</script>

<style scoped>
.health-page {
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

.record-card {
  margin-bottom: 12px;
}

.record-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
}

.btn-delete-small {
  padding: 4px 8px;
  background: #FF6B6B;
  color: white;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
}

.record-type {
  font-size: 14px;
  font-weight: 500;
}

.record-date {
  font-size: 14px;
  color: #666;
}

.record-card h3 {
  margin: 8px 0;
}

.record-card p {
  margin: 4px 0;
  color: #666;
  font-size: 14px;
}

.next-visit {
  color: var(--primary-color) !important;
  font-weight: 500;
}

textarea.input {
  resize: vertical;
  font-family: inherit;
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
  max-height: 80vh;
  overflow-y: auto;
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
