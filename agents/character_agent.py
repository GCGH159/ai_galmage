"""
角色对话Agent - 使用LangChain Tools自动决策

使用LangChain框架和Tools，支持流式输出和自动状态更新
"""
from typing import List, Dict, Generator
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langchain_core.utils.function_calling import convert_to_openai_function
from utils.llm_factory import get_llm_factory
from game_state import GameState


class CharacterAgent:
    """
    角色对话Agent - 使用LangChain Tools
    
    根据游戏状态生成角色对话内容，并自动调用工具更新状态
    """
    
    def __init__(self):
        """
        初始化角色Agent
        """
        self.llm_factory = get_llm_factory()
        self.memory: List[Dict[str, str]] = []
        
        # 初始化带Tools的LLM
        self.api_key = "sk-e97d21787a474f1f8f0cd5b475550e03"
        self.base_url = "https://api.deepseek.com"
        self.default_model = "deepseek-chat"
        
        self._llm = ChatOpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            model=self.default_model,
            temperature=0.7,
            max_tokens=2000,
            streaming=True
        )
    
    def set_game_state(self, game_state: GameState):
        """设置游戏状态引用"""
        self.game_state = game_state
    
    def _update_player_status(self, status_text: str) -> dict:
        """根据状态描述文本更新玩家状态"""
        if not hasattr(self, 'game_state'):
            return {}
        
        changes = {
            "money": 0,
            "charm": 0,
            "embarrassment": 0,
            "energy": 0,
            "hp": 0
        }
        
        import re
        
        # 解析消耗（负数）
        consume_patterns = [
            (r'消耗[金币钱](\d+)', 'money'),
            (r'消耗体力(\d+)', 'energy'),
            (r'体力[-−](\d+)', 'energy'),
        ]
        for pattern, key in consume_patterns:
            matches = re.findall(pattern, status_text)
            for match in matches:
                changes[key] -= int(match)
        
        # 解析获得（正数）
        gain_patterns = [
            (r'获得[+]?(\d+)[金币]', 'money'),
            (r'金币[+]?(\d+)', 'money'),
            (r'[+]?(\d+)社死', 'embarrassment'),
            (r'社死值?[+]?(\d+)', 'embarrassment'),
            (r'魅力[值]?[+]?(\d+)', 'charm'),
            (r'体力[+]?(\d+)', 'energy'),
        ]
        for pattern, key in gain_patterns:
            matches = re.findall(pattern, status_text)
            for match in matches:
                changes[key] += int(match)
        
        # 应用变化
        if changes.get("money"):
            if changes["money"] > 0:
                self.game_state.player.earn_money(changes["money"])
            else:
                self.game_state.player.spend_money(-changes["money"])
        
        if changes.get("charm"):
            if changes["charm"] > 0:
                self.game_state.player.add_charm(changes["charm"])
            else:
                self.game_state.player.reduce_charm(-changes["charm"])
        
        if changes.get("embarrassment"):
            self.game_state.player.add_embarrassment(changes["embarrassment"])
        
        if changes.get("energy"):
            self.game_state.player.use_energy(-changes["energy"])
        
        if changes.get("hp"):
            if changes["hp"] > 0:
                self.game_state.player.heal(changes["hp"])
            else:
                self.game_state.player.take_damage(-changes["hp"])
        
        return {k: v for k, v in changes.items() if v != 0}
    
    def generate_dialogue(self, game_state_dict: dict) -> Generator[str, None, None]:
        """
        生成开场对话（流式输出）
        """
        player = game_state_dict.get("player", {})
        active_quests = game_state_dict.get("active_quests", [])
        
        system_prompt = f"""你是"保安追爱记"的角色对话生成器。

【世界观】
这是一个搞笑恋爱喜剧游戏，主角李康是小区保安，追求高冷业主林小美。

【主要角色】
- 李康（玩家）：35岁保安队长，脑洞大，追爱方式离谱但真诚
- 林小美：28岁高冷业主，开保时捷
- 李大爷：小区热心大爷
- 张大妈：物业八卦天后

【输出格式】
生成一个游戏场景：
1. 场景描述（用【】包裹）
2. 角色对话（角色名：对话内容）

【玩家状态】
- 生命值：{player.get('hp', 100)}/{player.get('max_hp', 100)}
- 金币：{player.get('money', 0)}
- 魅力值：{player.get('charm', 50)}
- 社死值：{player.get('embarrassment', 0)}
- 体力：{player.get('energy', 100)}/{player.get('max_energy', 100)}

【任务】
{chr(10).join([f"- {q['name']}: {q['description']}" for q in active_quests]) if active_quests else "无"}

请生成开场对话："""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content="请生成开场对话：")
        ]
        
        full_response = ""
        
        for chunk in self._llm.stream(messages):
            if chunk.content:
                full_response += chunk.content
                yield chunk.content
        
        self.memory.append({"role": "ai", "content": full_response})
    
    def generate_response(self, game_state_dict: dict, user_choice: str) -> Generator[str, None, None]:
        """
        根据用户选择生成后续对话
        """
        player = game_state_dict.get("player", {})
        dialogue_history = game_state_dict.get("dialogue_history", [])
        
        history_text = ""
        for msg in dialogue_history[-4:]:
            content = msg.get("content", "")
            if content:
                history_text += f"{content}\n"
        
        system_prompt = f"""你是"保安追爱记"的角色对话生成器。

【风格】搞笑、抽象、无厘头、反转多

【输出格式】
生成后续剧情：
1. 场景描述（用【】包裹）
2. 角色对话

【玩家当前状态】
- 生命值：{player.get('hp', 100)}/{player.get('max_hp', 100)}
- 金币：{player.get('money', 0)}
- 魅力值：{player.get('charm', 50)}
- 社死值：{player.get('embarrassment', 0)}
- 体力：{player.get('energy', 100)}/{player.get('max_energy', 100)}

【玩家选择】
{user_choice}

请生成后续对话："""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"玩家选择了：{user_choice}\n\n请生成后续剧情：")
        ]
        
        full_response = ""
        
        for chunk in self._llm.stream(messages):
            if chunk.content:
                full_response += chunk.content
                yield chunk.content
        
        # 解析并应用状态变化
        status_changes = self._update_player_status(user_choice + "\n" + full_response)
        
        self.memory.append({"role": "ai", "content": full_response})
    
    def generate_branch(self, game_state_dict: dict) -> Generator[str, None, None]:
        """
        生成分支场景
        """
        player = game_state_dict.get("player", {})
        
        system_prompt = f"""你是"保安追爱记"的角色对话生成器。

【分支场景】
这是一个关键的剧情分支点！

【输出格式】
1. 场景描述（用【】包裹）
2. 角色对话

风格：搞笑、抽象、无厘头

【玩家状态】
- 生命值：{player.get('hp', 100)}/{player.get('max_hp', 100)}
- 金币：{player.get('money', 0)}
- 魅力值：{player.get('charm', 50)}
- 社死值：{player.get('embarrassment', 0)}

请生成分支剧情："""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content="请生成分支剧情：")
        ]
        
        full_response = ""
        
        for chunk in self._llm.stream(messages):
            if chunk.content:
                full_response += chunk.content
                yield chunk.content
        
        # 解析状态变化
        self._update_player_status(full_response)
        
        self.memory.append({"role": "ai", "content": full_response})
    
    def generate_options(self, scene: str, game_state_dict: dict) -> List[str]:
        """
        根据场景生成选项
        """
        player = game_state_dict.get("player", {})
        
        messages = [
            SystemMessage(content=f"""你是"保安追爱记"选项生成器。

【玩家状态】
- 金币：{player.get('money', 0)}
- 魅力值：{player.get('charm', 50)}
- 社死值：{player.get('embarrassment', 0)}
- 体力：{player.get('energy', 100)}/{player.get('max_energy', 100)}

【选项要求】
- 生成3-5个选项
- 每个选项格式：选项描述（效果说明）
- 效果用中文描述，如：消耗金币10、魅力+5、社死值+10、体力-20
- 体现李康的搞笑风格

请生成选项，每行一个："""),
            HumanMessage(content=f"场景：\n{scene}\n\n生成选项：")
        ]
        
        response = self._llm.invoke(messages).content
        
        options = []
        for line in response.strip().split('\n'):
            line = line.strip()
            if line:
                import re
                line = re.sub(r'^\d+[.、]\s*', '', line)
                if line:
                    options.append(line)
        
        if len(options) < 3:
            options = [
                "假装巡逻，实则偷看（消耗10体力）",
                "上前搭话，展示智商（魅力±10）",
                "找李大爷商量对策（消耗20金币）",
                "溜之大吉，明天再来（体力+20）"
            ]
        
        return options[:5]
    
    def reset_memory(self):
        """重置记忆"""
        self.memory = []
    
    def get_memory(self) -> List[Dict[str, str]]:
        """获取记忆"""
        return self.memory
