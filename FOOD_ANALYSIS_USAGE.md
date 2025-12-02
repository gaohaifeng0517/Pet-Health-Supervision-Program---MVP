# 🍖 食物分析功能使用指南

## 🎯 功能说明

宠物食物配料表分析功能可以帮助您：
- 📸 上传宠物食品配料表图片
- 🔍 AI自动识别配料成分
- 📊 获得专业的营养分析
- 💡 得到针对性的喂养建议

## 🚀 快速开始

### 1. 启动服务

#### 后端服务
```bash
cd server
python3 main.py
```

服务将在 http://localhost:3000 启动

#### 前端服务
```bash
cd web
npm run dev
```

前端将在 http://localhost:5173 启动

### 2. 访问功能

1. 打开浏览器访问 http://localhost:5173
2. 登录账号（测试账号：13800138000 / 123456）
3. 在首页点击"🍖 食物分析"图标
4. 或直接访问 http://localhost:5173/food-analysis

### 3. 使用功能

#### 步骤1：准备图片
- 拍摄宠物食品包装上的配料表
- 确保图片清晰，文字可读
- 支持 JPG、PNG 格式

#### 步骤2：上传图片
- 点击上传区域选择图片
- 或直接拖拽图片到上传区域
- 预览图片确认无误

#### 步骤3：开始分析
- 点击"🔍 开始分析"按钮
- 等待10-30秒（取决于图片大小和网络）
- AI正在识别和分析配料表

#### 步骤4：查看结果
分析完成后，您将看到：

**📊 分析结果**
- ⭐ 整体评分
- 🥩 配料成分列表
- 🎂 适用年龄段
- ✨ 营养亮点
- ⚠️ 可能的营养缺陷
- 💊 建议补充的营养素
- 📝 注意事项
- 💡 总体推荐意见

#### 步骤5：查看历史
- 滚动到页面底部
- 查看之前的分析记录
- 点击历史记录查看详情

## 📸 测试示例

### 准备测试图片

您可以使用以下方式准备测试图片：

#### 方法1：拍摄真实配料表
- 找一袋宠物食品
- 拍摄包装上的配料表部分
- 确保光线充足，文字清晰

#### 方法2：使用示例图片
创建一个包含以下内容的图片：

```
宠物食品配料表

配料：
鸡肉粉 30%
大米 25%
玉米 15%
鸡脂肪 8%
鱼油 5%
维生素A、D、E
钙 1.2%
磷 0.9%
Omega-3脂肪酸

营养成分分析保证值：
粗蛋白质 ≥26%
粗脂肪 ≥15%
粗纤维 ≤4%
水分 ≤10%

适用对象：成年犬
净含量：2.5kg
```

## 🧪 API测试

### 使用curl测试

```bash
# 1. 登录获取token
TOKEN=$(curl -s -X POST "http://localhost:3000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{"phone":"13800138000","password":"123456"}' | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")

# 2. 获取宠物ID
PET_ID=$(curl -s -X GET "http://localhost:3000/api/pets" \
  -H "Authorization: Bearer $TOKEN" | \
  python3 -c "import sys, json; print(json.load(sys.stdin)['pets'][0]['id'])")

# 3. 上传并分析图片
curl -X POST "http://localhost:3000/api/food-analysis/analyze" \
  -H "Authorization: Bearer $TOKEN" \
  -F "pet_id=$PET_ID" \
  -F "image=@test_food_label.jpg"
```

### 使用Python测试

```python
import requests

# 1. 登录
response = requests.post('http://localhost:3000/api/auth/login', json={
    'phone': '13800138000',
    'password': '123456'
})
token = response.json()['token']
headers = {'Authorization': f'Bearer {token}'}

# 2. 获取宠物
response = requests.get('http://localhost:3000/api/pets', headers=headers)
pet_id = response.json()['pets'][0]['id']

# 3. 上传分析
with open('test_food_label.jpg', 'rb') as f:
    files = {'image': ('food_label.jpg', f, 'image/jpeg')}
    data = {'pet_id': pet_id}
    response = requests.post(
        'http://localhost:3000/api/food-analysis/analyze',
        headers=headers,
        files=files,
        data=data
    )
    
print(response.json())
```

## 📊 分析结果示例

```json
{
  "ingredients": [
    "鸡肉粉 30%",
    "大米 25%",
    "玉米 15%",
    "鸡脂肪 8%",
    "鱼油 5%",
    "维生素A、D、E",
    "钙 1.2%",
    "磷 0.9%",
    "Omega-3脂肪酸"
  ],
  "suitable_age": "成年犬",
  "nutritional_highlights": [
    "蛋白质含量充足（26%），适合成年犬日常需求",
    "含有Omega-3脂肪酸，有助于皮肤和毛发健康",
    "钙磷比例合理，有利于骨骼健康"
  ],
  "deficiencies": [
    "玉米含量较高，可能导致部分犬只过敏",
    "缺少新鲜肉类，主要依赖肉粉"
  ],
  "supplements_needed": [
    "建议额外补充益生菌，促进肠道健康",
    "可适当补充新鲜蔬菜水果"
  ],
  "precautions": [
    "首次喂食建议逐步过渡，观察是否有过敏反应",
    "根据犬只体重控制喂食量，避免肥胖",
    "确保充足饮水"
  ],
  "overall_rating": "4星",
  "recommendation": "这是一款营养较为均衡的成年犬粮，蛋白质和脂肪含量适中，添加了有益的Omega-3脂肪酸。但玉米含量较高，对玉米过敏的犬只需谨慎选择。建议配合新鲜食材和益生菌使用，效果更佳。"
}
```

## ⚙️ 配置说明

### AI模型配置

在 `server/.env` 中：

```env
# 使用阿里云通义千问VL（推荐）
DASHSCOPE_API_KEY=your_api_key_here
AI_VISION_MODEL=qwen-vl-plus

# 或使用OpenAI GPT-4V
# OPENAI_API_KEY=your_openai_key
# AI_VISION_MODEL=gpt-4-vision-preview
```

### 模型选择

| 模型 | 提供商 | 优点 | 缺点 |
|------|--------|------|------|
| qwen-vl-plus | 阿里云 | 中文识别好，速度快 | 需要阿里云账号 |
| qwen-vl-max | 阿里云 | 识别最准确 | 较慢，成本高 |
| gpt-4-vision | OpenAI | 理解能力强 | 需要OpenAI账号，较贵 |

## 🔧 故障排查

### 问题1：上传失败
**症状**：点击分析后提示上传失败

**解决方案**：
1. 检查图片格式（只支持JPG、PNG）
2. 检查图片大小（建议<5MB）
3. 检查网络连接
4. 查看浏览器控制台错误信息

### 问题2：分析超时
**症状**：分析一直显示"分析中..."

**解决方案**：
1. 检查后端服务是否正常运行
2. 检查AI API密钥是否正确
3. 检查网络连接
4. 尝试使用更小的图片

### 问题3：识别不准确
**症状**：AI识别的配料不正确

**解决方案**：
1. 确保图片清晰，文字可读
2. 避免反光和阴影
3. 尝试重新拍摄图片
4. 使用更高分辨率的图片

### 问题4：API错误
**症状**：返回500错误

**解决方案**：
1. 查看后端日志
2. 检查AI API配额是否用完
3. 检查数据库连接
4. 重启后端服务

## 💡 使用技巧

### 1. 拍摄技巧
- 📱 使用手机相机的文档模式
- 💡 确保光线充足
- 📐 保持镜头垂直，避免倾斜
- 🔍 确保配料表文字清晰可读

### 2. 分析技巧
- 🔄 对比多个品牌的分析结果
- 📝 保存重要的分析记录
- 💬 结合AI助手进一步咨询
- 📊 定期分析当前使用的食品

### 3. 应用技巧
- 🛒 购买前先分析配料表
- 📅 定期检查食品营养
- 🏥 配合健康记录使用
- 👨‍⚕️ 咨询兽医专业意见

## 📱 移动端使用

功能完全支持移动端浏览器：

1. 使用手机浏览器访问
2. 直接调用相机拍摄
3. 或从相册选择图片
4. 其他操作与PC端相同

## 🔐 隐私说明

- ✅ 图片仅用于分析，不会永久存储
- ✅ 分析结果保存在本地浏览器
- ✅ 不会分享给第三方
- ✅ 可随时清除历史记录

## 📞 获取帮助

如遇问题，请：
1. 查看本文档的故障排查部分
2. 查看 `FOOD_ANALYSIS_FEATURE.md` 技术文档
3. 查看后端日志文件
4. 运行测试脚本 `test_food_analysis.py`

---

**祝您使用愉快！** 🐾
