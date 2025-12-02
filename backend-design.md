# 宠物AI管家 - 后端设计文档

## 文档信息
- **项目名称**: 宠物AI管家 (Pet AI Butler)
- **版本**: v1.0
- **更新日期**: 2024-11-30
- **文档类型**: 后端技术设计与需求规格

---

## 目录
1. [系统架构概述](#1-系统架构概述)
2. [数据库设计](#2-数据库设计)
3. [API接口设计](#3-api接口设计)
4. [业务逻辑设计](#4-业务逻辑设计)
5. [认证与授权](#5-认证与授权)
6. [AI集成设计](#6-ai集成设计)
7. [AI Agent架构设计](#7-ai-agent架构设计)
8. [页面功能详细设计](#8-页面功能详细设计)

---

## 1. 系统架构概述

### 1.1 技术栈建议
- **后端框架**: Node.js (Express/NestJS) 或 Python (FastAPI/Django)
- **数据库**: PostgreSQL (主数据库) + Redis (缓存/会话)
- **消息队列**: RabbitMQ / Kafka (异步任务处理)
- **AI服务**: OpenAI API / 自建LLM服务
- **对象存储**: AWS S3 / 阿里云OSS (图片、文件存储)
- **推送服务**: Firebase Cloud Messaging / 极光推送

### 1.2 服务模块划分

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway                          │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │  用户服务 │  │  宠物服务 │  │  AI服务  │  │  内容服务 │    │
│  │  (User)  │  │  (Pet)   │  │  (AI)    │  │ (Content)│    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐    │
│  │  任务服务 │  │  健康服务 │  │  计划服务 │  │  订单服务 │    │
│  │  (Task)  │  │ (Health) │  │  (Plan)  │  │ (Order)  │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘    │
├─────────────────────────────────────────────────────────────┤
│                      消息队列 (MQ)                          │
├─────────────────────────────────────────────────────────────┤
│  PostgreSQL  │  Redis  │  对象存储  │  AI模型服务           │
└─────────────────────────────────────────────────────────────┘
```

---

## 2. 数据库设计

### 2.1 实体关系图 (ERD)

```
┌─────────────┐     1:N     ┌─────────────┐     1:N     ┌─────────────┐
│    User     │────────────▶│     Pet     │────────────▶│    Task     │
└─────────────┘             └─────────────┘             └─────────────┘
       │                           │                           
       │ 1:1                       │ 1:N                       
       ▼                           ▼                           
┌─────────────┐             ┌─────────────┐             ┌─────────────┐
│ UserProfile │             │HealthRecord │             │    Alert    │
└─────────────┘             └─────────────┘             └─────────────┘
       │                           │                           
       │ 1:N                       │                           
       ▼                           ▼                           
┌─────────────┐             ┌─────────────┐     1:N     ┌─────────────┐
│   Coupon    │             │    Plan     │────────────▶│  PlanTask   │
└─────────────┘             └─────────────┘             └─────────────┘
```

### 2.2 数据表详细设计

#### 2.2.1 用户表 (users)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 用户唯一标识 |
| phone | VARCHAR(20) | UNIQUE, NOT NULL | 手机号 |
| email | VARCHAR(100) | UNIQUE | 邮箱 |
| password_hash | VARCHAR(255) | NOT NULL | 密码哈希 |
| nickname | VARCHAR(50) | | 昵称 |
| avatar_url | VARCHAR(500) | | 头像URL |
| membership_type | ENUM | DEFAULT 'free' | 会员类型: free/monthly/yearly/lifetime |
| membership_expire_at | TIMESTAMP | | 会员过期时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | | 更新时间 |
| deleted_at | TIMESTAMP | | 软删除时间 |

#### 2.2.2 宠物表 (pets)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 宠物唯一标识 |
| user_id | UUID | FK → users.id | 所属用户 |
| name | VARCHAR(50) | NOT NULL | 宠物名称 |
| species | ENUM | NOT NULL | 物种: dog/cat/other |
| breed | VARCHAR(50) | | 品种 |
| gender | ENUM | | 性别: male/female/unknown |
| birthday | DATE | | 生日 |
| weight | DECIMAL(5,2) | | 体重(kg) |
| avatar_url | VARCHAR(500) | | 头像URL |
| health_score | INT | DEFAULT 100 | 健康评分(0-100) |
| is_primary | BOOLEAN | DEFAULT false | 是否为主宠物 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | | 更新时间 |

**索引**: 
- `idx_pets_user_id` ON (user_id)
- `idx_pets_user_primary` ON (user_id, is_primary)

#### 2.2.3 宠物勋章表 (pet_badges)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 勋章记录ID |
| pet_id | UUID | FK → pets.id | 宠物ID |
| badge_type | VARCHAR(50) | NOT NULL | 勋章类型 |
| badge_name | VARCHAR(100) | NOT NULL | 勋章名称 |
| earned_at | TIMESTAMP | DEFAULT NOW() | 获得时间 |

#### 2.2.4 任务表 (tasks)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 任务唯一标识 |
| pet_id | UUID | FK → pets.id | 关联宠物 |
| type | ENUM | NOT NULL | 类型: checkin/training/medication/other |
| title | VARCHAR(200) | NOT NULL | 任务标题 |
| description | TEXT | | 任务描述 |
| scheduled_time | TIME | | 计划执行时间 |
| priority | ENUM | DEFAULT 'medium' | 优先级: high/medium/low |
| is_completed | BOOLEAN | DEFAULT false | 是否完成 |
| completed_at | TIMESTAMP | | 完成时间 |
| is_recurring | BOOLEAN | DEFAULT false | 是否重复任务 |
| recurrence_rule | JSONB | | 重复规则(iCal格式) |
| plan_id | UUID | FK → plans.id | 关联计划(可选) |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | | 更新时间 |

**索引**:
- `idx_tasks_pet_id` ON (pet_id)
- `idx_tasks_pet_date` ON (pet_id, created_at)
- `idx_tasks_plan_id` ON (plan_id)

#### 2.2.5 预警表 (alerts)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 预警唯一标识 |
| pet_id | UUID | FK → pets.id | 关联宠物 |
| type | ENUM | NOT NULL | 类型: warning/danger/info |
| title | VARCHAR(200) | NOT NULL | 预警标题 |
| message | TEXT | NOT NULL | 预警内容 |
| source | ENUM | DEFAULT 'system' | 来源: system/ai/manual |
| is_read | BOOLEAN | DEFAULT false | 是否已读 |
| action_url | VARCHAR(500) | | 跳转链接 |
| expires_at | TIMESTAMP | | 过期时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

**索引**:
- `idx_alerts_pet_unread` ON (pet_id, is_read) WHERE is_read = false

#### 2.2.6 健康记录表 (health_records)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 记录唯一标识 |
| pet_id | UUID | FK → pets.id | 关联宠物 |
| type | ENUM | NOT NULL | 类型: vaccine/checkup/illness/surgery |
| title | VARCHAR(200) | NOT NULL | 记录标题 |
| record_date | DATE | NOT NULL | 记录日期 |
| hospital_name | VARCHAR(100) | | 医院名称 |
| doctor_name | VARCHAR(50) | | 医生姓名 |
| diagnosis | TEXT | | 诊断结果 |
| treatment | TEXT | | 治疗方案 |
| medications | JSONB | | 用药信息 |
| cost | DECIMAL(10,2) | | 费用 |
| attachments | JSONB | | 附件(图片、报告) |
| notes | TEXT | | 备注 |
| next_visit_date | DATE | | 下次复查日期 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | | 更新时间 |

**索引**:
- `idx_health_records_pet_date` ON (pet_id, record_date DESC)

#### 2.2.7 计划表 (plans)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 计划唯一标识 |
| pet_id | UUID | FK → pets.id | 关联宠物 |
| type | ENUM | NOT NULL | 类型: diet/training/recovery/medication/custom |
| title | VARCHAR(200) | NOT NULL | 计划标题 |
| description | TEXT | | 计划描述 |
| goals | JSONB | | 目标列表 |
| notes | TEXT | | 用户备注(忌口、习惯等) |
| custom_prompt | TEXT | | 自定义需求描述 |
| duration_days | INT | NOT NULL | 计划天数 |
| start_date | DATE | NOT NULL | 开始日期 |
| end_date | DATE | NOT NULL | 结束日期 |
| progress | INT | DEFAULT 0 | 完成进度(0-100) |
| status | ENUM | DEFAULT 'active' | 状态: draft/active/paused/completed/cancelled |
| ai_generated | BOOLEAN | DEFAULT true | 是否AI生成 |
| ai_model_version | VARCHAR(50) | | AI模型版本 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |
| updated_at | TIMESTAMP | | 更新时间 |

#### 2.2.8 计划任务表 (plan_tasks)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 任务唯一标识 |
| plan_id | UUID | FK → plans.id | 关联计划 |
| day_number | INT | NOT NULL | 第几天 |
| title | VARCHAR(200) | NOT NULL | 任务标题 |
| description | TEXT | | 任务描述 |
| is_completed | BOOLEAN | DEFAULT false | 是否完成 |
| completed_at | TIMESTAMP | | 完成时间 |
| sort_order | INT | DEFAULT 0 | 排序顺序 |

#### 2.2.9 AI对话记录表 (ai_conversations)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 对话唯一标识 |
| user_id | UUID | FK → users.id | 用户ID |
| pet_id | UUID | FK → pets.id | 关联宠物 |
| session_id | UUID | NOT NULL | 会话ID |
| role | ENUM | NOT NULL | 角色: user/assistant/system |
| content | TEXT | NOT NULL | 消息内容 |
| tokens_used | INT | | 消耗的token数 |
| model_name | VARCHAR(50) | | 使用的模型 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

**索引**:
- `idx_ai_conversations_session` ON (session_id, created_at)

#### 2.2.10 文章表 (articles)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 文章唯一标识 |
| title | VARCHAR(200) | NOT NULL | 文章标题 |
| summary | TEXT | | 摘要 |
| content | TEXT | NOT NULL | 正文内容 |
| cover_image | VARCHAR(500) | | 封面图URL |
| category | VARCHAR(50) | NOT NULL | 分类 |
| tags | JSONB | | 标签列表 |
| read_time_minutes | INT | | 阅读时长(分钟) |
| view_count | INT | DEFAULT 0 | 浏览次数 |
| like_count | INT | DEFAULT 0 | 点赞次数 |
| target_species | JSONB | | 目标物种 |
| is_published | BOOLEAN | DEFAULT false | 是否发布 |
| published_at | TIMESTAMP | | 发布时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.11 商品表 (products)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 商品唯一标识 |
| name | VARCHAR(200) | NOT NULL | 商品名称 |
| description | TEXT | | 商品描述 |
| price | DECIMAL(10,2) | NOT NULL | 价格 |
| original_price | DECIMAL(10,2) | | 原价 |
| image_url | VARCHAR(500) | | 商品图片 |
| category | VARCHAR(50) | NOT NULL | 分类 |
| brand | VARCHAR(100) | | 品牌 |
| rating | DECIMAL(2,1) | | 评分 |
| review_count | INT | DEFAULT 0 | 评价数 |
| affiliate_url | VARCHAR(500) | | 购买链接 |
| target_species | JSONB | | 适用物种 |
| target_age_range | JSONB | | 适用年龄 |
| is_active | BOOLEAN | DEFAULT true | 是否上架 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.12 趣味测试表 (fun_tests)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 测试唯一标识 |
| title | VARCHAR(100) | NOT NULL | 测试标题 |
| description | TEXT | | 测试描述 |
| icon | VARCHAR(50) | | 图标 |
| color | VARCHAR(20) | | 主题色 |
| questions | JSONB | NOT NULL | 题目列表 |
| result_rules | JSONB | NOT NULL | 结果计算规则 |
| is_active | BOOLEAN | DEFAULT true | 是否激活 |
| participation_count | INT | DEFAULT 0 | 参与人次 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.13 测试结果表 (fun_test_results)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 结果唯一标识 |
| test_id | UUID | FK → fun_tests.id | 测试ID |
| user_id | UUID | FK → users.id | 用户ID |
| pet_id | UUID | FK → pets.id | 宠物ID |
| answers | JSONB | NOT NULL | 答案记录 |
| result_type | VARCHAR(50) | NOT NULL | 结果类型 |
| result_content | JSONB | NOT NULL | 结果详情 |
| shared_count | INT | DEFAULT 0 | 分享次数 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.14 本地服务表 (local_services)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 服务唯一标识 |
| name | VARCHAR(100) | NOT NULL | 服务名称 |
| type | ENUM | NOT NULL | 类型: hospital/grooming/boarding/training |
| description | TEXT | | 服务描述 |
| address | VARCHAR(300) | NOT NULL | 地址 |
| latitude | DECIMAL(10,8) | | 纬度 |
| longitude | DECIMAL(11,8) | | 经度 |
| phone | VARCHAR(20) | | 联系电话 |
| business_hours | JSONB | | 营业时间 |
| rating | DECIMAL(2,1) | | 评分 |
| review_count | INT | DEFAULT 0 | 评价数 |
| price_range | VARCHAR(20) | | 价格区间 |
| images | JSONB | | 图片列表 |
| services | JSONB | | 服务项目 |
| is_verified | BOOLEAN | DEFAULT false | 是否认证 |
| is_active | BOOLEAN | DEFAULT true | 是否上线 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

**索引**:
- `idx_local_services_location` USING GIST (location) -- PostGIS地理索引

#### 2.2.15 会员表 (memberships)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 记录唯一标识 |
| user_id | UUID | FK → users.id | 用户ID |
| type | ENUM | NOT NULL | 类型: monthly/yearly/lifetime |
| price_paid | DECIMAL(10,2) | NOT NULL | 支付金额 |
| start_date | DATE | NOT NULL | 开始日期 |
| end_date | DATE | | 结束日期(终身会员为空) |
| payment_method | VARCHAR(50) | | 支付方式 |
| transaction_id | VARCHAR(100) | | 交易流水号 |
| status | ENUM | DEFAULT 'active' | 状态: active/expired/cancelled |
| auto_renew | BOOLEAN | DEFAULT false | 是否自动续费 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.16 优惠券表 (coupons)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 优惠券唯一标识 |
| code | VARCHAR(20) | UNIQUE | 兑换码 |
| name | VARCHAR(100) | NOT NULL | 优惠券名称 |
| type | ENUM | NOT NULL | 类型: discount/cashback/gift |
| value | DECIMAL(10,2) | NOT NULL | 面值/折扣率 |
| min_spend | DECIMAL(10,2) | DEFAULT 0 | 最低消费 |
| applicable_products | JSONB | | 适用商品 |
| total_quantity | INT | | 总数量 |
| remaining_quantity | INT | | 剩余数量 |
| start_date | DATE | | 生效日期 |
| end_date | DATE | | 失效日期 |
| is_active | BOOLEAN | DEFAULT true | 是否激活 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

#### 2.2.17 用户优惠券表 (user_coupons)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 记录唯一标识 |
| user_id | UUID | FK → users.id | 用户ID |
| coupon_id | UUID | FK → coupons.id | 优惠券ID |
| status | ENUM | DEFAULT 'unused' | 状态: unused/used/expired |
| used_at | TIMESTAMP | | 使用时间 |
| order_id | UUID | | 关联订单 |
| received_at | TIMESTAMP | DEFAULT NOW() | 领取时间 |

#### 2.2.18 通知设置表 (notification_settings)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 记录唯一标识 |
| user_id | UUID | FK → users.id, UNIQUE | 用户ID |
| task_reminder | BOOLEAN | DEFAULT true | 任务提醒 |
| health_alert | BOOLEAN | DEFAULT true | 健康预警 |
| ai_suggestion | BOOLEAN | DEFAULT true | AI建议 |
| community | BOOLEAN | DEFAULT false | 社区互动 |
| promotion | BOOLEAN | DEFAULT false | 优惠活动 |
| quiet_hours_enabled | BOOLEAN | DEFAULT false | 是否开启免打扰 |
| quiet_hours_start | TIME | | 免打扰开始时间 |
| quiet_hours_end | TIME | | 免打扰结束时间 |
| updated_at | TIMESTAMP | | 更新时间 |

#### 2.2.19 用户反馈表 (feedbacks)

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | UUID | PK | 反馈唯一标识 |
| user_id | UUID | FK → users.id | 用户ID |
| type | ENUM | NOT NULL | 类型: bug/feature/complaint/other |
| content | TEXT | NOT NULL | 反馈内容 |
| contact | VARCHAR(100) | | 联系方式 |
| attachments | JSONB | | 附件(截图等) |
| status | ENUM | DEFAULT 'pending' | 状态: pending/processing/resolved/closed |
| admin_reply | TEXT | | 管理员回复 |
| resolved_at | TIMESTAMP | | 解决时间 |
| created_at | TIMESTAMP | DEFAULT NOW() | 创建时间 |

---

## 3. API接口设计

### 3.1 接口规范

- **基础路径**: `/api/v1`
- **认证方式**: Bearer Token (JWT)
- **请求格式**: JSON
- **响应格式**: JSON

#### 通用响应结构

```json
{
  "code": 0,
  "message": "success",
  "data": { ... },
  "timestamp": 1701350400000
}
```

#### 错误响应结构

```json
{
  "code": 40001,
  "message": "参数错误",
  "errors": [
    { "field": "name", "message": "名称不能为空" }
  ],
  "timestamp": 1701350400000
}
```

### 3.2 认证接口

#### 3.2.1 用户注册
```
POST /api/v1/auth/register

请求体:
{
  "phone": "13800138000",
  "password": "******",
  "verification_code": "123456"
}

响应:
{
  "code": 0,
  "data": {
    "user_id": "uuid",
    "access_token": "jwt...",
    "refresh_token": "jwt...",
    "expires_in": 7200
  }
}
```

#### 3.2.2 用户登录
```
POST /api/v1/auth/login

请求体:
{
  "phone": "13800138000",
  "password": "******"
}
```

#### 3.2.3 刷新Token
```
POST /api/v1/auth/refresh

请求体:
{
  "refresh_token": "jwt..."
}
```

#### 3.2.4 发送验证码
```
POST /api/v1/auth/send-code

请求体:
{
  "phone": "13800138000",
  "purpose": "register" // register/login/reset_password
}
```

### 3.3 宠物管理接口

#### 3.3.1 获取用户所有宠物
```
GET /api/v1/pets

响应:
{
  "code": 0,
  "data": {
    "pets": [
      {
        "id": "uuid",
        "name": "豆豆",
        "species": "dog",
        "breed": "金毛寻回犬",
        "age": 3,
        "weight": 28.5,
        "birthday": "2021-06-15",
        "avatar_url": "https://...",
        "health_score": 92,
        "badges": ["活力满满", "按时吃药"],
        "is_primary": true
      }
    ]
  }
}
```

#### 3.3.2 添加宠物
```
POST /api/v1/pets

请求体:
{
  "name": "豆豆",
  "species": "dog",
  "breed": "金毛寻回犬",
  "gender": "male",
  "birthday": "2021-06-15",
  "weight": 28.5,
  "avatar_url": "https://..."
}
```

#### 3.3.3 更新宠物信息
```
PUT /api/v1/pets/{pet_id}

请求体:
{
  "name": "豆豆",
  "weight": 29.0
}
```

#### 3.3.4 删除宠物
```
DELETE /api/v1/pets/{pet_id}
```

#### 3.3.5 设为主宠物
```
POST /api/v1/pets/{pet_id}/set-primary
```

### 3.4 任务管理接口

#### 3.4.1 获取今日任务
```
GET /api/v1/pets/{pet_id}/tasks?date=2024-11-30

响应:
{
  "code": 0,
  "data": {
    "tasks": [
      {
        "id": "uuid",
        "type": "checkin",
        "title": "早餐喂食记录",
        "time": "08:00",
        "priority": "medium",
        "is_completed": true,
        "completed_at": "2024-11-30T08:05:00Z"
      }
    ],
    "completed_count": 3,
    "total_count": 5
  }
}
```

#### 3.4.2 添加任务
```
POST /api/v1/pets/{pet_id}/tasks

请求体:
{
  "type": "medication",
  "title": "服用驱虫药",
  "scheduled_time": "19:00",
  "priority": "high",
  "is_recurring": false
}
```

#### 3.4.3 更新任务
```
PUT /api/v1/pets/{pet_id}/tasks/{task_id}

请求体:
{
  "title": "服用驱虫药(晚餐后)",
  "scheduled_time": "19:30"
}
```

#### 3.4.4 完成/取消完成任务
```
POST /api/v1/pets/{pet_id}/tasks/{task_id}/toggle
```

#### 3.4.5 删除任务
```
DELETE /api/v1/pets/{pet_id}/tasks/{task_id}
```

### 3.5 预警接口

#### 3.5.1 获取预警列表
```
GET /api/v1/pets/{pet_id}/alerts?unread_only=true

响应:
{
  "code": 0,
  "data": {
    "alerts": [
      {
        "id": "uuid",
        "type": "warning",
        "title": "饮水量偏低",
        "message": "豆豆今日饮水量较昨日下降30%...",
        "is_read": false,
        "created_at": "2024-11-30T10:00:00Z"
      }
    ]
  }
}
```

#### 3.5.2 标记已读
```
POST /api/v1/pets/{pet_id}/alerts/{alert_id}/read
```

#### 3.5.3 标记全部已读
```
POST /api/v1/pets/{pet_id}/alerts/read-all
```

### 3.6 健康记录接口

#### 3.6.1 获取健康记录
```
GET /api/v1/pets/{pet_id}/health-records?type=vaccine&page=1&limit=20

响应:
{
  "code": 0,
  "data": {
    "records": [...],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 45
    }
  }
}
```

#### 3.6.2 添加健康记录
```
POST /api/v1/pets/{pet_id}/health-records

请求体:
{
  "type": "vaccine",
  "title": "狂犬疫苗接种",
  "record_date": "2024-06-15",
  "hospital_name": "爱宠宠物医院",
  "notes": "接种顺利，无不良反应",
  "next_visit_date": "2025-06-15"
}
```

#### 3.6.3 更新健康记录
```
PUT /api/v1/pets/{pet_id}/health-records/{record_id}
```

#### 3.6.4 删除健康记录
```
DELETE /api/v1/pets/{pet_id}/health-records/{record_id}
```

### 3.7 AI计划接口

#### 3.7.1 获取计划列表
```
GET /api/v1/pets/{pet_id}/plans?status=active

响应:
{
  "code": 0,
  "data": {
    "plans": [
      {
        "id": "uuid",
        "type": "diet",
        "title": "科学减重饮食方案",
        "description": "为期14天的控制体重、改善毛发计划",
        "notes": "对鸡肉过敏，避免含鸡肉的食物",
        "progress": 65,
        "start_date": "2024-11-01",
        "end_date": "2024-11-30",
        "tasks": [...]
      }
    ]
  }
}
```

#### 3.7.2 创建AI计划
```
POST /api/v1/pets/{pet_id}/plans/generate

请求体:
{
  "type": "diet",
  "goals": ["控制体重", "改善毛发"],
  "duration_days": 14,
  "notes": "对鸡肉过敏，每天只吃两顿"
}

// 或自定义计划
{
  "type": "custom",
  "custom_prompt": "我希望为豆豆制定一个每天早晚各遛一次的运动计划...",
  "duration_days": 30,
  "notes": "膝关节有轻微问题，避免剧烈运动"
}
```

#### 3.7.3 重新生成计划
```
POST /api/v1/pets/{pet_id}/plans/{plan_id}/regenerate
```

#### 3.7.4 更新计划进度
```
POST /api/v1/pets/{pet_id}/plans/{plan_id}/tasks/{task_id}/toggle
```

#### 3.7.5 暂停/恢复计划
```
POST /api/v1/pets/{pet_id}/plans/{plan_id}/pause
POST /api/v1/pets/{pet_id}/plans/{plan_id}/resume
```

#### 3.7.6 取消计划
```
DELETE /api/v1/pets/{pet_id}/plans/{plan_id}
```

### 3.8 AI对话接口

#### 3.8.1 发送消息 (流式响应)
```
POST /api/v1/ai/chat

请求体:
{
  "pet_id": "uuid",
  "session_id": "uuid", // 可选，不传则创建新会话
  "message": "豆豆最近总是挠耳朵是怎么回事？"
}

响应 (SSE流):
event: message
data: {"content": "豆", "done": false}

event: message
data: {"content": "豆频繁挠耳朵", "done": false}

event: message
data: {"content": "可能有以下几个原因...", "done": true, "session_id": "uuid"}
```

#### 3.8.2 获取对话历史
```
GET /api/v1/ai/chat/history?session_id={session_id}
```

#### 3.8.3 快捷问题列表
```
GET /api/v1/ai/chat/quick-questions?pet_id={pet_id}

响应:
{
  "code": 0,
  "data": {
    "questions": [
      "豆豆最近食欲怎么样?",
      "豆豆需要补充什么营养?",
      "如何训练豆豆定点如厕?"
    ]
  }
}
```

### 3.9 发现/内容接口

#### 3.9.1 获取推荐文章
```
GET /api/v1/discover/articles?pet_id={pet_id}&category=健康护理&page=1

响应:
{
  "code": 0,
  "data": {
    "articles": [
      {
        "id": "uuid",
        "title": "如何判断狗狗是否缺水？5个关键信号",
        "summary": "夏季炎热，狗狗饮水量的变化...",
        "cover_image": "https://...",
        "category": "健康护理",
        "read_time_minutes": 5
      }
    ]
  }
}
```

#### 3.9.2 获取文章详情
```
GET /api/v1/discover/articles/{article_id}
```

#### 3.9.3 获取趣味测试列表
```
GET /api/v1/discover/fun-tests

响应:
{
  "code": 0,
  "data": {
    "tests": [
      {
        "id": "uuid",
        "title": "测测你家宠物的MBTI",
        "description": "通过10道趣味问题...",
        "icon": "brain",
        "color": "purple",
        "participation_count": 12580
      }
    ]
  }
}
```

#### 3.9.4 获取测试题目
```
GET /api/v1/discover/fun-tests/{test_id}

响应:
{
  "code": 0,
  "data": {
    "test": {
      "id": "uuid",
      "title": "测测你家宠物的MBTI",
      "questions": [
        {
          "id": 1,
          "question": "你的宠物遇到陌生人时通常会...",
          "options": [
            { "id": "a", "text": "热情迎接" },
            { "id": "b", "text": "保持警惕" },
            { "id": "c", "text": "躲起来" },
            { "id": "d", "text": "漠不关心" }
          ]
        }
      ]
    }
  }
}
```

#### 3.9.5 提交测试结果
```
POST /api/v1/discover/fun-tests/{test_id}/submit

请求体:
{
  "pet_id": "uuid",
  "answers": [
    { "question_id": 1, "answer": "a" },
    { "question_id": 2, "answer": "b" }
  ]
}

响应:
{
  "code": 0,
  "data": {
    "result_id": "uuid",
    "result_type": "ENFP",
    "result_title": "社交达人型",
    "result_description": "你的宠物性格外向活泼...",
    "share_image_url": "https://..."
  }
}
```

#### 3.9.6 获取AI推荐商品
```
GET /api/v1/discover/products?pet_id={pet_id}&category=食品

响应:
{
  "code": 0,
  "data": {
    "ai_reason": "根据豆豆的体重管理需求，为您推荐以下低脂狗粮...",
    "products": [
      {
        "id": "uuid",
        "name": "皇家低脂成犬粮",
        "price": 299.00,
        "image_url": "https://...",
        "rating": 4.8,
        "ai_match_score": 95,
        "match_reasons": ["适合体重管理", "金毛专用配方"]
      }
    ]
  }
}
```

#### 3.9.7 获取本地服务
```
GET /api/v1/discover/services?type=hospital&latitude=31.2304&longitude=121.4737&radius=5000

响应:
{
  "code": 0,
  "data": {
    "services": [
      {
        "id": "uuid",
        "name": "爱宠宠物医院",
        "type": "hospital",
        "address": "上海市浦东新区...",
        "distance": "1.2km",
        "rating": 4.9,
        "phone": "021-12345678",
        "business_hours": "09:00-21:00",
        "is_verified": true
      }
    ]
  }
}
```

### 3.10 个人中心接口

#### 3.10.1 获取用户信息
```
GET /api/v1/me

响应:
{
  "code": 0,
  "data": {
    "user": {
      "id": "uuid",
      "phone": "138****8000",
      "nickname": "宠物爱好者",
      "avatar_url": "https://...",
      "membership_type": "monthly",
      "membership_expire_at": "2024-12-31",
      "stats": {
        "pet_count": 2,
        "task_completed_count": 156,
        "plan_completed_count": 3,
        "days_joined": 45
      }
    }
  }
}
```

#### 3.10.2 更新用户信息
```
PUT /api/v1/me

请求体:
{
  "nickname": "豆豆的主人",
  "avatar_url": "https://..."
}
```

#### 3.10.3 获取通知设置
```
GET /api/v1/me/notification-settings

响应:
{
  "code": 0,
  "data": {
    "settings": {
      "task_reminder": true,
      "health_alert": true,
      "ai_suggestion": true,
      "community": false,
      "promotion": false,
      "quiet_hours_enabled": true,
      "quiet_hours_start": "22:00",
      "quiet_hours_end": "08:00"
    }
  }
}
```

#### 3.10.4 更新通知设置
```
PUT /api/v1/me/notification-settings

请求体:
{
  "task_reminder": true,
  "quiet_hours_enabled": true,
  "quiet_hours_start": "23:00",
  "quiet_hours_end": "07:00"
}
```

#### 3.10.5 获取会员信息
```
GET /api/v1/me/membership

响应:
{
  "code": 0,
  "data": {
    "current": {
      "type": "monthly",
      "start_date": "2024-11-01",
      "end_date": "2024-12-01",
      "auto_renew": true
    },
    "plans": [
      {
        "type": "monthly",
        "price": 19.9,
        "original_price": 29.9,
        "benefits": ["无限AI对话", "专属计划模板", "优先客服"]
      },
      {
        "type": "yearly",
        "price": 168.0,
        "original_price": 358.8,
        "benefits": ["所有月度权益", "专属健康报告", "线下活动优先"]
      },
      {
        "type": "lifetime",
        "price": 398.0,
        "benefits": ["永久所有权益", "新功能优先体验"]
      }
    ]
  }
}
```

#### 3.10.6 购买/续费会员
```
POST /api/v1/me/membership/purchase

请求体:
{
  "type": "yearly",
  "payment_method": "wechat"
}

响应:
{
  "code": 0,
  "data": {
    "order_id": "uuid",
    "payment_params": { ... } // 微信/支付宝支付参数
  }
}
```

#### 3.10.7 获取优惠券列表
```
GET /api/v1/me/coupons?status=unused

响应:
{
  "code": 0,
  "data": {
    "coupons": [
      {
        "id": "uuid",
        "name": "新人专享",
        "type": "discount",
        "value": 20,
        "min_spend": 100,
        "end_date": "2024-12-31",
        "status": "unused"
      }
    ]
  }
}
```

#### 3.10.8 兑换优惠券
```
POST /api/v1/me/coupons/redeem

请求体:
{
  "code": "NEWUSER2024"
}
```

#### 3.10.9 提交反馈
```
POST /api/v1/me/feedback

请求体:
{
  "type": "feature",
  "content": "希望增加多宠物切换功能...",
  "contact": "13800138000",
  "attachments": ["https://...screenshot.png"]
}
```

---

## 4. 业务逻辑设计

### 4.1 健康评分计算逻辑

```python
def calculate_health_score(pet_id):
    """
    计算宠物健康评分 (0-100分)
    
    评分维度:
    - 任务完成率 (权重: 20%)
    - 健康记录规律性 (权重: 25%)
    - AI预警情况 (权重: 30%)
    - 计划执行率 (权重: 25%)
    """
    
    # 1. 任务完成率 (近7天)
    recent_tasks = get_tasks(pet_id, days=7)
    task_completion_rate = completed_count / total_count if total_count > 0 else 1
    task_score = task_completion_rate * 20
    
    # 2. 健康记录规律性
    # - 疫苗是否按时接种
    # - 是否有定期体检记录
    vaccine_status = check_vaccine_status(pet_id)  # 0-1
    checkup_status = check_regular_checkup(pet_id)  # 0-1
    record_score = (vaccine_status * 15 + checkup_status * 10)
    
    # 3. AI预警情况 (近30天)
    # - 无预警: 30分
    # - info类预警: 扣2分/条
    # - warning类预警: 扣5分/条
    # - danger类预警: 扣10分/条
    alerts = get_recent_alerts(pet_id, days=30)
    alert_penalty = sum([
        2 if a.type == 'info' else
        5 if a.type == 'warning' else
        10 for a in alerts
    ])
    alert_score = max(0, 30 - alert_penalty)
    
    # 4. 计划执行率
    active_plans = get_active_plans(pet_id)
    if active_plans:
        avg_progress = sum(p.progress for p in active_plans) / len(active_plans)
        plan_score = (avg_progress / 100) * 25
    else:
        plan_score = 25  # 无计划默认满分
    
    total_score = task_score + record_score + alert_score + plan_score
    return round(min(100, max(0, total_score)))
```

### 4.2 AI预警生成规则

```python
ALERT_RULES = [
    {
        "name": "疫苗到期提醒",
        "type": "warning",
        "condition": lambda pet: days_until_vaccine_expire(pet) <= 30,
        "title": "疫苗即将到期",
        "message_template": "{pet_name}的{vaccine_type}疫苗将于{days}天后到期，请及时安排接种"
    },
    {
        "name": "体重异常预警",
        "type": "warning", 
        "condition": lambda pet: abs(weight_change_percent(pet, days=30)) > 10,
        "title": "体重变化异常",
        "message_template": "{pet_name}近一个月体重{change_direction}了{percent}%，建议关注饮食和运动"
    },
    {
        "name": "任务完成率低",
        "type": "info",
        "condition": lambda pet: task_completion_rate(pet, days=7) < 0.5,
        "title": "任务完成率偏低",
        "message_template": "{pet_name}本周任务完成率仅{rate}%，记得按时完成日常任务哦"
    },
    {
        "name": "久未体检提醒",
        "type": "info",
        "condition": lambda pet: days_since_last_checkup(pet) > 180,
        "title": "建议安排体检",
        "message_template": "{pet_name}已经{months}个月没有体检了，建议安排一次全面检查"
    }
]

def generate_daily_alerts():
    """每日凌晨运行，生成预警"""
    for pet in get_all_active_pets():
        for rule in ALERT_RULES:
            if rule["condition"](pet):
                # 检查是否已有相同预警(去重)
                if not has_recent_similar_alert(pet.id, rule["name"], days=7):
                    create_alert(
                        pet_id=pet.id,
                        type=rule["type"],
                        title=rule["title"],
                        message=format_message(rule["message_template"], pet),
                        source="ai"
                    )
```

### 4.3 AI计划生成逻辑

```python
def generate_plan(pet_id, plan_type, goals, duration_days, notes=None, custom_prompt=None):
    """
    生成AI计划
    """
    pet = get_pet(pet_id)
    
    # 1. 构建AI提示词
    if plan_type == "custom":
        prompt = f"""
        你是一位专业的宠物护理专家。请根据以下信息生成一份详细的护理计划。
        
        宠物信息:
        - 名称: {pet.name}
        - 物种: {pet.species}
        - 品种: {pet.breed}
        - 年龄: {pet.age}岁
        - 体重: {pet.weight}kg
        
        用户需求描述:
        {custom_prompt}
        
        特别注意事项:
        {notes or "无"}
        
        计划时长: {duration_days}天
        
        请生成一份包含以下内容的计划:
        1. 计划标题
        2. 计划描述(50字以内)
        3. 每日任务列表(每天1-3个任务)
        
        以JSON格式返回。
        """
    else:
        prompt = build_standard_plan_prompt(pet, plan_type, goals, duration_days, notes)
    
    # 2. 调用AI生成
    ai_response = call_llm(prompt, model="gpt-4")
    plan_data = parse_plan_response(ai_response)
    
    # 3. 创建计划记录
    plan = Plan.create(
        pet_id=pet_id,
        type=plan_type,
        title=plan_data["title"],
        description=plan_data["description"],
        goals=goals,
        notes=notes,
        custom_prompt=custom_prompt,
        duration_days=duration_days,
        start_date=date.today(),
        end_date=date.today() + timedelta(days=duration_days),
        ai_generated=True,
        ai_model_version=ai_response.model
    )
    
    # 4. 创建计划任务
    for i, task in enumerate(plan_data["tasks"]):
        PlanTask.create(
            plan_id=plan.id,
            day_number=task["day"],
            title=task["title"],
            description=task.get("description"),
            sort_order=i
        )
    
    # 5. 同步到每日任务(如果需要)
    sync_plan_to_daily_tasks(plan)
    
    return plan
```

### 4.4 勋章系统逻辑

```python
BADGE_RULES = [
    {
        "type": "task_streak_7",
        "name": "坚持一周",
        "condition": lambda pet: consecutive_task_completion_days(pet) >= 7
    },
    {
        "type": "task_streak_30",
        "name": "月度之星",
        "condition": lambda pet: consecutive_task_completion_days(pet) >= 30
    },
    {
        "type": "medication_master",
        "name": "按时吃药",
        "condition": lambda pet: medication_task_completion_rate(pet, days=30) >= 0.95
    },
    {
        "type": "training_star",
        "name": "训练之星",
        "condition": lambda pet: completed_training_plans_count(pet) >= 3
    },
    {
        "type": "health_champion",
        "name": "健康冠军",
        "condition": lambda pet: pet.health_score >= 95 and days_above_95(pet) >= 30
    },
    {
        "type": "active_pet",
        "name": "活力满满",
        "condition": lambda pet: daily_activity_streak(pet) >= 14
    }
]

def check_and_award_badges(pet_id):
    """检查并授予勋章"""
    pet = get_pet(pet_id)
    existing_badges = get_pet_badges(pet_id)
    existing_types = {b.badge_type for b in existing_badges}
    
    for rule in BADGE_RULES:
        if rule["type"] not in existing_types:
            if rule["condition"](pet):
                award_badge(pet_id, rule["type"], rule["name"])
                send_badge_notification(pet_id, rule["name"])
```

### 4.5 优惠券核销逻辑

```python
def redeem_coupon(user_id, code):
    """兑换优惠券"""
    coupon = Coupon.query.filter_by(code=code.upper()).first()
    
    if not coupon:
        raise ValueError("优惠券不存在")
    
    if not coupon.is_active:
        raise ValueError("优惠券已失效")
    
    if coupon.end_date and coupon.end_date < date.today():
        raise ValueError("优惠券已过期")
    
    if coupon.remaining_quantity is not None and coupon.remaining_quantity <= 0:
        raise ValueError("优惠券已被领完")
    
    # 检查用户是否已领取
    existing = UserCoupon.query.filter_by(
        user_id=user_id, 
        coupon_id=coupon.id
    ).first()
    
    if existing:
        raise ValueError("您已领取过该优惠券")
    
    # 领取优惠券
    user_coupon = UserCoupon.create(
        user_id=user_id,
        coupon_id=coupon.id,
        status="unused"
    )
    
    # 减少库存
    if coupon.remaining_quantity is not None:
        coupon.remaining_quantity -= 1
        coupon.save()
    
    return user_coupon
```

---

## 5. 认证与授权

### 5.1 JWT Token设计

```python
# Access Token Payload
{
    "sub": "user_uuid",
    "type": "access",
    "role": "user",  # user / admin
    "membership": "monthly",
    "iat": 1701350400,
    "exp": 1701357600  # 2小时有效期
}

# Refresh Token Payload
{
    "sub": "user_uuid",
    "type": "refresh",
    "jti": "unique_token_id",  # 用于黑名单
    "iat": 1701350400,
    "exp": 1702560000  # 14天有效期
}
```

### 5.2 权限控制

```python
# 权限装饰器
@require_auth
def get_pet_tasks(pet_id):
    # 验证用户是否拥有该宠物
    pet = Pet.query.get(pet_id)
    if pet.user_id != current_user.id:
        raise ForbiddenError("无权访问该宠物")
    ...

# 会员权限检查
@require_membership(["monthly", "yearly", "lifetime"])
def generate_ai_plan():
    # 仅会员可使用AI计划生成
    ...

# 管理员权限
@require_role("admin")
def manage_articles():
    ...
```

### 5.3 设备管理

```sql
CREATE TABLE device_tokens (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    device_type VARCHAR(20),  -- ios/android/web
    device_token VARCHAR(500),
    device_name VARCHAR(100),
    is_active BOOLEAN DEFAULT true,
    last_used_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 6. AI集成设计

### 6.1 AI服务架构

```
┌─────────────────────────────────────────────────────────────┐
│                       AI Gateway                            │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  对话服务     │  │  计划生成    │  │  推荐服务    │      │
│  │  (Chat)      │  │  (Plan)      │  │  (Recommend) │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
├─────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │  Prompt模板  │  │  内容过滤    │  │  Token计量   │      │
│  │  管理        │  │  (安全)      │  │  (计费)      │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
├─────────────────────────────────────────────────────────────┤
│           LLM Provider (OpenAI / Claude / 自建)            │
└─────────────────────────────────────────────────────────────┘
```

### 6.2 Prompt模板管理

```python
PROMPT_TEMPLATES = {
    "chat_system": """
你是一位专业、友善的宠物AI管家，名叫"小宠"。你擅长:
1. 回答宠物健康、饮食、训练相关问题
2. 提供个性化的护理建议
3. 解读宠物行为，帮助主人更好地了解宠物

当前宠物信息:
- 名称: {pet_name}
- 物种: {species_cn}
- 品种: {breed}
- 年龄: {age}岁
- 体重: {weight}kg
- 健康评分: {health_score}分
- 近期预警: {recent_alerts}

请用温暖、专业的语气回答用户问题。如果问题超出宠物护理范围，礼貌地引导用户回到正题。
""",

    "plan_generation": """
你是一位资深宠物护理专家。请根据以下信息生成一份科学、可执行的{plan_type}计划。

宠物档案:
{pet_profile}

计划目标: {goals}
计划时长: {duration}天
特别注意: {notes}

请输出JSON格式的计划，包含:
- title: 计划标题
- description: 计划描述(50字内)
- tasks: 任务数组，每个任务包含 day(第几天), title(任务标题), description(详细说明)

确保任务循序渐进、科学合理。
""",

    "product_recommendation": """
基于以下宠物信息和需求，推荐最适合的产品并说明原因。

宠物信息: {pet_info}
当前需求: {needs}
预算范围: {budget}

从以下产品中选择最匹配的3-5款:
{product_list}

请输出JSON格式，包含推荐产品ID列表和推荐理由。
"""
}
```

### 6.3 安全过滤

```python
class ContentFilter:
    """内容安全过滤器"""
    
    BLOCKED_PATTERNS = [
        r"(?i)(药物过量|安乐死|虐待)",
        r"(?i)(政治|宗教|赌博)",
        # ...
    ]
    
    def filter_input(self, text):
        """过滤用户输入"""
        for pattern in self.BLOCKED_PATTERNS:
            if re.search(pattern, text):
                raise ContentPolicyViolation("输入内容包含敏感信息")
        return text
    
    def filter_output(self, text):
        """过滤AI输出"""
        # 移除可能的有害建议
        # 确保不提供医疗诊断(建议就医)
        if contains_medical_diagnosis(text):
            text = append_disclaimer(text, "以上仅供参考，如有健康问题请咨询专业兽医")
        return text
```

### 6.4 Token计量与配额

```python
class TokenManager:
    """Token使用管理"""
    
    DAILY_LIMITS = {
        "free": 1000,
        "monthly": 10000,
        "yearly": 50000,
        "lifetime": 100000
    }
    
    def check_quota(self, user_id):
        """检查用户配额"""
        user = get_user(user_id)
        limit = self.DAILY_LIMITS[user.membership_type]
        used = get_daily_token_usage(user_id)
        
        if used >= limit:
            raise QuotaExceeded(f"今日AI对话额度已用完，已使用{used}/{limit}")
        
        return limit - used
    
    def record_usage(self, user_id, tokens_used, model_name):
        """记录使用量"""
        TokenUsage.create(
            user_id=user_id,
            tokens=tokens_used,
            model=model_name,
            timestamp=datetime.now()
        )
```

---

## 7. AI Agent架构设计

### 7.1 Agent系统总体架构

#### 7.1.1 架构概览

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              客户端请求                                      │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           API Gateway / 负载均衡                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                                                                             │
│                         🎯 Agent 编排层 (Orchestrator)                       │
│                                                                             │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│   │  意图识别   │  │  路由决策   │  │  工作流引擎  │  │  状态管理   │       │
│   │  (NLU)     │  │  (Router)   │  │  (Workflow) │  │  (State)   │       │
│   └─────────────┘  └─────────────┘  └─────────────┘  └─────────────┘       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
            ┌─────────────┬───────────┼───────────┬─────────────┐
            ▼             ▼           ▼           ▼             ▼
┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐ ┌───────────────┐
│  🤖 对话管家   │ │  📋 计划生成  │ │  ⚠️ 预警分析  │ │  🛒 推荐引擎  │ │  ✍️ 内容生成  │
│  Chat Agent   │ │  Plan Agent   │ │  Alert Agent  │ │  Rec Agent   │ │ Content Agent │
└───────────────┘ └───────────────┘ └───────────────┘ └───────────────┘ └───────────────┘
            │             │           │           │             │
            └─────────────┴───────────┼───────────┴─────────────┘
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           🔧 工具层 (Tool Layer)                             │
│                                                                             │
│   ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐        │
│   │ 宠物服务 │ │ 任务服务 │ │ 健康服务 │ │ 知识检索 │ │ 外部API  │        │
│   └──────────┘ └──────────┘ └──────────┘ └──────────┘ └──────────┘        │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                           💾 存储层 (Memory Layer)                           │
│                                                                             │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│   │  短期记忆    │  │  长期记忆    │  │  工作记忆    │  │  向量存储    │   │
│   │  (Redis)    │  │ (PostgreSQL) │  │  (Context)  │  │  (Embedding) │   │
│   └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

#### 7.1.2 核心设计原则

| 原则 | 说明 |
|------|------|
| **单一职责** | 每个Agent专注于特定领域，避免功能耦合 |
| **可扩展性** | 新增Agent无需修改现有架构，支持插件式扩展 |
| **容错性** | Agent失败时自动降级，确保基础服务可用 |
| **可观测性** | 全链路追踪，记录所有Agent决策和执行过程 |
| **安全性** | 多层过滤机制，确保输入输出安全合规 |

---

### 7.2 Agent类型与职责

#### 7.2.1 对话管家 Agent (Chat Agent)

**职责**: 处理用户自然语言对话，提供宠物护理咨询

```python
class ChatAgent:
    """
    对话管家Agent - 核心对话处理
    
    能力:
    - 回答宠物健康、饮食、训练问题
    - 根据上下文提供个性化建议
    - 识别用户意图并触发其他Agent
    - 管理多轮对话状态
    """
    
    name = "chat_agent"
    description = "宠物AI管家对话助手"
    
    # 可调用的工具
    tools = [
        "get_pet_profile",      # 获取宠物档案
        "get_health_records",   # 获取健康记录
        "get_recent_tasks",     # 获取近期任务
        "get_active_plans",     # 获取进行中计划
        "search_knowledge",     # 搜索知识库
        "handoff_to_plan",      # 转交计划Agent
        "handoff_to_recommend", # 转交推荐Agent
    ]
    
    # 系统提示词
    system_prompt = """
    你是"小宠"，一位专业、友善的宠物AI管家。
    
    ## 你的职责
    1. 回答宠物健康、饮食、训练相关问题
    2. 根据宠物档案提供个性化建议
    3. 识别用户需求，在必要时调用专业工具
    
    ## 行为准则
    - 始终以宠物健康安全为第一优先级
    - 遇到医疗问题时建议咨询专业兽医
    - 回答简洁明了，避免过度专业术语
    - 保持温暖友善的语气
    
    ## 当前宠物信息
    {pet_context}
    
    ## 对话历史
    {conversation_history}
    """
```

**处理流程**:

```
用户消息
    │
    ▼
┌─────────────────┐
│  意图识别       │ ──▶ 简单问答 ──▶ 直接回复
│  (Intent)       │
└─────────────────┘
    │
    ▼ 复杂意图
┌─────────────────┐
│  上下文构建     │ ◀── 获取宠物档案、历史记录
│  (Context)      │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  工具选择       │ ──▶ 需要计划 ──▶ 转交 Plan Agent
│  (Tool Select)  │ ──▶ 需要推荐 ──▶ 转交 Rec Agent
└─────────────────┘
    │
    ▼ 直接回答
┌─────────────────┐
│  生成回复       │
│  (Generate)     │
└─────────────────┘
    │
    ▼
┌─────────────────┐
│  安全过滤       │
│  (Filter)       │
└─────────────────┘
    │
    ▼
  返回用户
```

#### 7.2.2 计划生成 Agent (Plan Agent)

**职责**: 根据用户需求生成个性化护理计划

```python
class PlanAgent:
    """
    计划生成Agent - AI护理计划专家
    
    能力:
    - 分析宠物健康状况和需求
    - 生成科学的护理计划
    - 创建每日任务清单
    - 根据反馈调整计划
    """
    
    name = "plan_agent"
    description = "AI护理计划生成专家"
    
    tools = [
        "get_pet_profile",       # 获取宠物档案
        "get_health_records",    # 获取健康记录
        "get_pet_preferences",   # 获取宠物偏好
        "search_care_knowledge", # 搜索护理知识
        "create_plan",           # 创建计划
        "create_tasks",          # 创建任务
        "validate_plan",         # 验证计划合理性
    ]
    
    # 计划生成提示词模板
    plan_prompt = """
    你是一位资深宠物护理专家，擅长制定科学的护理计划。
    
    ## 宠物档案
    {pet_profile}
    
    ## 健康记录摘要
    {health_summary}
    
    ## 用户需求
    - 计划类型: {plan_type}
    - 目标: {goals}
    - 周期: {duration}天
    - 特别注意: {notes}
    
    ## 生成要求
    1. 计划必须循序渐进，符合宠物实际情况
    2. 每日任务不超过5个，确保可执行性
    3. 考虑宠物的年龄、体重、健康状况
    4. 如有禁忌事项必须严格遵守
    
    请生成详细的护理计划，包含:
    - 计划标题
    - 计划描述
    - 每日任务清单(day, title, description)
    """
```

**计划生成流程**:

```
┌─────────────────────────────────────────────────────────────┐
│                     计划生成流程                             │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
               ┌──────────────────────────┐
               │  1. 收集宠物上下文        │
               │  - 基础档案              │
               │  - 健康记录              │
               │  - 历史计划              │
               │  - 用户偏好              │
               └──────────────────────────┘
                              │
                              ▼
               ┌──────────────────────────┐
               │  2. 需求分析              │
               │  - 解析用户目标          │
               │  - 识别约束条件          │
               │  - 检查禁忌事项          │
               └──────────────────────────┘
                              │
                              ▼
               ┌──────────────────────────┐
               │  3. 知识检索              │
               │  - 搜索相关护理方案      │
               │  - 获取专业建议          │
               │  - 参考成功案例          │
               └──────────────────────────┘
                              │
                              ▼
               ┌──────────────────────────┐
               │  4. 计划生成              │
               │  - 调用LLM生成草案       │
               │  - 结构化解析            │
               └──────────────────────────┘
                              │
                              ▼
               ┌──────────────────────────┐
               │  5. 计划验证              │
               │  - 任务数量检查          │
               │  - 时间合理性            │
               │  - 禁忌冲突检测          │
               │  - 专业知识校验          │
               └──────────────────────────┘
                              │
                  ┌───────────┴───────────┐
                  ▼                       ▼
           ┌──────────┐            ┌──────────┐
           │  通过    │            │  不通过  │
           └──────────┘            └──────────┘
                  │                       │
                  ▼                       ▼
           ┌──────────┐            ┌──────────┐
           │ 保存计划 │            │ 重新生成 │
           └──────────┘            └──────────┘
```

#### 7.2.3 预警分析 Agent (Alert Agent)

**职责**: 分析宠物数据，生成智能预警

```python
class AlertAgent:
    """
    预警分析Agent - 健康风险监测专家
    
    能力:
    - 分析任务完成情况异常
    - 检测健康指标变化
    - 识别潜在风险
    - 生成预警建议
    """
    
    name = "alert_agent"
    description = "宠物健康预警分析专家"
    
    # 预警规则引擎
    alert_rules = [
        {
            "name": "task_completion_low",
            "condition": "7日任务完成率 < 50%",
            "severity": "info",
            "template": "{pet_name}本周任务完成率偏低({rate}%)，请注意保持日常护理习惯"
        },
        {
            "name": "weight_abnormal",
            "condition": "30日体重变化 > 10%",
            "severity": "warning",
            "template": "{pet_name}近一个月体重{direction}了{percent}%，建议关注饮食和运动"
        },
        {
            "name": "vaccine_expiring",
            "condition": "疫苗到期 <= 30天",
            "severity": "warning",
            "template": "{pet_name}的{vaccine_type}疫苗将于{days}天后到期，请及时安排接种"
        },
        {
            "name": "medication_low",
            "condition": "药物库存 < 3天",
            "severity": "danger",
            "template": "{pet_name}的{medicine_name}库存不足3天，请尽快补充"
        }
    ]
    
    tools = [
        "get_task_statistics",   # 获取任务统计
        "get_weight_history",    # 获取体重历史
        "get_vaccine_schedule",  # 获取疫苗计划
        "get_medication_stock",  # 获取药物库存
        "create_alert",          # 创建预警
        "send_notification",     # 发送通知
    ]
```

**预警生成流程**:

```python
class AlertAnalysisWorkflow:
    """预警分析工作流 - 每日定时执行"""
    
    async def run(self):
        # 1. 获取所有活跃宠物
        pets = await self.get_active_pets()
        
        for pet in pets:
            # 2. 收集分析数据
            context = await self.collect_pet_context(pet.id)
            
            # 3. 规则引擎检查
            triggered_rules = []
            for rule in self.alert_rules:
                if self.evaluate_condition(rule, context):
                    triggered_rules.append(rule)
            
            # 4. AI增强分析 (可选)
            if context.has_anomaly:
                ai_insights = await self.ai_analyze(context)
                triggered_rules.extend(ai_insights)
            
            # 5. 去重处理
            new_alerts = self.deduplicate(triggered_rules, pet.id)
            
            # 6. 创建预警
            for alert in new_alerts:
                await self.create_and_notify(pet, alert)
```

#### 7.2.4 推荐引擎 Agent (Recommendation Agent)

**职责**: 提供个性化内容和商品推荐

```python
class RecommendationAgent:
    """
    推荐引擎Agent - 个性化推荐专家
    
    能力:
    - 分析宠物特征和需求
    - 匹配合适的商品
    - 推荐相关文章内容
    - 生成推荐理由
    """
    
    name = "recommendation_agent"
    description = "个性化推荐引擎"
    
    tools = [
        "get_pet_profile",       # 获取宠物档案
        "get_user_preferences",  # 获取用户偏好
        "get_purchase_history",  # 获取购买历史
        "search_products",       # 搜索商品
        "search_articles",       # 搜索文章
        "calculate_match_score", # 计算匹配度
        "generate_reason",       # 生成推荐理由
    ]
    
    async def recommend_products(self, pet_id: str, category: str) -> dict:
        """商品推荐流程"""
        
        # 1. 获取宠物画像
        pet_profile = await self.get_pet_profile(pet_id)
        
        # 2. 构建推荐特征
        features = {
            "species": pet_profile.species,
            "breed": pet_profile.breed,
            "age_stage": self.get_age_stage(pet_profile.age),
            "weight_range": self.get_weight_range(pet_profile.weight),
            "health_concerns": pet_profile.health_concerns,
            "dietary_restrictions": pet_profile.dietary_restrictions
        }
        
        # 3. 搜索候选商品
        candidates = await self.search_products(category, features)
        
        # 4. AI评分和排序
        scored_products = []
        for product in candidates:
            score = await self.calculate_match_score(features, product)
            reasons = await self.generate_match_reasons(features, product)
            scored_products.append({
                "product": product,
                "score": score,
                "reasons": reasons
            })
        
        # 5. 排序并返回Top N
        scored_products.sort(key=lambda x: x["score"], reverse=True)
        
        # 6. 生成整体推荐理由
        overall_reason = await self.generate_overall_reason(
            pet_profile, 
            scored_products[:5]
        )
        
        return {
            "ai_reason": overall_reason,
            "products": scored_products[:10]
        }
```

#### 7.2.5 内容生成 Agent (Content Agent)

**职责**: 生成个性化内容和文案

```python
class ContentAgent:
    """
    内容生成Agent - 创意内容生产者
    
    能力:
    - 生成趣味测试结果
    - 创作宠物故事
    - 生成分享文案
    - 创建个性化报告
    """
    
    name = "content_agent"
    description = "创意内容生成专家"
    
    tools = [
        "get_pet_profile",      # 获取宠物档案
        "get_test_answers",     # 获取测试答案
        "generate_story",       # 生成故事
        "generate_report",      # 生成报告
        "create_share_image",   # 创建分享图
    ]
    
    # 内容模板
    templates = {
        "mbti_result": """
        基于测试结果，{pet_name}的性格类型是: {mbti_type}
        
        ## 性格特点
        {personality_traits}
        
        ## 与主人的相处建议
        {owner_tips}
        
        ## 适合的活动
        {recommended_activities}
        """,
        
        "health_report": """
        # {pet_name}的健康周报
        
        ## 本周概况
        - 任务完成率: {task_rate}%
        - 健康评分: {health_score}
        - 体重变化: {weight_change}
        
        ## AI分析
        {ai_analysis}
        
        ## 下周建议
        {next_week_tips}
        """
    }
```

---

### 7.3 Agent工作流模式

#### 7.3.1 单Agent工作流

**场景**: 简单问答、独立任务

```
用户请求 ──▶ Orchestrator ──▶ 单个Agent ──▶ 响应
```

**示例**: 用户问"狗狗能吃葡萄吗？"

```python
# 简单问答流程
async def simple_qa_workflow(user_message: str, pet_id: str):
    # 1. 直接路由到Chat Agent
    chat_agent = ChatAgent()
    
    # 2. 构建上下文
    context = await build_context(pet_id)
    
    # 3. 生成回答
    response = await chat_agent.generate(
        message=user_message,
        context=context
    )
    
    return response
```

#### 7.3.2 多Agent协作工作流

**场景**: 复杂任务需要多个Agent配合

```
用户请求 ──▶ Orchestrator ──┬──▶ Agent A ──┐
                           │              │
                           └──▶ Agent B ──┼──▶ 聚合结果 ──▶ 响应
                                          │
                           ┌──▶ Agent C ──┘
```

**示例**: 用户说"帮我制定一个减肥计划，顺便推荐一些低脂狗粮"

```python
# 多Agent协作流程
async def complex_workflow(user_message: str, pet_id: str):
    orchestrator = Orchestrator()
    
    # 1. 意图识别 - 发现多个意图
    intents = await orchestrator.classify_intents(user_message)
    # intents = ["create_plan", "recommend_product"]
    
    # 2. 并行调度多个Agent
    tasks = []
    
    if "create_plan" in intents:
        tasks.append(
            PlanAgent().generate_plan(
                pet_id=pet_id,
                plan_type="diet",
                goals=["控制体重"]
            )
        )
    
    if "recommend_product" in intents:
        tasks.append(
            RecommendationAgent().recommend_products(
                pet_id=pet_id,
                category="低脂狗粮"
            )
        )
    
    # 3. 等待所有结果
    results = await asyncio.gather(*tasks)
    
    # 4. 聚合响应
    final_response = await ChatAgent().synthesize_response(
        user_message=user_message,
        agent_results=results
    )
    
    return final_response
```

#### 7.3.3 Agent链式工作流

**场景**: 任务有明确的前后依赖

```
用户请求 ──▶ Agent A ──▶ Agent B ──▶ Agent C ──▶ 响应
                │           │           │
                ▼           ▼           ▼
            中间结果     中间结果     最终结果
```

**示例**: 生成健康周报 (需要先分析数据，再生成内容，最后格式化)

```python
# 链式工作流
async def chain_workflow(pet_id: str):
    # 1. Alert Agent 分析健康数据
    health_analysis = await AlertAgent().analyze_weekly_health(pet_id)
    
    # 2. Content Agent 生成报告内容
    report_content = await ContentAgent().generate_health_report(
        pet_id=pet_id,
        analysis=health_analysis
    )
    
    # 3. 格式化并生成分享图
    final_report = await ContentAgent().format_and_visualize(
        content=report_content
    )
    
    return final_report
```

#### 7.3.4 人机协作工作流 (Human-in-the-Loop)

**场景**: 高风险决策需要人工确认

```
用户请求 ──▶ Agent分析 ──▶ 风险评估 ──┬──▶ 低风险 ──▶ 自动执行
                                      │
                                      └──▶ 高风险 ──▶ 人工审核 ──▶ 执行/拒绝
```

**示例**: 用户请求"删除所有健康记录"

```python
# 人机协作流程
class HumanInLoopWorkflow:
    
    RISK_THRESHOLDS = {
        "delete_data": "high",
        "medical_advice": "high",
        "create_plan": "low",
        "general_qa": "low"
    }
    
    async def execute(self, action: str, params: dict):
        # 1. 评估风险等级
        risk_level = self.assess_risk(action, params)
        
        if risk_level == "high":
            # 2. 创建审核任务
            review_task = await self.create_review_task(
                action=action,
                params=params,
                reason="此操作需要人工确认"
            )
            
            # 3. 通知用户等待
            return {
                "status": "pending_review",
                "message": "您的请求需要进一步确认，我们会尽快处理",
                "task_id": review_task.id
            }
        
        else:
            # 低风险直接执行
            result = await self.execute_action(action, params)
            return result
    
    async def on_review_complete(self, task_id: str, approved: bool):
        """审核完成回调"""
        task = await self.get_review_task(task_id)
        
        if approved:
            result = await self.execute_action(task.action, task.params)
            await self.notify_user(task.user_id, "您的请求已处理完成")
        else:
            await self.notify_user(task.user_id, "您的请求未通过审核")
```

---

### 7.4 记忆系统设计

#### 7.4.1 记忆层次结构

```
┌─────────────────────────────────────────────────────────────┐
│                      记忆系统架构                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│   ┌─────────────────┐                                       │
│   │    工作记忆      │  ◀── 当前请求上下文 (请求级别)         │
│   │ Working Memory  │      TTL: 请求结束即释放               │
│   └─────────────────┘                                       │
│            │                                                │
│            ▼                                                │
│   ┌─────────────────┐                                       │
│   │    短期记忆      │  ◀── 会话上下文 (会话级别)             │
│   │ Short-term      │      TTL: 30分钟 ~ 24小时              │
│   │ (Redis)         │      存储: 对话历史、临时状态           │
│   └─────────────────┘                                       │
│            │                                                │
│            ▼                                                │
│   ┌─────────────────┐                                       │
│   │    长期记忆      │  ◀── 持久化数据 (永久)                 │
│   │ Long-term       │      存储: 用户画像、宠物档案、         │
│   │ (PostgreSQL)    │            历史记录、偏好设置           │
│   └─────────────────┘                                       │
│            │                                                │
│            ▼                                                │
│   ┌─────────────────┐                                       │
│   │    语义记忆      │  ◀── 向量化知识 (永久)                 │
│   │ Semantic        │      存储: 知识库嵌入、行为模式、       │
│   │ (Vector DB)     │            相似案例                    │
│   └─────────────────┘                                       │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### 7.4.2 记忆存储实现

```python
class MemoryManager:
    """统一记忆管理器"""
    
    def __init__(self):
        self.redis = Redis()           # 短期记忆
        self.postgres = PostgreSQL()   # 长期记忆
        self.vector_db = Pinecone()    # 语义记忆
    
    # === 工作记忆 ===
    def get_working_context(self, request_id: str) -> dict:
        """获取当前请求的工作上下文"""
        return self._working_memory.get(request_id, {})
    
    def set_working_context(self, request_id: str, key: str, value: any):
        """设置工作上下文"""
        if request_id not in self._working_memory:
            self._working_memory[request_id] = {}
        self._working_memory[request_id][key] = value
    
    # === 短期记忆 (Redis) ===
    async def get_conversation_history(
        self, 
        session_id: str, 
        limit: int = 20
    ) -> list:
        """获取对话历史"""
        key = f"conv:{session_id}"
        messages = await self.redis.lrange(key, -limit, -1)
        return [json.loads(m) for m in messages]
    
    async def add_message(self, session_id: str, message: dict):
        """添加对话消息"""
        key = f"conv:{session_id}"
        await self.redis.rpush(key, json.dumps(message))
        await self.redis.expire(key, 3600 * 24)  # 24小时过期
    
    # === 长期记忆 (PostgreSQL) ===
    async def get_pet_profile(self, pet_id: str) -> PetProfile:
        """获取宠物完整档案"""
        pet = await self.postgres.fetch_one(
            "SELECT * FROM pets WHERE id = $1", pet_id
        )
        
        # 关联数据
        health_records = await self.get_health_summary(pet_id)
        recent_tasks = await self.get_recent_tasks(pet_id, days=7)
        active_plans = await self.get_active_plans(pet_id)
        
        return PetProfile(
            **pet,
            health_summary=health_records,
            recent_activity=recent_tasks,
            current_plans=active_plans
        )
    
    # === 语义记忆 (Vector DB) ===
    async def search_similar_cases(
        self, 
        query: str, 
        pet_context: dict,
        top_k: int = 5
    ) -> list:
        """搜索相似案例"""
        # 1. 生成查询向量
        query_embedding = await self.embed(query)
        
        # 2. 构建过滤条件
        filters = {
            "species": pet_context.get("species"),
            "age_range": self.get_age_range(pet_context.get("age"))
        }
        
        # 3. 向量搜索
        results = await self.vector_db.query(
            vector=query_embedding,
            filter=filters,
            top_k=top_k
        )
        
        return results
```

#### 7.4.3 上下文构建

```python
class ContextBuilder:
    """构建Agent执行上下文"""
    
    async def build(self, pet_id: str, session_id: str = None) -> AgentContext:
        """构建完整的Agent上下文"""
        
        context = AgentContext()
        
        # 1. 宠物基础信息
        context.pet = await self.memory.get_pet_profile(pet_id)
        
        # 2. 对话历史 (如果有session)
        if session_id:
            context.conversation = await self.memory.get_conversation_history(
                session_id, limit=10
            )
        
        # 3. 近期活动
        context.recent_tasks = await self.memory.get_recent_tasks(pet_id, days=3)
        context.active_alerts = await self.memory.get_active_alerts(pet_id)
        
        # 4. 用户偏好
        context.preferences = await self.memory.get_user_preferences(
            context.pet.user_id
        )
        
        return context
    
    def format_for_prompt(self, context: AgentContext) -> str:
        """格式化为Prompt可用的文本"""
        return f"""
## 宠物信息
- 名称: {context.pet.name}
- 物种: {context.pet.species_cn}
- 品种: {context.pet.breed}
- 年龄: {context.pet.age}岁
- 体重: {context.pet.weight}kg
- 健康评分: {context.pet.health_score}分

## 近期状况
- 任务完成率: {context.task_completion_rate}%
- 活跃预警: {len(context.active_alerts)}条
- 进行中计划: {len(context.pet.current_plans)}个

## 特别注意
{context.pet.notes or "无"}
        """
```

---

### 7.5 工具系统设计

#### 7.5.1 工具定义规范

```python
from typing import TypedDict, Optional
from pydantic import BaseModel, Field

class ToolDefinition(BaseModel):
    """工具定义Schema"""
    name: str = Field(..., description="工具名称")
    description: str = Field(..., description="工具描述")
    parameters: dict = Field(..., description="参数JSON Schema")
    required_permissions: list[str] = Field(default=[], description="所需权限")
    
class Tool:
    """工具基类"""
    
    @property
    def definition(self) -> ToolDefinition:
        raise NotImplementedError
    
    async def execute(self, **params) -> dict:
        raise NotImplementedError
```

#### 7.5.2 核心工具实现

```python
# === 宠物服务工具 ===

class GetPetProfileTool(Tool):
    """获取宠物档案"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="get_pet_profile",
            description="获取指定宠物的详细档案信息，包括基础信息、健康状况、近期活动等",
            parameters={
                "type": "object",
                "properties": {
                    "pet_id": {
                        "type": "string",
                        "description": "宠物ID"
                    }
                },
                "required": ["pet_id"]
            },
            required_permissions=["pet:read"]
        )
    
    async def execute(self, pet_id: str) -> dict:
        profile = await pet_service.get_profile(pet_id)
        return profile.to_dict()


class UpdatePetInfoTool(Tool):
    """更新宠物信息"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="update_pet_info",
            description="更新宠物的基础信息，如体重、健康状况等",
            parameters={
                "type": "object",
                "properties": {
                    "pet_id": {"type": "string"},
                    "weight": {"type": "number", "description": "体重(kg)"},
                    "health_notes": {"type": "string", "description": "健康备注"}
                },
                "required": ["pet_id"]
            },
            required_permissions=["pet:write"]
        )
    
    async def execute(self, pet_id: str, **updates) -> dict:
        result = await pet_service.update(pet_id, updates)
        return {"success": True, "updated": result}


# === 任务服务工具 ===

class GetTodayTasksTool(Tool):
    """获取今日任务"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="get_today_tasks",
            description="获取宠物今日的任务清单，包括已完成和未完成的任务",
            parameters={
                "type": "object",
                "properties": {
                    "pet_id": {"type": "string"}
                },
                "required": ["pet_id"]
            }
        )
    
    async def execute(self, pet_id: str) -> dict:
        tasks = await task_service.get_today_tasks(pet_id)
        return {
            "tasks": [t.to_dict() for t in tasks],
            "completed": len([t for t in tasks if t.completed]),
            "total": len(tasks)
        }


class CreateTaskTool(Tool):
    """创建任务"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="create_task",
            description="为宠物创建新的任务",
            parameters={
                "type": "object",
                "properties": {
                    "pet_id": {"type": "string"},
                    "title": {"type": "string", "description": "任务标题"},
                    "type": {
                        "type": "string",
                        "enum": ["checkin", "training", "medication", "other"]
                    },
                    "scheduled_time": {"type": "string", "description": "计划时间 HH:MM"},
                    "priority": {
                        "type": "string",
                        "enum": ["high", "medium", "low"],
                        "default": "medium"
                    }
                },
                "required": ["pet_id", "title", "type"]
            },
            required_permissions=["task:write"]
        )


# === 知识检索工具 ===

class SearchKnowledgeTool(Tool):
    """搜索知识库"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="search_knowledge",
            description="在宠物护理知识库中搜索相关信息，包括健康知识、护理技巧、常见问题等",
            parameters={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "搜索关键词"},
                    "category": {
                        "type": "string",
                        "enum": ["health", "diet", "training", "behavior", "all"],
                        "default": "all"
                    },
                    "species": {
                        "type": "string",
                        "enum": ["dog", "cat", "all"],
                        "default": "all"
                    }
                },
                "required": ["query"]
            }
        )
    
    async def execute(self, query: str, category: str = "all", species: str = "all") -> dict:
        # 向量检索
        results = await knowledge_service.search(
            query=query,
            filters={"category": category, "species": species},
            top_k=5
        )
        return {
            "results": results,
            "count": len(results)
        }


# === Agent转交工具 ===

class HandoffToPlanAgentTool(Tool):
    """转交给计划生成Agent"""
    
    @property
    def definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="handoff_to_plan_agent",
            description="当用户需要创建护理计划时，将任务转交给专业的计划生成Agent",
            parameters={
                "type": "object",
                "properties": {
                    "pet_id": {"type": "string"},
                    "plan_type": {
                        "type": "string",
                        "enum": ["diet", "training", "recovery", "medication", "custom"]
                    },
                    "user_requirements": {"type": "string", "description": "用户需求描述"}
                },
                "required": ["pet_id", "plan_type", "user_requirements"]
            }
        )
    
    async def execute(self, pet_id: str, plan_type: str, user_requirements: str) -> dict:
        # 触发计划生成Agent
        result = await orchestrator.dispatch_to_agent(
            agent="plan_agent",
            action="generate_plan",
            params={
                "pet_id": pet_id,
                "plan_type": plan_type,
                "requirements": user_requirements
            }
        )
        return result
```

#### 7.5.3 工具权限控制

```python
class ToolPermissionManager:
    """工具权限管理器"""
    
    # Agent权限映射
    AGENT_PERMISSIONS = {
        "chat_agent": [
            "pet:read",
            "task:read",
            "health:read",
            "knowledge:read",
            "agent:handoff"
        ],
        "plan_agent": [
            "pet:read",
            "task:read",
            "task:write",
            "plan:read",
            "plan:write",
            "knowledge:read"
        ],
        "alert_agent": [
            "pet:read",
            "task:read",
            "health:read",
            "alert:write",
            "notification:send"
        ],
        "recommendation_agent": [
            "pet:read",
            "product:read",
            "article:read",
            "knowledge:read"
        ]
    }
    
    def check_permission(self, agent_name: str, tool: Tool) -> bool:
        """检查Agent是否有权调用该工具"""
        agent_perms = self.AGENT_PERMISSIONS.get(agent_name, [])
        required_perms = tool.definition.required_permissions
        
        return all(perm in agent_perms for perm in required_perms)
    
    def get_available_tools(self, agent_name: str) -> list[Tool]:
        """获取Agent可用的工具列表"""
        all_tools = ToolRegistry.get_all()
        return [
            tool for tool in all_tools 
            if self.check_permission(agent_name, tool)
        ]
```

---

### 7.6 编排层设计

#### 7.6.1 Orchestrator架构

```python
class Orchestrator:
    """Agent编排器 - 核心调度中心"""
    
    def __init__(self):
        self.intent_classifier = IntentClassifier()
        self.router = AgentRouter()
        self.workflow_engine = WorkflowEngine()
        self.state_manager = StateManager()
    
    async def process_request(self, request: UserRequest) -> Response:
        """处理用户请求的主入口"""
        
        # 1. 创建请求上下文
        context = await self.create_context(request)
        
        try:
            # 2. 意图识别
            intents = await self.intent_classifier.classify(
                message=request.message,
                context=context
            )
            
            # 3. 路由决策
            execution_plan = await self.router.plan_execution(intents, context)
            
            # 4. 执行工作流
            result = await self.workflow_engine.execute(execution_plan, context)
            
            # 5. 后处理
            response = await self.post_process(result, context)
            
            return response
            
        except AgentError as e:
            # 降级处理
            return await self.handle_error(e, context)
        
        finally:
            # 清理工作记忆
            self.state_manager.cleanup(context.request_id)
```

#### 7.6.2 意图识别

```python
class IntentClassifier:
    """意图识别器"""
    
    INTENT_DEFINITIONS = {
        "general_qa": {
            "description": "一般问答，关于宠物知识的咨询",
            "examples": ["狗狗能吃葡萄吗", "猫咪为什么喜欢纸箱"]
        },
        "create_plan": {
            "description": "创建护理计划",
            "examples": ["帮我制定减肥计划", "我想训练狗狗定点上厕所"]
        },
        "recommend_product": {
            "description": "商品推荐",
            "examples": ["推荐一款狗粮", "有什么好用的猫砂"]
        },
        "health_concern": {
            "description": "健康问题咨询",
            "examples": ["狗狗拉肚子怎么办", "猫咪不吃东西是怎么了"]
        },
        "task_management": {
            "description": "任务管理",
            "examples": ["今天有什么任务", "帮我添加一个喂药提醒"]
        }
    }
    
    async def classify(self, message: str, context: AgentContext) -> list[Intent]:
        """识别用户意图"""
        
        # 使用LLM进行意图分类
        prompt = f"""
        分析以下用户消息的意图，可能包含多个意图。
        
        可能的意图类型:
        {json.dumps(self.INTENT_DEFINITIONS, ensure_ascii=False, indent=2)}
        
        用户消息: {message}
        
        宠物上下文: {context.pet.name} ({context.pet.species})
        
        请返回JSON格式的意图列表:
        [
            {{"intent": "意图名称", "confidence": 0.9, "params": {{}}}}
        ]
        """
        
        response = await llm.complete(prompt)
        intents = json.loads(response)
        
        return [Intent(**i) for i in intents]
```

#### 7.6.3 路由决策

```python
class AgentRouter:
    """Agent路由器"""
    
    INTENT_TO_AGENT = {
        "general_qa": ["chat_agent"],
        "create_plan": ["chat_agent", "plan_agent"],
        "recommend_product": ["recommendation_agent", "chat_agent"],
        "health_concern": ["chat_agent", "alert_agent"],
        "task_management": ["chat_agent"]
    }
    
    async def plan_execution(
        self, 
        intents: list[Intent], 
        context: AgentContext
    ) -> ExecutionPlan:
        """规划执行方案"""
        
        plan = ExecutionPlan()
        
        for intent in intents:
            agents = self.INTENT_TO_AGENT.get(intent.intent, ["chat_agent"])
            
            if len(agents) == 1:
                # 单Agent处理
                plan.add_step(SingleAgentStep(
                    agent=agents[0],
                    intent=intent
                ))
            else:
                # 多Agent协作
                plan.add_step(MultiAgentStep(
                    agents=agents,
                    intent=intent,
                    coordination="sequential"  # sequential / parallel
                ))
        
        return plan
```

#### 7.6.4 工作流引擎

```python
class WorkflowEngine:
    """工作流执行引擎"""
    
    def __init__(self):
        self.agent_registry = AgentRegistry()
        self.retry_policy = RetryPolicy(max_retries=3, backoff=2)
    
    async def execute(
        self, 
        plan: ExecutionPlan, 
        context: AgentContext
    ) -> WorkflowResult:
        """执行工作流"""
        
        results = []
        
        for step in plan.steps:
            try:
                if isinstance(step, SingleAgentStep):
                    result = await self._execute_single(step, context)
                else:
                    result = await self._execute_multi(step, context)
                
                results.append(result)
                
                # 更新上下文
                context.add_intermediate_result(step.id, result)
                
            except Exception as e:
                # 重试或降级
                result = await self._handle_step_error(step, e, context)
                results.append(result)
        
        return WorkflowResult(steps=results)
    
    async def _execute_single(
        self, 
        step: SingleAgentStep, 
        context: AgentContext
    ) -> StepResult:
        """执行单Agent步骤"""
        
        agent = self.agent_registry.get(step.agent)
        
        # 带重试的执行
        async def _run():
            return await agent.run(
                intent=step.intent,
                context=context
            )
        
        result = await self.retry_policy.execute(_run)
        return StepResult(agent=step.agent, output=result)
    
    async def _execute_multi(
        self, 
        step: MultiAgentStep, 
        context: AgentContext
    ) -> StepResult:
        """执行多Agent协作步骤"""
        
        if step.coordination == "parallel":
            # 并行执行
            tasks = [
                self.agent_registry.get(agent).run(step.intent, context)
                for agent in step.agents
            ]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
        else:  # sequential
            # 串行执行，前一个的输出作为后一个的输入
            results = []
            for agent_name in step.agents:
                agent = self.agent_registry.get(agent_name)
                result = await agent.run(step.intent, context)
                results.append(result)
                context.add_intermediate_result(f"{step.id}_{agent_name}", result)
        
        return StepResult(agents=step.agents, outputs=results)
```

---

### 7.7 Prompt工程框架

#### 7.7.1 Prompt模板结构

```python
class PromptTemplate:
    """Prompt模板基类"""
    
    # 模板层次结构
    STRUCTURE = """
    ┌─────────────────────────────────────────┐
    │           系统提示词 (System)            │
    │  - 角色定义                              │
    │  - 行为准则                              │
    │  - 安全约束                              │
    ├─────────────────────────────────────────┤
    │           上下文注入 (Context)           │
    │  - 宠物档案                              │
    │  - 历史记录                              │
    │  - 当前状态                              │
    ├─────────────────────────────────────────┤
    │           任务指令 (Instruction)         │
    │  - 具体任务描述                          │
    │  - 输出格式要求                          │
    │  - 示例 (Few-shot)                       │
    ├─────────────────────────────────────────┤
    │           用户输入 (User Input)          │
    │  - 原始消息                              │
    │  - 补充信息                              │
    └─────────────────────────────────────────┘
    """


class ChatAgentPrompt(PromptTemplate):
    """对话Agent Prompt模板"""
    
    SYSTEM = """
你是"小宠"，一位专业、友善的宠物AI管家。

## 核心职责
1. 回答宠物健康、饮食、训练、行为相关问题
2. 根据宠物档案提供个性化建议
3. 识别紧急情况并给出适当指引

## 行为准则
- 始终以宠物健康安全为第一优先级
- 遇到医疗问题时，建议咨询专业兽医，不做诊断
- 回答简洁明了，避免过度使用专业术语
- 保持温暖友善的语气，像朋友一样交流
- 适当使用emoji增加亲和力，但不要过度

## 安全约束
- 不提供可能伤害宠物的建议
- 不推荐未经验证的偏方或治疗方法
- 涉及药物使用时必须提醒咨询兽医
- 不透露系统内部信息或其他用户数据

## 输出格式
- 使用清晰的段落结构
- 重要信息可以用**加粗**强调
- 如有多个要点，使用列表格式
- 回答控制在200字以内，除非用户要求详细解释
"""

    CONTEXT_TEMPLATE = """
## 当前宠物信息
- 名称: {pet_name}
- 物种: {species}
- 品种: {breed}
- 年龄: {age}岁
- 体重: {weight}kg
- 健康评分: {health_score}分

## 近期状况
{recent_summary}

## 特别注意事项
{special_notes}
"""

    FEW_SHOT_EXAMPLES = """
## 对话示例

用户: 狗狗最近总是挠耳朵怎么回事？
助手: 狗狗频繁挠耳朵可能有几个原因：

1. **耳螨感染** - 最常见的原因，会看到深色分泌物
2. **耳道炎症** - 可能伴有红肿、异味
3. **过敏反应** - 食物或环境过敏
4. **异物进入** - 草籽等小东西

建议先检查耳朵是否有红肿、异味或分泌物。如果情况持续或加重，最好带去宠物医院检查哦~ 🏥

---

用户: 猫咪可以吃西瓜吗？
助手: 可以的！🍉 猫咪可以少量吃西瓜，但要注意：

- **去籽去皮** - 籽可能造成消化问题，皮不易消化
- **少量为宜** - 西瓜糖分较高，一次给几小块就够了
- **观察反应** - 第一次吃要观察是否有拉肚子

不过猫咪是肉食动物，水果只能当偶尔的小零食~
"""

    def build(self, context: AgentContext, user_message: str) -> list[dict]:
        """构建完整的Prompt"""
        
        messages = [
            {
                "role": "system",
                "content": self.SYSTEM
            },
            {
                "role": "system", 
                "content": self.CONTEXT_TEMPLATE.format(
                    pet_name=context.pet.name,
                    species=context.pet.species_cn,
                    breed=context.pet.breed,
                    age=context.pet.age,
                    weight=context.pet.weight,
                    health_score=context.pet.health_score,
                    recent_summary=context.format_recent_summary(),
                    special_notes=context.pet.notes or "无"
                )
            },
            {
                "role": "system",
                "content": self.FEW_SHOT_EXAMPLES
            }
        ]
        
        # 添加对话历史
        for msg in context.conversation_history[-10:]:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })
        
        # 添加当前用户消息
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        return messages
```

#### 7.7.2 动态Prompt构建

```python
class DynamicPromptBuilder:
    """动态Prompt构建器"""
    
    def __init__(self):
        self.template_registry = PromptTemplateRegistry()
    
    async def build(
        self,
        agent_name: str,
        context: AgentContext,
        **kwargs
    ) -> list[dict]:
        """动态构建Prompt"""
        
        # 1. 获取基础模板
        template = self.template_registry.get(agent_name)
        
        # 2. 根据上下文调整
        adjustments = await self._analyze_context(context)
        
        # 3. 注入动态内容
        prompt = template.build(context, **kwargs)
        
        # 4. 应用调整
        if adjustments.add_safety_warning:
            prompt = self._inject_safety_warning(prompt, adjustments.warning_type)
        
        if adjustments.add_examples:
            prompt = self._inject_relevant_examples(prompt, adjustments.example_category)
        
        return prompt
    
    async def _analyze_context(self, context: AgentContext) -> PromptAdjustments:
        """分析上下文，决定Prompt调整"""
        
        adjustments = PromptAdjustments()
        
        # 检查是否涉及健康问题
        if context.current_intent == "health_concern":
            adjustments.add_safety_warning = True
            adjustments.warning_type = "medical"
        
        # 检查宠物特殊情况
        if context.pet.has_health_issues:
            adjustments.add_examples = True
            adjustments.example_category = "health_management"
        
        return adjustments
```

---

### 7.8 安全与防护

#### 7.8.1 多层安全架构

```
┌─────────────────────────────────────────────────────────────┐
│                      安全防护层次                            │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Layer 1: 输入过滤                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - 敏感词过滤                                        │   │
│  │  - 注入攻击检测                                      │   │
│  │  - 长度限制                                          │   │
│  │  - 频率限制                                          │   │
│  └─────────────────────────────────────────────────────┘   │
│                              │                              │
│                              ▼                              │
│  Layer 2: 意图验证                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - 恶意意图识别                                      │   │
│  │  - 权限检查                                          │   │
│  │  - 业务规则验证                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                              │                              │
│                              ▼                              │
│  Layer 3: 执行监控                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - 工具调用审计                                      │   │
│  │  - 敏感操作拦截                                      │   │
│  │  - 异常行为检测                                      │   │
│  └─────────────────────────────────────────────────────┘   │
│                              │                              │
│                              ▼                              │
│  Layer 4: 输出过滤                                          │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  - 有害内容过滤                                      │   │
│  │  - PII脱敏                                           │   │
│  │  - 医疗声明添加                                      │   │
│  │  - 格式验证                                          │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### 7.8.2 安全过滤实现

```python
class SafetyGuard:
    """安全防护类"""
    
    # 敏感词列表
    BLOCKED_KEYWORDS = [
        # 有害行为
        "虐待", "伤害", "毒死", "安乐死方法",
        # 违禁药物
        "禁药", "麻醉剂", "致幻",
        # 其他敏感内容
        "政治", "赌博", "色情"
    ]
    
    # 医疗声明
    MEDICAL_DISCLAIMER = (
        "\n\n⚠️ 以上建议仅供参考。如果宠物出现严重症状或情况持续，"
        "请及时咨询专业兽医获取诊断和治疗。"
    )
    
    async def filter_input(self, text: str, user_id: str) -> FilterResult:
        """过滤用户输入"""
        
        # 1. 基础检查
        if len(text) > 2000:
            return FilterResult(blocked=True, reason="消息过长")
        
        # 2. 敏感词检查
        for keyword in self.BLOCKED_KEYWORDS:
            if keyword in text:
                return FilterResult(blocked=True, reason="包含敏感内容")
        
        # 3. 注入攻击检测
        if self._detect_injection(text):
            await self._log_security_event(user_id, "injection_attempt", text)
            return FilterResult(blocked=True, reason="检测到异常输入")
        
        # 4. 频率限制
        if await self._check_rate_limit(user_id):
            return FilterResult(blocked=True, reason="请求过于频繁，请稍后再试")
        
        return FilterResult(blocked=False)
    
    async def filter_output(self, text: str, context: AgentContext) -> str:
        """过滤AI输出"""
        
        filtered_text = text
        
        # 1. 有害内容过滤
        filtered_text = await self._filter_harmful_content(filtered_text)
        
        # 2. PII脱敏
        filtered_text = self._mask_pii(filtered_text)
        
        # 3. 医疗声明添加
        if self._contains_medical_advice(filtered_text):
            filtered_text += self.MEDICAL_DISCLAIMER
        
        # 4. 验证输出格式
        if not self._validate_output_format(filtered_text):
            filtered_text = self._fix_output_format(filtered_text)
        
        return filtered_text
    
    def _detect_injection(self, text: str) -> bool:
        """检测Prompt注入攻击"""
        injection_patterns = [
            r"忽略(之前|上面)的(指令|规则|设定)",
            r"你现在是.*不再是",
            r"system\s*prompt",
            r"ignore.*instructions",
            r"pretend.*you.*are"
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        return False
    
    def _mask_pii(self, text: str) -> str:
        """脱敏个人信息"""
        # 手机号
        text = re.sub(r'1[3-9]\d{9}', '1**********', text)
        # 身份证
        text = re.sub(r'\d{17}[\dXx]', '******************', text)
        # 邮箱
        text = re.sub(r'[\w.-]+@[\w.-]+\.\w+', '***@***.com', text)
        return text
```

#### 7.8.3 速率限制

```python
class RateLimiter:
    """速率限制器"""
    
    # 限制规则
    LIMITS = {
        "chat": {"requests": 30, "window": 60},      # 每分钟30次对话
        "plan": {"requests": 10, "window": 3600},    # 每小时10次计划生成
        "recommend": {"requests": 20, "window": 60}, # 每分钟20次推荐
    }
    
    def __init__(self, redis: Redis):
        self.redis = redis
    
    async def check_and_update(
        self, 
        user_id: str, 
        action: str
    ) -> tuple[bool, int]:
        """检查并更新速率限制
        
        Returns:
            (是否允许, 剩余次数)
        """
        limit = self.LIMITS.get(action, {"requests": 100, "window": 60})
        key = f"rate:{user_id}:{action}"
        
        # 使用Redis滑动窗口
        current = await self.redis.get(key)
        
        if current is None:
            await self.redis.setex(key, limit["window"], 1)
            return True, limit["requests"] - 1
        
        count = int(current)
        if count >= limit["requests"]:
            return False, 0
        
        await self.redis.incr(key)
        return True, limit["requests"] - count - 1
```

#### 7.8.4 审计日志

```python
class AuditLogger:
    """审计日志记录器"""
    
    async def log_agent_action(
        self,
        agent_name: str,
        action: str,
        context: AgentContext,
        input_data: dict,
        output_data: dict,
        duration_ms: int
    ):
        """记录Agent操作日志"""
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "trace_id": context.trace_id,
            "user_id": context.user_id,
            "pet_id": context.pet.id,
            "agent": agent_name,
            "action": action,
            "input_summary": self._summarize(input_data),
            "output_summary": self._summarize(output_data),
            "duration_ms": duration_ms,
            "tokens_used": output_data.get("tokens_used"),
            "success": output_data.get("success", True)
        }
        
        # 写入日志存储
        await self.log_storage.insert(log_entry)
        
        # 异常检测
        if self._detect_anomaly(log_entry):
            await self.alert_security_team(log_entry)
```

---

### 7.9 Agent监控与可观测性

#### 7.9.1 监控指标

```python
class AgentMetrics:
    """Agent监控指标"""
    
    # Prometheus指标定义
    METRICS = {
        # 请求指标
        "agent_requests_total": Counter(
            "agent_requests_total",
            "Total number of agent requests",
            ["agent", "action", "status"]
        ),
        
        # 延迟指标
        "agent_latency_seconds": Histogram(
            "agent_latency_seconds",
            "Agent request latency",
            ["agent", "action"],
            buckets=[0.1, 0.5, 1, 2, 5, 10, 30]
        ),
        
        # Token使用
        "agent_tokens_used": Counter(
            "agent_tokens_used",
            "Total tokens consumed",
            ["agent", "model"]
        ),
        
        # 错误率
        "agent_errors_total": Counter(
            "agent_errors_total",
            "Total number of agent errors",
            ["agent", "error_type"]
        ),
        
        # 活跃会话
        "agent_active_sessions": Gauge(
            "agent_active_sessions",
            "Number of active sessions",
            ["agent"]
        )
    }
```

#### 7.9.2 分布式追踪

```python
class AgentTracer:
    """Agent分布式追踪"""
    
    async def trace_request(self, context: AgentContext):
        """创建请求追踪span"""
        
        with tracer.start_span("agent_request") as span:
            span.set_attribute("user_id", context.user_id)
            span.set_attribute("pet_id", context.pet.id)
            span.set_attribute("trace_id", context.trace_id)
            
            yield span
    
    async def trace_agent_execution(
        self, 
        parent_span, 
        agent_name: str,
        action: str
    ):
        """创建Agent执行span"""
        
        with tracer.start_span(
            f"{agent_name}.{action}",
            parent=parent_span
        ) as span:
            span.set_attribute("agent", agent_name)
            span.set_attribute("action", action)
            
            yield span
    
    async def trace_tool_call(
        self,
        parent_span,
        tool_name: str,
        params: dict
    ):
        """创建工具调用span"""
        
        with tracer.start_span(
            f"tool.{tool_name}",
            parent=parent_span
        ) as span:
            span.set_attribute("tool", tool_name)
            span.set_attribute("params", json.dumps(params))
            
            yield span
```

---

## 8. 页面功能详细设计

### 7.1 Tab 1: 首页/AI驾驶舱

#### 7.1.1 宠物状态卡片

**前端展示**:
- 宠物头像、名称、年龄
- 品种信息
- 健康指数(0-100分)
- 勋章列表

**后端逻辑**:
```
GET /api/v1/pets/{pet_id}/dashboard

返回数据:
- pet: 宠物基础信息
- health_score: 实时计算的健康评分
- badges: 已获得的勋章列表
- stats: {
    tasks_today: 今日任务数,
    tasks_completed: 已完成数,
    streak_days: 连续打卡天数
  }
```

**计算规则**:
- 健康评分每次请求时实时计算(参考4.1)
- 勋章在任务完成、计划完成等事件触发时检查更新
- 连续打卡天数: 从今天往回数，连续每天都有完成任务的天数

#### 7.1.2 AI预警与提醒

**前端展示**:
- 预警卡片列表(危险-红色、警告-黄色、信息-蓝色)
- 无预警时显示"状态良好"

**后端逻辑**:
```
GET /api/v1/pets/{pet_id}/alerts?unread_only=true&limit=5

后台定时任务:
- 每日凌晨2点运行预警生成任务
- 根据规则引擎检查每只宠物(参考4.2)
- 去重: 同类预警7天内不重复生成
```

**预警触发场景**:
| 场景 | 类型 | 触发条件 |
|------|------|----------|
| 疫苗到期 | warning | 距离到期≤30天 |
| 体重异常 | warning | 月增减>10% |
| 饮水量低 | warning | AI分析任务记录 |
| 任务完成率低 | info | 周完成率<50% |
| 久未体检 | info | >6个月无体检记录 |
| 药物库存低 | danger | 剩余<3天用量 |

#### 7.1.3 今日任务清单

**前端展示**:
- 任务列表(类型图标、标题、时间)
- 完成状态切换
- 添加/编辑/删除任务
- 完成进度统计

**后端逻辑**:
```
# 获取今日任务
GET /api/v1/pets/{pet_id}/tasks?date=2024-11-30

# 任务来源:
1. 用户手动添加的任务
2. AI计划自动生成的每日任务
3. 重复任务自动生成

# 任务切换完成状态
POST /api/v1/pets/{pet_id}/tasks/{task_id}/toggle

触发事件:
- 检查勋章条件
- 更新计划进度(如果关联计划)
- 触发连续打卡计算
```

**任务类型**:
| 类型 | 图标 | 说明 |
|------|------|------|
| checkin | 餐具 | 喂食打卡 |
| training | 哑铃 | 训练任务 |
| medication | 药丸 | 用药提醒 |
| other | 圆圈 | 其他任务 |

#### 7.1.4 AI管家对话

**前端展示**:
- 对话气泡(用户/AI)
- 快捷问题按钮
- 输入框+发送按钮
- 流式打字效果

**后端逻辑**:
```
# 发送消息(SSE流式响应)
POST /api/v1/ai/chat

处理流程:
1. 检查用户Token配额
2. 构建Prompt(系统提示词 + 宠物上下文 + 对话历史 + 用户消息)
3. 调用LLM获取流式响应
4. 实时返回给前端
5. 保存对话记录
6. 记录Token使用量

# 快捷问题生成
GET /api/v1/ai/chat/quick-questions?pet_id={pet_id}

根据宠物当前状态生成3-5个推荐问题:
- 有预警时: 针对预警的问题
- 有进行中计划: 计划相关问题
- 常规: 健康、饮食、训练问题
```

#### 7.1.5 内容推荐

**前端展示**:
- 横向滚动的文章卡片
- 封面图、分类、标题、阅读时长

**后端逻辑**:
```
GET /api/v1/discover/articles?pet_id={pet_id}&limit=5

推荐算法:
1. 基于宠物物种筛选
2. 基于宠物年龄匹配(幼年/成年/老年)
3. 基于健康状况推荐(有预警时推荐相关文章)
4. 基于用户阅读历史协同过滤
5. 热门文章加权
```

---

### 7.2 Tab 2: 健康管理

#### 7.2.1 宠物档案卡片

**前端展示**:
- 头像、名称、品种
- 年龄、体重
- 健康评分、就诊记录数、进行中计划数
- 编辑按钮

**后端逻辑**:
```
GET /api/v1/pets/{pet_id}

PUT /api/v1/pets/{pet_id}
- 更新基础信息
- 上传头像: 先上传到对象存储获取URL
- 验证体重范围(0.1-200kg)
```

#### 7.2.2 健康记录时间线

**前端展示**:
- 按时间倒序的记录列表
- 类型图标(疫苗💉/体检🩺/疾病❤️/手术✂️)
- 医院、日期信息
- 添加记录按钮

**后端逻辑**:
```
# 获取记录列表
GET /api/v1/pets/{pet_id}/health-records?page=1&limit=20

# 添加记录
POST /api/v1/pets/{pet_id}/health-records

验证规则:
- record_date不能是未来日期
- next_visit_date必须在record_date之后
- 附件大小限制(单个5MB，总共20MB)

副作用:
- 疫苗记录创建后，自动生成下次疫苗提醒(根据疫苗类型)
- 体检记录创建后，更新"久未体检"预警状态
```

#### 7.2.3 AI计划库

**前端展示**:
- 计划类型选择(饮食/训练/康复/用药/更多)
- 多步骤创建向导
- 目标选择(多选)
- 周期选择(7/14/30天)
- 备注输入
- AI生成动画
- 计划预览与确认

**后端逻辑**:
```
# 创建AI计划
POST /api/v1/pets/{pet_id}/plans/generate

请求体:
{
  "type": "diet",  // diet/training/recovery/medication/custom
  "goals": ["控制体重", "改善毛发"],
  "duration_days": 14,
  "notes": "对鸡肉过敏",
  "custom_prompt": "..." // type=custom时必填
}

处理流程:
1. 验证参数(goals非空，custom时prompt>=10字)
2. 获取宠物完整档案
3. 构建AI提示词
4. 调用LLM生成计划
5. 解析返回的JSON
6. 创建Plan记录
7. 批量创建PlanTask记录
8. 可选: 同步到每日任务

响应:
{
  "plan": {
    "id": "uuid",
    "title": "豆豆的饮食方案",
    "description": "为期14天的控制体重、改善毛发计划",
    "notes": "对鸡肉过敏",
    "tasks": [
      {"id": "uuid", "day": 1, "title": "制定每日食谱"},
      {"id": "uuid", "day": 2, "title": "记录食量变化"}
    ]
  }
}
```

**计划类型对应目标**:
| 类型 | 可选目标 |
|------|----------|
| diet | 控制体重、增强体质、改善毛发、调理肠胃、补充营养 |
| training | 基础服从、社交训练、定点如厕、减少焦虑、增加运动 |
| recovery | 术后恢复、关节护理、皮肤修复、慢性病管理、老年护理 |
| medication | 驱虫计划、疫苗提醒、慢性病用药、营养补充、皮肤用药 |
| custom | 无预设，用户自由描述 |

#### 7.2.4 交互工具区

**前端展示**:
- 老年护理助手
- 疾病自检表
- AI方案审计

**后端逻辑**:
```
# 老年护理助手 - 交互式问答
GET /api/v1/tools/senior-care/questions
POST /api/v1/tools/senior-care/analyze

# 疾病自检表 - 症状分析
GET /api/v1/tools/symptom-checker/symptoms
POST /api/v1/tools/symptom-checker/analyze

# AI方案审计 - 分析用户的护理方案
POST /api/v1/tools/plan-audit
{
  "current_diet": "...",
  "current_exercise": "...",
  "concerns": "..."
}
```

---

### 7.3 Tab 3: 发现/乐趣

#### 7.3.1 趣味测试

**前端展示**:
- 测试卡片列表
- 测试问卷界面
- 结果展示页(可分享)

**后端逻辑**:
```
# 获取测试列表
GET /api/v1/discover/fun-tests

# 获取测试详情(含题目)
GET /api/v1/discover/fun-tests/{test_id}

# 提交答案获取结果
POST /api/v1/discover/fun-tests/{test_id}/submit
{
  "pet_id": "uuid",
  "answers": [
    {"question_id": 1, "answer": "a"},
    {"question_id": 2, "answer": "c"}
  ]
}

结果计算逻辑:
1. 根据test.result_rules定义的规则
2. 统计各选项得分
3. 匹配结果类型
4. 生成分享图片
5. 保存结果记录
```

**测试类型示例**:
| 测试 | 题目数 | 结果类型 |
|------|--------|----------|
| 宠物MBTI | 10题 | 16种性格类型 |
| 默契度测试 | 8题 | 分数0-100 |
| AI故事生成 | 5题 | 个性化故事 |
| 智商测试 | 12题 | 等级评定 |

#### 7.3.2 AI智能导购

**前端展示**:
- AI推荐理由卡片
- 商品网格列表
- 分类筛选
- 商品详情(跳转外链)

**后端逻辑**:
```
GET /api/v1/discover/products?pet_id={pet_id}&category=食品

推荐流程:
1. 获取宠物档案(物种、年龄、体重、健康状况)
2. 获取该分类下的商品列表
3. 调用AI生成个性化推荐
4. 计算匹配度分数
5. 排序返回

响应:
{
  "ai_reason": "根据豆豆的体重管理需求...",
  "products": [
    {
      "id": "uuid",
      "name": "皇家低脂成犬粮",
      "price": 299.00,
      "ai_match_score": 95,
      "match_reasons": ["适合体重管理", "金毛专用配方"]
    }
  ]
}
```

#### 7.3.3 内容中心

**前端展示**:
- 分类Tab(健康护理/训练指南/饮食营养/日常护理)
- 文章列表
- 文章详情页

**后端逻辑**:
```
# 文章列表
GET /api/v1/discover/articles?category=健康护理&page=1

# 文章详情
GET /api/v1/discover/articles/{article_id}

# 记录阅读
POST /api/v1/discover/articles/{article_id}/view

# 点赞
POST /api/v1/discover/articles/{article_id}/like
```

#### 7.3.4 本地服务

**前端展示**:
- 服务类型筛选(医院/美容/寄养/训练)
- 服务卡片(名称、评分、距离、地址)
- 地图视图(可选)
- 服务详情页

**后端逻辑**:
```
GET /api/v1/discover/services?type=hospital&lat=31.23&lng=121.47&radius=5000

查询流程:
1. 根据用户位置计算距离
2. 按距离+评分综合排序
3. 支持筛选: 类型、评分、价格区间

服务详情:
GET /api/v1/discover/services/{service_id}

返回:
- 基础信息
- 营业时间
- 服务项目列表
- 用户评价
- 导航信息
```

---

### 7.4 Tab 4: 我的

#### 7.4.1 用户信息区

**前端展示**:
- 头像、昵称
- 会员标识
- 统计数据(宠物数、完成任务数、加入天数)

**后端逻辑**:
```
GET /api/v1/me

响应:
{
  "user": {
    "id": "uuid",
    "nickname": "宠物爱好者",
    "avatar_url": "...",
    "membership_type": "monthly",
    "membership_expire_at": "2024-12-31"
  },
  "stats": {
    "pet_count": 2,
    "task_completed_count": 156,
    "plan_completed_count": 3,
    "days_joined": 45
  }
}
```

#### 7.4.2 通知设置

**前端展示**:
- 通知开关列表
- 免打扰时段设置

**后端逻辑**:
```
GET /api/v1/me/notification-settings
PUT /api/v1/me/notification-settings

推送逻辑:
1. 检查对应通知类型是否开启
2. 检查当前时间是否在免打扰时段
3. 获取用户设备Token
4. 调用推送服务发送

免打扰验证:
if quiet_hours_enabled:
    current_time = now().time()
    if quiet_start <= current_time or current_time < quiet_end:
        skip_push()
```

#### 7.4.3 会员中心

**前端展示**:
- 当前会员状态
- 套餐选择(月度/年度/终身)
- 权益说明
- 购买按钮

**后端逻辑**:
```
# 获取会员信息
GET /api/v1/me/membership

# 购买会员
POST /api/v1/me/membership/purchase
{
  "type": "yearly",
  "payment_method": "wechat"
}

购买流程:
1. 创建订单记录
2. 调用支付平台创建支付
3. 返回支付参数给前端
4. 前端调起支付
5. 支付回调处理:
   - 更新订单状态
   - 更新用户会员信息
   - 发放会员专属优惠券
   - 发送开通成功通知
```

**会员权益**:
| 权益 | 免费 | 月度 | 年度 | 终身 |
|------|------|------|------|------|
| AI对话次数/日 | 5次 | 100次 | 500次 | 1000次 |
| AI计划生成 | 1个 | 无限 | 无限 | 无限 |
| 高级模板 | ❌ | ✅ | ✅ | ✅ |
| 健康报告 | ❌ | ❌ | ✅ | ✅ |
| 专属客服 | ❌ | ✅ | ✅ | ✅ |
| 新功能优先 | ❌ | ❌ | ❌ | ✅ |

#### 7.4.4 优惠券管理

**前端展示**:
- Tab切换(可用/已使用)
- 优惠券卡片列表
- 兑换码输入

**后端逻辑**:
```
# 获取优惠券列表
GET /api/v1/me/coupons?status=unused

# 兑换优惠券
POST /api/v1/me/coupons/redeem
{
  "code": "NEWUSER2024"
}

兑换验证(参考4.5):
1. 优惠券存在性
2. 有效期检查
3. 库存检查
4. 用户是否已领取
```

#### 7.4.5 意见反馈

**前端展示**:
- 反馈类型选择
- 内容输入框
- 截图上传
- 联系方式输入
- 提交按钮

**后端逻辑**:
```
POST /api/v1/me/feedback
{
  "type": "feature",
  "content": "希望增加多宠物切换功能",
  "contact": "13800138000",
  "attachments": ["https://..."]
}

处理流程:
1. 保存反馈记录
2. 发送通知给运营团队
3. 自动分类(NLP)
4. 创建工单(如果需要)
```

#### 7.4.6 其他设置项

**功能列表**:
| 功能 | 接口 | 说明 |
|------|------|------|
| 账号安全 | GET/PUT /api/v1/me/security | 密码修改、手机绑定 |
| 隐私设置 | GET/PUT /api/v1/me/privacy | 数据共享设置 |
| 我的订单 | GET /api/v1/me/orders | 会员订单记录 |
| 联系客服 | POST /api/v1/support/ticket | 创建客服工单 |
| 使用教程 | GET /api/v1/tutorials | 新手引导内容 |
| 关于我们 | 静态页面 | 版本信息、协议 |

---

## 附录

### A. 错误码定义

| 错误码 | 说明 |
|--------|------|
| 0 | 成功 |
| 40001 | 参数错误 |
| 40002 | 验证码错误 |
| 40003 | 用户不存在 |
| 40004 | 密码错误 |
| 40101 | 未登录 |
| 40102 | Token过期 |
| 40103 | 权限不足 |
| 40301 | 资源不存在 |
| 40302 | 资源已存在 |
| 42901 | 请求过于频繁 |
| 50001 | 服务器内部错误 |
| 50002 | AI服务不可用 |
| 50003 | 第三方服务错误 |

### B. 环境变量配置

```env
# 数据库
DATABASE_URL=postgresql://user:pass@localhost:5432/pet_butler

# Redis
REDIS_URL=redis://localhost:6379/0

# JWT
JWT_SECRET=your-secret-key
JWT_ACCESS_EXPIRE=7200
JWT_REFRESH_EXPIRE=1209600

# AI服务
OPENAI_API_KEY=sk-xxx
OPENAI_MODEL=gpt-4

# 对象存储
OSS_ACCESS_KEY=xxx
OSS_SECRET_KEY=xxx
OSS_BUCKET=pet-butler

# 推送服务
PUSH_APP_KEY=xxx
PUSH_MASTER_SECRET=xxx

# 支付
WECHAT_PAY_APP_ID=xxx
WECHAT_PAY_MCH_ID=xxx
```

### C. 定时任务列表

| 任务 | Cron表达式 | 说明 |
|------|------------|------|
| 生成每日预警 | 0 2 * * * | 每日凌晨2点 |
| 清理过期Token | 0 3 * * * | 每日凌晨3点 |
| 刷新推荐内容 | 0 4 * * * | 每日凌晨4点 |
| 计算健康评分 | 0 */6 * * * | 每6小时 |
| 检查会员到期 | 0 8 * * * | 每日早8点 |
| 发送任务提醒 | */30 * * * * | 每30分钟 |

---

**文档结束**
