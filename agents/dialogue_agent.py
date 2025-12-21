from utils.openrouter_client import OpenRouterClient

class DialogueAgent:
    def __init__(self, api_key, model):
        """
        对话生成Agent初始化
        
        Args:
            api_key (str): OpenRouter API密钥
            model (str): 使用的模型名称
        """
        self.client = OpenRouterClient(api_key, model)
    
    def generate_initial_story(self, background):
        """
        根据用户背景生成初始故事
        
        Args:
            background (str): 用户输入的故事背景
        
        Returns:
            str: 生成的初始故事
        """
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文字冒险游戏编剧，擅长根据用户提供的背景生成引人入胜的故事。请根据以下背景生成一个精彩的初始故事场景，设置好主要角色和初始冲突。故事应该生动有趣，具有沉浸感，适合作为游戏的开场。"
            },
            {
                "role": "user",
                "content": f"故事背景：{background}"
            }
        ]
        
        return self.client.chat_completion(messages, temperature=0.8, max_tokens=1500)
    
    def generate_next_scene(self, background, dialogue_history, user_choice):
        """
        根据对话历史和用户选择生成下一个场景
        
        Args:
            background (str): 故事背景
            dialogue_history (list): 对话历史
            user_choice (str): 用户的选择
        
        Returns:
            str: 生成的下一个场景
        """
        # 准备历史对话文本
        history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in dialogue_history])
        
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文字冒险游戏编剧，擅长根据对话历史和用户选择生成连续的故事场景。请根据以下背景、对话历史和用户选择，生成一个连贯的下一个故事场景。故事应该保持连贯性，根据用户选择产生合理的发展，并为后续情节埋下伏笔。"
            },
            {
                "role": "user",
                "content": f"故事背景：{background}\n\n对话历史：\n{history_text}\n\n用户选择：{user_choice}\n\n请生成下一个故事场景："
            }
        ]
        
        return self.client.chat_completion(messages, temperature=0.7, max_tokens=1500)
    
    def generate_branch_scene(self, background, dialogue_history, branch_count):
        """
        根据对话历史生成分支场景
        
        Args:
            background (str): 故事背景
            dialogue_history (list): 对话历史
            branch_count (int): 当前分支计数
        
        Returns:
            str: 生成的分支场景
        """
        # 准备历史对话文本
        history_text = "\n".join([f"{msg['role']}: {msg['content']}" for msg in dialogue_history[-5:]])  # 只使用最近5条对话
        
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文字冒险游戏编剧，擅长根据对话历史生成分支故事。现在需要根据当前对话历史生成一个分支场景，这个场景应该提供多个不同的发展方向，让玩家做出重要选择，从而影响故事的走向。分支场景应该具有转折性和重要性。"
            },
            {
                "role": "user",
                "content": f"故事背景：{background}\n\n最近的对话历史：\n{history_text}\n\n当前分支计数：{branch_count}\n\n请生成一个分支场景，这个场景应该有明显的转折，提供多个发展方向："
            }
        ]
        
        return self.client.chat_completion(messages, temperature=0.9, max_tokens=1500)

