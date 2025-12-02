<template>
  <view class="health-page">
    <!-- 宠物档案 -->
    <view class="section">
      <text class="section-title">宠物档案</text>
      <view class="card pet-profile" v-if="currentPet">
        <view class="profile-row">
          <text class="label">名字</text>
          <text class="value">{{ currentPet.name }}</text>
        </view>
        <view class="profile-row">
          <text class="label">类型</text>
          <text class="value">{{ formatSpecies(currentPet.species) }}</text>
        </view>
        <view class="profile-row">
          <text class="label">品种</text>
          <text class="value">{{ currentPet.breed || '未知' }}</text>
        </view>
        <view class="profile-row">
          <text class="label">性别</text>
          <text class="value">{{ formatGender(currentPet.gender) }}</text>
        </view>
        <view class="profile-row">
          <text class="label">生日</text>
          <text class="value">{{ currentPet.birthday || '未设置' }}</text>
        </view>
        <view class="profile-row">
          <text class="label">体重</text>
          <text class="value">{{ currentPet.weight ? currentPet.weight + 'kg' : '未记录' }}</text>
        </view>
        <button class="btn-edit" @click="editPet">编辑档案</button>
      </view>
      <view class="card" v-else>
        <view class="empty-state">
          <text class="icon">📋</text>
          <text class="text">请先添加宠物</text>
        </view>
      </view>
    </view>
    
    <!-- 健康记录 -->
    <view class="section">
      <view class="section-header">
        <text class="section-title">健康记录</text>
        <text class="btn-text" @click="showAddRecord = true" v-if="currentPet">+ 添加</text>
      </view>
      
      <view class="timeline" v-if="records.length > 0">
        <view class="timeline-item" v-for="record in records" :key="record.id">
          <view class="timeline-dot" :class="record.type"></view>
          <view class="timeline-content card">
            <view class="record-header">
              <text class="record-type">{{ formatRecordType(record.type) }}</text>
              <text class="record-date">{{ record.record_date }}</text>
            </view>
            <text class="record-title">{{ record.title }}</text>
            <text class="record-hospital" v-if="record.hospital_name">📍 {{ record.hospital_name }}</text>
            <text class="record-desc" v-if="record.description">{{ record.description }}</text>
          </view>
        </view>
      </view>
      
      <view class="card" v-else>
        <view class="empty-state small">
          <text class="icon">🏥</text>
          <text class="text">暂无健康记录</text>
        </view>
      </view>
    </view>
    
    <!-- AI计划库 -->
    <view class="section">
      <view class="section-header">
        <text class="section-title">AI计划库</text>
        <text class="btn-text" @click="showCreatePlan = true" v-if="currentPet">+ 创建</text>
      </view>
      
      <view v-if="plans.length > 0">
        <view class="card plan-card" v-for="plan in plans" :key="plan.id">
          <view class="plan-header">
            <view class="plan-type-tag">{{ formatPlanType(plan.type) }}</view>
            <text class="plan-status">{{ formatPlanStatus(plan.status) }}</text>
          </view>
          <text class="plan-title">{{ plan.title }}</text>
          <view class="plan-progress">
            <view class="progress-bar">
              <view class="progress-fill" :style="{ width: plan.progress + '%' }"></view>
            </view>
            <text class="progress-text">{{ plan.progress }}%</text>
          </view>
          <text class="plan-duration">{{ plan.start_date }} ~ {{ plan.end_date }}</text>
        </view>
      </view>
      
      <view class="card" v-else>
        <view class="empty-state small">
          <text class="icon">📝</text>
          <text class="text">暂无进行中的计划</text>
        </view>
      </view>
    </view>
    
    <!-- 添加健康记录弹窗 -->
    <view class="modal" v-if="showAddRecord">
      <view class="modal-mask" @click="showAddRecord = false"></view>
      <view class="modal-content">
        <view class="modal-header">
          <text class="modal-title">添加健康记录</text>
          <text class="modal-close" @click="showAddRecord = false">×</text>
        </view>
        <view class="modal-body">
          <view class="form-item">
            <text class="label">记录类型</text>
            <picker :range="recordTypes" range-key="label" @change="onRecordTypeChange">
              <view class="picker">{{ recordTypes[newRecord.typeIndex].label }}</view>
            </picker>
          </view>
          <view class="form-item">
            <text class="label">标题</text>
            <input v-model="newRecord.title" placeholder="如：年度体检" class="input" />
          </view>
          <view class="form-item">
            <text class="label">日期</text>
            <picker mode="date" @change="onDateChange">
              <view class="picker">{{ newRecord.date || '选择日期' }}</view>
            </picker>
          </view>
          <view class="form-item">
            <text class="label">医院名称（选填）</text>
            <input v-model="newRecord.hospital" placeholder="如：XX宠物医院" class="input" />
          </view>
          <view class="form-item">
            <text class="label">描述（选填）</text>
            <textarea v-model="newRecord.description" placeholder="记录详细情况..." class="textarea"></textarea>
          </view>
          <button class="btn-primary" @click="addRecord">保存记录</button>
        </view>
      </view>
    </view>
    
    <!-- 创建计划弹窗 -->
    <view class="modal" v-if="showCreatePlan">
      <view class="modal-mask" @click="showCreatePlan = false"></view>
      <view class="modal-content">
        <view class="modal-header">
          <text class="modal-title">创建AI计划</text>
          <text class="modal-close" @click="showCreatePlan = false">×</text>
        </view>
        <view class="modal-body">
          <view class="form-item">
            <text class="label">计划类型</text>
            <view class="plan-type-grid">
              <view 
                v-for="(type, index) in planTypes" 
                :key="type.value"
                :class="['type-item', { active: newPlan.typeIndex === index }]"
                @click="newPlan.typeIndex = index"
              >
                <text class="type-icon">{{ type.icon }}</text>
                <text class="type-label">{{ type.label }}</text>
              </view>
            </view>
          </view>
          <view class="form-item">
            <text class="label">计划周期（天）</text>
            <picker :range="durationOptions" @change="onDurationChange">
              <view class="picker">{{ durationOptions[newPlan.durationIndex] }} 天</view>
            </picker>
          </view>
          <view class="form-item">
            <text class="label">目标（选填）</text>
            <input v-model="newPlan.goals" placeholder="如：减重2kg、改善挑食" class="input" />
          </view>
          <view class="form-item">
            <text class="label">备注（选填）</text>
            <textarea v-model="newPlan.notes" placeholder="记录宠物忌口、习惯等..." class="textarea"></textarea>
          </view>
          <button class="btn-primary" :loading="generating" @click="createPlan">
            {{ generating ? 'AI生成中...' : '生成计划' }}
          </button>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { mapState, mapGetters } from 'vuex'
import { getHealthRecords, createHealthRecord } from '@/api/health.js'
import { getPlans, generatePlan } from '@/api/plans.js'

export default {
  data() {
    return {
      records: [],
      plans: [],
      showAddRecord: false,
      showCreatePlan: false,
      generating: false,
      recordTypes: [
        { value: 'vaccine', label: '疫苗接种' },
        { value: 'checkup', label: '体检检查' },
        { value: 'illness', label: '疾病治疗' },
        { value: 'surgery', label: '手术记录' }
      ],
      planTypes: [
        { value: 'diet', label: '饮食计划', icon: '🍖' },
        { value: 'training', label: '训练计划', icon: '🏃' },
        { value: 'recovery', label: '康复计划', icon: '💊' },
        { value: 'medication', label: '用药计划', icon: '💉' }
      ],
      durationOptions: [7, 14, 21, 30],
      newRecord: {
        typeIndex: 0,
        title: '',
        date: '',
        hospital: '',
        description: ''
      },
      newPlan: {
        typeIndex: 0,
        durationIndex: 0,
        goals: '',
        notes: ''
      }
    }
  },
  computed: {
    ...mapState(['currentPet']),
    ...mapGetters(['currentPetId'])
  },
  onShow() {
    this.loadData()
  },
  methods: {
    async loadData() {
      if (this.currentPetId) {
        await Promise.all([
          this.loadRecords(),
          this.loadPlans()
        ])
      }
    },
    
    async loadRecords() {
      try {
        const res = await getHealthRecords(this.currentPetId)
        this.records = res.records || []
      } catch (e) {
        console.error(e)
      }
    },
    
    async loadPlans() {
      try {
        const res = await getPlans(this.currentPetId, 'active')
        this.plans = res.plans || []
      } catch (e) {
        console.error(e)
      }
    },
    
    formatSpecies(species) {
      return { dog: '狗狗', cat: '猫咪', other: '其他' }[species] || '宠物'
    },
    
    formatGender(gender) {
      return { male: '男孩', female: '女孩', unknown: '未知' }[gender] || '未知'
    },
    
    formatRecordType(type) {
      return { vaccine: '疫苗', checkup: '体检', illness: '治疗', surgery: '手术' }[type] || type
    },
    
    formatPlanType(type) {
      return { diet: '饮食', training: '训练', recovery: '康复', medication: '用药', custom: '自定义' }[type] || type
    },
    
    formatPlanStatus(status) {
      return { active: '进行中', completed: '已完成', cancelled: '已取消' }[status] || status
    },
    
    editPet() {
      uni.showToast({ title: '编辑功能开发中', icon: 'none' })
    },
    
    onRecordTypeChange(e) {
      this.newRecord.typeIndex = e.detail.value
    },
    
    onDateChange(e) {
      this.newRecord.date = e.detail.value
    },
    
    onDurationChange(e) {
      this.newPlan.durationIndex = e.detail.value
    },
    
    async addRecord() {
      if (!this.newRecord.title || !this.newRecord.date) {
        uni.showToast({ title: '请填写必填项', icon: 'none' })
        return
      }
      
      try {
        await createHealthRecord(this.currentPetId, {
          type: this.recordTypes[this.newRecord.typeIndex].value,
          title: this.newRecord.title,
          record_date: this.newRecord.date,
          hospital_name: this.newRecord.hospital || null,
          description: this.newRecord.description || null
        })
        uni.showToast({ title: '添加成功', icon: 'success' })
        this.showAddRecord = false
        this.newRecord = { typeIndex: 0, title: '', date: '', hospital: '', description: '' }
        this.loadRecords()
      } catch (e) {
        console.error(e)
      }
    },
    
    async createPlan() {
      this.generating = true
      try {
        const goals = this.newPlan.goals ? this.newPlan.goals.split(/[,，、]/) : []
        await generatePlan(this.currentPetId, {
          type: this.planTypes[this.newPlan.typeIndex].value,
          duration_days: this.durationOptions[this.newPlan.durationIndex],
          goals: goals,
          notes: this.newPlan.notes || null
        })
        uni.showToast({ title: '计划创建成功', icon: 'success' })
        this.showCreatePlan = false
        this.newPlan = { typeIndex: 0, durationIndex: 0, goals: '', notes: '' }
        this.loadPlans()
      } catch (e) {
        console.error(e)
      } finally {
        this.generating = false
      }
    }
  }
}
</script>

<style scoped>
.health-page {
  padding: 24rpx;
  padding-bottom: 120rpx;
}

.section {
  margin-bottom: 32rpx;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24rpx;
}

.btn-text {
  color: #FF8C00;
  font-size: 28rpx;
}

.pet-profile .profile-row {
  display: flex;
  justify-content: space-between;
  padding: 20rpx 0;
  border-bottom: 1rpx solid #EEEEEE;
}

.pet-profile .profile-row:last-of-type {
  border-bottom: none;
}

.pet-profile .label {
  color: #999999;
  font-size: 28rpx;
}

.pet-profile .value {
  color: #333333;
  font-size: 28rpx;
}

.btn-edit {
  margin-top: 24rpx;
  background: transparent;
  color: #FF8C00;
  border: 1rpx solid #FF8C00;
  border-radius: 8rpx;
  height: 72rpx;
  line-height: 72rpx;
  font-size: 28rpx;
}

.timeline {
  position: relative;
  padding-left: 32rpx;
}

.timeline::before {
  content: '';
  position: absolute;
  left: 8rpx;
  top: 24rpx;
  bottom: 24rpx;
  width: 2rpx;
  background: #EEEEEE;
}

.timeline-item {
  position: relative;
  margin-bottom: 24rpx;
}

.timeline-dot {
  position: absolute;
  left: -32rpx;
  top: 24rpx;
  width: 16rpx;
  height: 16rpx;
  border-radius: 50%;
  background: #FF8C00;
}

.timeline-dot.vaccine { background: #4CD964; }
.timeline-dot.checkup { background: #5AC8FA; }
.timeline-dot.illness { background: #FF9500; }
.timeline-dot.surgery { background: #FF3B30; }

.record-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 12rpx;
}

.record-type {
  color: #FF8C00;
  font-size: 24rpx;
  background: rgba(255, 140, 0, 0.1);
  padding: 4rpx 12rpx;
  border-radius: 8rpx;
}

.record-date {
  color: #999999;
  font-size: 24rpx;
}

.record-title {
  font-size: 30rpx;
  color: #333333;
  font-weight: 500;
  display: block;
  margin-bottom: 8rpx;
}

.record-hospital, .record-desc {
  font-size: 26rpx;
  color: #666666;
  display: block;
  margin-top: 8rpx;
}

.plan-card {
  margin-bottom: 16rpx;
}

.plan-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16rpx;
}

.plan-type-tag {
  background: #FF8C00;
  color: #FFFFFF;
  padding: 8rpx 16rpx;
  border-radius: 8rpx;
  font-size: 24rpx;
}

.plan-status {
  color: #4CD964;
  font-size: 24rpx;
}

.plan-title {
  font-size: 32rpx;
  color: #333333;
  font-weight: 500;
  display: block;
  margin-bottom: 16rpx;
}

.plan-progress {
  display: flex;
  align-items: center;
  margin-bottom: 12rpx;
}

.progress-bar {
  flex: 1;
  height: 12rpx;
  background: #EEEEEE;
  border-radius: 6rpx;
  overflow: hidden;
  margin-right: 16rpx;
}

.progress-fill {
  height: 100%;
  background: #FF8C00;
  border-radius: 6rpx;
}

.progress-text {
  font-size: 24rpx;
  color: #FF8C00;
}

.plan-duration {
  font-size: 24rpx;
  color: #999999;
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

.modal-content {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background: #FFFFFF;
  border-radius: 24rpx 24rpx 0 0;
  max-height: 80vh;
  overflow-y: auto;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 32rpx;
  border-bottom: 1rpx solid #EEEEEE;
}

.modal-title {
  font-size: 36rpx;
  font-weight: 600;
}

.modal-close {
  font-size: 48rpx;
  color: #999999;
}

.modal-body {
  padding: 32rpx;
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

.textarea {
  width: 100%;
  height: 160rpx;
  background: #F5F5F5;
  border-radius: 12rpx;
  padding: 24rpx;
  font-size: 28rpx;
  box-sizing: border-box;
}

.plan-type-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 16rpx;
}

.type-item {
  width: calc(50% - 8rpx);
  padding: 24rpx;
  background: #F5F5F5;
  border-radius: 12rpx;
  text-align: center;
  border: 2rpx solid transparent;
}

.type-item.active {
  border-color: #FF8C00;
  background: rgba(255, 140, 0, 0.1);
}

.type-icon {
  font-size: 48rpx;
  display: block;
  margin-bottom: 8rpx;
}

.type-label {
  font-size: 28rpx;
  color: #333333;
}

.empty-state.small {
  padding: 40rpx;
}
</style>
