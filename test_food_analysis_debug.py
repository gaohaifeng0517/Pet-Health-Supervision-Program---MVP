#!/usr/bin/env python3
"""
食物分析功能调试脚本
"""
import requests
import base64
import json
from pathlib import Path

# API配置
BASE_URL = "http://localhost:3000"

def test_food_analysis():
    """测试食物分析功能"""
    print("=" * 60)
    print("食物分析功能调试")
    print("=" * 60)
    
    # 1. 测试注册/登录
    print("\n1. 测试注册/登录...")
    auth_data = {
        "phone": "13900139000",
        "password": "test123456",
        "nickname": "测试用户"
    }
    
    token = None
    
    # 先尝试登录
    try:
        response = requests.post(f"{BASE_URL}/api/auth/login", json={
            "phone": auth_data["phone"],
            "password": auth_data["password"]
        })
        if response.status_code == 200:
            token = response.json()["token"]
            print(f"✓ 登录成功，Token: {token[:20]}...")
        else:
            # 登录失败，尝试注册
            print(f"  登录失败，尝试注册...")
            response = requests.post(f"{BASE_URL}/api/auth/register", json=auth_data)
            if response.status_code == 200:
                token = response.json()["token"]
                print(f"✓ 注册成功，Token: {token[:20]}...")
            else:
                print(f"✗ 注册失败: {response.status_code}")
                print(f"  响应: {response.text}")
                return
    except Exception as e:
        print(f"✗ 认证异常: {e}")
        return
    
    if not token:
        print("✗ 无法获取认证令牌")
        return
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # 2. 获取或创建宠物
    print("\n2. 获取或创建宠物...")
    pet_id = None
    try:
        response = requests.get(f"{BASE_URL}/api/pets", headers=headers)
        if response.status_code == 200:
            pets = response.json()
            if isinstance(pets, dict) and "pets" in pets:
                pets = pets["pets"]
            
            if pets:
                pet = pets[0]
                pet_id = pet["id"]
                print(f"✓ 找到宠物: {pet['name']} (ID: {pet_id})")
            else:
                # 创建测试宠物
                print("  没有宠物，创建测试宠物...")
                pet_data = {
                    "name": "旺财",
                    "species": "dog",
                    "breed": "金毛",
                    "age": 3,
                    "gender": "male",
                    "weight": 30.0
                }
                response = requests.post(f"{BASE_URL}/api/pets", headers=headers, json=pet_data)
                if response.status_code == 200:
                    pet = response.json()
                    pet_id = pet["id"]
                    print(f"✓ 创建宠物成功: {pet['name']} (ID: {pet_id})")
                else:
                    print(f"✗ 创建宠物失败: {response.status_code}")
                    print(f"  响应: {response.text}")
                    return
        else:
            print(f"✗ 获取宠物失败: {response.status_code}")
            print(f"  响应: {response.text}")
            return
    except Exception as e:
        print(f"✗ 宠物操作异常: {e}")
        return
    
    if not pet_id:
        print("✗ 无法获取宠物ID")
        return
    
    # 3. 创建测试图片
    print("\n3. 创建测试图片...")
    test_image_path = Path("test_food_image.jpg")
    
    if not test_image_path.exists():
        # 创建一个简单的测试图片
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            img = Image.new('RGB', (800, 600), color='white')
            draw = ImageDraw.Draw(img)
            
            # 绘制配料表文本
            text = """
宠物食品配料表
Ingredients List

主要成分：
鸡肉粉 30%
玉米 25%
大米 20%
鱼油 5%
维生素预混料 3%
矿物质 2%
其他 15%

营养成分：
蛋白质 ≥ 28%
脂肪 ≥ 15%
粗纤维 ≤ 4%
水分 ≤ 10%
            """
            
            # 绘制文本
            y = 50
            for line in text.strip().split('\n'):
                draw.text((50, y), line, fill='black')
                y += 30
            
            img.save(test_image_path)
            print(f"✓ 创建测试图片: {test_image_path}")
        except ImportError:
            print("! PIL未安装，使用空白图片")
            # 创建一个最小的JPEG文件
            with open(test_image_path, 'wb') as f:
                # 最小的JPEG文件头
                f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $.\' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x00\x01\x05\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"q\x142\x81\x91\xa1\x08#B\xb1\xc1\x15R\xd1\xf0$3br\x82\t\n\x16\x17\x18\x19\x1a%&\'()*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x08\x01\x01\x00\x00?\x00\xfe\xfe\xa2\x8a(\xff\xd9')
            print(f"✓ 创建最小测试图片: {test_image_path}")
    else:
        print(f"✓ 使用已存在的测试图片: {test_image_path}")
    
    # 4. 测试食物分析API
    print("\n4. 测试食物分析API...")
    try:
        with open(test_image_path, 'rb') as f:
            files = {'image': ('test.jpg', f, 'image/jpeg')}
            data = {'pet_id': pet_id}
            
            print(f"  发送请求到: {BASE_URL}/api/food-analysis/analyze")
            print(f"  宠物ID: {pet_id}")
            
            response = requests.post(
                f"{BASE_URL}/api/food-analysis/analyze",
                headers=headers,
                files=files,
                data=data,
                timeout=120  # 增加超时时间
            )
            
            print(f"  响应状态码: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print("\n✓ 分析成功！")
                print("\n分析结果:")
                print(json.dumps(result, ensure_ascii=False, indent=2))
            else:
                print(f"\n✗ 分析失败: {response.status_code}")
                print(f"  响应内容: {response.text}")
                
                # 尝试解析错误信息
                try:
                    error_data = response.json()
                    print(f"  错误详情: {json.dumps(error_data, ensure_ascii=False, indent=2)}")
                except:
                    pass
                    
    except requests.exceptions.Timeout:
        print("✗ 请求超时（可能AI响应较慢）")
    except Exception as e:
        print(f"✗ 分析异常: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    test_food_analysis()
