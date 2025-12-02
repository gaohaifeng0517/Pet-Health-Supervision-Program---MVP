#!/bin/bash

# 测试AI对话功能

echo "=== 测试AI对话功能 ==="
echo ""

# 首先登录获取token
echo "1. 登录获取token..."
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:3000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000","password":"123456"}')

TOKEN=$(echo $LOGIN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])" 2>/dev/null)

if [ -z "$TOKEN" ]; then
    echo "❌ 登录失败，请先注册账号"
    exit 1
fi

echo "✅ 登录成功"
echo ""

# 获取或创建宠物
echo "2. 获取宠物列表..."
PETS_RESPONSE=$(curl -s -X GET http://localhost:3000/api/pets \
  -H "Authorization: Bearer $TOKEN")

PET_ID=$(echo $PETS_RESPONSE | python3 -c "import sys, json; pets=json.load(sys.stdin); print(pets[0]['id'] if pets else '')" 2>/dev/null)

if [ -z "$PET_ID" ]; then
    echo "创建测试宠物..."
    CREATE_PET=$(curl -s -X POST http://localhost:3000/api/pets \
      -H "Authorization: Bearer $TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"name":"旺财","species":"dog","breed":"金毛"}')
    
    PET_ID=$(echo $CREATE_PET | python3 -c "import sys, json; print(json.load(sys.stdin)['id'])" 2>/dev/null)
fi

echo "✅ 宠物ID: $PET_ID"
echo ""

# 测试AI对话
echo "3. 测试AI对话..."
echo "问题: 我的狗狗不吃饭怎么办？"
echo ""

AI_RESPONSE=$(curl -s -X POST http://localhost:3000/api/ai/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d "{\"pet_id\":\"$PET_ID\",\"message\":\"我的狗狗不吃饭怎么办？\"}")

echo "AI回复:"
echo $AI_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin).get('reply', '请求失败'))" 2>/dev/null || echo "❌ AI调用失败"
echo ""

echo "=== 测试完成 ==="
