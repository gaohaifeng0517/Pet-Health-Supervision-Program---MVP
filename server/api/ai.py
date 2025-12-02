from fastapi import APIRouter, HTTPException, Depends
from models.schemas import ChatRequest, ChatResponse
from services.database import get_pet_by_id
from ai.chains.chat_chain import chat_chain
from ai.utils import sanitize_input
from api.auth import get_current_user
import logging

router = APIRouter(prefix="/ai", tags=["AI对话"])
logger = logging.getLogger(__name__)

@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    user_id: str = Depends(get_current_user)
):
    message = sanitize_input(request.message, max_length=1000)
    if not message:
        raise HTTPException(status_code=400, detail="消息不能为空")
    
    pet = await get_pet_by_id(request.pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    try:
        reply = await chat_chain.chat(
            user_message=message,
            pet=pet,
            chat_history=None,
        )
        
        return ChatResponse(
            reply=reply,
            pet_context={
                "name": pet["name"],
                "species": pet["species"],
            }
        )
        
    except Exception as e:
        logger.error(f"AI对话失败: {str(e)}")
        raise HTTPException(status_code=500, detail="AI服务暂时不可用")
