# 宠物AI管家 - MVP到完整版升级路线图

## 目录
1. [MVP版本功能清单](#1-mvp版本功能清单)
2. [完整版功能规划](#2-完整版功能规划)
3. [差距分析](#3-差距分析)
4. [后端升级计划](#4-后端升级计划)
5. [前端升级计划](#5-前端升级计划)
6. [AI模块升级计划](#6-ai模块升级计划)
7. [数据迁移策略](#7-数据迁移策略)
8. [开发时间线](#8-开发时间线)
9. [技术债务清理](#9-技术债务清理)

---

## 1. MVP版本功能清单

### 1.1 已实现功能

| 模块 | 功能 | 状态 |
|------|------|------|
| **认证** | 手机号注册/登录 | ✅ 完成 |
| **认证** | JWT Token认证 | ✅ 完成 |
| **宠物** | 宠物档案CRUD | ✅ 完成 |
| **宠物** | 多宠物管理 | ✅ 完成 |
| **宠物** | 主宠物设置 | ✅ 完成 |
| **任务** | 日常任务CRUD | ✅ 完成 |
| **任务** | 任务完成状态 | ✅ 完成 |
| **健康** | 健康记录CRUD | ✅ 完成 |
| **健康** | 记录类型分类 | ✅ 完成 |
| **计划** | AI计划生成 | ✅ 完成 |
| **计划** | 计划任务管理 | ✅ 完成 |
| **AI** | 基础对话 | ✅ 完成 |
| **AI** | 宠物上下文 | ✅ 完成 |
| **内容** | 文章列表/详情 | ✅ 完成 |

### 1.2 MVP技术限制

| 类别 | 当前状态 | 限制说明 |
|------|----------|----------|
| 数据库 | psycopg2 + run_in_executor | 阻塞式驱动，非原生异步 |
| AI调用 | 同步阻塞 | 无流式响应，用户等待时间长 |
| 缓存 | 无 | 所有请求直接查询数据库 |
| 文件存储 | 无 | 无图片上传功能 |
| 消息推送 | 无 | 无任务提醒通知 |
| 支付 | 无 | 无会员/订单系统 |
| 监控 | 无 | 无日志收集和性能监控 |

---

## 2. 完整版功能规划

### 2.1 核心功能扩展

#### 用户系统
- [ ] 微信/支付宝第三方登录
- [ ] 手机号验证码登录
- [ ] 用户头像上传
- [ ] 个人资料完善
- [ ] 账号安全设置（密码修改、账号注销）

#### 宠物管理
- [ ] 宠物头像上传
- [ ] 宠物相册
- [ ] 宠物成长记录
- [ ] 体重/身高趋势图表
- [ ] 宠物二维码名片

#### 智能任务
- [ ] 任务重复规则（每日/每周/自定义）
- [ ] 任务提醒推送
- [ ] 任务统计报表
- [ ] 任务模板库
- [ ] 家庭成员任务分配

#### 健康管理
- [ ] 疫苗提醒日历
- [ ] 体检报告OCR识别
- [ ] 健康数据可视化
- [ ] 异常指标预警
- [ ] 医院/医生评价

#### AI能力
- [ ] 流式对话响应
- [ ] 多轮对话记忆
- [ ] 图片识别（皮肤病、便便分析）
- [ ] 语音输入/输出
- [ ] AI预警系统（基于历史数据）
- [ ] 个性化推荐引擎

#### 社区功能
- [ ] 宠物圈动态
- [ ] 话题讨论
- [ ] 宠物好友
- [ ] 同城活动
- [ ] 达人认证

#### 电商服务
- [ ] 商品推荐
- [ ] 购物车/订单
- [ ] 支付集成
- [ ] 会员体系
- [ ] 优惠券系统

#### 本地服务
- [ ] 附近宠物医院
- [ ] 美容/寄养预约
- [ ] 服务评价系统
- [ ] LBS定位

### 2.2 技术架构升级

#### 后端架构
- [ ] 微服务拆分
- [ ] 消息队列（Celery/RabbitMQ）
- [ ] 分布式缓存（Redis）
- [ ] 对象存储（OSS/S3）
- [ ] 搜索引擎（Elasticsearch）
- [ ] API网关
- [ ] 服务注册/发现

#### 前端架构
- [ ] 组件库封装
- [ ] 主题定制系统
- [ ] 离线缓存
- [ ] 骨架屏优化
- [ ] 性能监控SDK

#### AI架构
- [ ] Agent工作流
- [ ] RAG知识库
- [ ] 模型微调
- [ ] A/B测试框架
- [ ] 成本监控

---

## 3. 差距分析

### 3.1 功能差距矩阵

| 功能领域 | MVP完成度 | 完整版目标 | 差距 |
|----------|-----------|------------|------|
| 用户系统 | 30% | 100% | 第三方登录、验证码、头像 |
| 宠物管理 | 60% | 100% | 相册、成长记录、图表 |
| 任务系统 | 50% | 100% | 重复规则、推送、统计 |
| 健康管理 | 40% | 100% | 提醒、OCR、可视化 |
| AI能力 | 30% | 100% | 流式、图片、语音、预警 |
| 社区功能 | 0% | 100% | 全部待开发 |
| 电商服务 | 0% | 100% | 全部待开发 |
| 本地服务 | 10% | 100% | LBS、预约、评价 |

### 3.2 技术债务清单

| 类别 | 问题描述 | 优先级 | 估时 |
|------|----------|--------|------|
| 数据库 | psycopg2阻塞调用 | P1 | 2天 |
| AI | 无流式响应 | P1 | 3天 |
| 缓存 | 无Redis缓存层 | P1 | 2天 |
| 安全 | 无请求限流 | P2 | 1天 |
| 监控 | 无日志/APM | P2 | 2天 |
| 测试 | 无自动化测试 | P2 | 5天 |
| 文档 | API文档不完整 | P3 | 1天 |

---

## 4. 后端升级计划

### 4.1 第一阶段：基础设施升级 (2周)

#### 4.1.1 数据库层升级
```
当前: psycopg2 (同步) + run_in_executor
目标: SQLAlchemy 2.0 (async) + asyncpg

步骤:
1. 安装 sqlalchemy[asyncio] asyncpg
2. 创建 SQLAlchemy 模型定义
3. 重写 database.py 为原生异步
4. 添加连接池配置
5. 迁移测试验证
```

**代码示例 - 异步数据库配置:**
```python
# database_async.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

DATABASE_URL = "postgresql+asyncpg://user:pass@localhost/pet_butler"

engine = create_async_engine(DATABASE_URL, pool_size=20, max_overflow=10)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
```

#### 4.1.2 缓存层添加
```
目标: Redis缓存热点数据

缓存策略:
- 用户信息: 缓存1小时
- 宠物档案: 缓存30分钟
- 文章列表: 缓存10分钟
- AI对话历史: 缓存24小时
```

**代码示例 - Redis缓存装饰器:**
```python
# cache.py
import redis.asyncio as redis
import json
from functools import wraps

redis_client = redis.from_url("redis://localhost:6379")

def cache(expire=300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            key = f"{func.__name__}:{hash(str(args) + str(kwargs))}"
            cached = await redis_client.get(key)
            if cached:
                return json.loads(cached)
            result = await func(*args, **kwargs)
            await redis_client.setex(key, expire, json.dumps(result, default=str))
            return result
        return wrapper
    return decorator
```

#### 4.1.3 请求限流
```python
# middleware/rate_limit.py
from fastapi import Request, HTTPException
from redis.asyncio import Redis

async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    key = f"rate_limit:{client_ip}"
    
    redis = request.app.state.redis
    count = await redis.incr(key)
    if count == 1:
        await redis.expire(key, 60)  # 1分钟窗口
    
    if count > 100:  # 每分钟100次
        raise HTTPException(429, "请求过于频繁")
    
    return await call_next(request)
```

### 4.2 第二阶段：功能扩展 (3周)

#### 4.2.1 文件存储服务
```python
# services/storage.py
import boto3
from botocore.config import Config

class StorageService:
    def __init__(self):
        self.s3 = boto3.client(
            's3',
            endpoint_url='https://oss-cn-hangzhou.aliyuncs.com',
            aws_access_key_id=settings.OSS_ACCESS_KEY,
            aws_secret_access_key=settings.OSS_SECRET_KEY
        )
        self.bucket = settings.OSS_BUCKET
    
    async def upload_image(self, file, folder: str) -> str:
        filename = f"{folder}/{uuid4()}.{file.filename.split('.')[-1]}"
        await asyncio.to_thread(
            self.s3.upload_fileobj, file.file, self.bucket, filename
        )
        return f"https://{self.bucket}.oss-cn-hangzhou.aliyuncs.com/{filename}"
```

#### 4.2.2 消息推送服务
```python
# services/push.py
class PushService:
    async def send_task_reminder(self, user_id: str, task: dict):
        # 微信小程序订阅消息
        await self.send_wechat_template(user_id, {
            "template_id": "TASK_REMINDER",
            "data": {
                "thing1": {"value": task['title']},
                "time2": {"value": task['scheduled_time']}
            }
        })
    
    async def send_vaccine_reminder(self, user_id: str, pet_name: str, vaccine: str):
        # 发送疫苗提醒
        pass
```

#### 4.2.3 定时任务调度
```python
# tasks/scheduler.py
from celery import Celery
from celery.schedules import crontab

celery = Celery('pet_butler', broker='redis://localhost:6379/1')

celery.conf.beat_schedule = {
    'send-daily-reminders': {
        'task': 'tasks.send_daily_reminders',
        'schedule': crontab(hour=8, minute=0),
    },
    'check-vaccine-due': {
        'task': 'tasks.check_vaccine_due',
        'schedule': crontab(hour=9, minute=0),
    },
    'generate-weekly-report': {
        'task': 'tasks.generate_weekly_report',
        'schedule': crontab(day_of_week=0, hour=10),
    },
}

@celery.task
def send_daily_reminders():
    # 发送每日任务提醒
    pass
```

### 4.3 第三阶段：微服务拆分 (4周)

#### 服务拆分规划
```
┌─────────────────────────────────────────────────────┐
│                    API Gateway                       │
│               (Kong / Traefik)                       │
└──────────┬──────────┬──────────┬──────────┬─────────┘
           │          │          │          │
    ┌──────▼───┐ ┌────▼────┐ ┌───▼───┐ ┌────▼────┐
    │ 用户服务  │ │ 宠物服务 │ │AI服务 │ │ 内容服务 │
    │ user-svc │ │ pet-svc │ │ai-svc │ │content- │
    └────┬─────┘ └────┬────┘ └───┬───┘ └────┬────┘
         │           │          │          │
    ┌────▼─────────────────────────────────▼────┐
    │              消息队列 (RabbitMQ)            │
    └───────────────────────────────────────────┘
```

#### 服务通信协议
```protobuf
// proto/pet.proto
syntax = "proto3";

service PetService {
  rpc GetPet(GetPetRequest) returns (Pet);
  rpc CreatePet(CreatePetRequest) returns (Pet);
  rpc UpdatePet(UpdatePetRequest) returns (Pet);
}

message Pet {
  string id = 1;
  string user_id = 2;
  string name = 3;
  string species = 4;
  string breed = 5;
}
```

---

## 5. 前端升级计划

### 5.1 第一阶段：体验优化 (2周)

#### 5.1.1 组件库封装
```
目标: 抽取通用组件，统一设计语言

components/
├── ui/
│   ├── PetCard.vue          # 宠物卡片
│   ├── TaskItem.vue         # 任务条目
│   ├── HealthTimeline.vue   # 健康时间线
│   ├── PlanProgress.vue     # 计划进度
│   ├── EmptyState.vue       # 空状态
│   └── LoadingSpinner.vue   # 加载动画
├── form/
│   ├── DatePicker.vue       # 日期选择
│   ├── TimePicker.vue       # 时间选择
│   ├── ImageUploader.vue    # 图片上传
│   └── FormField.vue        # 表单字段
└── feedback/
    ├── Toast.vue            # 轻提示
    ├── Modal.vue            # 弹窗
    └── ActionSheet.vue      # 操作菜单
```

#### 5.1.2 状态管理升级
```javascript
// store/modules/pet.js (Vuex -> Pinia)
import { defineStore } from 'pinia'
import { getPets, createPet, updatePet } from '@/api/pets'

export const usePetStore = defineStore('pet', {
  state: () => ({
    pets: [],
    currentPet: null,
    loading: false
  }),
  
  getters: {
    primaryPet: (state) => state.pets.find(p => p.is_primary),
    petById: (state) => (id) => state.pets.find(p => p.id === id)
  },
  
  actions: {
    async fetchPets() {
      this.loading = true
      try {
        const { pets } = await getPets()
        this.pets = pets
        if (!this.currentPet && pets.length) {
          this.currentPet = this.primaryPet || pets[0]
        }
      } finally {
        this.loading = false
      }
    },
    
    async addPet(data) {
      const { pet } = await createPet(data)
      this.pets.push(pet)
      return pet
    }
  }
})
```

#### 5.1.3 离线缓存策略
```javascript
// utils/offline.js
const CACHE_KEYS = {
  USER: 'cache_user',
  PETS: 'cache_pets',
  TASKS: 'cache_tasks_',
  ARTICLES: 'cache_articles'
}

export const offlineCache = {
  async getPets() {
    const cached = uni.getStorageSync(CACHE_KEYS.PETS)
    if (cached && Date.now() - cached.timestamp < 30 * 60 * 1000) {
      return cached.data
    }
    return null
  },
  
  async setPets(pets) {
    uni.setStorageSync(CACHE_KEYS.PETS, {
      data: pets,
      timestamp: Date.now()
    })
  },
  
  async getTasks(petId, date) {
    const key = `${CACHE_KEYS.TASKS}${petId}_${date}`
    const cached = uni.getStorageSync(key)
    if (cached && Date.now() - cached.timestamp < 5 * 60 * 1000) {
      return cached.data
    }
    return null
  }
}
```

### 5.2 第二阶段：功能完善 (3周)

#### 5.2.1 图片上传组件
```vue
<!-- components/ImageUploader.vue -->
<template>
  <view class="uploader">
    <view class="preview" v-for="(img, index) in images" :key="index">
      <image :src="img.url" mode="aspectFill" />
      <view class="delete" @click="removeImage(index)">×</view>
    </view>
    <view class="add-btn" v-if="images.length < maxCount" @click="chooseImage">
      <text class="icon">+</text>
      <text class="text">添加图片</text>
    </view>
  </view>
</template>

<script>
export default {
  props: {
    maxCount: { type: Number, default: 9 },
    uploadUrl: { type: String, required: true }
  },
  data() {
    return { images: [] }
  },
  methods: {
    async chooseImage() {
      const res = await uni.chooseImage({
        count: this.maxCount - this.images.length,
        sizeType: ['compressed']
      })
      
      for (const path of res.tempFilePaths) {
        await this.uploadImage(path)
      }
    },
    
    async uploadImage(path) {
      uni.showLoading({ title: '上传中...' })
      try {
        const res = await uni.uploadFile({
          url: this.uploadUrl,
          filePath: path,
          name: 'file',
          header: { Authorization: `Bearer ${uni.getStorageSync('token')}` }
        })
        const data = JSON.parse(res.data)
        this.images.push({ url: data.url })
        this.$emit('change', this.images)
      } finally {
        uni.hideLoading()
      }
    }
  }
}
</script>
```

#### 5.2.2 图表可视化
```vue
<!-- components/WeightChart.vue -->
<template>
  <view class="chart-container">
    <canvas canvas-id="weightChart" class="chart"></canvas>
  </view>
</template>

<script>
import uCharts from '@/utils/u-charts.js'

export default {
  props: {
    data: { type: Array, required: true }
  },
  mounted() {
    this.drawChart()
  },
  methods: {
    drawChart() {
      new uCharts({
        $bindbindbindbindbindbindThis bindbindBindnbindbindBindBindBindBindBind bindThis bindThis bindThis bindThis  bindThisBindThisthis,bindthis,bindThisBindBindThisBindBindBindThisBindBindThisBindThisBindThisBindThisBindThisBindThisBindThisbindBindThis: canvasId: 'weightChart',
        type: 'line',bindThisBindThisbindThisbindThisBindThisBindThis
        bindThisbindThisbindThisBindThisBindThisBindThisBindThisBindThis categories: this.data.map(d => d.date),
        series: [{
          name: '体重(kg)',
bindThisbindThisbindThisBindThisBindThisBindThisBindThisBindThis          data: this.data.map(d => d.weight)
        }],
        bindThisbindThisbindThisBindThisBindThisBindThisBindThisBindThis bindThisbindThisbindThisBindThisBindThisBindThisBindThisBindThisextra: {bindThisbindThisbindThisBindThisBindThisBindThisBindThisBindThis
          line: { type: 'curve' }
        }
      })
    }
  }
}
</script>
```

### 5.3 第三阶段：多端适配 (2周)

#### 平台差异处理
```javascript
// utils/platform.js
export const platform = {
  isH5: process.env.VUE_APP_PLATFORM === 'h5',
  isMP: process.env.VUE_APP_PLATFORM === 'mp-weixin',
  isApp: process.env.VUE_APP_PLATFORM === 'app',
  
  // 平台特定功能
  async scanCode() {
    if (this.isH5) {
      // H5使用第三方扫码库
      return await h5Scanner.scan()
    } else {
      // 小程序/App使用原生API
      const res = await uni.scanCode({ scanType: ['qrCode'] })
      return res.result
    }
  },
  
  async getLocation() {
    if (this.isH5) {
      return await this.getH5Location()
    } else {
      const res = await uni.getLocation({ type: 'gcj02' })
      return { lat: res.latitude, lng: res.longitude }
    }
  }
}
```

---

## 6. AI模块升级计划

### 6.1 第一阶段：体验优化 (2周)

#### 6.1.1 流式响应实现
```python
# ai/chains/stream_chat_chain.py
from langchain.callbacks import AsyncIteratorCallbackHandler
from fastapi.responses import StreamingResponse

class StreamChatChain:
    async def stream_chat(self, message: str, pet: dict):
        callback = AsyncIteratorCallbackHandler()
        
        task = asyncio.create_task(
            self.llm.agenerate(
                [self._build_messages(message, pet)],
                callbacks=[callback]
            )
        )
        
        async for token in callback.aiter():
            yield f"data: {json.dumps({'token': token})}\n\n"
        
        await task
        yield "data: [DONE]\n\n"

# API端点
@router.post("/ai/chat/stream")
async def stream_chat(request: ChatRequest):
    async def generate():
        async for chunk in stream_chain.stream_chat(
            request.message, 
            await get_pet(request.pet_id)
        ):
            yield chunk
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream"
    )
```

**前端流式接收:**
```javascript
// api/ai.js
export async function streamChat(petId, message, onToken) {
  const response = await fetch(`${BASE_URL}/ai/chat/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${getToken()}`
    },
    body: JSON.stringify({ pet_id: petId, message })
  })
  
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  
  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    
    const text = decoder.decode(value)
    const lines = text.split('\n')
    
    for (const line of lines) {
      if (line.startsWith('data: ') && line !== 'data: [DONE]') {
        const data = JSON.parse(line.slice(6))
        onToken(data.token)
      }
    }
  }
}
```

#### 6.1.2 对话历史持久化
```python
# services/chat_history.py
class ChatHistoryService:
    def __init__(self, redis: Redis):
        self.redis = redis
        self.max_history = 20
        self.expire_time = 86400 * 7  # 7天
    
    async def add_message(self, user_id: str, pet_id: str, role: str, content: str):
        key = f"chat:{user_id}:{pet_id}"
        message = {
            "role": role,
            "content": content,
            "timestamp": datetime.now().isoformat()
        }
        await self.redis.lpush(key, json.dumps(message))
        await self.redis.ltrim(key, 0, self.max_history - 1)
        await self.redis.expire(key, self.expire_time)
    
    async def get_history(self, user_id: str, pet_id: str, limit: int = 10):
        key = f"chat:{user_id}:{pet_id}"
        messages = await self.redis.lrange(key, 0, limit - 1)
        return [json.loads(m) for m in reversed(messages)]
```

### 6.2 第二阶段：能力扩展 (4周)

#### 6.2.1 图片识别集成
```python
# ai/vision/skin_analyzer.py
from langchain.chat_models import ChatOpenAI
from langchain.schema import HumanMessage

class SkinAnalyzer:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4-vision-preview")
    
    async def analyze(self, image_url: str, pet: dict) -> dict:
        prompt = f"""
        你是一位专业的宠物皮肤科医生。请分析这张{pet['species']}的皮肤照片。
        
        请按以下格式返回JSON:
        {{
            "condition": "皮肤状况描述",
            "possible_issues": ["可能的问题1", "可能的问题2"],
            "severity": "low/medium/high",
            "recommendations": ["建议1", "建议2"],
            "need_vet": true/false
        }}
        """
        
        response = await self.llm.ainvoke([
            HumanMessage(content=[
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": image_url}}
            ])
        ])
        
        return self._parse_response(response.content)
```

#### 6.2.2 RAG知识库
```python
# ai/rag/knowledge_base.py
from langchain.embeddings import OpenAIEmbeddings
from langchain.vectorstores import Chroma
from langchain.text_splitter import RecursiveCharacterTextSplitter

class PetKnowledgeBase:
    def __init__(self):
        self.embeddings = OpenAIEmbeddings()
        self.vectorstore = Chroma(
            collection_name="pet_knowledge",
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )
    
    async def add_documents(self, documents: list):
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )
        chunks = splitter.split_documents(documents)
        await self.vectorstore.aadd_documents(chunks)
    
    async def search(self, query: str, k: int = 5) -> list:
        results = await self.vectorstore.asimilarity_search(query, k=k)
        return results

# 在对话中使用
class RAGChatChain:
    async def chat_with_knowledge(self, message: str, pet: dict):
        # 1. 检索相关知识
        docs = await self.knowledge_base.search(message)
        context = "\n".join([d.page_content for d in docs])
        
        # 2. 增强提示词
        enhanced_prompt = f"""
        参考以下专业知识回答用户问题：
        {context}
        
        用户问题：{message}
        """
        
        # 3. 生成回答
        return await self.chat(enhanced_prompt, pet)
```

#### 6.2.3 AI预警系统
```python
# ai/alerts/health_monitor.py
class HealthAlertSystem:
    def __init__(self, llm, db):
        self.llm = llm
        self.db = db
    
    async def analyze_health_trends(self, pet_id: str) -> list:
        # 获取历史数据
        health_records = await self.db.get_health_records(pet_id, limit=50)
        weight_history = await self.db.get_weight_history(pet_id)
        task_completion = await self.db.get_task_completion_rate(pet_id)
        
        # AI分析
        analysis_prompt = f"""
        分析以下宠物健康数据，识别潜在风险：
        
        健康记录: {json.dumps(health_records)}
        体重趋势: {json.dumps(weight_history)}
        任务完成率: {task_completion}%
        
        请返回JSON格式的预警列表：
        [
            {{
                "type": "weight_change/vaccine_due/behavior_change/...",
                "severity": "info/warning/critical",
                "title": "预警标题",
                "description": "详细描述",
                "action": "建议采取的行动"
            }}
        ]
        """
        
        response = await self.llm.ainvoke(analysis_prompt)
        return self._parse_alerts(response.content)
```

### 6.3 第三阶段：Agent工作流 (3周)

#### 6.3.1 多Agent协作
```python
# ai/agents/pet_butler_agent.py
from langgraph.graph import StateGraph, END
from typing import TypedDict, Annotated

class AgentState(TypedDict):
    messages: list
    pet_context: dict
    current_agent: str
    final_response: str

class PetButlerAgent:
    def __init__(self):
        self.graph = self._build_graph()
    
    def _build_graph(self):
        workflow = StateGraph(AgentState)
        
        # 添加节点
        workflow.add_node("router", self.route_query)
        workflow.add_node("health_agent", self.health_agent)
        workflow.add_node("nutrition_agent", self.nutrition_agent)
        workflow.add_node("behavior_agent", self.behavior_agent)
        workflow.add_node("general_agent", self.general_agent)
        
        # 添加边
        workflow.set_entry_point("router")
        workflow.add_conditional_edges(
            "router",
            self.select_agent,
            {
                "health": "health_agent",
                "nutrition": "nutrition_agent",
                "behavior": "behavior_agent",
                "general": "general_agent"
            }
        )
        
        for agent in ["health_agent", "nutrition_agent", "behavior_agent", "general_agent"]:
            workflow.add_edge(agent, END)
        
        return workflow.compile()
    
    async def route_query(self, state: AgentState) -> AgentState:
        # 分类用户意图
        classifier = await self.llm.ainvoke(
            f"将以下问题分类为 health/nutrition/behavior/general: {state['messages'][-1]}"
        )
        state["current_agent"] = classifier.content.strip()
        return state
    
    async def health_agent(self, state: AgentState) -> AgentState:
        # 健康专家回答
        response = await self.health_chain.chat(
            state["messages"][-1], 
            state["pet_context"]
        )
        state["final_response"] = response
        return state
```

---

## 7. 数据迁移策略

### 7.1 数据库迁移

#### 7.1.1 迁移工具选择
```
推荐: Alembic (SQLAlchemy生态)

优势:
- 版本控制
- 自动生成迁移脚本
- 支持回滚
- 团队协作友好
```

#### 7.1.2 迁移流程
```bash
# 1. 初始化Alembic
alembic init alembic

# 2. 配置数据库连接
# alembic/env.py

# 3. 创建迁移脚本
alembic revision --autogenerate -m "add user avatar"

# 4. 执行迁移
alembic upgrade head

# 5. 回滚(如果需要)
alembic downgrade -1
```

#### 7.1.3 新增字段迁移示例
```python
# alembic/versions/xxxx_add_user_avatar.py
from alembic import op
import sqlalchemy as sa

def upgrade():
    op.add_column('users', sa.Column('avatar_url', sa.String(500)))
    op.add_column('users', sa.Column('wechat_openid', sa.String(100)))
    op.create_index('idx_users_wechat', 'users', ['wechat_openid'])

def downgrade():
    op.drop_index('idx_users_wechat')
    op.drop_column('users', 'wechat_openid')
    op.drop_column('users', 'avatar_url')
```

### 7.2 数据迁移脚本

#### 7.2.1 用户数据迁移
```python
# scripts/migrate_users.py
async def migrate_user_data():
    """迁移用户数据到新表结构"""
    
    async with old_db.connect() as old_conn:
        users = await old_conn.fetch("SELECT * FROM users")
    
    async with new_db.connect() as new_conn:
        for user in users:
            await new_conn.execute("""
                INSERT INTO users_new (id, phone, password_hash, nickname, avatar_url, created_at)
                VALUES ($1, $2, $3, $4, $5, $6)
                ON CONFLICT (id) DO UPDATE SET
                    nickname = EXCLUDED.nickname,
                    avatar_url = EXCLUDED.avatar_url
            """, user['id'], user['phone'], user['password_hash'], 
                user['nickname'], user.get('avatar_url'), user['created_at'])
    
    print(f"迁移完成: {len(users)} 用户")
```

### 7.3 零停机迁移策略

```
阶段1: 双写
- 新老数据库同时写入
- 读取仍从老库

阶段2: 切换读取
- 写入双写
- 读取从新库
- 监控数据一致性

阶段3: 停止老库写入
- 只写新库
- 老库保留备份

阶段4: 下线老库
- 确认无问题后下线
```

---

## 8. 开发时间线

### 8.1 整体规划 (16周)

```
Week 1-2:   基础设施升级 (数据库异步、缓存、限流)
Week 3-4:   前端体验优化 (组件库、状态管理、离线)
Week 5-6:   AI流式响应 + 对话持久化
Week 7-8:   文件存储 + 图片上传
Week 9-10:  消息推送 + 定时任务
Week 11-12: 图片识别 + RAG知识库
Week 13-14: Agent工作流 + 预警系统
Week 15-16: 测试 + 优化 + 发布
```

### 8.2 里程碑

| 里程碑 | 时间 | 交付内容 |
|--------|------|----------|
| M1 | Week 2 | 基础设施升级完成 |
| M2 | Week 4 | 前端体验优化完成 |
| M3 | Week 6 | AI流式对话上线 |
| M4 | Week 8 | 图片功能上线 |
| M5 | Week 10 | 推送系统上线 |
| M6 | Week 12 | AI图片识别上线 |
| M7 | Week 14 | Agent系统上线 |
| M8 | Week 16 | 完整版发布 |

### 8.3 资源需求

| 角色 | 人数 | 职责 |
|------|------|------|
| 后端工程师 | 2 | API开发、数据库、微服务 |
| 前端工程师 | 2 | UniApp开发、组件库 |
| AI工程师 | 1 | LangChain、模型调优 |
| 测试工程师 | 1 | 自动化测试、性能测试 |
| DevOps | 1 | 部署、监控、CI/CD |

---

## 9. 技术债务清理

### 9.1 代码质量

#### 9.1.1 类型检查
```python
# 添加类型注解
from pydantic import BaseModel
from typing import Optional, List

class PetCreate(BaseModel):
    name: str
    species: Literal["dog", "cat", "other"]
    breed: Optional[str] = None
    gender: Optional[Literal["male", "female", "unknown"]] = None
    birthday: Optional[date] = None
    weight: Optional[float] = Field(None, gt=0, lt=200)
```

#### 9.1.2 单元测试
```python
# tests/test_pets.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_pet(client: AsyncClient, auth_headers: dict):
    response = await client.post(
        "/api/pets",
        json={
            "name": "小白",
            "species": "dog",
            "breed": "金毛"
        },
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["pet"]["name"] == "小白"
    assert data["pet"]["species"] == "dog"
```

### 9.2 性能优化

#### 9.2.1 N+1查询优化
```python
# 优化前: N+1查询
async def get_plans_with_tasks(pet_id: str):
    plans = await db.fetch_all("SELECT * FROM plans WHERE pet_id = $1", pet_id)
    for plan in plans:
        plan["tasks"] = await db.fetch_all(
            "SELECT * FROM plan_tasks WHERE plan_id = $1", plan["id"]
        )  # N次查询!
    return plans

# 优化后: JOIN查询
async def get_plans_with_tasks_optimized(pet_id: str):
    query = """
        SELECT p.*, 
               json_agg(json_build_object(
                   'id', pt.id,
                   'title', pt.title,
                   'day_number', pt.day_number
               )) as tasks
        FROM plans p
        LEFT JOIN plan_tasks pt ON p.id = pt.plan_id
        WHERE p.pet_id = $1
        GROUP BY p.id
    """
    return await db.fetch_all(query, pet_id)
```

#### 9.2.2 索引优化
```sql
-- 高频查询索引
CREATE INDEX CONCURRENTLY idx_tasks_pet_date ON tasks(pet_id, task_date);
CREATE INDEX CONCURRENTLY idx_health_records_pet_date ON health_records(pet_id, record_date DESC);
CREATE INDEX CONCURRENTLY idx_plans_pet_status ON plans(pet_id, status) WHERE status = 'active';
```

### 9.3 安全加固

#### 9.3.1 输入验证
```python
# validators.py
import re
from pydantic import validator

class PhoneValidator:
    @validator('phone')
    def validate_phone(cls, v):
        if not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError('手机号格式不正确')
        return v

class SQLInjectionPrevention:
    @validator('*', pre=True)
    def prevent_sql_injection(cls, v):
        if isinstance(v, str):
            dangerous_patterns = ['--', ';', 'DROP', 'DELETE', 'UPDATE', 'INSERT']
            for pattern in dangerous_patterns:
                if pattern.upper() in v.upper():
                    raise ValueError('包含非法字符')
        return v
```

#### 9.3.2 日志脱敏
```python
# utils/logging.py
import re

class SensitiveDataFilter(logging.Filter):
    PATTERNS = [
        (r'password["\']?\s*[:=]\s*["\']?([^"\'\s]+)', 'password=***'),
        (r'token["\']?\s*[:=]\s*["\']?([^"\'\s]+)', 'token=***'),
        (r'1[3-9]\d{9}', '1**********'),
    ]
    
    def filter(self, record):
        message = record.getMessage()
        for pattern, replacement in self.PATTERNS:
            message = re.sub(pattern, replacement, message)
        record.msg = message
        return True
```

---

## 附录

### A. 技术选型对比

| 类别 | MVP方案 | 完整版方案 | 迁移难度 |
|------|---------|------------|----------|
| 数据库驱动 | psycopg2 | asyncpg | 中 |
| ORM | 无 | SQLAlchemy 2.0 | 高 |
| 缓存 | 无 | Redis | 低 |
| 消息队列 | 无 | Celery+RabbitMQ | 中 |
| 对象存储 | 无 | 阿里云OSS | 低 |
| AI框架 | LangChain | LangGraph | 中 |
| 状态管理 | Vuex | Pinia | 低 |

### B. 参考资源

- [FastAPI最佳实践](https://github.com/zhanymkanov/fastapi-best-practices)
- [LangChain文档](https://python.langchain.com/docs/)
- [UniApp官方文档](https://uniapp.dcloud.net.cn/)
- [SQLAlchemy 2.0迁移指南](https://docs.sqlalchemy.org/en/20/changelog/migration_20.html)

### C. 联系方式

如有问题，请联系开发团队。
