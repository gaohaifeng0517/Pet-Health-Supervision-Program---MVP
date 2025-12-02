<template>
  <div class="pets-page">
    <div class="header">
      <button @click="$router.back()" class="btn-back">← 返回</button>
      <h1>我的宠物</h1>
      <button @click="showAddDialog = true" class="btn-add">+ 添加</button>
    </div>
    
    <div class="container">
      <div v-if="pets.length === 0" class="empty">
        <p>还没有添加宠物</p>
        <button @click="showAddDialog = true" class="btn btn-primary">添加第一只宠物</button>
      </div>
      
      <div v-for="pet in pets" :key="pet.id" class="pet-card card">
        <div class="pet-info">
          <div class="pet-avatar">{{ pet.species === 'dog' ? '🐕' : pet.species === 'cat' ? '🐱' : '🐾' }}</div>
          <div class="pet-details">
            <h3>{{ pet.name }}</h3>
            <p>{{ pet.breed || '未知品种' }} · {{ pet.gender === 'male' ? '♂' : pet.gender === 'female' ? '♀' : '' }}</p>
            <p v-if="pet.birthday">生日: {{ pet.birthday }}</p>
          </div>
        </div>
        <div class="pet-actions">
          <button v-if="!pet.is_primary" @click="setPrimary(pet.id)" class="btn-small">设为主宠物</button>
          <span v-else class="badge">主宠物</span>
          <button @click="editPet(pet)" class="btn-small btn-edit">编辑</button>
          <button @click="deletePet(pet.id, pet.name)" class="btn-small btn-delete">删除</button>
        </div>
      </div>
    </div>
    
    <!-- 添加宠物对话框 -->
    <div v-if="showAddDialog" class="dialog-overlay" @click="showAddDialog = false">
      <div class="dialog card" @click.stop>
        <h2>添加宠物</h2>
        <form @submit.prevent="addPet">
          <input v-model="newPet.name" class="input" placeholder="宠物名字" required />
          <select v-model="newPet.species" class="input" required>
            <option value="">选择物种</option>
            <option value="dog">狗狗</option>
            <option value="cat">猫咪</option>
            <option value="other">其他</option>
          </select>
          <input v-model="newPet.breed" class="input" placeholder="品种（选填）" />
          <select v-model="newPet.gender" class="input">
            <option value="">选择性别</option>
            <option value="male">公</option>
            <option value="female">母</option>
          </select>
          <input v-model="newPet.birthday" type="date" class="input" placeholder="生日" />
          <div class="dialog-actions">
            <button type="button" @click="showAddDialog = false" class="btn">取消</button>
            <button type="submit" class="btn btn-primary">添加</button>
          </div>
        </form>
      </div>
    </div>

    <!-- 编辑宠物对话框 -->
    <div v-if="showEditDialog" class="dialog-overlay" @click="showEditDialog = false">
      <div class="dialog card" @click.stop>
        <h2>编辑宠物</h2>
        <form @submit.prevent="updatePet">
          <input v-model="editingPet.name" class="input" placeholder="宠物名字" required />
          <select v-model="editingPet.species" class="input" required>
            <option value="dog">狗狗</option>
            <option value="cat">猫咪</option>
            <option value="other">其他</option>
          </select>
          <input v-model="editingPet.breed" class="input" placeholder="品种（选填）" />
          <select v-model="editingPet.gender" class="input">
            <option value="male">公</option>
            <option value="female">母</option>
            <option value="">未知</option>
          </select>
          <input v-model="editingPet.birthday" type="date" class="input" placeholder="生日" />
          <div class="dialog-actions">
            <button type="button" @click="showEditDialog = false" class="btn">取消</button>
            <button type="submit" class="btn btn-primary">更新</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { petsAPI } from '../api'

const pets = ref([])
const showAddDialog = ref(false)
const showEditDialog = ref(false)
const editingPet = ref(null)
const newPet = ref({
  name: '',
  species: '',
  breed: '',
  gender: '',
  birthday: ''
})

const loadPets = async () => {
  try {
    const result = await petsAPI.list()
    pets.value = result.pets || result || []
  } catch (error) {
    console.error('加载宠物列表失败:', error)
  }
}

const addPet = async () => {
  try {
    const result = await petsAPI.create(newPet.value)
    showAddDialog.value = false
    newPet.value = { name: '', species: '', breed: '', gender: '', birthday: '' }
    alert('添加宠物成功！')
    await loadPets()
  } catch (error) {
    console.error('添加宠物失败:', error)
    alert('添加宠物失败，请重试')
  }
}

const setPrimary = async (id) => {
  try {
    await petsAPI.setPrimary(id)
    alert('设置成功！')
    await loadPets()
  } catch (error) {
    console.error('设置主宠物失败:', error)
    alert('设置失败，请重试')
  }
}

const editPet = (pet) => {
  editingPet.value = { ...pet }
  showEditDialog.value = true
}

const updatePet = async () => {
  try {
    await petsAPI.update(editingPet.value.id, editingPet.value)
    showEditDialog.value = false
    editingPet.value = null
    alert('更新宠物成功！')
    await loadPets()
  } catch (error) {
    console.error('更新宠物失败:', error)
    alert('更新宠物失败，请重试')
  }
}

const deletePet = async (id, name) => {
  if (confirm(`确定要删除宠物 "${name}" 吗？此操作不可恢复。`)) {
    try {
      await petsAPI.delete(id)
      alert('删除宠物成功！')
      await loadPets()
    } catch (error) {
      console.error('删除宠物失败:', error)
      alert('删除宠物失败，请重试')
    }
  }
}

onMounted(() => {
  loadPets()
})
</script>

<style scoped>
.pets-page {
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

.pet-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.pet-info {
  display: flex;
  gap: 16px;
  align-items: center;
}

.pet-avatar {
  font-size: 48px;
}

.pet-details h3 {
  margin: 0 0 8px 0;
}

.pet-details p {
  margin: 4px 0;
  color: #666;
  font-size: 14px;
}

.pet-actions {
  display: flex;
  gap: 8px;
  align-items: center;
  flex-wrap: wrap;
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

.badge {
  padding: 6px 12px;
  background: #4ECDC4;
  color: white;
  border-radius: 6px;
  font-size: 14px;
}

.btn-edit {
  background: #FFA500 !important;
}

.btn-delete {
  background: #FF6B6B !important;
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
