import json
import os

class GameManager:
    def __init__(self):
        """
        游戏管理器初始化
        """
        self.game_state = {
            "background": "",  # 用户输入的故事背景
            "dialogue_history": [],  # 对话历史
            "current_scene": "",  # 当前场景描述
            "options": [],  # 当前选项列表
            "turn_count": 0,  # 对话轮次
            "branch_count": 0,  # 分支计数
            "game_over": False  # 游戏是否结束
        }
        
        self.save_file = "data/game_state.json"
    
    def set_background(self, background):
        """
        设置游戏背景
        
        Args:
            background (str): 用户输入的故事背景
        """
        self.game_state["background"] = background
    
    def add_dialogue(self, role, content):
        """
        添加对话到历史记录
        
        Args:
            role (str): 角色，"user"或"ai"
            content (str): 对话内容
        """
        self.game_state["dialogue_history"].append({
            "role": role,
            "content": content
        })
    
    def update_scene(self, scene):
        """
        更新当前场景
        
        Args:
            scene (str): 新的场景描述
        """
        self.game_state["current_scene"] = scene
        self.add_dialogue("ai", scene)
    
    def set_options(self, options):
        """
        设置当前选项
        
        Args:
            options (list): 选项列表
        """
        # 添加固定选项
        fixed_options = [
            "1. 自动选择（选择第一个）",
            "2. 回车选择第一个选项"
        ]
        
        # 合并自定义选项和固定选项
        self.game_state["options"] = [
            f"{i+3}. {option}" for i, option in enumerate(options)
        ]
        self.game_state["options"] = fixed_options + self.game_state["options"]
    
    def get_current_scene(self):
        """
        获取当前场景
        
        Returns:
            str: 当前场景描述
        """
        return self.game_state["current_scene"]
    
    def get_options(self):
        """
        获取当前选项
        
        Returns:
            list: 选项列表
        """
        return self.game_state["options"]
    
    def get_dialogue_history(self):
        """
        获取对话历史
        
        Returns:
            list: 对话历史列表
        """
        return self.game_state["dialogue_history"]
    
    def increment_turn(self):
        """
        增加对话轮次
        """
        self.game_state["turn_count"] += 1
    
    def get_turn_count(self):
        """
        获取对话轮次
        
        Returns:
            int: 对话轮次数
        """
        return self.game_state["turn_count"]
    
    def should_branch(self):
        """
        判断是否应该进入分支
        规则：每3轮对话进入一次分支
        
        Returns:
            bool: 是否应该进入分支
        """
        return self.game_state["turn_count"] % 3 == 0
    
    def increment_branch(self):
        """
        增加分支计数
        """
        self.game_state["branch_count"] += 1
    
    def get_branch_count(self):
        """
        获取分支计数
        
        Returns:
            int: 分支计数
        """
        return self.game_state["branch_count"]
    
    def is_game_over(self):
        """
        检查游戏是否结束
        
        Returns:
            bool: 游戏是否结束
        """
        return self.game_state["game_over"]
    
    def set_game_over(self):
        """
        设置游戏结束
        """
        self.game_state["game_over"] = True
    
    def save_game(self):
        """
        保存游戏状态到文件
        """
        # 确保保存目录存在
        os.makedirs(os.path.dirname(self.save_file), exist_ok=True)
        
        with open(self.save_file, "w", encoding="utf-8") as f:
            json.dump(self.game_state, f, ensure_ascii=False, indent=2)
    
    def load_game(self):
        """
        从文件加载游戏状态
        
        Returns:
            bool: 是否成功加载
        """
        if os.path.exists(self.save_file):
            with open(self.save_file, "r", encoding="utf-8") as f:
                self.game_state = json.load(f)
            return True
        return False
    
    def reset_game(self):
        """
        重置游戏状态
        """
        self.game_state = {
            "background": "",
            "dialogue_history": [],
            "current_scene": "",
            "options": [],
            "turn_count": 0,
            "branch_count": 0,
            "game_over": False
        }
    
    def get_background(self):
        """
        获取游戏背景
        
        Returns:
            str: 游戏背景
        """
        return self.game_state["background"]
