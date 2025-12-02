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