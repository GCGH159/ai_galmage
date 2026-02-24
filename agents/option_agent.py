"""
选项生成Agent - 使用DeepAgent理念重构

提供选项生成功能，支持工具调用和记忆管理
"""
from typing import Optional, List, Dict, Any
from utils.llm_factory import get_llm_factory


class OptionAgent:
    """
    选项生成Agent
    
    使用DeepAgent理念，支持工具调用和记忆管理
    """
    
    def __init__(self):
        """
        初始化选项Agent
        """
        self.llm_factory = get_llm_factory()
        self.memory: List[Dict[str, str]] = []
    
    def generate_options(self, scene: str) -> List[str]:
        """
        根据当前场景生成选项
        
        Args:
            scene: 当前场景描述
        
        Returns:
            List[str]: 生成的选项列表
        """
        messages = [
            {
                "role": "system",
                "content": """你是"保安追爱记"选项生成器。

主角：李康，保安，追高冷业主林小美
风格：搞笑、抽象、无厘头、网络梗

要求：生成3-5个搞笑选项，每个选项要离谱但真诚，内容丰富有趣，不要简短输出。"""
            },
            {
                "role": "user",
                "content": f"场景：\n{scene}\n\n生成3-5个搞笑选项，每行一个："
            }
        ]
        
        response = self.llm_factory.chat(messages, temperature=0.9, max_tokens=500)
        
        # 解析选项
        options = self._parse_options(response)
        
        # 添加到记忆
        self.memory.append({"role": "ai", "content": response})
        
        return options
    
    def generate_branch_options(self, scene: str, branch_count: int) -> List[str]:
        """
        为分支场景生成关键选项
        
        Args:
            scene: 分支场景描述
            branch_count: 分支计数
        
        Returns:
            List[str]: 生成的分支选项列表
        """
        messages = [
            {
                "role": "system",
                "content": """你是"保安追爱记"分支选项生成器。

主角：李康，保安，追高冷业主林小美
风格：搞笑、抽象、无厘头、网络梗

要求：生成3-5个关键分支选项，每个选项代表不同故事走向，内容丰富有趣，不要简短输出。"""
            },
            {
                "role": "user",
                "content": f"场景：\n{scene}\n\n生成3-5个关键分支选项，每行一个："
            }
        ]
        
        response = self.llm_factory.chat(messages, temperature=0.9, max_tokens=500)
        
        # 解析选项
        options = self._parse_options(response)
        
        # 添加到记忆
        self.memory.append({"role": "ai", "content": response})
        
        return options
    
    def _parse_options(self, response: str) -> List[str]:
        """
        解析生成的选项
        
        Args:
            response: AI生成的响应内容
        
        Returns:
            List[str]: 纯文本选项列表
        """
        # 分割响应文本为行
        lines = response.strip().split('\n')
        
        options = []
        for line in lines:
            line = line.strip()
            # 跳过空行
            if not line:
                continue
            
            # 去除可能的编号前缀
            if line and line[0].isdigit():
                # 处理数字编号
                option = line.split('.', 1)[1].strip() if '.' in line else line
            elif line and (line.startswith('-') or line.startswith('•') or line.startswith('*')):
                # 处理符号前缀
                option = line[1:].strip()
            else:
                # 直接使用行内容
                option = line
            
            # 只添加非空选项
            if option:
                options.append(option)
        
        # 确保选项数量在3-5个之间
        if len(options) < 3:
            options = [
                "用对讲机给她唱情歌（五音不全版）",
                "假装巡逻实则跟踪",
                "让李大爷帮忙递情书（他老花眼）"
            ]
        elif len(options) > 5:
            options = options[:5]
        
        return options
    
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
