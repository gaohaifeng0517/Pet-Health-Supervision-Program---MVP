# Docker 生产环境部署指南

本指南基于 DEPLOYMENT.md 中的方案B，使用Docker Compose进行一键部署。

## 一、前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少2GB可用内存
- 至少10GB可用磁盘空间

## 二、快速开始

### 2.1 配置环境变量

```bash
# 复制环境变量模板
cp .env.production .env

# 编辑.env文件，填入以下必需配置：
# - DB_PASSWORD: 数据库密码（建议使用强密码）
# - DASHSCOPE_API_KEY: 阿里云通义千问API密钥
# - JWT_SECRET: JWT签名密钥（建议使用32位以上随机字符串）
```

生成安全的JWT密钥：
```bash
# 使用openssl生成随机密钥
openssl rand -hex 32
```

### 2.2 启动服务

```bash
# 构建并启动所有服务
docker-compose up -d

# 查看服务状态
docker-compose ps

# 查看日志
docker-compose logs -f
```

### 2.3 初始化数据库

```bash
# 进入后端容器
docker-compose exec backend bash

# 运行数据库初始化脚本
python scripts/init_db.py

# 退出容器
exit
```

### 2.4 访问应用

- **前端H5应用**: http://localhost
- **后端API**: http://localhost:3000
- **API文档**: http://localhost:3000/docs

## 三、服务管理

### 3.1 常用命令

```bash
# 启动服务
docker-compose up -d

# 停止服务
docker-compose stop

# 重启服务
docker-compose restart

# 停止并删除容器
docker-compose down

# 停止并删除容器及数据卷（谨慎使用！）
docker-compose down -v

# 查看日志
docker-compose logs -f [service_name]

# 进入容器
docker-compose exec [service_name] bash
```

### 3.2 单独管理服务

```bash
# 重启后端服务
docker-compose restart backend

# 查看后端日志
docker-compose logs -f backend

# 重新构建并启动后端
docker-compose up -d --build backend
```

## 四、生产环境优化

### 4.1 使用生产级Web服务器

修改 `server/Dockerfile`，使用Gunicorn：

```dockerfile
# 在requirements.txt中添加
gunicorn

# 修改CMD命令
CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:3000"]
```

### 4.2 配置Nginx反向代理

创建 `nginx/nginx.conf`：

```nginx
upstream backend {
    server backend:3000;
}

server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        proxy_pass http://frontend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    # 后端API
    location /api/ {
        proxy_pass http://backend/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

### 4.3 启用HTTPS

使用Let's Encrypt获取免费SSL证书：

```bash
# 安装certbot
apt-get install certbot python3-certbot-nginx

# 获取证书
certbot --nginx -d your-domain.com

# 自动续期
certbot renew --dry-run
```

### 4.4 数据备份

```bash
# 备份数据库
docker-compose exec postgres pg_dump -U postgres pet_butler > backup_$(date +%Y%m%d).sql

# 恢复数据库
docker-compose exec -T postgres psql -U postgres pet_butler < backup_20241202.sql
```

## 五、监控与日志

### 5.1 查看资源使用

```bash
# 查看容器资源使用情况
docker stats

# 查看特定容器
docker stats pet_butler_backend
```

### 5.2 日志管理

```bash
# 查看最近100行日志
docker-compose logs --tail=100 backend

# 实时查看日志
docker-compose logs -f backend

# 导出日志
docker-compose logs backend > backend.log
```

### 5.3 健康检查

```bash
# 检查后端API健康状态
curl http://localhost:3000/health

# 检查数据库连接
docker-compose exec postgres pg_isready -U postgres
```

## 六、故障排查

### 6.1 容器无法启动

```bash
# 查看容器日志
docker-compose logs [service_name]

# 检查容器状态
docker-compose ps

# 重新构建镜像
docker-compose build --no-cache [service_name]
```

### 6.2 数据库连接失败

```bash
# 检查数据库是否就绪
docker-compose exec postgres pg_isready

# 检查数据库日志
docker-compose logs postgres

# 进入数据库容器
docker-compose exec postgres psql -U postgres -d pet_butler
```

### 6.3 端口冲突

如果端口被占用，修改 `docker-compose.yml` 中的端口映射：

```yaml
ports:
  - "8080:80"  # 将前端端口改为8080
  - "3001:3000"  # 将后端端口改为3001
```

## 七、安全建议

1. **修改默认密码**: 生产环境务必修改数据库密码和JWT密钥
2. **限制端口访问**: 使用防火墙限制数据库端口(5432)仅内网访问
3. **启用HTTPS**: 生产环境必须使用HTTPS
4. **定期更新**: 定期更新Docker镜像和依赖包
5. **日志脱敏**: 确保日志中不包含敏感信息
6. **备份策略**: 建立定期备份机制

## 八、性能优化

### 8.1 数据库优化

```bash
# 进入数据库容器
docker-compose exec postgres psql -U postgres -d pet_butler

# 创建索引（如果还没有）
CREATE INDEX IF NOT EXISTS idx_pets_user_id ON pets(user_id);
CREATE INDEX IF NOT EXISTS idx_tasks_pet_date ON tasks(pet_id, created_at);
```

### 8.2 应用缓存

考虑添加Redis缓存服务：

```yaml
# 在docker-compose.yml中添加
redis:
  image: redis:7-alpine
  container_name: pet_butler_redis
  ports:
    - "6379:6379"
  restart: unless-stopped
  networks:
    - pet_butler_network
```

## 九、扩展部署

### 9.1 多实例部署

```bash
# 启动多个后端实例
docker-compose up -d --scale backend=3
```

### 9.2 使用外部数据库

如果使用云数据库（如阿里云RDS），修改 `.env`：

```bash
DATABASE_URL=postgresql://user:password@your-rds-host:5432/pet_butler
```

然后在 `docker-compose.yml` 中移除postgres服务。

## 十、更新部署

```bash
# 1. 拉取最新代码
git pull

# 2. 重新构建镜像
docker-compose build

# 3. 停止旧容器
docker-compose down

# 4. 启动新容器
docker-compose up -d

# 5. 查看日志确认启动成功
docker-compose logs -f
```

## 十一、联系支持

如遇到部署问题，请提供：
1. Docker版本: `docker --version`
2. Docker Compose版本: `docker-compose --version`
3. 错误日志: `docker-compose logs`
4. 系统信息: `uname -a`
