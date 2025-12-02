# 🍖 宠物食物配料表分析功能

> 基于AI视觉识别的宠物食品营养分析系统

## 🎯 功能简介

上传宠物食品配料表图片，AI自动识别并提供专业的营养分析和喂养建议。

### 核心能力
- 📸 **智能识别** - 自动识别配料表文字
- 🔍 **专业分析** - 8个维度的营养评估
- 💡 **个性化建议** - 针对不同宠物的喂养指导
- 📜 **历史管理** - 保存和查看分析记录

---

## 🚀 快速开始

### 1. 启动服务

```bash
# 终端1：后端
cd server
python3 main.py

# 终端2：前端
cd web
npm run dev
```

### 2. 访问功能

1. 打开 http://localhost:5173
2. 登录：`13800138000` / `123456`
3. 点击 **🍖 食物分析**

### 3. 开始分析

1. 上传配料表图片
2. 点击"开始分析"
3. 查看详细报告

---

## 📊 分析维度

| 维度 | 说明 |
|------|------|
| 🥩 配料成分 | 识别所有配料及比例 |
| 🎂 适用年龄 | 判断适合的年龄段 |
| ✨ 营养亮点 | 指出优质营养成分 |
| ⚠️ 营养缺陷 | 发现可能的不足 |
| 💊 补充建议 | 推荐额外营养素 |
| 📝 注意事项 | 喂养提醒事项 |
| ⭐ 整体评分 | 综合评价（1-5星）|
| 💡 推荐意见 | 专业喂养建议 |

---

## 📁 项目结构

```
├── server/
│   ├── api/
│   │   └── food_analysis.py          # API路由
│   └── ai/
│       └── food_analyzer.py          # AI分析逻辑
│
├── web/src/
│   ├── views/
│   │   └── FoodAnalysis.vue          # 分析页面
│   ├── api/
│   │   └── index.js                  # API封装
│   └── router/
│       └── index.js                  # 路由配置
│
└── docs/
    ├── QUICK_START_FOOD_ANALYSIS.md  # 快速开始
    ├── FOOD_ANALYSIS_USAGE.md        # 使用指南
    ├── FOOD_ANALYSIS_FEATURE.md      # 技术文档
    └── FOOD_ANALYSIS_COMPLETE.md     # 完成报告
```

---

## 🛠️ 技术栈

### 后端
- **框架**: FastAPI
- **AI模型**: 阿里云通义千问VL (qwen-vl-plus)
- **图片处理**: base64编码
- **API**: OpenAI兼容接口

### 前端
- **框架**: Vue 3
- **上传**: FormData + File API
- **存储**: localStorage
- **UI**: 响应式卡片布局

---

## ⚙️ 配置

### 环境变量 (server/.env)

```env
# AI视觉模型
DASHSCOPE_API_KEY=your_api_key_here
AI_VISION_MODEL=qwen-vl-plus
```

### 依赖安装

```bash
# 后端
pip install python-multipart

# 前端（已包含）
npm install
```

---

## 🧪 测试

### 方法1：前端测试（推荐）
访问 http://localhost:5173/food-analysis

### 方法2：脚本测试
```bash
python3 test_food_analysis.py
```

### 方法3：API测试
```bash
curl -X POST http://localhost:3000/api/food-analysis/analyze \
  -H "Authorization: Bearer TOKEN" \
  -F "pet_id=PET_ID" \
  -F "image=@test_food_label.jpg"
```

---

## 📸 测试图片

创建包含以下内容的图片：

```
宠物食品配料表

配料：鸡肉粉30%、大米25%、玉米15%、
鸡脂肪8%、鱼油5%、维生素A/D/E

营养成分：
粗蛋白质 ≥26%
粗脂肪 ≥15%

适用对象：成年犬
```

---

## 📚 文档

| 文档 | 说明 |
|------|------|
| [快速开始](QUICK_START_FOOD_ANALYSIS.md) | 5分钟快速上手 |
| [使用指南](FOOD_ANALYSIS_USAGE.md) | 详细使用说明 |
| [技术文档](FOOD_ANALYSIS_FEATURE.md) | 技术实现细节 |
| [完成报告](FOOD_ANALYSIS_COMPLETE.md) | 开发完成报告 |
| [实现总结](IMPLEMENTATION_SUMMARY.md) | 功能实现总结 |

---

## 🎯 应用场景

### 购买决策
在宠物店选购时，拍照分析配料表，对比不同品牌

### 营养管理
定期检查食品营养，了解是否均衡，及时调整

### 健康咨询
配合健康记录使用，为兽医提供参考

### 知识学习
了解宠物营养知识，学习配料表解读

---

## 💡 使用技巧

### 拍摄技巧
- 📱 使用文档模式
- 💡 确保光线充足
- 📐 保持镜头垂直
- 🔍 文字清晰可读

### 分析技巧
- 🔄 对比多个品牌
- 📝 保存重要记录
- 💬 结合AI助手咨询
- 📊 定期分析食品

---

## ⚠️ 注意事项

1. **API限制** - 通义千问VL有调用频率限制
2. **图片质量** - 确保图片清晰，文字可读
3. **分析准确性** - AI分析仅供参考，不能替代专业建议
4. **隐私安全** - 图片仅用于分析，不会永久存储

---

## 🔮 未来计划

- [ ] 批量分析对比
- [ ] 生成PDF报告
- [ ] 食品数据库
- [ ] 品牌评分排行
- [ ] 社区分享功能

---

## 📞 技术支持

- 查看文档：`docs/` 目录
- 运行测试：`test_food_analysis.py`
- 查看日志：后端控制台输出

---

## 📄 许可证

MIT License

---

## 🙏 致谢

- 阿里云通义千问VL - AI视觉模型
- FastAPI - 后端框架
- Vue 3 - 前端框架

---

**版本**: 1.0.0  
**更新**: 2024-12-02  
**状态**: ✅ 开发完成

---

**开始使用** → [快速开始指南](QUICK_START_FOOD_ANALYSIS.md)
