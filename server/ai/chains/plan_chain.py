from ai.llm import llm_service, plan_llm
from ai.prompts import (
    PLAN_PROMPT, 
    CUSTOM_PLAN_PROMPT,
    format_pet_context, 
    format_plan_type
)
from ai.utils import extract_json, validate_plan_json
from datetime import datetime, date
import logging
import json

logger = logging.getLogger(__name__)

class PlanChain:
    def __init__(self):
        self.llm = plan_llm
        self.prompt = PLAN_PROMPT
        self.custom_prompt = CUSTOM_PLAN_PROMPT
        self.max_retries = 2
    
    async def generate(
        self,
        pet: dict,
        plan_type: str,
        goals: list = None,
        duration_days: int = 7,
        notes: str = None,
        custom_prompt: str = None,
    ) -> dict:
        for attempt in range(self.max_retries + 1):
            try:
                if plan_type == "custom" and custom_prompt:
                    prompt = self.custom_prompt
                    input_vars = {
                        "pet_name": pet.get("name", "宠物"),
                        "species": self._format_species(pet.get("species")),
                        "breed": pet.get("breed", "未知"),
                        "age": self._format_age(pet.get("birthday")),
                        "weight": f"{pet.get('weight', '未知')}kg",
                        "custom_prompt": custom_prompt,
                        "notes": notes or "无",
                        "duration": duration_days,
                    }
                else:
                    prompt = self.prompt
                    input_vars = {
                        "pet_name": pet.get("name", "宠物"),
                        "species": self._format_species(pet.get("species")),
                        "breed": pet.get("breed", "未知"),
                        "age": self._format_age(pet.get("birthday")),
                        "weight": f"{pet.get('weight', '未知')}kg",
                        "plan_type": format_plan_type(plan_type),
                        "goals": "、".join(goals) if goals else "改善整体状况",
                        "duration": duration_days,
                        "notes": notes or "无特殊禁忌",
                    }
                
                messages = prompt.format_messages(**input_vars)
                
                response, stats = await llm_service.invoke_with_tracking(
                    self.llm,
                    messages
                )
                
                logger.info(f"计划生成完成, tokens: {stats['total_tokens']}")
                
                plan_data = extract_json(response)
                
                if validate_plan_json(plan_data, duration_days):
                    return plan_data
                else:
                    logger.warning(f"计划格式验证失败, 尝试 {attempt + 1}")
                    continue
                
            except json.JSONDecodeError as e:
                logger.warning(f"JSON解析失败: {e}, 尝试 {attempt + 1}")
                continue
            except Exception as e:
                logger.error(f"计划生成失败: {str(e)}")
                if attempt == self.max_retries:
                    raise
        
        return self._generate_fallback_plan(pet, plan_type, duration_days)
    
    def _format_species(self, species: str) -> str:
        return {"dog": "狗", "cat": "猫", "other": "宠物"}.get(species, "宠物")
    
    def _format_age(self, birthday: str) -> str:
        if not birthday:
            return "未知"
        try:
            if isinstance(birthday, date):
                birth = birthday
            else:
                birth = datetime.strptime(str(birthday), "%Y-%m-%d").date()
            today = date.today()
            age = today.year - birth.year
            if (today.month, today.day) < (birth.month, birth.day):
                age -= 1
            return f"{age}岁"
        except:
            return "未知"
    
    def _generate_fallback_plan(
        self, 
        pet: dict, 
        plan_type: str, 
        duration_days: int
    ) -> dict:
        title_map = {
            "diet": f"{pet.get('name', '宠物')}的健康饮食计划",
            "training": f"{pet.get('name', '宠物')}的日常训练计划",
            "recovery": f"{pet.get('name', '宠物')}的康复护理计划",
            "medication": f"{pet.get('name', '宠物')}的用药管理计划",
            "custom": f"{pet.get('name', '宠物')}的专属护理计划",
        }
        
        return {
            "title": title_map.get(plan_type, "护理计划"),
            "description": f"为期{duration_days}天的护理计划",
            "tasks": [
                {"day": i + 1, "title": f"第{i + 1}天任务", "description": "请根据实际情况执行"}
                for i in range(min(duration_days, 7))
            ]
        }

plan_chain = PlanChain()
