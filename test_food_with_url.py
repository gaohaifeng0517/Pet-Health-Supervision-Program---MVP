#!/usr/bin/env python3
"""使用图片URL测试食物分析"""

import requests
import json
import base64

BASE_URL = "http://localhost:3000/api"

def test_with_url_image():
    """使用网络图片测试"""
    print("=" * 60)
    print("测试食物分析API - 使用网络图片")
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
    
    # 3. 下载一个测试图片
    print("\n3. 下载测试图片...")
    # 使用一个简单的测试图片URL
    image_url = "https://via.placeholder.com/400x300.jpg?text=Pet+Food+Ingredients"
    
    try:
        img_response = requests.get(image_url, timeout=10)
        if img_response.status_code == 200:
            print("✅ 图片下载成功")
            image_data = img_response.content
            
            # 4. 测试食物分析
            print("\n4. 测试食物分析...")
            files = {
                'image': ('test.jpg', image_data, 'image/jpeg')
            }
            data = {
                'pet_id': pet_id
            }
            
            response = requests.post(
                f"{BASE_URL}/food-analysis/analyze",
                files=files,
                data=data,
                headers=headers,
                timeout=60
            )
            
            print(f"\n响应状态码: {response.status_code}")
            
            try:
                result = response.json()
                print(json.dumps(result, indent=2, ensure_ascii=False))
                
                if response.status_code == 200:
                    print("\n✅ 食物分析成功")
                else:
                    print(f"\n⚠️ 食物分析返回错误")
            except:
                print(response.text)
        else:
            print(f"❌ 图片下载失败: {img_response.status_code}")
            
    except Exception as e:
        print(f"❌ 异常: {str(e)}")
        import traceback
        traceback.print_exc()

def test_direct_ai():
    """直接测试AI模型"""
    print("\n" + "=" * 60)
    print("直接测试AI视觉模型")
    print("=" * 60)
    
    from server.ai.food_analyzer import analyze_food_ingredients
    import asyncio
    
    # 创建一个简单的测试
    async def run_test():
        # 使用一个简单的base64图片
        test_image = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        pet_info = {
            "name": "测试宠物",
            "species": "dog",
            "breed": "金毛",
            "age": "3岁"
        }
        
        try:
            result = await analyze_food_ingredients(test_image, pet_info)
            print("\n✅ AI分析成功")
            print(json.dumps(result, indent=2, ensure_ascii=False))
        except Exception as e:
            print(f"\n❌ AI分析失败: {str(e)}")
    
    asyncio.run(run_test())

if __name__ == "__main__":
    test_with_url_image()
    # test_direct_ai()  # 可选：直接测试AI
