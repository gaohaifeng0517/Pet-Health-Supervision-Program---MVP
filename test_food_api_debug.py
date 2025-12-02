#!/usr/bin/env python3
"""调试食物分析API"""

import requests
import base64
import json
import io

BASE_URL = "http://localhost:3000/api"

def create_test_image():
    """创建一个最小的JPEG测试图片"""
    # 最小的有效JPEG文件（1x1像素）
    jpeg_data = base64.b64decode(
        '/9j/4AAQSkZJRgABAQEAYABgAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0a'
        'HBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/2wBDAQkJCQwLDBgNDRgyIRwhMjIyMjIy'
        'MjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjIyMjL/wAARCAABAAEDASIA'
        'AhEBAxEB/8QAFQABAQAAAAAAAAAAAAAAAAAAAAv/xAAUEAEAAAAAAAAAAAAAAAAAAAAA/8QAFQEB'
        'AQAAAAAAAAAAAAAAAAAAAAX/xAAUEQEAAAAAAAAAAAAAAAAAAAAA/9oADAMBAAIRAxEAPwCwAA/9k='
    )
    return io.BytesIO(jpeg_data)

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
    
    # 3. 测试食物分析API
    print("\n3. 测试食物分析API...")
    
    # 创建测试图片
    test_image = create_test_image()
    
    # 准备表单数据
    files = {
        'image': ('test.jpg', test_image, 'image/jpeg')
    }
    data = {
        'pet_id': pet_id
    }
    
    print(f"发送请求到: {BASE_URL}/food-analysis/analyze")
    print(f"Pet ID: {pet_id}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/food-analysis/analyze",
            files=files,
            data=data,
            headers=headers,
            timeout=60
        )
        
        print(f"\n响应状态码: {response.status_code}")
        print(f"响应头: {dict(response.headers)}")
        print(f"\n响应内容:")
        
        try:
            result = response.json()
            print(json.dumps(result, indent=2, ensure_ascii=False))
            
            if response.status_code == 200:
                print("\n✅ 食物分析API测试成功")
            else:
                print(f"\n❌ 食物分析API返回错误: {response.status_code}")
        except:
            print(response.text)
            
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
    except Exception as e:
        print(f"❌ 请求异常: {str(e)}")

if __name__ == "__main__":
    test_food_analysis()
