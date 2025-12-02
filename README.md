# 宠物AI管家 - MVP实现

智能宠物健康管理助手，基于AI技术为宠物主人提供全方位的宠物护理服务。

## 项目结构

```
MVP/
├── README.md                    # 本文件
├── DEPLOYMENT.md                # 详细部署指南
│
├── server/                      # 后端服务 (Python/FastAPI)
│   ├── main.py                  # 应用入口
│   ├── config.py                # 配置管理
│   ├── requirements.txt         # Python依赖
│   ├── .env.example             # 环境变量模板
│   │
│   ├── api/                     # API路由
│   │   ├── auth.py              # 认证 (注册/登录)
│   │   ├── pets.py              # 宠物管理
│   │   ├── tasks.py             # 任务管理
│   │   ├── health.py            # 健康记录
│   │   ├── plans.py             # AI计划
│   │   ├── ai.py                # AI对话
│   │   └── discover.py          # 发现页
│   │
│   ├── ai/                      # AI模块 (LangChain)
│   │   ├── llm.py               # LLM客户端
│   │   ├── prompts.py           # Prompt模板
│   │   ├── utils.py             # 工具函数
│   │   └── chains/              # LangChain Chains
│   │       ├── chat_chain.py    # 对话Chain
│   │       └── plan_chain.py    # 计划生成Chain
│   │
│   ├── services/
│   │   └── database.py          # 数据库操作
│   │
│   ├── models/
│   │   └── schemas.py           # Pydantic模型
│   │
│   └── scripts/
│       └── init_db.py           # 数据库初始化
│
└── uniapp/                      # 前端应用 (Vue/UniApp)
    ├── manifest.json            # UniApp配置
    ├── pages.json               # 页面路由配置
    ├── App.vue                  # 根组件
    ├── main.js                  # 入口文件
    ├── package.json             # Node依赖
    │
    ├── pages/                   # 页面组件
    │   ├── home/                # Tab1: AI驾驶舱
    │   ├── health/              # Tab2: 健康管理
    │   ├── discover/            # Tab3: 发现
    │   ├── profile/             # Tab4: 我的
    │   └── login/               # 登录页
    │
    ├── api/                     # API调用层
    │   ├── auth.js              # 认证API
    │   ├── pets.js              # 宠物API
    │   ├── tasks.js             # 任务API
    │   ├── health.js            # 健康记录API
    │   ├── plans.js             # 计划API
    │   ├── ai.js                # AI对话API
    │   └── discover.js          # 发现API
    │
    ├── store/                   # Vuex状态管理
    │   └── index.js
    │
    ├── utils/                   # 工具函数
    │   ├── auth.js              # 认证工具
    │   └── request.js           # 请求封装
    │
    └── static/                  # 静态资源
```

## 技术栈

### 后端
- **框架**: FastAPI (Python 3.10+)
- **数据库**: PostgreSQL 14+
- **AI**: LangChain + OpenAI GPT
- **认证**: JWT (PyJWT)

### 前端
- **框架**: Vue 3 + UniApp
- **状态管理**: Vuex 4
- **平台**: H5 / 微信小程序 / App

## 快速开始

### 1. 后端启动

```bash
cd MVP/server

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/macOS

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入 DATABASE_URL 和 OPENAI_API_KEY

# 初始化数据库
python -m scripts.init_db

# 启动服务 (端口3000)
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

### 2. 前端启动

```bash
cd MVP/uniapp

# 安装依赖
npm install

# 修改API地址 (utils/request.js)
# 将 BASE_URL 改为后端地址

# H5开发模式 (端口5000)
npm run dev:h5

# 微信小程序
npm run dev:mp-weixin
```

### 3. API文档

启动后端后访问: http://localhost:3000/docs

## 核心功能

### Tab 1: AI驾驶舱 (首页)
- 宠物状态卡片
- AI预警提醒
- 今日任务清单
- AI管家对话

### Tab 2: 健康管理
- 宠物档案
- 健康记录时间线
- AI计划库 (饮食/训练/康复/用药)

### Tab 3: 发现
- 趣味测试
- 科普文章
- 本地服务

### Tab 4: 我的
- 个人信息
- 账户管理
- 增值服务

## AI模块说明

### ChatChain (对话)
- 基于宠物档案的上下文对话
- 支持6条历史消息记忆
- 专业宠物护理知识

### PlanChain (计划生成)
- 4种预设计划类型 + 自定义
- 根据宠物信息生成个性化计划
- 支持备注和目标设定

## 数据库表结构

| 表名 | 说明 |
|------|------|
| users | 用户表 |
| pets | 宠物表 |
| tasks | 日常任务表 |
| health_records | 健康记录表 |
| plans | 护理计划表 |
| plan_tasks | 计划任务表 |
| articles | 文章表 |

## 部署说明

详细部署步骤请参考 [DEPLOYMENT.md](./DEPLOYMENT.md)

支持的部署方式：
- 本地开发
- Docker 容器
- 云服务器 (ECS)
- PaaS 平台 (Vercel/Railway)

## 环境变量

### 后端必需配置
```
DATABASE_URL=postgresql://user:pass@localhost:5432/pet_butler
OPENAI_API_KEY=sk-your-openai-api-key
JWT_SECRET=your-jwt-secret-key
```

### 可选配置
```
OPENAI_MODEL=gpt-3.5-turbo
JWT_EXPIRE_HOURS=168
```

## 相关文档

- [升级路线图](./ROADMAP.md) - MVP到完整版的升级计划
- [部署指南](./DEPLOYMENT.md) - 详细部署步骤
- [后端API设计](../mvp-docs/00-backend-api-design.md)
- [前端设计](../mvp-docs/01-frontend-design.md)
- [LangChain AI设计](../mvp-docs/02-langchain-ai-design.md)
- [部署指南](../mvp-docs/03-deployment-guide.md)

## 许可证

MIT License
