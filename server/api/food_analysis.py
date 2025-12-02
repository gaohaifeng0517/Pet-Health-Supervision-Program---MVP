from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form
from models.schemas import FoodAnalysisResponse
from api.auth import get_current_user
from services.database import get_pet_by_id
from ai.food_analyzer import analyze_food_ingredients
import logging
import base64
from PIL import Image
import io

router = APIRouter(prefix="/food-analysis", tags=["食物分析"])
logger = logging.getLogger(__name__)

def preprocess_image(image_data: bytes, max_size: int = 1024, quality: int = 85) -> bytes:
    """
    预处理图片：压缩和格式转换
    
    Args:
        image_data: 原始图片数据
        max_size: 最大边长（像素）
        quality: JPEG质量（1-100）
    
    Returns:
        处理后的图片数据
    """
    try:
        # 打开图片
        img = Image.open(io.BytesIO(image_data))
        
        # 转换为RGB模式（确保兼容性）
        if img.mode in ('RGBA', 'LA', 'P'):
            # 创建白色背景
            background = Image.new('RGB', img.size, (255, 255, 255))
            if img.mode == 'P':
                img = img.convert('RGBA')
            background.paste(img, mask=img.split()[-1] if img.mode in ('RGBA', 'LA') else None)
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # 计算新尺寸（保持宽高比）
        width, height = img.size
        if width > max_size or height > max_size:
            if width > height:
                new_width = max_size
                new_height = int(height * (max_size / width))
            else:
                new_height = max_size
                new_width = int(width * (max_size / height))
            
            # 使用高质量的重采样算法
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
            logger.info(f"图片已压缩: {width}x{height} -> {new_width}x{new_height}")
        
        # 保存为JPEG格式
        output = io.BytesIO()
        img.save(output, format='JPEG', quality=quality, optimize=True)
        processed_data = output.getvalue()
        
        # 记录压缩效果
        original_size = len(image_data)
        processed_size = len(processed_data)
        compression_ratio = (1 - processed_size / original_size) * 100
        logger.info(f"图片压缩: {original_size} bytes -> {processed_size} bytes (压缩率: {compression_ratio:.1f}%)")
        
        return processed_data
        
    except Exception as e:
        logger.error(f"图片预处理失败: {str(e)}")
        # 如果预处理失败，返回原始数据
        return image_data

@router.post("/analyze", response_model=FoodAnalysisResponse)
async def analyze_food(
    pet_id: str = Form(...),
    image: UploadFile = File(...),
    user_id: str = Depends(get_current_user)
):
    """
    分析宠物粮食配料表图片
    """
    # 验证宠物所有权
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    # 验证文件类型
    if not image.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="只支持图片文件")
    
    # 读取图片内容
    try:
        image_data = await image.read()
        logger.info(f"接收到图片: {len(image_data)} bytes, 类型: {image.content_type}")
        
        # 预处理图片（压缩和格式转换）
        processed_image = preprocess_image(image_data, max_size=1024, quality=85)
        
        # 转换为base64
        image_base64 = base64.b64encode(processed_image).decode('utf-8')
        
        # 调用AI分析
        analysis_result = await analyze_food_ingredients(
            image_base64=image_base64,
            pet_info={
                "name": pet["name"],
                "species": pet["species"],
                "breed": pet.get("breed", ""),
                "age": pet.get("age", "未知")
            }
        )
        
        return FoodAnalysisResponse(**analysis_result)
        
    except HTTPException:
        # 重新抛出HTTP异常
        raise
    except Exception as e:
        logger.error(f"食物分析失败: {str(e)}")
        
        # 检查是否是配额超限错误（只检查异常类型，不检查消息内容）
        error_msg = str(e)
        if "quota" in error_msg.lower() and "exceeded" in error_msg.lower():
            raise HTTPException(
                status_code=429, 
                detail="AI服务配额已用完，请稍后再试或联系管理员"
            )
        
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
