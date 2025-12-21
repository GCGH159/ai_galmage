import sys
import os
import msvcrt
import time

class KeyboardMenu:
    """
    键盘菜单选择器，支持上下键导航和回车确认
    兼容Windows和Unix-like系统
    """
    
    @staticmethod
    def get_choice(options, default_index=0):
        """
        显示选项菜单并获取用户选择
        
        Args:
            options (list): 选项列表
            default_index (int): 默认选中的选项索引
            
        Returns:
            int: 选中的选项索引
        """
        # Windows系统使用msvcrt实现键盘控制
        if os.name == 'nt':
            return KeyboardMenu._get_choice_windows(options, default_index)
        else:
            # Unix-like系统使用termios
            return KeyboardMenu._get_choice_unix(options, default_index)
    
    @staticmethod
    def _get_choice_windows(options, default_index):
        """
        Windows系统下的选项选择实现
        
        Args:
            options (list): 选项列表
            default_index (int): 默认选中的选项索引
            
        Returns:
            int: 选中的选项索引
        """
        current_index = default_index
        
        # 首次显示菜单
        KeyboardMenu._display_menu(options, current_index)
        
        while True:
            # 检查是否有按键
            if msvcrt.kbhit():
                key = msvcrt.getch()
                
                # 处理特殊键（方向键等）
                if key == b'\xe0':  # 特殊键前缀
                    key = msvcrt.getch()
                    if key == b'H':  # 上箭头
                        current_index = (current_index - 1) % len(options)
                        KeyboardMenu._update_menu_display(options, current_index)
                    elif key == b'P':  # 下箭头
                        current_index = (current_index + 1) % len(options)
                        KeyboardMenu._update_menu_display(options, current_index)
                elif key == b'\r':  # 回车键
                    return current_index
                elif key == b'\x03':  # Ctrl+C
                    raise KeyboardInterrupt()
                elif key == b'\x1b':  # ESC键
                    # 也可以使用ESC退出，这里返回默认选项
                    return default_index
                elif key.isdigit() and len(options) <= 9:
                    # 支持数字键直接选择
                    num = int(key) - 1
                    if 0 <= num < len(options):
                        current_index = num
                        KeyboardMenu._update_menu_display(options, current_index)
                        time.sleep(0.5)  # 短暂延迟，让用户看到选择
                        return current_index
            
            # 短暂休眠，减少CPU占用
            time.sleep(0.05)
    
    @staticmethod
    def _get_choice_unix(options, default_index):
        """
        Unix-like系统下的选项选择实现
        
        Args:
            options (list): 选项列表
            default_index (int): 默认选中的选项索引
            
        Returns:
            int: 选中的选项索引
        """
        import tty
        import termios
        
        current_index = default_index
        
        # 保存终端设置
        old_settings = termios.tcgetattr(sys.stdin)
        
        try:
            # 设置终端为原始模式
            tty.setraw(sys.stdin.fileno())
            
            # 首次显示菜单
            KeyboardMenu._display_menu(options, current_index)
            
            while True:
                # 读取用户输入
                char = sys.stdin.read(1)
                
                # 处理特殊键
                if char == '\x1b':  # ESC序列开始
                    # 读取接下来的两个字符
                    next1 = sys.stdin.read(1)
                    next2 = sys.stdin.read(1)
                    
                    if next1 == '[':
                        if next2 == 'A':  # 上箭头
                            current_index = (current_index - 1) % len(options)
                            KeyboardMenu._update_menu_display(options, current_index)
                        elif next2 == 'B':  # 下箭头
                            current_index = (current_index + 1) % len(options)
                            KeyboardMenu._update_menu_display(options, current_index)
                elif char == '\r' or char == '\n':  # 回车
                    return current_index
                elif char == '\x03':  # Ctrl+C
                    raise KeyboardInterrupt()
                elif char.isdigit() and len(options) <= 9:
                    # 支持数字键直接选择
                    num = int(char) - 1
                    if 0 <= num < len(options):
                        current_index = num
                        KeyboardMenu._update_menu_display(options, current_index)
                        time.sleep(0.5)  # 短暂延迟，让用户看到选择
                        return current_index
                    
        finally:
            # 恢复终端设置
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
    
    @staticmethod
    def _update_menu_display(options, current_index):
        """
        更新选项菜单显示（不清屏，只更新选项部分）
        
        Args:
            options (list): 选项列表
            current_index (int): 当前选中的选项索引
        """
        # Windows和Unix系统使用不同的方法更新显示
        if os.name == 'nt':
            # Windows系统：使用光标控制
            # 计算需要上移的行数：标题(2行) + 选项(len(options)行) + 提示(2行) + 分隔线(1行)
            total_lines = len(options) + 5
            
            # 使用Windows控制台API移动光标
            import ctypes
            hStdout = ctypes.windll.kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
            csbi = ctypes.create_string_buffer(22)
            ctypes.windll.kernel32.GetConsoleScreenBufferInfo(hStdout, csbi)
            
            # 获取当前光标位置
            cursor_pos = ctypes.cast(ctypes.addressof(csbi) + 4, ctypes.POINTER(ctypes.c_short))[0]
            
            # 计算新位置
            new_pos = cursor_pos - total_lines
            if new_pos < 0:
                new_pos = 0
            
            # 设置光标位置
            ctypes.windll.kernel32.SetConsoleCursorPosition(hStdout, new_pos)
            
            # 重新显示选项
            print("\n请使用上下键选择，回车确认：\n")
            for i, option in enumerate(options):
                if i == current_index:
                    print(f"> {i+1}. {option} <")
                else:
                    print(f"  {i+1}. {option}")
            
            # 显示提示
            print("\n提示：使用上下键选择，回车确认，数字键直接选择")
            print("=" * 50)
        else:
            # Unix系统：使用ANSI转义序列
            total_lines = len(options) + 5
            
            # 使用ANSI转义序列移动光标
            print(f"\033[{total_lines}A", end="")  # 上移total_lines行
            
            # 重新显示选项
            print("\n请使用上下键选择，回车确认：\n")
            for i, option in enumerate(options):
                if i == current_index:
                    print(f"> {i+1}. {option} <")
                else:
                    print(f"  {i+1}. {option}")
            
            # 显示提示
            print("\n提示：使用上下键选择，回车确认，数字键直接选择")
            print("=" * 50)

    @staticmethod
    def _display_menu(options, current_index):
        """
        显示选项菜单
        
        Args:
            options (list): 选项列表
            current_index (int): 当前选中的选项索引
        """
        # 不再清屏，保留对话历史
        # 添加一些空行，使选项菜单更加突出
        print("\n" + "=" * 50)
        print("\n请使用上下键选择，回车确认：\n")
        
        # 显示选项
        for i, option in enumerate(options):
            if i == current_index:
                print(f"> {i+1}. {option} <")
            else:
                print(f"  {i+1}. {option}")
        
        # 显示提示
        print("\n提示：使用上下键选择，回车确认，数字键直接选择")
        print("=" * 50)