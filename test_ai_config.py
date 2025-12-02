#!/usr/bin/env python3
"""测试AI配置"""

import requests
import json

BASE_URL = "http://localhost:3000/api"

def test_ai_config():
    print("=" * 50)
    print("测试AI配置")
    print("=" * 50)
    print()
    
    # 1. 登录
    print("1. 登录...")
    login_data = {
        "phone": "13800138000",
        "password": "123456"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    if response.status_code != 200:
        print("❌ 登录失败")
        return
    
    token = response.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功")
    print()
    
    # 2. 获取或创建宠物
    print("2. 获取宠物...")
    response = requests.get(f"{BASE_URL}/pets", headers=headers)
    result = response.json()
    pets = result.get("pets", result) if isinstance(result, dict) else result
    
    if not pets or len(pets) == 0:
        print("创建测试宠物...")
        pet_data = {
            "name": "旺财",
            "species": "dog",
            "breed": "金毛",
            "gender": "male"
        }
        response = requests.post(f"{BASE_URL}/pets", json=pet_data, headers=headers)
        if response.status_code == 200:
            result = response.json()
            pet = result.get("pet", result)
            pet_id = pet.get("id")
            if not pet_id:
                print(f"❌ 创建宠物失败: 无法获取宠物ID")
                print(f"返回数据: {result}")
                return
            print(f"✅ 创建宠物成功: {pet.get('name', 'N/A')}")
        else:
            print(f"❌ 创建宠物失败: {response.text}")
            return
    else:
        pet_id = pets[0]["id"]
        print(f"✅ 使用现有宠物: {pets[0]['name']}")
    
    print()
    
    # 3. 测试AI对话
    print("3. 测试AI对话...")
    print("问题: 我的狗狗不吃饭怎么办？")
    print()
    
    chat_data = {
        "pet_id": pet_id,
        "message": "我的狗狗不吃饭怎么办？"
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/ai/chat", 
            json=chat_data, 
            headers=headers,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ AI回复:")
            print("-" * 50)
            print(result.get("reply", "无回复"))
            print("-" * 50)
            print()
            print("宠物信息:")
            pet_context = result.get("pet_context", {})
            print(f"  名字: {pet_context.get('name', 'N/A')}")
            print(f"  物种: {pet_context.get('species', 'N/A')}")
            print(f"  品种: {pet_context.get('breed', 'N/A')}")
        else:
            print(f"❌ AI调用失败: {response.status_code}")
            print(f"错误信息: {response.text}")
    except requests.exceptions.Timeout:
        print("❌ AI调用超时（30秒）")
    except Exception as e:
        print(f"❌ AI调用异常: {str(e)}")
    
    print()
    print("=" * 50)
    print("测试完成")
    print("=" * 50)

if __name__ == "__main__":
    test_ai_config()
