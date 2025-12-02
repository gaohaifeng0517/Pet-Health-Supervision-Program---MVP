#!/usr/bin/env python3
"""创建测试用的配料表图片"""

from PIL import Image, ImageDraw, ImageFont
import os

def create_test_food_label():
    # 创建一个白色背景的图片
    width, height = 800, 600
    image = Image.new('RGB', (width, height), 'white')
    draw = ImageDraw.Draw(image)
    
    # 尝试使用系统字体
    try:
        font_title = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 40)
        font_text = ImageFont.truetype("/System/Library/Fonts/PingFang.ttc", 24)
    except:
        font_title = ImageFont.load_default()
        font_text = ImageFont.load_default()
    
    # 绘制标题
    draw.text((50, 30), "宠物食品配料表", fill='black', font=font_title)
    
    # 绘制配料信息
    y_position = 100
    ingredients = [
        "配料表：",
        "鸡肉粉 30%",
        "大米 25%",
        "玉米 15%",
        "鸡脂肪 8%",
        "鱼油 5%",
        "维生素A、D、E",
        "钙 1.2%",
        "磷 0.9%",
        "Omega-3脂肪酸",
        "",
        "营养成分分析保证值：",
        "粗蛋白质 ≥26%",
        "粗脂肪 ≥15%",
        "粗纤维 ≤4%",
        "水分 ≤10%",
        "",
        "适用对象：成年犬",
        "净含量：2.5kg"
    ]
    
    for line in ingredients:
        draw.text((50, y_position), line, fill='black', font=font_text)
        y_position += 30
    
    # 保存图片
    image.save('test_food_label.jpg', 'JPEG')
    print("✅ 测试图片已创建: test_food_label.jpg")

if __name__ == "__main__":
    try:
        create_test_food_label()
    except Exception as e:
        print(f"❌ 创建图片失败: {str(e)}")
        print("请手动准备一张宠物食品配料表图片")
