from langchain_openai import ChatOpenAI
from config import settings
import logging

logger = logging.getLogger(__name__)

def get_llm(
    model: str = None,
    temperature: float = 0.7,
    max_tokens: int = 1000,
):
    """
    获取LLM实例，支持阿里云通义千问
    通过OpenAI兼容接口调用
    """
    # 阿里云通义千问使用OpenAI兼容接口
    api_key = getattr(settings, 'DASHSCOPE_API_KEY', None) or getattr(settings, 'OPENAI_API_KEY', '')
    model_name = getattr(settings, 'AI_MODEL', None) or getattr(settings, 'OPENAI_MODEL', 'qwen-turbo')
    
    return ChatOpenAI(
        model=model or model_name,
        temperature=temperature,
        max_tokens=max_tokens,
        openai_api_key=api_key,
        openai_api_base="https://dashscope.aliyuncs.com/compatible-mode/v1",
        request_timeout=30,
    )

chat_llm = get_llm(temperature=0.7, max_tokens=500)
plan_llm = get_llm(temperature=0.5, max_tokens=2000)

class LLMService:
    def __init__(self):
        self.chat_llm = chat_llm
        self.plan_llm = plan_llm
    
    async def invoke_with_tracking(self, llm, messages):
        """调用LLM并记录统计信息"""
        try:
            response = await llm.ainvoke(messages)
            stats = {
                "model": llm.model_name,
                "success": True
            }
            logger.info(f"LLM调用成功: {stats}")
            return response.content, stats
        except Exception as e:
            logger.error(f"LLM调用失败: {str(e)}")
            raise

llm_service = LLMService()
