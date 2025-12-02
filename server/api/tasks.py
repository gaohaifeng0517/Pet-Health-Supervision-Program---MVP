from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional
from models.schemas import CreateTaskRequest, UpdateTaskRequest
from services.database import (
    get_pet_by_id, get_tasks_by_pet, create_task, 
    update_task, toggle_task, delete_task
)
from api.auth import get_current_user
import logging

router = APIRouter(prefix="/pets/{pet_id}/tasks", tags=["任务管理"])
logger = logging.getLogger(__name__)

@router.get("")
async def get_tasks(
    pet_id: str, 
    date: Optional[str] = Query(None),
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    tasks = await get_tasks_by_pet(pet_id, date)
    completed = sum(1 for t in tasks if t['is_completed'])
    
    return {
        "tasks": tasks,
        "stats": {
            "total": len(tasks),
            "completed": completed
        }
    }

@router.post("")
async def create_task_endpoint(
    pet_id: str, 
    request: CreateTaskRequest, 
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    if request.type not in ['checkin', 'training', 'medication', 'other']:
        raise HTTPException(status_code=400, detail="无效的任务类型")
    
    data = request.model_dump(exclude_none=True)
    task = await create_task(pet_id, data)
    return {"task": task}

@router.put("/{task_id}")
async def update_task_endpoint(
    pet_id: str, 
    task_id: str, 
    request: UpdateTaskRequest, 
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    data = request.model_dump(exclude_none=True)
    if not data:
        raise HTTPException(status_code=400, detail="没有要更新的数据")
    
    task = await update_task(task_id, pet_id, data)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"task": task}

@router.post("/{task_id}/toggle")
async def toggle_task_endpoint(
    pet_id: str, 
    task_id: str, 
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    result = await toggle_task(task_id, pet_id)
    if not result:
        raise HTTPException(status_code=404, detail="任务不存在")
    return result

@router.delete("/{task_id}")
async def delete_task_endpoint(
    pet_id: str, 
    task_id: str, 
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    success = await delete_task(task_id, pet_id)
    if not success:
        raise HTTPException(status_code=404, detail="任务不存在")
    return {"success": True}
