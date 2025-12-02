from pydantic_settings import BaseSettings
from functools import lru_cache
import os

class Settings(BaseSettings):
    # 数据库配置
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/pet_butler")
    
    # AI配置（支持阿里云通义千问和OpenAI）
    DASHSCOPE_API_KEY: str = os.environ.get("DASHSCOPE_API_KEY", "")
    AI_MODEL: str = os.environ.get("AI_MODEL", "qwen-turbo")
    AI_VISION_MODEL: str = os.environ.get("AI_VISION_MODEL", "qwen-vl-plus")
    
    # 兼容旧的OpenAI配置
    OPENAI_API_KEY: str = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.environ.get("OPENAI_MODEL", "gpt-3.5-turbo")
    
    # JWT配置
    JWT_SECRET: str = os.environ.get("JWT_SECRET", "your-super-secret-key-change-in-production")
    JWT_EXPIRE_HOURS: int = int(os.environ.get("JWT_EXPIRE_HOURS", "168"))
    
    # 服务配置
    API_HOST: str = os.environ.get("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.environ.get("API_PORT", "3000"))
    DEBUG: bool = os.environ.get("DEBUG", "true").lower() == "true"

    class Config:
        env_file = ".env"
        extra = "allow"

@lru_cache()
def get_settings():
    return Settings()

settings = get_settings()
