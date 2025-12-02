# 🐾 宠物管家 - Pet Butler

一个智能的宠物健康管理系统，提供AI驱动的健康咨询、食物分析、任务提醒等功能。

## ✨ 主要功能

- 🐕 **宠物档案管理** - 记录宠物的基本信息、健康状况
- 🤖 **AI健康咨询** - 基于通义千问的智能问答系统
- 🍖 **食物成分分析** - 上传配料表图片，AI自动分析营养成分
- 📋 **任务提醒** - 喂食、遛狗、体检等任务管理
- 📊 **健康记录** - 疫苗、体检、用药记录追踪

## 🚀 快速开始

### 环境要求

- Docker 20.10+
- Docker Compose 2.0+
- 2核CPU / 4GB内存 / 20GB硬盘

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd pet-butler
```

2. **配置环境变量**
```bash
cp server/.env.production.template server/.env
nano server/.env  # 填写配置
```

必需配置项：
- `DASHSCOPE_API_KEY` - 阿里云通义千问API密钥
- `JWT_SECRET` - JWT加密密钥（32位以上随机字符串）
- `DB_PASSWORD` - 数据库密码

3. **启动服务**
```bash
docker-compose up -d
```

4. **验证服务**
```bash
# 检查服务状态
docker-compose ps

# 健康检查
curl http://localhost:3000/health
```

## 📖 使用指南

### 访问应用

- 前端: http://localhost:80
- 后端API: http://localhost:3000
- API文档: http://localhost:3000/docs

### 首次使用

1. 注册账号
2. 添加宠物信息
3. 开始使用各项功能

## 🔧 维护

### 查看日志
```bash
docker-compose logs -f backend
```

### 重启服务
```bash
docker-compose restart
```

### 更新应用
```bash
git pull
docker-compose up -d --build
```

### 数据备份
```bash
./backup.sh
```

## 📊 技术栈

- **后端**: FastAPI + Python 3.11
- **前端**: Vue 3 + Vite
- **数据库**: PostgreSQL 15
- **AI**: 阿里云通义千问
- **部署**: Docker + Docker Compose

## 🔒 安全

- 所有API接口需要JWT认证
- 密码使用bcrypt加密
- 支持HTTPS部署
- 文件上传大小和类型限制
- API速率限制

## 📝 API文档

详细的API文档请访问: http://localhost:3000/docs

主要接口：
- `POST /api/auth/register` - 用户注册
- `POST /api/auth/login` - 用户登录
- `GET /api/pets` - 获取宠物列表
- `POST /api/ai/chat` - AI对话
- `POST /api/food-analysis/analyze` - 食物分析

## 🐛 问题反馈

如遇到问题，请查看：
1. 日志文件: `docker-compose logs`
2. 健康检查: `./health_check.sh`
3. 常见问题: 见下方FAQ

## ❓ 常见问题

### Q: 如何获取阿里云API密钥？
A: 访问 https://dashscope.console.aliyun.com/ 注册并创建API密钥

### Q: 忘记密码怎么办？
A: 目前需要直接修改数据库，后续版本会添加找回密码功能

### Q: 如何修改端口？
A: 修改 `docker-compose.yml` 中的端口映射

### Q: 数据存储在哪里？
A: 数据存储在Docker volume中，位置: `/var/lib/docker/volumes/`

## 📄 许可证

[MIT License](LICENSE)

## 🙏 致谢

- [FastAPI](https://fastapi.tiangolo.com/)
- [Vue.js](https://vuejs.org/)
- [阿里云通义千问](https://tongyi.aliyun.com/)

---

**版本**: 1.0.0  
**最后更新**: 2024-12-02
