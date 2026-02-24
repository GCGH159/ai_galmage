"""
对话生成Agent - 使用DeepAgent理念重构

提供对话生成功能，支持工具调用和记忆管理，支持流式输出
"""
from typing import Optional, List, Dict, Any, Generator
from utils.llm_factory import get_llm_factory


class DialogueAgent:
    """
    对话生成Agent
    
    使用DeepAgent理念，支持工具调用和记忆管理
    """
    
    def __init__(self):
        """
        初始化对话Agent
        """
        self.llm_factory = get_llm_factory()
        self.memory: List[Dict[str, str]] = []
    
    def generate_initial_story(self, background: str = "") -> Generator[str, None, None]:
        """
        生成初始故事（流式输出）
        
        Args:
            background: 用户输入的故事背景（可选，现在使用固定故事）
        
        Yields:
            str: 生成的初始故事片段
        """
        # 清除历史记忆
        self.memory = []
        
        messages = [
            {
                "role": "system",
                "content": """你是搞笑恋爱喜剧编剧。写"保安追爱记"开场。

主角：李康，35岁保安队长，脑洞大，追爱方式离谱但真诚
女主：林小美，28岁高冷业主，开保时捷

风格：搞笑、抽象、无厘头、反转多、网络梗

要求：写李康第一次见林小美的场景，展示他的"天才"追爱计划。内容要丰富详细，不要简短输出。"""
            },
            {
                "role": "user",
                "content": "请生成初始故事场景："
            }
        ]
        
        full_response = ""
        for chunk in self.llm_factory.chat_stream(messages, temperature=0.9, max_tokens=1500):
            full_response += chunk
            yield chunk
        
        # 添加到记忆
        self.memory.append({"role": "ai", "content": full_response})
    
    def generate_next_scene(self, dialogue_history: List[Dict[str, str]], 
                           user_choice: str) -> Generator[str, None, None]:
        """
        根据对话历史和用户选择生成下一个场景（流式输出）
        
        Args:
            dialogue_history: 对话历史记录
            user_choice: 用户的选项选择
        
        Yields:
            str: 生成的下一个场景片段
        """
        # 构建历史文本
        history_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in dialogue_history[-3:]
        ])
        
        messages = [
            {
                "role": "system",
                "content": """你是搞笑恋爱喜剧编剧，续写"保安追爱记"。

主角：李康，保安，追高冷业主林小美
风格：搞笑、抽象、无厘头、反转多、网络梗

要求：根据用户选择生成后续场景，内容要丰富详细，不要简短输出。"""
            },
            {
                "role": "user",
                "content": f"历史：\n{history_text}\n\n选择：{user_choice}\n\n生成下一个场景："
            }
        ]
        
        full_response = ""
        for chunk in self.llm_factory.chat_stream(messages, temperature=0.9, max_tokens=1500):
            full_response += chunk
            yield chunk
        
        # 添加到记忆
        self.memory.append({"role": "ai", "content": full_response})
    
    def generate_branch_scene(self, dialogue_history: List[Dict[str, str]], 
                             branch_count: int) -> Generator[str, None, None]:
        """
        生成分支场景（流式输出）
        
        Args:
            dialogue_history: 对话历史记录
            branch_count: 分支计数
        
        Yields:
            str: 生成的分支场景片段
        """
        # 构建最近的历史文本
        history_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in dialogue_history[-2:]
        ])
        
        messages = [
            {
                "role": "system",
                "content": """你是搞笑恋爱喜剧编剧，写"保安追爱记"分支场景。

主角：李康，保安，追高冷业主林小美
风格：搞笑、抽象、无厘头、反转多、网络梗

要求：写一个关键转折点，让李康面临重要选择。内容要丰富详细，不要简短输出。"""
            },
            {
                "role": "user",
                "content": f"历史：\n{history_text}\n\n生成分支场景："
            }
        ]
        
        full_response = ""
        for chunk in self.llm_factory.chat_stream(messages, temperature=0.9, max_tokens=1500):
            full_response += chunk
            yield chunk
        
        # 添加到记忆
        self.memory.append({"role": "ai", "content": full_response})
    
    def reset_memory(self):
        """
        重置对话记忆
        """
        self.memory = []
    
    def get_memory(self) -> List[Dict[str, str]]:
        """
        获取对话记忆
        
        Returns:
            List[Dict[str, str]]: 对话记忆列表
        """
        return self.memory
    
    def add_to_memory(self, role: str, content: str):
        """
        添加内容到记忆
        
        Args:
            role: 角色 ("user" 或 "ai")
            content: 内容
        """
        self.memory.append({"role": role, "content": content})
