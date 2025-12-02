from fastapi import APIRouter, HTTPException, Depends
from models.schemas import CreatePetRequest, UpdatePetRequest
from services.database import (
    get_pets_by_user, get_pet_by_id, create_pet, 
    update_pet, delete_pet, set_pet_primary
)
from api.auth import get_current_user
import logging

router = APIRouter(prefix="/pets", tags=["宠物管理"])
logger = logging.getLogger(__name__)

@router.get("")
async def get_pets(user_id: str = Depends(get_current_user)):
    pets = await get_pets_by_user(user_id)
    return {"pets": pets}

@router.get("/{pet_id}")
async def get_pet(pet_id: str, user_id: str = Depends(get_current_user)):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    return {"pet": pet}

@router.post("")
async def create_pet_endpoint(request: CreatePetRequest, user_id: str = Depends(get_current_user)):
    if request.species not in ['dog', 'cat', 'other']:
        raise HTTPException(status_code=400, detail="无效的宠物类型")
    
    data = request.model_dump(exclude_none=True)
    pet = await create_pet(user_id, data)
    return {"pet": pet}

@router.put("/{pet_id}")
async def update_pet_endpoint(
    pet_id: str, 
    request: UpdatePetRequest, 
    user_id: str = Depends(get_current_user)
):
    data = request.model_dump(exclude_none=True)
    if not data:
        raise HTTPException(status_code=400, detail="没有要更新的数据")
    
    pet = await update_pet(pet_id, user_id, data)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    return {"pet": pet}

@router.delete("/{pet_id}")
async def delete_pet_endpoint(pet_id: str, user_id: str = Depends(get_current_user)):
    success = await delete_pet(pet_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="宠物不存在")
    return {"success": True}

@router.post("/{pet_id}/primary")
async def set_primary_pet(pet_id: str, user_id: str = Depends(get_current_user)):
    success = await set_pet_primary(pet_id, user_id)
    if not success:
        raise HTTPException(status_code=404, detail="宠物不存在")
    return {"success": True}
