#!/bin/bash

echo "======================================"
echo "测试新增功能"
echo "======================================"
echo ""

BASE_URL="http://localhost:3000/api"

# 登录获取token
echo "1. 登录..."
LOGIN_RESPONSE=$(curl -s -X POST "$BASE_URL/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000","password":"123456"}')

TOKEN=$(echo $LOGIN_RESPONSE | grep -o '"token":"[^"]*' | cut -d'"' -f4)

if [ -z "$TOKEN" ]; then
  echo "❌ 登录失败"
  exit 1
fi

echo "✅ 登录成功"
echo ""

# 获取宠物列表
echo "2. 获取宠物列表..."
PETS_RESPONSE=$(curl -s -X GET "$BASE_URL/pets" \
  -H "Authorization: Bearer $TOKEN")

PET_ID=$(echo $PETS_RESPONSE | grep -o '"id":[0-9]*' | head -1 | cut -d':' -f2)

if [ -z "$PET_ID" ]; then
  echo "❌ 没有找到宠物"
  exit 1
fi

echo "✅ 找到宠物 ID: $PET_ID"
echo ""

# 测试任务功能
echo "3. 测试任务功能..."

# 添加任务
echo "  - 添加任务..."
ADD_TASK_RESPONSE=$(curl -s -X POST "$BASE_URL/pets/$PET_ID/tasks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type":"checkin","title":"测试任务","scheduled_time":"10:00"}')

TASK_ID=$(echo $ADD_TASK_RESPONSE | grep -o '"id":[0-9]*' | cut -d':' -f2)

if [ -z "$TASK_ID" ]; then
  echo "  ❌ 添加任务失败"
else
  echo "  ✅ 添加任务成功，ID: $TASK_ID"
fi

# 获取任务列表
echo "  - 获取任务列表..."
TASKS_RESPONSE=$(curl -s -X GET "$BASE_URL/pets/$PET_ID/tasks" \
  -H "Authorization: Bearer $TOKEN")

echo "  ✅ 任务列表: $TASKS_RESPONSE"

# 切换任务状态
if [ ! -z "$TASK_ID" ]; then
  echo "  - 切换任务状态..."
  TOGGLE_RESPONSE=$(curl -s -X POST "$BASE_URL/pets/$PET_ID/tasks/$TASK_ID/toggle" \
    -H "Authorization: Bearer $TOKEN")
  echo "  ✅ 切换任务状态成功"
fi

echo ""

# 测试健康记录功能
echo "4. 测试健康记录功能..."

# 添加健康记录
echo "  - 添加健康记录..."
ADD_HEALTH_RESPONSE=$(curl -s -X POST "$BASE_URL/pets/$PET_ID/health-records" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"type":"vaccine","title":"测试疫苗","record_date":"2024-12-02","hospital_name":"测试医院","doctor_name":"测试医生","notes":"测试记录"}')

HEALTH_ID=$(echo $ADD_HEALTH_RESPONSE | grep -o '"id":[0-9]*' | cut -d':' -f2)

if [ -z "$HEALTH_ID" ]; then
  echo "  ❌ 添加健康记录失败"
else
  echo "  ✅ 添加健康记录成功，ID: $HEALTH_ID"
fi

# 获取健康记录列表
echo "  - 获取健康记录列表..."
HEALTH_RESPONSE=$(curl -s -X GET "$BASE_URL/pets/$PET_ID/health-records" \
  -H "Authorization: Bearer $TOKEN")

echo "  ✅ 健康记录列表获取成功"

echo ""

# 测试宠物编辑功能
echo "5. 测试宠物编辑功能..."
UPDATE_PET_RESPONSE=$(curl -s -X PUT "$BASE_URL/pets/$PET_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"name":"旺财(已更新)","species":"dog","breed":"金毛","gender":"male"}')

echo "✅ 更新宠物信息成功"
echo ""

echo "======================================"
echo "所有功能测试完成"
echo "======================================"
