from utils.openrouter_client import OpenRouterClient

class OptionAgent:
    def __init__(self, api_key, model):
        """
        选项生成Agent初始化
        
        Args:
            api_key (str): OpenRouter API密钥
            model (str): 使用的模型名称
        """
        self.client = OpenRouterClient(api_key, model)
    
    def generate_options(self, scene):
        """
        根据当前场景生成选项
        
        Args:
            scene (str): 当前场景描述
        
        Returns:
            list: 生成的选项列表
        """
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文字冒险游戏选项生成器，擅长根据当前场景生成多个有意义的选项。请根据以下场景生成3-5个合理的选项，这些选项应该能够推动故事发展，并且每个选项都应该有明显不同的后果。选项应该简洁明了，符合场景上下文。"
            },
            {
                "role": "user",
                "content": f"当前场景：{scene}\n\n请生成3-5个选项，每个选项以简短的句子形式呈现，不要包含数字编号："
            }
        ]
        
        response = self.client.chat_completion(messages, temperature=0.7, max_tokens=500)
        
        # 解析生成的选项，提取纯文本选项
        options = self._parse_options(response)
        
        return options
    
    def _parse_options(self, response):
        """
        解析生成的选项，提取纯文本选项列表
        
        Args:
            response (str): AI生成的响应内容
        
        Returns:
            list: 纯文本选项列表
        """
        # 分割响应文本为行
        lines = response.strip().split('\n')
        
        options = []
        for line in lines:
            line = line.strip()
            # 跳过空行
            if not line:
                continue
            
            # 去除可能的编号前缀（如"1. "、"- "等）
            if line[0].isdigit():
                # 处理数字编号，如"1. 选项内容"
                option = line.split('.', 1)[1].strip() if '.' in line else line
            elif line.startswith('-') or line.startswith('•') or line.startswith('*'):
                # 处理符号前缀，如"- 选项内容"
                option = line[1:].strip()
            else:
                # 直接使用行内容
                option = line
            
            # 只添加非空选项
            if option:
                options.append(option)
        
        # 确保选项数量在3-5个之间
        if len(options) < 3:
            # 如果选项太少，返回默认选项
            options = [
                "继续前进",
                "仔细观察周围环境",
                "与周围的人交谈"
            ]
        elif len(options) > 5:
            # 如果选项太多，只取前5个
            options = options[:5]
        
        return options
    
    def generate_branch_options(self, scene, branch_count):
        """
        为分支场景生成关键选项
        
        Args:
            scene (str): 分支场景描述
            branch_count (int): 当前分支计数
        
        Returns:
            list: 生成的分支选项列表
        """
        messages = [
            {
                "role": "system",
                "content": "你是一个专业的文字冒险游戏选项生成器，擅长为分支场景生成关键选项。请根据以下分支场景生成3-5个重要的选项，这些选项将显著影响故事的走向，每个选项都应该代表一个不同的故事分支方向。选项应该具有转折性和重要性，能够让玩家感受到选择的重量。"
            },
            {
                "role": "user",
                "content": f"分支场景：{scene}\n\n当前分支计数：{branch_count}\n\n请生成3-5个关键选项，每个选项以简短的句子形式呈现，不要包含数字编号："
            }
        ]
        
        response = self.client.chat_completion(messages, temperature=0.8, max_tokens=500)
        
        # 解析生成的选项
        options = self._parse_options(response)
        
        return options
