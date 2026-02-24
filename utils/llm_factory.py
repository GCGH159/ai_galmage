"""
LLM工厂类 - 使用LangChain框架

提供统一的LLM接口，支持流式输出
"""
from typing import List, Dict, Generator
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage


class LLMFactory:
    """
    LLM工厂类，使用LangChain框架
    
    支持OpenAI兼容的API，提供统一的接口
    """
    
    def __init__(self):
        """
        初始化LLM工厂类
        """
        # DeepSeek API配置
        self.api_key = "sk-e97d21787a474f1f8f0cd5b475550e03"
        self.base_url = "https://api.deepseek.com"
        self.default_model = "deepseek-chat"
        
        # 初始化LangChain ChatOpenAI
        self._llm = ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.default_model,
            temperature=0.7,
            max_tokens=2000
        )
        
        # 流式LLM实例
        self._llm_stream = ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.default_model,
            temperature=0.7,
            max_tokens=2000,
            streaming=True
        )
    
    def _convert_messages(self, messages: List[Dict[str, str]]) -> List:
        """
        将字典格式的消息转换为LangChain消息对象
        
        Args:
            messages: 消息列表，格式为[{"role": "user", "content": "消息内容"}]
        
        Returns:
            List: LangChain消息对象列表
        """
        langchain_messages = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            
            if role == "system":
                langchain_messages.append(SystemMessage(content=content))
            elif role == "ai" or role == "assistant":
                langchain_messages.append(AIMessage(content=content))
            else:
                langchain_messages.append(HumanMessage(content=content))
        
        return langchain_messages
    
    def chat(self, messages: List[Dict[str, str]], 
             temperature: float = 0.7,
             max_tokens: int = 2000) -> str:
        """
        简单的对话接口
        
        Args:
            messages: 消息列表，格式为[{"role": "user", "content": "消息内容"}]
            temperature: 温度参数
            max_tokens: 最大生成tokens数
        
        Returns:
            str: AI生成的响应内容
        """
        # 更新参数
        self._llm.temperature = temperature
        self._llm.max_tokens = max_tokens
        
        # 转换消息格式
        langchain_messages = self._convert_messages(messages)
        
        try:
            response = self._llm.invoke(langchain_messages)
            return response.content
        except Exception as e:
            print(f"API请求错误: {e}")
            return "抱歉，我无法生成响应。请稍后重试。"
    
    def chat_stream(self, messages: List[Dict[str, str]], 
                    temperature: float = 0.7,
                    max_tokens: int = 2000) -> Generator[str, None, None]:
        """
        流式对话接口
        
        Args:
            messages: 消息列表，格式为[{"role": "user", "content": "消息内容"}]
            temperature: 温度参数
            max_tokens: 最大生成tokens数
        
        Yields:
            str: AI生成的响应内容片段
        """
        # 更新参数
        self._llm_stream.temperature = temperature
        self._llm_stream.max_tokens = max_tokens
        
        # 转换消息格式
        langchain_messages = self._convert_messages(messages)
        
        try:
            for chunk in self._llm_stream.stream(langchain_messages):
                if chunk.content:
                    yield chunk.content
        except Exception as e:
            print(f"API请求错误: {e}")
            yield "抱歉，我无法生成响应。请稍后重试。"


# 全局工厂实例
llm_factory = LLMFactory()


def get_llm_factory() -> LLMFactory:
    """
    获取全局LLM工厂实例
    
    Returns:
        LLMFactory: 全局工厂实例
    """
    return llm_factory
