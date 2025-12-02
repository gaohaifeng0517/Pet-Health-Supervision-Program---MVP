from fastapi import APIRouter, HTTPException, Depends, Query
from typing import Optional
from datetime import date, timedelta
from models.schemas import GeneratePlanRequest
from services.database import (
    get_pet_by_id, get_plans_by_pet, create_plan, 
    create_plan_tasks, toggle_plan_task, cancel_plan
)
from ai.chains.plan_chain import plan_chain
from ai.utils import sanitize_input
from api.auth import get_current_user
import logging

router = APIRouter(prefix="/pets/{pet_id}/plans", tags=["计划管理"])
logger = logging.getLogger(__name__)

@router.get("")
async def get_plans(
    pet_id: str,
    status: Optional[str] = Query(None),
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    plans = await get_plans_by_pet(pet_id, status)
    return {"plans": plans}

@router.post("/generate")
async def generate_plan(
    pet_id: str,
    request: GeneratePlanRequest,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    if request.type not in ['diet', 'training', 'recovery', 'medication', 'custom']:
        raise HTTPException(status_code=400, detail="无效的计划类型")
    
    if request.duration_days < 1 or request.duration_days > 90:
        raise HTTPException(status_code=400, detail="计划周期应为1-90天")
    
    if request.type == 'custom' and not request.custom_prompt:
        raise HTTPException(status_code=400, detail="自定义计划需要提供描述")
    
    notes = sanitize_input(request.notes or "", 500)
    custom_prompt = sanitize_input(request.custom_prompt or "", 1000)
    
    try:
        plan_data = await plan_chain.generate(
            pet=pet,
            plan_type=request.type,
            goals=request.goals,
            duration_days=request.duration_days,
            notes=notes,
            custom_prompt=custom_prompt,
        )
        
        start_date = date.today()
        end_date = start_date + timedelta(days=request.duration_days)
        
        plan = await create_plan(
            pet_id=pet_id,
            data={
                'type': request.type,
                'title': plan_data['title'],
                'description': plan_data.get('description'),
                'goals': request.goals,
                'notes': notes,
                'duration_days': request.duration_days,
                'start_date': start_date,
                'end_date': end_date,
            }
        )
        
        tasks = await create_plan_tasks(plan['id'], plan_data['tasks'])
        
        plan['tasks'] = tasks
        return {"plan": plan}
        
    except Exception as e:
        logger.error(f"计划生成失败: {str(e)}")
        raise HTTPException(status_code=500, detail="计划生成失败，请稍后重试")

@router.post("/{plan_id}/tasks/{task_id}/toggle")
async def toggle_plan_task_endpoint(
    pet_id: str,
    plan_id: str,
    task_id: str,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    result = await toggle_plan_task(task_id, plan_id)
    if not result:
        raise HTTPException(status_code=404, detail="任务不存在")
    return result

@router.delete("/{plan_id}")
async def cancel_plan_endpoint(
    pet_id: str,
    plan_id: str,
    user_id: str = Depends(get_current_user)
):
    pet = await get_pet_by_id(pet_id, user_id)
    if not pet:
        raise HTTPException(status_code=404, detail="宠物不存在")
    
    success = await cancel_plan(plan_id, pet_id)
    if not success:
        raise HTTPException(status_code=404, detail="计划不存在")
    return {"success": True}
