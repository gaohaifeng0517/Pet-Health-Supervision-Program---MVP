#!/bin/bash

# 宠物AI管家 - Docker一键部署脚本

set -e

echo "======================================"
echo "  宠物AI管家 - Docker部署脚本"
echo "======================================"
echo ""

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: Docker未安装"
    echo "请先安装Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# 检查Docker Compose是否安装
if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: Docker Compose未安装"
    echo "请先安装Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker环境检查通过"
echo ""

# 检查.env文件
if [ ! -f .env ]; then
    echo "⚠️  未找到.env文件，正在创建..."
    cp .env.production .env
    echo "✅ 已创建.env文件"
    echo ""
    echo "⚠️  请编辑.env文件，配置以下必需项："
    echo "   - DB_PASSWORD: 数据库密码"
    echo "   - DASHSCOPE_API_KEY: 阿里云API密钥"
    echo "   - JWT_SECRET: JWT签名密钥"
    echo ""
    read -p "是否现在编辑.env文件? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        ${EDITOR:-vi} .env
    else
        echo "请手动编辑.env文件后重新运行此脚本"
        exit 0
    fi
fi

echo "======================================"
echo "  开始部署..."
echo "======================================"
echo ""

# 停止旧容器
echo "🔄 停止旧容器..."
docker-compose down

# 构建镜像
echo "🔨 构建Docker镜像..."
docker-compose build

# 启动服务
echo "🚀 启动服务..."
docker-compose up -d

# 等待数据库就绪
echo "⏳ 等待数据库启动..."
sleep 10

# 初始化数据库
echo "📊 初始化数据库..."
docker-compose exec -T backend python scripts/init_db.py

echo ""
echo "======================================"
echo "  ✅ 部署完成！"
echo "======================================"
echo ""
echo "服务访问地址："
echo "  - 前端H5: http://localhost"
echo "  - 后端API: http://localhost:3000"
echo "  - API文档: http://localhost:3000/docs"
echo ""
echo "常用命令："
echo "  - 查看日志: docker-compose logs -f"
echo "  - 停止服务: docker-compose stop"
echo "  - 重启服务: docker-compose restart"
echo "  - 查看状态: docker-compose ps"
echo ""
