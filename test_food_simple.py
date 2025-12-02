#!/usr/bin/env python3
"""简单测试食物分析API"""

import requests
import json

BASE_URL = "http://localhost:3000/api"

def test_food_analysis():
    print("=" * 60)
    print("测试食物分析API")
    print("=" * 60)
    
    # 1. 登录
    print("\n1. 登录...")
    login_data = {
        "phone": "13800138000",
        "password": "123456"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
    if response.status_code != 200:
        print(f"❌ 登录失败: {response.text}")
        return
    
    token = response.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}
    print("✅ 登录成功")
    
    # 2. 获取宠物
    print("\n2. 获取宠物...")
    response = requests.get(f"{BASE_URL}/pets", headers=headers)
    if response.status_code != 200:
        print(f"❌ 获取宠物失败: {response.text}")
        return
    
    pets_data = response.json()
    pets = pets_data.get("pets", [])
    if not pets:
        print("❌ 没有宠物")
        return
    
    pet_id = pets[0]["id"]
    print(f"✅ 使用宠物: {pets[0]['name']} (ID: {pet_id})")
    
    # 3. 测试食物分析API - 使用一个简单的文本文件模拟图片
    print("\n3. 测试食物分析API...")
    
    # 创建一个简单的测试文件
    test_content = b"Test image content"
    
    files = {
        'image': ('test.jpg', test_content, 'image/jpeg')
    }
    data = {
        'pet_id': pet_id
    }
    
    print(f"发送请求到: {BASE_URL}/food-analysis/analyze")
    
    try:
        response = requests.post(
            f"{BASE_URL}/food-analysis/analyze",
            files=files,
            data=data,
            headers=headers,
            timeout=60
        )
        
        print(f"\n响应状态码: {response.status_code}")
        print(f"\n响应内容:")
        
        try:
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            if response.status_code == 200:
                print("\n✅ 食物分析API可以访问")
            else:
                print(f"\n⚠️ 食物分析API返回错误: {response.status_code}")
                if 'detail' in result:
                    print(f"错误详情: {result['detail']}")
        except:
            print(response.text)
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_food_analysis()
