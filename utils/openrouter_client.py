import os
import requests
import json
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class OpenRouterClient:
    """
    OpenRouter API客户端，用于与AI模型交互
    直接使用requests API调用，不依赖LangChain
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "microsoft/wizardlm-2-8x22b"):
        """
        初始化OpenRouter客户端
        
        Args:
            api_key: OpenRouter API密钥，如果为None则从环境变量获取
            model: 要使用的模型名称
        """
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        self.model = model
        
        if not self.api_key:
            raise ValueError("OpenRouter API密钥未设置，请设置OPENROUTER_API_KEY环境变量")
            
        self.base_url = "https://openrouter.ai/api/v1"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://your-app-url.com",  # 替换为你的应用URL
            "X-Title": "GalGame AI"
        }
    
    def chat_completion(self, messages: List[Dict[str, str]], temperature: float = 0.7, max_tokens: int = 1000) -> str:
        """
        调用OpenRouter API进行聊天补全
        
        Args:
            messages: 聊天消息列表，格式为[{"role": "user", "content": "消息内容"}]
            temperature: 生成温度，控制输出随机性
            max_tokens: 最大生成 tokens 数
        
        Returns:
            AI生成的响应内容
        """
        try:
            data = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=data
            )
            
            if response.status_code == 200:
                result = response.json()
                return result["choices"][0]["message"]["content"]
            else:
                print(f"API请求错误: {response.status_code} - {response.text}")
                return "抱歉，我无法生成响应。请稍后重试。"
                
        except Exception as e:
            print(f"API请求错误: {e}")
            return "抱歉，我无法生成响应。请稍后重试。"