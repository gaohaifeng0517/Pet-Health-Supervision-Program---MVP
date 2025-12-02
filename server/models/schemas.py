from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, time

class LoginRequest(BaseModel):
    phone: str
    password: str

class RegisterRequest(BaseModel):
    phone: str
    password: str
    nickname: Optional[str] = None

class AuthResponse(BaseModel):
    token: str
    user: dict

class CreatePetRequest(BaseModel):
    name: str
    species: str
    breed: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[str] = None
    weight: Optional[float] = None
    notes: Optional[str] = None

class UpdatePetRequest(BaseModel):
    name: Optional[str] = None
    species: Optional[str] = None
    breed: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[str] = None
    weight: Optional[float] = None
    notes: Optional[str] = None

class CreateTaskRequest(BaseModel):
    type: str
    title: str
    scheduled_time: Optional[str] = None

class UpdateTaskRequest(BaseModel):
    type: Optional[str] = None
    title: Optional[str] = None
    scheduled_time: Optional[str] = None

class CreateHealthRecordRequest(BaseModel):
    type: str
    title: str
    record_date: str
    hospital_name: Optional[str] = None
    description: Optional[str] = None
    next_visit_date: Optional[str] = None

class UpdateHealthRecordRequest(BaseModel):
    type: Optional[str] = None
    title: Optional[str] = None
    record_date: Optional[str] = None
    hospital_name: Optional[str] = None
    description: Optional[str] = None
    next_visit_date: Optional[str] = None

class GeneratePlanRequest(BaseModel):
    type: str
    goals: Optional[List[str]] = None
    duration_days: int = 7
    notes: Optional[str] = None
    custom_prompt: Optional[str] = None

class ChatRequest(BaseModel):
    pet_id: str
    message: str

class ChatResponse(BaseModel):
    reply: str
    pet_context: dict

class FoodAnalysisResponse(BaseModel):
    ingredients: List[str] = Field(description="配料列表")
    suitable_age: str = Field(description="适用年龄段")
    nutritional_highlights: List[str] = Field(description="营养亮点")
    deficiencies: List[str] = Field(description="营养缺陷")
    supplements_needed: List[str] = Field(description="建议补充的营养素")
    precautions: List[str] = Field(description="注意事项")
    overall_rating: str = Field(description="整体评分")
    recommendation: str = Field(description="总体推荐意见")
