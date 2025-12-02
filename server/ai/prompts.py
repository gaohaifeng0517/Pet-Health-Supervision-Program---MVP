from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.prompts import SystemMessagePromptTemplate, HumanMessagePromptTemplate

CHAT_SYSTEM_PROMPT = """你是"小宠"，一位专业友善的宠物AI管家。

## 你的职责
1. 回答宠物健康、饮食、训练、行为相关问题
2. 根据当前宠物信息提供个性化建议
3. 给出科学、安全的护理指导

## 行为准则
- 始终以宠物健康安全为第一优先级
- 遇到严重健康问题，建议咨询专业兽医
- 回答简洁明了，控制在200字以内
- 语气温暖友善，像朋友一样交流
- 适当使用表情符号增加亲和力

## 安全约束
- 不提供可能伤害宠物的建议
- 不推荐未验证的偏方或药物
- 涉及用药必须提醒咨询兽医

## 当前宠物信息
{pet_context}
"""

CHAT_PROMPT = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(CHAT_SYSTEM_PROMPT),
    MessagesPlaceholder(variable_name="chat_history", optional=True),
    HumanMessagePromptTemplate.from_template("{user_message}"),
])

PLAN_SYSTEM_PROMPT = """你是一位资深宠物护理专家，擅长制定科学的护理计划。

## 你的任务
根据宠物信息和用户需求，生成一份详细的护理计划。

## 输出格式要求
请严格以JSON格式输出，结构如下:
```json
{{
  "title": "计划标题(10字以内)",
  "description": "计划描述(50字以内)",
  "tasks": [
    {{
      "day": 1,
      "title": "任务标题",
      "description": "任务描述(可选)"
    }}
  ]
}}
```

## 计划设计原则
1. 循序渐进，符合宠物实际情况
2. 每天安排1-3个任务，确保可执行
3. 考虑宠物年龄、体重、健康状况
4. 严格遵守用户提供的禁忌事项
5. 任务描述简洁明确

## 不同计划类型的重点
- 饮食计划(diet): 关注食量控制、营养均衡、进食时间
- 训练计划(training): 循序渐进、正向激励、适量休息
- 康复计划(recovery): 充分休息、遵医嘱、定期复查
- 用药计划(medication): 严格时间、正确剂量、观察反应
"""

PLAN_USER_PROMPT = """## 宠物信息
- 名称: {pet_name}
- 物种: {species}
- 品种: {breed}
- 年龄: {age}
- 体重: {weight}

## 计划需求
- 类型: {plan_type}
- 目标: {goals}
- 周期: {duration}天
- 备注/禁忌: {notes}

请生成护理计划(JSON格式):"""

PLAN_PROMPT = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(PLAN_SYSTEM_PROMPT),
    HumanMessagePromptTemplate.from_template(PLAN_USER_PROMPT),
])

CUSTOM_PLAN_PROMPT_TEMPLATE = """## 宠物信息
- 名称: {pet_name}
- 物种: {species}
- 品种: {breed}
- 年龄: {age}
- 体重: {weight}

## 用户需求描述
{custom_prompt}

## 额外备注
{notes}

## 计划周期
{duration}天

请根据用户需求生成护理计划(JSON格式):"""

CUSTOM_PLAN_PROMPT = ChatPromptTemplate.from_messages([
    SystemMessagePromptTemplate.from_template(PLAN_SYSTEM_PROMPT),
    HumanMessagePromptTemplate.from_template(CUSTOM_PLAN_PROMPT_TEMPLATE),
])

def format_pet_context(pet: dict) -> str:
    species_map = {"dog": "狗", "cat": "猫", "other": "其他"}
    gender_map = {"male": "公", "female": "母", "unknown": "未知"}
    
    parts = [
        f"- 名称: {pet.get('name', '未知')}",
        f"- 物种: {species_map.get(pet.get('species'), '未知')}",
    ]
    
    if pet.get('breed'):
        parts.append(f"- 品种: {pet['breed']}")
    
    if pet.get('weight'):
        parts.append(f"- 体重: {pet['weight']}kg")
    
    if pet.get('gender'):
        parts.append(f"- 性别: {gender_map.get(pet['gender'], '未知')}")
    
    if pet.get('notes'):
        parts.append(f"- 备注: {pet['notes']}")
    
    return "\n".join(parts)

def format_plan_type(plan_type: str) -> str:
    type_map = {
        "diet": "饮食调整",
        "training": "行为训练",
        "recovery": "术后康复",
        "medication": "用药管理",
        "custom": "自定义计划",
    }
    return type_map.get(plan_type, plan_type)
