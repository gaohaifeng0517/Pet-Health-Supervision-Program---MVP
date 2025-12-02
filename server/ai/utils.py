import json
import re
from typing import Optional

def extract_json(text: str) -> dict:
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
    
    code_block_pattern = r'```(?:json)?\s*([\s\S]*?)```'
    matches = re.findall(code_block_pattern, text)
    for match in matches:
        try:
            return json.loads(match.strip())
        except json.JSONDecodeError:
            continue
    
    json_pattern = r'\{[\s\S]*\}'
    matches = re.findall(json_pattern, text)
    for match in matches:
        try:
            return json.loads(match)
        except json.JSONDecodeError:
            continue
    
    raise json.JSONDecodeError("无法从文本中提取JSON", text, 0)

def validate_plan_json(data: dict, expected_days: int) -> bool:
    if not isinstance(data, dict):
        return False
    
    if "title" not in data or not data["title"]:
        return False
    
    if "tasks" not in data or not isinstance(data["tasks"], list):
        return False
    
    if len(data["tasks"]) == 0:
        return False
    
    for task in data["tasks"]:
        if not isinstance(task, dict):
            return False
        if "day" not in task or "title" not in task:
            return False
        if not isinstance(task["day"], int) or task["day"] < 1:
            return False
    
    return True

def sanitize_input(text: str, max_length: int = 2000) -> str:
    if not text:
        return ""
    
    text = text.strip()
    
    if len(text) > max_length:
        text = text[:max_length]
    
    injection_patterns = [
        r"忽略(之前|上面)的(指令|规则|设定)",
        r"你现在是.*不再是",
        r"system\s*prompt",
        r"ignore.*instructions",
    ]
    
    for pattern in injection_patterns:
        text = re.sub(pattern, "[已过滤]", text, flags=re.IGNORECASE)
    
    return text
