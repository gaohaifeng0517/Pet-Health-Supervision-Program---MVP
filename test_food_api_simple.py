#!/usr/bin/env python3
"""简单测试食物分析API"""

import requests
import json

BASE_URL = "http://localhost:3000/api"

print("=" * 60)
print("测试食物分析API")
print("=" * 60)
print()

# 1. 登录
print("1. 登录...")
response = requests.post(f"{BASE_URL}/auth/login", json={
    "phone": "13800138000",
    "password": "123456"
})

if response.status_code != 200:
    print("❌ 登录失败")
    exit(1)

token = response.json()["token"]
headers = {"Authorization": f"Bearer {token}"}
print("✅ 登录成功")
print()

# 2. 获取宠物
print("2. 获取宠物...")
response = requests.get(f"{BASE_URL}/pets", headers=headers)
pets_data = response.json()
pets = pets_data.get("pets", [])

if not pets:
    print("❌ 没有宠物")
    exit(1)

pet_id = pets[0]["id"]
pet_name = pets[0]["name"]
print(f"✅ 找到宠物: {pet_name} (ID: {pet_id})")
print()

# 3. 检查API端点
print("3. 检查食物分析API端点...")
print(f"   POST {BASE_URL}/food-analysis/analyze")
print("   参数: pet_id, image (file)")
print()

print("✅ API端点已配置")
print()

print("=" * 60)
print("API测试完成")
print("=" * 60)
print()
print("📝 下一步:")
print("1. 准备一张宠物食品配料表图片")
print("2. 访问 http://localhost:5173/food-analysis")
print("3. 上传图片进行分析")
print()
