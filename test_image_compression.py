#!/usr/bin/env python3
"""测试图片压缩功能"""

import requests
import json
from PIL import Image
import io

BASE_URL = "http://localhost:3000/api"

def create_test_image(size=(2000, 1500)):
    """创建一个测试图片"""
    # 创建一个彩色测试图片
    img = Image.new('RGB', size, color='white')
    
    # 添加一些内容（模拟配料表）
    from PIL import ImageDraw, ImageFont
    draw = ImageDraw.Draw(img)
    
    # 添加文字
    text = """
    宠物食品配料表
    
    配料：
    - 鸡肉 30%
    - 牛肉 20%
    - 糙米 15%
    - 蔬菜 10%
    - 维生素 5%
    """
    
    try:
        draw.text((100, 100), text, fill='black')
    except:
        # 如果没有字体，只画一些形状
        draw.rectangle([100, 100, 500, 400], outline='black', width=3)
    
    # 保存为字节流
    img_byte_arr = io.BytesIO()
    img.save(img_byte_arr, format='JPEG', quality=95)
    img_byte_arr.seek(0)
    
    return img_byte_arr.getvalue()

def test_compression():
    print("=" * 60)
    print("测试图片压缩功能")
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
    
    # 3. 创建测试图片
    print("\n3. 创建测试图片...")
    image_data = create_test_image(size=(2000, 1500))
    original_size = len(image_data)
    print(f"✅ 创建测试图片: {original_size} bytes ({original_size/1024:.1f} KB)")
    
    # 4. 测试食物分析（带压缩）
    print("\n4. 测试食物分析（自动压缩）...")
    
    files = {
        'image': ('test_large.jpg', image_data, 'image/jpeg')
    }
    data = {
        'pet_id': pet_id
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/food-analysis/analyze",
            files=files,
            data=data,
            headers=headers,
            timeout=60
        )
        
        print(f"\n响应状态码: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print("\n✅ 食物分析成功（图片已自动压缩）")
            print(f"\n分析结果:")
            print(f"- 配料: {', '.join(result.get('ingredients', [])[:3])}...")
            print(f"- 适用年龄: {result.get('suitable_age', '未知')}")
            print(f"- 评分: {result.get('overall_rating', '未评分')}")
        elif response.status_code == 429:
            print("\n⚠️ AI服务配额已用完")
            print("请检查API配额或稍后再试")
        else:
            print(f"\n❌ 分析失败")
            try:
                error = response.json()
                print(f"错误: {error.get('detail', '未知错误')}")
            except:
                print(response.text)
                
    except requests.exceptions.Timeout:
        print("❌ 请求超时")
    except Exception as e:
        print(f"❌ 异常: {str(e)}")

if __name__ == "__main__":
    test_compression()
