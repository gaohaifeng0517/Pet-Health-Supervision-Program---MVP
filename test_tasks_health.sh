#!/bin/bash

echo "=== 测试任务和健康记录功能 ==="
echo ""

# 登录
echo "1. 登录..."
TOKEN=$(curl -s -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000","password":"123456"}' \
  | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")

if [ -z "$TOKEN" ]; then
    echo "❌ 登录失败"
    exit 1
fi
echo "✅ 登录成功"
echo ""

# 获取宠物
echo "2. 获取宠物..."
PETS=$(curl -s -X GET http://localhost:3000/api/pets \
  -H "Authorization: Bearer $TOKEN")

PET_ID=$(echo $PETS | python3 -c "import sys, json; data=json.load(sys.stdin); pets=data.get('pets', []); print(pets[0]['id'] if pets else '')")

if [ -z "$PET_ID" ]; then
    echo "❌ 没有宠物，请先添加宠物"
    exit 1
fi
echo "✅ 宠物ID: $PET_ID"
echo ""

# 测试任务功能
echo "3. 测试任务功能..."
echo "3.1 获取任务列表..."
TASKS=$(curl -s -X GET "http://localhost:3000/api/pets/$PET_ID/tasks" \
  -H "Authorization: Bearer $TOKEN")
echo "任务列表: $TASKS"
echo ""

echo "3.2 创建任务..."
CREATE_TASK=$(curl -s -X POST "http://localhost:3000/api/pets/$PET_ID/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type":"checkin","title":"早晨遛狗","scheduled_time":"08:00"}')
echo "创建结果: $CREATE_TASK"
echo ""

# 测试健康记录功能
echo "4. 测试健康记录功能..."
echo "4.1 获取健康记录..."
HEALTH=$(curl -s -X GET "http://localhost:3000/api/pets/$PET_ID/health/records" \
  -H "Authorization: Bearer $TOKEN")
echo "健康记录: $HEALTH"
echo ""

echo "4.2 创建健康记录..."
CREATE_HEALTH=$(curl -s -X POST "http://localhost:3000/api/pets/$PET_ID/health/records" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type":"vaccine","title":"狂犬疫苗","record_date":"2024-12-02","hospital_name":"宠物医院"}')
echo "创建结果: $CREATE_HEALTH"
echo ""

echo "=== 测试完成 ==="
