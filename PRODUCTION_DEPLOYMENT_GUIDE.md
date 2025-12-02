# 🚀 宠物管家项目上线发布流程

## 📋 目录
1. [文档整理](#1-文档整理)
2. [安全加固](#2-安全加固)
3. [环境配置](#3-环境配置)
4. [代码审查](#4-代码审查)
5. [部署准备](#5-部署准备)
6. [正式部署](#6-正式部署)
7. [上线后监控](#7-上线后监控)

---

## 1. 文档整理

### 1.1 清理开发文档
需要删除或移动到 `docs/development/` 目录的文件：

```bash
# 创建开发文档目录
mkdir -p docs/development

# 移动开发相关文档
mv *_COMPLETE.md docs/development/
mv *_STATUS.md docs/development/
mv *_FIX.md docs/development/
mv BUGFIX*.md docs/development/
mv IMPLEMENTATION_SUMMARY.md docs/development/
mv backend-design.md docs/development/
mv data.md docs/development/
mv ROADMAP.md docs/development/

# 移动测试脚本
mkdir -p tests
mv test_*.py tests/
mv test_*.sh tests/
mv create_test_image.py tests/
```

### 1.2 保留的核心文档
- `README.md` - 项目主文档
- `DEPLOYMENT.md` - 部署指南
- `LICENSE` - 开源协议（如需要）
- `.gitignore` - Git忽略配置

### 1.3 创建生产环境文档
需要创建以下文档：
- `PRODUCTION_README.md` - 生产环境说明
- `SECURITY.md` - 安全说明
- `API_DOCUMENTATION.md` - API文档（不含敏感信息）

---

## 2. 安全加固

### 2.1 移除敏感信息

#### ✅ 需要检查的文件：
- [ ] `.env` - 不应提交到Git
- [ ] `.env.production` - 移除真实的API密钥
- [ ] `server/.env.example` - 移除真实的API密钥
- [ ] 所有配置文件中的数据库密码
- [ ] 所有配置文件中的JWT密钥
- [ ] 代码注释中的个人信息

#### 🔒 安全检查清单：

```bash
# 1. 检查Git历史中的敏感信息
git log --all --full-history --source -- '*env*'

# 2. 搜索可能的API密钥
grep -r "sk-" . --exclude-dir={node_modules,.git,dist}
grep -r "DASHSCOPE_API_KEY" . --exclude-dir={node_modules,.git,dist}

# 3. 搜索数据库密码
grep -r "postgres:postgres" . --exclude-dir={node_modules,.git,dist}

# 4. 搜索JWT密钥
grep -r "JWT_SECRET" . --exclude-dir={node_modules,.git,dist}
```

### 2.2 更新 .gitignore

```bash
# 环境变量文件
.env
.env.local
.env.production
.env.*.local

# 数据库文件
*.db
*.sqlite
*.sqlite3

# 日志文件
logs/
*.log

# 临时文件
tmp/
temp/
*.tmp

# 密钥文件
*.pem
*.key
secrets/

# 开发文档
docs/development/
```

### 2.3 配置文件安全化

#### server/config.py 修改：
```python
# 移除默认的敏感值
JWT_SECRET: str = os.environ.get("JWT_SECRET")  # 必须从环境变量获取
DASHSCOPE_API_KEY: str = os.environ.get("DASHSCOPE_API_KEY")  # 必须从环境变量获取

# 添加启动检查
def validate_production_config():
    if not settings.JWT_SECRET or settings.JWT_SECRET == "your-super-secret-key-change-in-production":
        raise ValueError("生产环境必须设置安全的JWT_SECRET")
    if not settings.DASHSCOPE_API_KEY:
        raise ValueError("生产环境必须设置DASHSCOPE_API_KEY")
    if settings.DEBUG:
        print("⚠️  警告：生产环境不应开启DEBUG模式")
```

### 2.4 API响应安全

#### 移除错误信息中的敏感数据：
```python
# 不要在生产环境返回详细的错误堆栈
if not settings.DEBUG:
    # 返回通用错误信息
    raise HTTPException(status_code=500, detail="服务器内部错误")
else:
    # 开发环境可以返回详细信息
    raise HTTPException(status_code=500, detail=f"错误详情: {str(e)}")
```

### 2.5 数据库安全

```python
# 1. 使用强密码
DB_PASSWORD: 至少16位，包含大小写字母、数字、特殊字符

# 2. 限制数据库访问
# 在 docker-compose.yml 中不要暴露5432端口到外网
# ports:
#   - "127.0.0.1:5432:5432"  # 只允许本地访问

# 3. 定期备份
# 设置自动备份脚本
```

### 2.6 CORS配置

```python
# server/main.py
from fastapi.middleware.cors import CORSMiddleware

# 生产环境只允许特定域名
if settings.DEBUG:
    origins = ["*"]
else:
    origins = [
        "https://your-domain.com",
        "https://www.your-domain.com",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### 2.7 速率限制

```python
# 安装: pip install slowapi
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# 在路由上添加限制
@router.post("/analyze")
@limiter.limit("10/minute")  # 每分钟最多10次请求
async def analyze_food(...):
    ...
```

---

## 3. 环境配置

### 3.1 生产环境变量模板

创建 `server/.env.production.template`：

```bash
# ==========================================
# 生产环境配置模板
# 使用方法: 复制此文件为 .env 并填写真实值
# ==========================================

# 数据库配置
DATABASE_URL=postgresql://postgres:YOUR_SECURE_PASSWORD@postgres:5432/pet_butler
DB_PASSWORD=YOUR_SECURE_PASSWORD

# AI服务配置
DASHSCOPE_API_KEY=YOUR_DASHSCOPE_API_KEY
AI_MODEL=qwen-turbo
AI_VISION_MODEL=qwen-vl-plus

# JWT配置（使用以下命令生成随机密钥）
# python -c "import secrets; print(secrets.token_urlsafe(32))"
JWT_SECRET=YOUR_RANDOM_JWT_SECRET
JWT_EXPIRE_HOURS=168

# 服务配置
API_HOST=0.0.0.0
API_PORT=3000
DEBUG=false

# 允许的域名（CORS）
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

### 3.2 生成安全密钥

```bash
# 生成JWT密钥
python3 -c "import secrets; print('JWT_SECRET=' + secrets.token_urlsafe(32))"

# 生成数据库密码
python3 -c "import secrets; print('DB_PASSWORD=' + secrets.token_urlsafe(24))"
```

---

## 4. 代码审查

### 4.1 安全审查清单

- [ ] 所有API端点都有认证保护
- [ ] 所有用户输入都经过验证
- [ ] 文件上传有大小和类型限制
- [ ] SQL查询使用参数化（防止SQL注入）
- [ ] 密码使用bcrypt加密存储
- [ ] 没有硬编码的密钥或密码
- [ ] 错误信息不泄露敏感信息
- [ ] 日志不记录敏感数据（密码、token等）

### 4.2 性能优化

- [ ] 数据库查询添加索引
- [ ] 图片上传添加压缩
- [ ] API响应添加缓存
- [ ] 静态资源使用CDN
- [ ] 数据库连接池配置

### 4.3 代码质量

```bash
# Python代码检查
pip install pylint black
black server/  # 格式化代码
pylint server/  # 代码质量检查

# JavaScript代码检查
cd web
npm run lint
npm run format
```

---

## 5. 部署准备

### 5.1 服务器要求

**最低配置：**
- CPU: 2核
- 内存: 4GB
- 硬盘: 20GB SSD
- 带宽: 5Mbps

**推荐配置：**
- CPU: 4核
- 内存: 8GB
- 硬盘: 50GB SSD
- 带宽: 10Mbps

### 5.2 域名和SSL证书

```bash
# 1. 购买域名
# 推荐: 阿里云、腾讯云、Cloudflare

# 2. 配置DNS解析
# A记录: your-domain.com -> 服务器IP
# A记录: www.your-domain.com -> 服务器IP

# 3. 申请SSL证书（Let's Encrypt免费）
sudo apt install certbot
sudo certbot certonly --standalone -d your-domain.com -d www.your-domain.com
```

### 5.3 服务器初始化

```bash
# 1. 更新系统
sudo apt update && sudo apt upgrade -y

# 2. 安装Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 3. 安装Docker Compose
sudo apt install docker-compose -y

# 4. 配置防火墙
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable

# 5. 创建应用目录
sudo mkdir -p /opt/pet-butler
sudo chown $USER:$USER /opt/pet-butler
```

### 5.4 配置Nginx反向代理

创建 `nginx.conf`：

```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    
    # 重定向到HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com www.your-domain.com;
    
    # SSL证书
    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;
    
    # SSL配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # 前端
    location / {
        proxy_pass http://localhost:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
    
    # 后端API
    location /api {
        proxy_pass http://localhost:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 文件上传大小限制
        client_max_body_size 10M;
    }
}
```

---

## 6. 正式部署

### 6.1 部署步骤

```bash
# 1. 克隆代码到服务器
cd /opt/pet-butler
git clone <your-repo-url> .

# 2. 配置环境变量
cp server/.env.production.template server/.env
nano server/.env  # 填写真实的配置值

# 3. 构建并启动服务
docker-compose up -d --build

# 4. 检查服务状态
docker-compose ps
docker-compose logs -f

# 5. 初始化数据库
docker-compose exec backend python -c "from services.database import init_db; import asyncio; asyncio.run(init_db())"

# 6. 测试服务
curl http://localhost:3000/health
curl http://localhost:80
```

### 6.2 更新 docker-compose.yml

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    container_name: pet_butler_db
    environment:
      POSTGRES_DB: pet_butler
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    # 不要暴露端口到外网
    expose:
      - "5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups  # 备份目录
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - pet_butler_network

  backend:
    build:
      context: ./server
      dockerfile: Dockerfile
    container_name: pet_butler_backend
    env_file:
      - ./server/.env
    expose:
      - "3000"
    depends_on:
      postgres:
        condition: service_healthy
    restart: unless-stopped
    networks:
      - pet_butler_network
    # 健康检查
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:3000/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  frontend:
    build:
      context: ./web
      dockerfile: Dockerfile
    container_name: pet_butler_frontend
    expose:
      - "80"
    depends_on:
      - backend
    restart: unless-stopped
    networks:
      - pet_butler_network

  nginx:
    image: nginx:alpine
    container_name: pet_butler_nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - frontend
      - backend
    restart: unless-stopped
    networks:
      - pet_butler_network

networks:
  pet_butler_network:
    driver: bridge

volumes:
  postgres_data:
```

---

## 7. 上线后监控

### 7.1 日志监控

```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f postgres

# 查看错误日志
docker-compose logs --tail=100 backend | grep ERROR
```

### 7.2 性能监控

```bash
# 安装监控工具
docker run -d \
  --name=prometheus \
  -p 9090:9090 \
  prom/prometheus

docker run -d \
  --name=grafana \
  -p 3001:3000 \
  grafana/grafana
```

### 7.3 数据库备份

创建 `backup.sh`：

```bash
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/opt/pet-butler/backups"
DB_NAME="pet_butler"

# 创建备份
docker-compose exec -T postgres pg_dump -U postgres $DB_NAME > "$BACKUP_DIR/backup_$DATE.sql"

# 压缩备份
gzip "$BACKUP_DIR/backup_$DATE.sql"

# 删除30天前的备份
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete

echo "备份完成: backup_$DATE.sql.gz"
```

```bash
# 设置定时备份（每天凌晨2点）
crontab -e
# 添加: 0 2 * * * /opt/pet-butler/backup.sh
```

### 7.4 健康检查

创建 `health_check.sh`：

```bash
#!/bin/bash

# 检查后端API
if curl -f http://localhost:3000/health > /dev/null 2>&1; then
    echo "✅ 后端服务正常"
else
    echo "❌ 后端服务异常"
    # 发送告警（邮件、短信等）
fi

# 检查前端
if curl -f http://localhost:80 > /dev/null 2>&1; then
    echo "✅ 前端服务正常"
else
    echo "❌ 前端服务异常"
fi

# 检查数据库
if docker-compose exec -T postgres pg_isready -U postgres > /dev/null 2>&1; then
    echo "✅ 数据库服务正常"
else
    echo "❌ 数据库服务异常"
fi
```

---

## 8. 应急预案

### 8.1 服务回滚

```bash
# 1. 停止当前服务
docker-compose down

# 2. 切换到上一个版本
git checkout <previous-commit>

# 3. 重新构建并启动
docker-compose up -d --build
```

### 8.2 数据恢复

```bash
# 从备份恢复数据库
gunzip -c /opt/pet-butler/backups/backup_YYYYMMDD_HHMMSS.sql.gz | \
  docker-compose exec -T postgres psql -U postgres pet_butler
```

### 8.3 紧急联系方式

在 `SECURITY.md` 中添加：
```markdown
## 安全问题报告

如发现安全漏洞，请发送邮件至: security@your-domain.com
请勿公开披露，我们会在24小时内响应。
```

---

## 9. 检查清单

### 部署前检查
- [ ] 所有敏感信息已移除
- [ ] 环境变量已正确配置
- [ ] SSL证书已申请并配置
- [ ] 防火墙规则已设置
- [ ] 数据库密码已更改
- [ ] JWT密钥已更改
- [ ] DEBUG模式已关闭
- [ ] CORS配置正确
- [ ] 速率限制已启用
- [ ] 日志系统已配置
- [ ] 备份脚本已设置

### 部署后检查
- [ ] 所有服务正常运行
- [ ] API接口可正常访问
- [ ] 前端页面正常显示
- [ ] 用户注册登录正常
- [ ] 文件上传功能正常
- [ ] AI分析功能正常
- [ ] HTTPS正常工作
- [ ] 日志正常记录
- [ ] 监控系统正常
- [ ] 备份任务正常执行

---

## 10. 常见问题

### Q1: 如何更新应用？
```bash
cd /opt/pet-butler
git pull
docker-compose up -d --build
```

### Q2: 如何查看日志？
```bash
docker-compose logs -f backend
```

### Q3: 如何重启服务？
```bash
docker-compose restart backend
```

### Q4: 数据库连接失败？
检查 DATABASE_URL 配置和数据库服务状态

### Q5: AI服务调用失败？
检查 DASHSCOPE_API_KEY 是否正确，余额是否充足

---

## 📞 技术支持

- 文档: https://your-domain.com/docs
- 问题反馈: https://github.com/your-repo/issues
- 邮件: support@your-domain.com

---

**最后更新**: 2024-12-02
**版本**: 1.0.0
