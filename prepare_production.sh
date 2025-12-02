#!/bin/bash

# 宠物管家项目生产环境准备脚本
# 用途: 自动整理文档、检查安全问题、准备部署

set -e

echo "🚀 开始准备生产环境..."
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 1. 创建必要的目录
echo "📁 创建目录结构..."
mkdir -p docs/development
mkdir -p tests
mkdir -p backups
mkdir -p logs

# 2. 移动开发文档
echo "📝 整理开发文档..."
mv *_COMPLETE.md docs/development/ 2>/dev/null || true
mv *_STATUS.md docs/development/ 2>/dev/null || true
mv *_FIX.md docs/development/ 2>/dev/null || true
mv *_READY.md docs/development/ 2>/dev/null || true
mv *_USAGE.md docs/development/ 2>/dev/null || true
mv BUGFIX*.md docs/development/ 2>/dev/null || true
mv IMPLEMENTATION_SUMMARY.md docs/development/ 2>/dev/null || true
mv backend-design.md docs/development/ 2>/dev/null || true
mv data.md docs/development/ 2>/dev/null || true
mv ROADMAP.md docs/development/ 2>/dev/null || true

# 3. 移动测试文件
echo "🧪 整理测试文件..."
mv test_*.py tests/ 2>/dev/null || true
mv test_*.sh tests/ 2>/dev/null || true
mv create_test_image.py tests/ 2>/dev/null || true

# 4. 安全检查
echo ""
echo "🔒 执行安全检查..."
echo ""

# 检查敏感信息
echo "检查敏感信息..."
ISSUES=0

# 检查API密钥
if grep -r "sk-[a-zA-Z0-9]" . --exclude-dir={node_modules,.git,dist,docs,tests} --exclude="*.sh" 2>/dev/null; then
    echo -e "${RED}❌ 发现API密钥泄露${NC}"
    ISSUES=$((ISSUES+1))
else
    echo -e "${GREEN}✅ 未发现API密钥泄露${NC}"
fi

# 检查数据库密码
if grep -r "postgres:postgres@" . --exclude-dir={node_modules,.git,dist,docs,tests} --exclude="*.sh" --exclude="*.md" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  发现默认数据库密码${NC}"
    ISSUES=$((ISSUES+1))
else
    echo -e "${GREEN}✅ 未发现默认数据库密码${NC}"
fi

# 检查JWT密钥
if grep -r "your-super-secret-key" . --exclude-dir={node_modules,.git,dist,docs,tests} --exclude="*.sh" --exclude="*.md" 2>/dev/null; then
    echo -e "${YELLOW}⚠️  发现默认JWT密钥${NC}"
    ISSUES=$((ISSUES+1))
else
    echo -e "${GREEN}✅ 未发现默认JWT密钥${NC}"
fi

# 检查.env文件
if [ -f ".env" ]; then
    echo -e "${YELLOW}⚠️  发现.env文件，请确保不要提交到Git${NC}"
    ISSUES=$((ISSUES+1))
fi

if [ -f "server/.env" ]; then
    echo -e "${YELLOW}⚠️  发现server/.env文件，请确保不要提交到Git${NC}"
    ISSUES=$((ISSUES+1))
fi

echo ""

# 5. 更新.gitignore
echo "📝 更新.gitignore..."
cat > .gitignore << 'EOF'
# 环境变量
.env
.env.local
.env.production
.env.*.local
server/.env

# 数据库
*.db
*.sqlite
*.sqlite3
postgres_data/

# 日志
logs/
*.log

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Node
node_modules/
dist/
.nuxt/
.output/
.cache/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# 系统文件
.DS_Store
Thumbs.db

# 临时文件
tmp/
temp/
*.tmp

# 备份文件
backups/*.sql
backups/*.sql.gz

# 密钥文件
*.pem
*.key
secrets/

# 开发文档
docs/development/

# 测试文件
tests/
test_*.py
test_*.sh
EOF

echo -e "${GREEN}✅ .gitignore已更新${NC}"

# 6. 创建环境变量模板
echo ""
echo "📝 创建环境变量模板..."
cat > server/.env.production.template << 'EOF'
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
# python3 -c "import secrets; print(secrets.token_urlsafe(32))"
JWT_SECRET=YOUR_RANDOM_JWT_SECRET
JWT_EXPIRE_HOURS=168

# 服务配置
API_HOST=0.0.0.0
API_PORT=3000
DEBUG=false

# 允许的域名（CORS）
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com
EOF

echo -e "${GREEN}✅ 环境变量模板已创建${NC}"

# 7. 生成安全密钥示例
echo ""
echo "🔑 生成安全密钥示例..."
echo ""
echo "建议使用以下命令生成安全密钥："
echo ""
echo "JWT密钥:"
python3 -c "import secrets; print('JWT_SECRET=' + secrets.token_urlsafe(32))"
echo ""
echo "数据库密码:"
python3 -c "import secrets; print('DB_PASSWORD=' + secrets.token_urlsafe(24))"
echo ""

# 8. 创建备份脚本
echo "💾 创建备份脚本..."
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups"
DB_NAME="pet_butler"

mkdir -p $BACKUP_DIR

# 创建备份
docker-compose exec -T postgres pg_dump -U postgres $DB_NAME > "$BACKUP_DIR/backup_$DATE.sql"

# 压缩备份
gzip "$BACKUP_DIR/backup_$DATE.sql"

# 删除30天前的备份
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete

echo "✅ 备份完成: backup_$DATE.sql.gz"
EOF

chmod +x backup.sh
echo -e "${GREEN}✅ 备份脚本已创建${NC}"

# 9. 创建健康检查脚本
echo "🏥 创建健康检查脚本..."
cat > health_check.sh << 'EOF'
#!/bin/bash

echo "🏥 执行健康检查..."
echo ""

# 检查后端API
if curl -f http://localhost:3000/health > /dev/null 2>&1; then
    echo "✅ 后端服务正常"
else
    echo "❌ 后端服务异常"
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

# 检查磁盘空间
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 80 ]; then
    echo "⚠️  磁盘使用率: ${DISK_USAGE}%"
else
    echo "✅ 磁盘使用率: ${DISK_USAGE}%"
fi

# 检查内存使用
MEM_USAGE=$(free | grep Mem | awk '{print int($3/$2 * 100)}')
if [ $MEM_USAGE -gt 80 ]; then
    echo "⚠️  内存使用率: ${MEM_USAGE}%"
else
    echo "✅ 内存使用率: ${MEM_USAGE}%"
fi
EOF

chmod +x health_check.sh
echo -e "${GREEN}✅ 健康检查脚本已创建${NC}"

# 10. 创建部署脚本
echo "🚀 创建部署脚本..."
cat > deploy.sh << 'EOF'
#!/bin/bash

set -e

echo "🚀 开始部署..."

# 1. 拉取最新代码
echo "📥 拉取最新代码..."
git pull

# 2. 检查环境变量
if [ ! -f "server/.env" ]; then
    echo "❌ 错误: server/.env 文件不存在"
    echo "请复制 server/.env.production.template 为 server/.env 并填写配置"
    exit 1
fi

# 3. 构建并启动服务
echo "🔨 构建并启动服务..."
docker-compose down
docker-compose up -d --build

# 4. 等待服务启动
echo "⏳ 等待服务启动..."
sleep 10

# 5. 健康检查
echo "🏥 执行健康检查..."
./health_check.sh

echo ""
echo "✅ 部署完成！"
EOF

chmod +x deploy.sh
echo -e "${GREEN}✅ 部署脚本已创建${NC}"

# 11. 总结
echo ""
echo "=========================================="
echo "✅ 生产环境准备完成！"
echo "=========================================="
echo ""

if [ $ISSUES -gt 0 ]; then
    echo -e "${YELLOW}⚠️  发现 $ISSUES 个安全问题，请检查并修复${NC}"
    echo ""
fi

echo "📋 下一步操作："
echo ""
echo "1. 检查并修复上述安全问题"
echo "2. 复制 server/.env.production.template 为 server/.env"
echo "3. 填写 server/.env 中的真实配置值"
echo "4. 生成安全的JWT密钥和数据库密码"
echo "5. 配置域名和SSL证书"
echo "6. 运行 ./deploy.sh 进行部署"
echo "7. 设置定时备份: crontab -e"
echo "   添加: 0 2 * * * /path/to/backup.sh"
echo ""
echo "📖 详细文档请查看: PRODUCTION_DEPLOYMENT_GUIDE.md"
echo ""
