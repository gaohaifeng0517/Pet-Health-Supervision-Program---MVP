from fastapi import APIRouter, HTTPException, Depends, Query
from models.schemas import CreateHealthRecordRequest, UpdateHealthRecordRequest
from services.database import (
    get_pet_by_id, get_health_records_by_pet, create_health_record,
    update_health_record, delete_health_record
)
from api.auth import get_current_user
import logging

router = APIRouter(prefix="/pets/{pet_id}/health-records", tags=["健康记录"])
logger = logging.getLogger(__name__)

@router.get("")
async def get_health_records(
    pet_id: str,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    records, total = await get_health_records_by_pet(pet_id, page, limit)
    return {"records": records, "total": total}

@router.post("")
async def create_health_record_endpoint(
    pet_id: str,
    request: CreateHealthRecordRequest,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    if request.type not in ['vaccine', 'checkup', 'illness', 'surgery']:
        raise HTTPException(status_code=400, detail="无效的记录类型")
    
    data = request.model_dump(exclude_none=True)
    record = await create_health_record(pet_id, data)
    return {"record": record}

@router.put("/{record_id}")
async def update_health_record_endpoint(
    pet_id: str,
    record_id: str,
    request: UpdateHealthRecordRequest,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    data = request.model_dump(exclude_none=True)
    if not data:
        raise HTTPException(status_code=400, detail="没有要更新的数据")
    
    record = await update_health_record(record_id, pet_id, data)
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"record": record}

@router.delete("/{record_id}")
async def delete_health_record_endpoint(
    pet_id: str,
    record_id: str,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    success = await delete_health_record(record_id, pet_id)
    if not success:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"success": True}
