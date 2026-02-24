"""
文字對話遊戲主程序 - 使用LangChain DeepAgent重構

整合對話Agent和選項Agent，提供完整的遊戲體驗
"""
import sys
from game_manager import GameManager
from agents.dialogue_agent import DialogueAgent
from agents.option_agent import OptionAgent
from utils.keyboard_menu import KeyboardMenu


class GalGameAI:
    """
    文字對話遊戲主類
    
    使用LangChain DeepAgent系統，提供AI驅動的遊戲體驗
    """
    
    def __init__(self):
        """
        初始化文字對話遊戲
        """
        # 初始化遊戲管理器
        self.game_manager = GameManager()
        
        # 初始化兩個Agent
        self.dialogue_agent = DialogueAgent()
        self.option_agent = OptionAgent()
    
    def start_game(self):
        """
        開始遊戲
        """
        print("=" * 60)
        print("歡迎來到【保安追爱记】！")
        print("一个搞笑、抽象的恋爱喜剧游戏")
        print("=" * 60)
        
        # 檢查是否有保存的遊戲
        if self.game_manager.load_game():
            print("\n檢測到保存的遊戲進度，是否繼續？(y/n)")
            choice = input("請輸入選擇: ").strip().lower()
            if choice == 'y':
                print("\n繼續遊戲...")
                self._continue_game()
                return
            else:
                print("\n開始新遊戲...")
        
        # 開始新遊戲
        self._new_game()
    
    def _new_game(self):
        """
        開始新遊戲
        """
        # 重置遊戲狀態
        self.game_manager.reset_game()
        
        # 重置Agent記憶
        self.dialogue_agent.reset_memory()
        self.option_agent.reset_memory()
        
        # 使用固定故事背景（保安追爱记）
        background = "保安追爱记"
        
        print("\n" + "=" * 60)
        print("【保安追爱记】")
        print("一个搞笑、抽象的恋爱喜剧故事")
        print("=" * 60)
        print("\n故事简介：")
        print("你叫李康，是小区的保安队长，35岁单身多年。")
        print("某天，小区来了一位新业主——林小美，高冷女神范。")
        print("从她第一次经过保安亭的那一刻起，")
        print("你就知道——这就是命中注定的缘分！")
        print("=" * 60)
        
        # 設置遊戲背景
        self.game_manager.set_background(background)
        
        print("\n正在生成故事...\n")
        print("-" * 60)
        
        # 生成初始故事（流式输出）
        try:
            full_scene = ""
            for chunk in self.dialogue_agent.generate_initial_story(background):
                print(chunk, end="", flush=True)
                full_scene += chunk
            print("\n" + "-" * 60)
            self.game_manager.update_scene(full_scene)
        except Exception as e:
            print(f"\n生成故事時發生錯誤: {e}")
            print("將使用默認故事背景...")
            default_scene = "你站在保安亭里，阳光明媚...\n\n远处一辆保时捷缓缓驶来，你的人生即将改变。"
            self.game_manager.update_scene(default_scene)
        
        # 開始遊戲主循環
        self._game_loop()
    
    def _continue_game(self):
        """
        繼續遊戲
        """
        # 顯示當前場景
        print("\n" + self.game_manager.get_current_scene())
        
        # 開始遊戲主循環
        self._game_loop()
    
    def _game_loop(self):
        """
        遊戲主循環
        """
        while not self.game_manager.is_game_over():
            # 檢查是否需要進入分支
            if self.game_manager.should_branch():
                print("\n" + "=" * 60)
                print("【分支場景】")
                print("=" * 60)
                
                try:
                    full_scene = ""
                    for chunk in self.dialogue_agent.generate_branch_scene(
                        self.game_manager.get_dialogue_history(),
                        self.game_manager.get_branch_count()
                    ):
                        print(chunk, end="", flush=True)
                        full_scene += chunk
                    print("\n" + "-" * 60)
                    self.game_manager.update_scene(full_scene)
                    self.game_manager.increment_branch()
                except Exception as e:
                    print(f"\n生成分支場景時發生錯誤: {e}")
                    print("將繼續當前故事線...")
            
            # 顯示當前場景
            print("\n" + "=" * 60)
            print("【當前場景】")
            print("=" * 60)
            print(self.game_manager.get_current_scene())
            print("=" * 60)
            
            # 生成選項
            try:
                options = self.option_agent.generate_options(self.game_manager.get_current_scene())
                self.game_manager.set_options(options)
            except Exception as e:
                print(f"\n生成選項時發生錯誤: {e}")
                # 使用默認選項
                default_options = ["用对讲机唱情歌", "假装巡逻实则跟踪", "让李大爷帮忙递情书"]
                self.game_manager.set_options(default_options)
            
            # 使用鍵盤菜單讓用戶選擇
            try:
                selected_index = KeyboardMenu.get_choice(
                    self.game_manager.get_options(),
                    default_index=0
                )
                selected_option = self.game_manager.get_options()[selected_index]
                print(f"\n你選擇了：{selected_option}")
            except KeyboardInterrupt:
                print("\n\n遊戲已被用戶中斷")
                break
            except Exception as e:
                print(f"\n選項選擇時發生錯誤: {e}")
                # 錯誤時選擇第一個選項
                selected_option = self.game_manager.get_options()[0]
                print(f"\n自動選擇：{selected_option}")
            
            # 更新對話輪次
            self.game_manager.increment_turn()
            
            # 生成下一個場景（流式输出）
            print("\n" + "-" * 60)
            try:
                full_scene = ""
                for chunk in self.dialogue_agent.generate_next_scene(
                    self.game_manager.get_dialogue_history(),
                    selected_option
                ):
                    print(chunk, end="", flush=True)
                    full_scene += chunk
                print("\n" + "-" * 60)
                self.game_manager.update_scene(full_scene)
            except Exception as e:
                print(f"\n生成下一個場景時發生錯誤: {e}")
                print("將繼續當前故事...")
            
            # 保存遊戲進度
            try:
                self.game_manager.save_game()
            except Exception as e:
                print(f"\n保存遊戲進度時發生錯誤: {e}")
        
        # 遊戲結束
        print("\n" + "=" * 60)
        print("【遊戲結束】")
        print("感謝您的遊玩！")
        print("=" * 60)


def main():
    """
    主函數
    """
    try:
        game = GalGameAI()
        game.start_game()
    except KeyboardInterrupt:
        print("\n\n遊戲已被用戶中斷")
        sys.exit(0)
    except Exception as e:
        print(f"\n遊戲運行時發生錯誤: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
