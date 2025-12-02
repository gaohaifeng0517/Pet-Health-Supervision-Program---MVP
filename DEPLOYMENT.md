# 宠物AI管家 - 部署指南

## 项目概述

本项目包含三个主要部分：
1. **后端服务** (Python/FastAPI) - 位于 `server/` 目录
2. **前端应用** (Vue/UniApp) - 位于 `uniapp/` 目录
3. **AI模块** (LangChain) - 集成在后端服务中

---

## 一、环境要求

### 后端环境
- Python 3.10+
- PostgreSQL 14+
- pip (Python包管理器)

### 前端环境
- Node.js 18+
- npm 或 yarn
- HBuilderX (可选，用于App打包)

---

## 二、后端部署

### 2.1 本地开发部署

```bash
# 1. 进入后端目录
cd MVP/server

# 2. 创建Python虚拟环境
python -m venv venv

# 3. 激活虚拟环境
# Linux/macOS:
source venv/bin/activate
# Windows:
.\venv\Scripts\activate

# 4. 安装依赖
pip install -r requirements.txt

# 5. 配置环境变量
cp .env.example .env
# 编辑 .env 文件，填入以下配置：
# - DATABASE_URL: PostgreSQL连接地址
# - OPENAI_API_KEY: OpenAI API密钥
# - JWT_SECRET: JWT签名密钥（生产环境请使用随机字符串）

# 6. 初始化数据库
python -m scripts.init_db

# 7. 启动开发服务器
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

### 2.2 生产环境部署

#### 方案A：使用 Gunicorn + Nginx

```bash
# 1. 安装生产依赖
pip install gunicorn

# 2. 启动服务
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:3000
```

Nginx配置示例：
```nginx
server {
    listen 80;
    server_name api.petbutler.com;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

#### 方案B：使用 Docker

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "3000"]
```

```bash
# 构建镜像
docker build -t pet-butler-api .

# 运行容器
docker run -d -p 3000:3000 \
  -e DATABASE_URL="postgresql://..." \
  -e OPENAI_API_KEY="sk-..." \
  -e JWT_SECRET="your-secret" \
  pet-butler-api
```

#### 方案C：云平台部署

**阿里云/腾讯云 ECS：**
1. 购买云服务器（推荐2核4G以上）
2. 安装Python 3.10+、PostgreSQL
3. 按照本地开发步骤部署

**Vercel/Railway (PaaS)：**
1. 连接GitHub仓库
2. 设置环境变量
3. 自动部署

---

## 三、前端部署

### 3.1 H5 网页版

```bash
# 1. 进入前端目录
cd MVP/uniapp

# 2. 安装依赖
npm install

# 3. 修改API地址
# 编辑 utils/request.js，将 BASE_URL 改为后端地址

# 4. 开发模式
npm run dev:h5

# 5. 生产构建
npm run build:h5
# 构建产物在 dist/build/h5 目录
```

部署H5：
```bash
# 将 dist/build/h5 目录部署到任意静态服务器
# 如 Nginx、Apache、Vercel、Netlify 等
```

### 3.2 微信小程序

```bash
# 1. 构建小程序
npm run build:mp-weixin

# 2. 打开微信开发者工具
# 导入项目：dist/build/mp-weixin

# 3. 配置小程序
# - 在 manifest.json 中填入小程序 AppID
# - 在微信公众平台配置服务器域名

# 4. 上传并提交审核
```

### 3.3 App (Android/iOS)

```bash
# 1. 构建App
npm run build:app

# 2. 使用HBuilderX打开项目
# 发行 -> 原生App-云打包

# 或使用离线打包SDK
```

---

## 四、数据库配置

### 4.1 PostgreSQL 安装

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install postgresql postgresql-contrib

# 创建数据库和用户
sudo -u postgres psql
CREATE DATABASE pet_butler;
CREATE USER petuser WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE pet_butler TO petuser;
\q
```

**Docker:**
```bash
docker run -d \
  --name postgres \
  -e POSTGRES_DB=pet_butler \
  -e POSTGRES_USER=petuser \
  -e POSTGRES_PASSWORD=your_password \
  -p 5432:5432 \
  postgres:14
```

### 4.2 数据库迁移

```bash
# 初始化表结构和示例数据
cd MVP/server
python -m scripts.init_db
```

---

## 五、AI模块配置

### 5.1 OpenAI API

1. 访问 https://platform.openai.com 获取API Key
2. 在 `.env` 中配置：
```
OPENAI_API_KEY=sk-your-api-key
OPENAI_MODEL=gpt-3.5-turbo
```

### 5.2 成本优化

- 使用 `gpt-3.5-turbo` 替代 `gpt-4` 降低成本
- 实现缓存机制，减少重复请求
- 限制对话历史长度（默认保留最近6条）

---

## 六、环境变量清单

### 后端 (.env)

| 变量名 | 必需 | 说明 | 示例 |
|--------|------|------|------|
| DATABASE_URL | 是 | PostgreSQL连接URL | postgresql://user:pass@localhost:5432/pet_butler |
| OPENAI_API_KEY | 是 | OpenAI API密钥 | sk-xxx |
| JWT_SECRET | 是 | JWT签名密钥 | random-32-char-string |
| OPENAI_MODEL | 否 | 使用的模型 | gpt-3.5-turbo |
| JWT_EXPIRE_HOURS | 否 | Token过期时间(小时) | 168 |

### 前端

| 变量名 | 说明 | 配置位置 |
|--------|------|----------|
| BASE_URL | 后端API地址 | utils/request.js |

---

## 七、常见问题

### Q1: 数据库连接失败
- 检查 DATABASE_URL 格式是否正确
- 确认PostgreSQL服务已启动
- 检查用户权限和密码

### Q2: OpenAI请求超时
- 检查网络连接
- 确认API Key有效且有额度
- 考虑使用代理

### Q3: 小程序无法调用API
- 在微信公众平台配置服务器域名
- 确保API使用HTTPS
- 检查合法域名配置

### Q4: 图片无法显示
- 检查静态资源路径
- 确认图片已正确上传
- 检查CDN配置

---

## 八、安全建议

1. **生产环境务必修改 JWT_SECRET**
2. **使用 HTTPS 保护数据传输**
3. **定期更新依赖包**
4. **配置防火墙，仅开放必要端口**
5. **数据库定期备份**
6. **日志脱敏，不记录敏感信息**

---

## 九、监控与日志

### 推荐工具
- **日志**: loguru (Python) / uni.setStorageSync (前端)
- **监控**: Prometheus + Grafana
- **错误追踪**: Sentry
- **性能监控**: New Relic / 阿里云ARMS

### 日志配置
```python
# 在 main.py 中添加
import logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

---

## 十、联系与支持

如遇到部署问题，请提供以下信息：
1. 操作系统版本
2. Python/Node.js 版本
3. 错误日志截图
4. 相关配置文件（脱敏后）
