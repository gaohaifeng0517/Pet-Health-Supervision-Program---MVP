"""
宠物食物配料表分析模块
使用支持视觉的AI模型分析配料表图片
"""
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from config import settings
import logging
import json

logger = logging.getLogger(__name__)

async def analyze_food_ingredients(image_base64: str, pet_info: dict) -> dict:
    """
    分析宠物食物配料表
    
    Args:
        image_base64: 图片的base64编码
        pet_info: 宠物信息
    
    Returns:
        分析结果字典
    """
    try:
        # 验证图片数据
        if not image_base64 or len(image_base64) < 100:
            raise ValueError("图片数据无效或太小")
        
        # 使用支持视觉的模型（通义千问VL或GPT-4V）
        # 阿里云通义千问VL模型
        model_name = getattr(settings, 'AI_VISION_MODEL', 'qwen-vl-plus')
        api_key = getattr(settings, 'DASHSCOPE_API_KEY', '')
        
        if not api_key:
            raise ValueError("未配置AI API密钥")
        
        llm = ChatOpenAI(
            model=model_name,
            temperature=0.3,
            max_tokens=2000,
            openai_api_key=api_key,
            openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
            request_timeout=60,
        )
        
        # 构建分析提示词
        prompt = f"""你是一位专业的宠物营养师。请仔细分析这张宠物食品配料表图片，并提供详细的营养分析报告。

宠物信息：
- 名字：{pet_info['name']}
- 物种：{pet_info['species']}
- 品种：{pet_info.get('breed', '未知')}
- 年龄：{pet_info.get('age', '未知')}

请按照以下格式提供分析结果（使用JSON格式）：

{{
  "ingredients": ["配料1", "配料2", "配料3"],
  "suitable_age": "适用年龄段（如：成年犬、幼犬、全年龄段等）",
  "nutritional_highlights": ["营养亮点1", "营养亮点2"],
  "deficiencies": ["可能缺乏的营养素1", "可能缺乏的营养素2"],
  "supplements_needed": ["建议补充的营养素1", "建议补充的营养素2"],
  "precautions": ["注意事项1", "注意事项2"],
  "overall_rating": "整体评分（1-5星）",
  "recommendation": "总体推荐意见"
}}

请确保：
1. 识别所有可见的配料成分
2. 分析营养成分是否均衡
3. 根据宠物的物种和年龄给出针对性建议
4. 指出可能的营养缺陷
5. 提供实用的喂养建议

只返回JSON格式的结果，不要包含其他文字。"""

        # 构建消息
        message = HumanMessage(
            content=[
                {
                    "type": "text",
                    "text": prompt
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/jpeg;base64,{image_base64}"
                    }
                }
            ]
        )
        
        # 调用AI
        logger.info(f"开始分析食物配料表，宠物：{pet_info['name']}")
        response = await llm.ainvoke([message])
        
        # 解析结果
        result_text = response.content.strip()
        
        # 尝试提取JSON
        if "```json" in result_text:
            result_text = result_text.split("```json")[1].split("```")[0].strip()
        elif "```" in result_text:
            result_text = result_text.split("```")[1].split("```")[0].strip()
        
        try:
            analysis_result = json.loads(result_text)
            
            # 确保所有字段都是正确的类型
            # 将overall_rating转换为字符串
            if "overall_rating" in analysis_result:
                rating = analysis_result["overall_rating"]
                if isinstance(rating, (int, float)):
                    # 如果是数字，转换为"X星"格式
                    analysis_result["overall_rating"] = f"{rating}星"
                else:
                    analysis_result["overall_rating"] = str(rating)
            
            # 确保列表字段是列表
            for field in ["ingredients", "nutritional_highlights", "deficiencies", 
                         "supplements_needed", "precautions"]:
                if field in analysis_result and not isinstance(analysis_result[field], list):
                    analysis_result[field] = [str(analysis_result[field])]
            
            # 确保字符串字段是字符串
            for field in ["suitable_age", "recommendation"]:
                if field in analysis_result:
                    analysis_result[field] = str(analysis_result[field])
                    
        except json.JSONDecodeError:
            # 如果JSON解析失败，返回原始文本
            logger.warning("AI返回的不是有效的JSON，使用备用格式")
            analysis_result = {
                "ingredients": ["无法识别配料"],
                "suitable_age": "未知",
                "nutritional_highlights": ["分析失败"],
                "deficiencies": [],
                "supplements_needed": [],
                "precautions": ["请重新上传清晰的配料表图片"],
                "overall_rating": "未评分",
                "recommendation": result_text[:500]
            }
        
        logger.info(f"食物分析完成：{pet_info['name']}")
        return analysis_result
        
    except Exception as e:
        logger.error(f"食物分析异常: {str(e)}")
        
        error_msg = str(e).lower()
        
        # 检查是否是配额超限错误（需要同时包含quota和exceeded关键词）
        if ("quota" in error_msg and "exceeded" in error_msg) or "insufficient" in error_msg:
            logger.error("AI服务配额已用完")
            raise Exception("AI服务配额已用完，请稍后再试或联系管理员充值")
        
        # 检查是否是图片格式问题
        if "image format is illegal" in error_msg or "cannot be opened" in error_msg:
            return {
                "ingredients": ["无法识别配料"],
                "suitable_age": "未知",
                "nutritional_highlights": ["图片格式不支持或图片不清晰"],
                "deficiencies": [],
                "supplements_needed": [],
                "precautions": [
                    "请确保上传的是清晰的配料表照片",
                    "支持JPG、PNG等常见图片格式",
                    "请确保图片中的文字清晰可见",
                    "建议在光线充足的环境下拍摄"
                ],
                "overall_rating": "无法评分",
                "recommendation": "抱歉，无法识别您上传的图片。请重新拍摄一张清晰的配料表照片后再试。建议：1) 确保光线充足 2) 对准配料表文字 3) 保持相机稳定 4) 使用常见的图片格式（JPG/PNG）"
            }
        
        raise Exception(f"分析失败: {str(e)}")
