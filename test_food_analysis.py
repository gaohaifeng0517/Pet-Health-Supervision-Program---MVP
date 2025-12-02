#!/usr/bin/env python3
"""测试食物分析功能"""

import requests
import base64
import json

BASE_URL = "http://localhost:3000/api"

def test_food_analysis():
    print("=" * 60)
    print("测试食物分析功能")
    print("=" * 60)
    print()
    
    # 1. 登录
    print("1. 登录...")
    response = requests.post(f"{BASE_URL}/auth/login", json={
        "phone": "13193865639",
        "password": "123456"
    })
    
    if response.status_code != 200:
        print("❌ 登录失败")
        return
    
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
        return
    
    pet_id = pets[0]["id"]
    pet_name = pets[0]["name"]
    print(f"✅ 找到宠物: {pet_name}")
    print()
    
    # 3. 创建测试图片（简单的文本图片）
    print("3. 准备测试图片...")
    
    # 这里应该使用真实的配料表图片
    # 为了测试，我们创建一个简单的说明
    test_image_path = "test_food_label.jpg"
    
    print("⚠️  请准备一张宠物食品配料表图片")
    print(f"   将图片保存为: {test_image_path}")
    print()
    
    # 如果有测试图片，上传分析
    try:
        with open(test_image_path, 'rb') as f:
            files = {
                'image': ('food_label.jpg', f, 'image/jpeg')
            }
            data = {
                'pet_id': pet_id
            }
            
            print("4. 上传并分析配料表...")
            response = requests.post(
                f"{BASE_URL}/food-analysis/analyze",
                headers=headers,
                files=files,
                data=data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                print("✅ 分析成功！")
                print()
                print("📊 分析结果：")
                print("-" * 60)
                print(f"适用年龄段: {result.get('suitable_age', 'N/A')}")
                print(f"整体评分: {result.get('overall_rating', 'N/A')}")
                print()
                print("配料成分:")
                for ingredient in result.get('ingredients', [])[:5]:
                    print(f"  - {ingredient}")
                print()
                print("营养亮点:")
                for highlight in result.get('nutritional_highlights', []):
                    print(f"  ✓ {highlight}")
                print()
                if result.get('deficiencies'):
                    print("营养缺陷:")
                    for deficiency in result.get('deficiencies', []):
                        print(f"  ⚠ {deficiency}")
                    print()
                print("总体推荐:")
                print(f"  {result.get('recommendation', 'N/A')[:200]}...")
                print("-" * 60)
            else:
                print(f"❌ 分析失败: {response.text}")
                
    except FileNotFoundError:
        print(f"❌ 找不到测试图片: {test_image_path}")
        print("   请准备一张宠物食品配料表图片进行测试")
    except Exception as e:
        print(f"❌ 测试异常: {str(e)}")
    
    print()
    print("=" * 60)
    print("测试完成")
    print("=" * 60)

if __name__ == "__main__":
    test_food_analysis()
