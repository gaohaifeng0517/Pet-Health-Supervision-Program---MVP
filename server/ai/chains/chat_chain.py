from langchain.schema import HumanMessage, AIMessage
from ai.llm import llm_service, chat_llm
from ai.prompts import CHAT_PROMPT, format_pet_context
import logging

logger = logging.getLogger(__name__)

class ChatChain:
    def __init__(self):
        self.llm = chat_llm
        self.prompt = CHAT_PROMPT
    
    async def chat(
        self,
        user_message: str,
        pet: dict,
        chat_history: list = None,
    ) -> str:
        try:
            pet_context = format_pet_context(pet)
            
            history_messages = []
            if chat_history:
                for msg in chat_history[-6:]:
                    if msg["role"] == "user":
                        history_messages.append(HumanMessage(content=msg["content"]))
                    else:
                        history_messages.append(AIMessage(content=msg["content"]))
            
            messages = self.prompt.format_messages(
                pet_context=pet_context,
                chat_history=history_messages,
                user_message=user_message,
            )
            
            response, stats = await llm_service.invoke_with_tracking(
                self.llm, 
                messages
            )
            
            logger.info(f"对话完成, stats: {stats}")
            return response
            
        except Exception as e:
            logger.error(f"对话失败: {str(e)}")
            return "抱歉，我现在有点忙，请稍后再试~"
    
    async def quick_answer(self, question: str, pet: dict) -> str:
        return await self.chat(question, pet, chat_history=None)

chat_chain = ChatChain()
