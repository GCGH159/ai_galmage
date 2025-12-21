from game_manager import GameManager
from agents.dialogue_agent import DialogueAgent
from agents.option_agent import OptionAgent
from utils.keyboard_menu import KeyboardMenu

# API配置
API_KEY = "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"
MODEL = "cognitivecomputations/dolphin-mistral-24b-venice-edition:free"

class GalGameAI:
    def __init__(self):
        """
        文字对话游戏主类初始化
        """
        # 初始化游戏管理器
        self.game_manager = GameManager()
        
        # 初始化两个Agent
        self.dialogue_agent = DialogueAgent(API_KEY, MODEL)
        self.option_agent = OptionAgent(API_KEY, MODEL)
    
    def start_game(self):
        """
        开始游戏
        """
        print("=" * 50)
        print("欢迎来到AI文字对话游戏！")
        print("=" * 50)
        
        # 检查是否有保存的游戏
        if self.game_manager.load_game():
            print("检测到保存的游戏进度，是否继续？(y/n)")
            choice = input("请输入选择: ").strip().lower()
            if choice == 'y':
                print("\n继续游戏...")
                self._continue_game()
                return
            else:
                print("\n开始新游戏...")
        
        # 开始新游戏
        self._new_game()
    
    def _new_game(self):
        """
        开始新游戏
        """
        # 重置游戏状态
        self.game_manager.reset_game()
        
        # 用户输入故事背景
        print("\n请输入您想要的故事背景，例如：'在一个魔法世界中，你是一名年轻的冒险者，来到了一座神秘的古城'\n")
        background = input("故事背景: ")
        
        while not background.strip():
            print("故事背景不能为空，请重新输入！")
            background = input("故事背景: ")
        
        # 设置游戏背景
        self.game_manager.set_background(background)
        
        print("\n正在生成故事...\n")
        
        # 生成初始故事
        initial_scene = self.dialogue_agent.generate_initial_story(background)
        self.game_manager.update_scene(initial_scene)
        
        # 开始游戏主循环
        self._game_loop()
    
    def _continue_game(self):
        """
        继续游戏
        """
        # 显示当前场景
        print("\n" + self.game_manager.get_current_scene())
        
        # 开始游戏主循环
        self._game_loop()
    
    def _game_loop(self):
        """
        游戏主循环
        """
        while not self.game_manager.is_game_over():
            # 检查是否需要进入分支
            if self.game_manager.should_branch():
                print("\n--- 分支场景 ---\n")
                branch_scene = self.dialogue_agent.generate_branch_scene(
                    self.game_manager.get_background(),
                    self.game_manager.get_dialogue_history(),
                    self.game_manager.get_branch_count()
                )
                self.game_manager.update_scene(branch_scene)
                self.game_manager.increment_branch()
            
            # 显示当前场景，添加更多分隔线使内容更加清晰
            print("\n" + "=" * 50)
            print("当前场景：")
            print("=" * 50)
            print(self.game_manager.get_current_scene())
            print("=" * 50)
            
            # 生成选项
            options = self.option_agent.generate_options(self.game_manager.get_current_scene())
            self.game_manager.set_options(options)
            
            # 使用键盘菜单选择选项
            selected_index = self._select_option_with_keyboard()
            
            # 获取选择的选项内容
            selected_option = self.game_manager.get_options()[selected_index]
            
            # 处理固定选项
            if selected_index == 0 or selected_index == 1:
                # 自动选择或回车选择第一个选项，实际选择第一个自定义选项
                if len(self.game_manager.get_options()) > 2:
                    # 选择第一个自定义选项（索引2）
                    actual_option = self.game_manager.get_options()[2]
                    print(f"\n你选择了：{actual_option}")
                    selected_option = actual_option
            else:
                print(f"\n你选择了：{selected_option}")
            
            # 更新对话轮次
            self.game_manager.increment_turn()
            
            # 生成下一个场景
            next_scene = self.dialogue_agent.generate_next_scene(
                self.game_manager.get_background(),
                self.game_manager.get_dialogue_history(),
                selected_option
            )
            
            self.game_manager.update_scene(next_scene)
            
            # 保存游戏进度
            self.game_manager.save_game()
        
        # 游戏结束
        print("\n" + "=" * 50)
        print("游戏结束！")
        print("=" * 50)
    
    def _select_option_with_keyboard(self):
        """
        使用键盘菜单选择选项
        
        Returns:
            int: 选中的选项索引
        """
        options = self.game_manager.get_options()
        
        # 使用键盘菜单选择
        selected_index = KeyboardMenu.get_choice(options, default_index=2)  # 默认选择第一个自定义选项
        
        return selected_index
    
    def _handle_user_choice(self, user_input):
        """
        处理用户选择
        
        Args:
            user_input (str): 用户输入的选项
        
        Returns:
            str: 选择的选项内容
        """
        options = self.game_manager.get_options()
        
        # 直接回车，选择第一个选项（固定选项1）
        if not user_input:
            selected_index = 0
        else:
            try:
                selected_index = int(user_input) - 1
                
                # 验证选项编号是否有效
                if selected_index < 0 or selected_index >= len(options):
                    print(f"无效的选项编号，自动选择第一个选项！")
                    selected_index = 0
            except ValueError:
                print(f"无效的输入，自动选择第一个选项！")
                selected_index = 0
        
        # 获取选择的选项
        selected_option = options[selected_index]
        
        print(f"\n你选择了：{selected_option}")
        
        # 处理固定选项
        if selected_index == 0 or selected_index == 1:
            # 自动选择或回车选择第一个选项，实际选择第一个自定义选项
            if len(options) > 2:
                # 选择第一个自定义选项（索引2）
                actual_option = options[2]
                print(f"\n实际选择：{actual_option}")
                return actual_option
        
        return selected_option

if __name__ == "__main__":
    game = GalGameAI()
    game.start_game()

