"""
游戏工具定义 - 使用LangChain Tools

定义游戏中的各种工具，用于AI决策
"""
from typing import Optional
from langchain_core.tools import tool
from pydantic import BaseModel


class UpdatePlayerStatusInput(BaseModel):
    """更新玩家状态输入"""
    hp_change: int = 0
    money_change: int = 0
    charm_change: int = 0
    embarrassment_change: int = 0
    energy_change: int = 0
    reason: str = ""


class CheckQuestInput(BaseModel):
    """检查任务输入"""
    quest_id: str
    check_type: str  # "complete", "fail", "progress"


class DecideNextStepInput(BaseModel):
    """决定下一步输入"""
    current_scene: str
    user_choice: str
    player_state: dict


# 全局游戏状态（从api.py导入）
_game_state = None

def set_game_state(state):
    """设置全局游戏状态引用"""
    global _game_state
    _game_state = state


@tool("update_player_status", args_schema=UpdatePlayerStatusInput)
def update_player_status(
    hp_change: int = 0,
    money_change: int = 0,
    charm_change: int = 0,
    embarrassment_change: int = 0,
    energy_change: int = 0,
    reason: str = ""
) -> str:
    """
    更新玩家状态。根据场景中发生的事件来调整玩家的各项属性。
    
    Args:
        hp_change: 生命值变化（正数增加，负数减少）
        money_change: 金币变化（正数增加，负数减少）
        charm_change: 魅力值变化（正数增加，负数减少）
        embarrassment_change: 社死值变化（正数增加，负数减少）
        energy_change: 体力变化（正数增加，负数减少）
        reason: 变化原因描述
    
    Returns:
        str: 更新结果描述
    """
    if _game_state is None:
        return "错误：游戏状态未初始化"
    
    results = []
    
    if hp_change != 0:
        if hp_change > 0:
            _game_state.player.heal(hp_change)
            results.append(f"生命值+{hp_change}")
        else:
            _game_state.player.take_damage(-hp_change)
            results.append(f"生命值{hp_change}")
    
    if money_change != 0:
        if money_change > 0:
            _game_state.player.earn_money(money_change)
            results.append(f"金币+{money_change}")
        else:
            if _game_state.player.spend_money(-money_change):
                results.append(f"金币{money_change}")
            else:
                return f"金币不足！需要{-money_change}金币，但只有{_game_state.player.money}金币"
    
    if charm_change != 0:
        if charm_change > 0:
            _game_state.player.add_charm(charm_change)
            results.append(f"魅力值+{charm_change}")
        else:
            _game_state.player.reduce_charm(-charm_change)
            results.append(f"魅力值{charm_change}")
    
    if embarrassment_change != 0:
        _game_state.player.add_embarrassment(embarrassment_change)
        results.append(f"社死值+{embarrassment_change}")
    
    if energy_change != 0:
        if energy_change > 0:
            _game_state.player.energy = min(_game_state.player.max_energy, 
                                           _game_state.player.energy + energy_change)
            results.append(f"体力+{energy_change}")
        else:
            if _game_state.player.use_energy(-energy_change):
                results.append(f"体力{energy_change}")
            else:
                return f"体力不足！需要{-energy_change}体力，但只有{_game_state.player.energy}体力"
    
    result_str = ", ".join(results) if results else "无变化"
    if reason:
        result_str += f"（{reason}）"
    
    return result_str


@tool("check_quest", args_schema=CheckQuestInput)
def check_quest(quest_id: str, check_type: str = "complete") -> str:
    """
    检查并更新任务状态。
    
    Args:
        quest_id: 任务ID（如"main_1", "side_1"等）
        check_type: 检查类型："complete"完成任务，"fail"失败任务，"progress"查看进度
    
    Returns:
        str: 任务状态结果
    """
    if _game_state is None:
        return "错误：游戏状态未初始化"
    
    if check_type == "complete":
        if _game_state.complete_quest(quest_id):
            return f"任务 {quest_id} 完成！"
        else:
            return f"任务 {quest_id} 无法完成（可能未开始或已完成）"
    
    elif check_type == "fail":
        for quest in _game_state.quests:
            if quest.id == quest_id and quest.status.value == "进行中":
                quest.status = QuestStatus.FAILED
                return f"任务 {quest_id} 失败"
        return f"任务 {quest_id} 不在进行中"
    
    elif check_type == "progress":
        for quest in _game_state.quests:
            if quest.id == quest_id:
                return f"任务 {quest.name}: {quest.status.value} - {quest.description}"
        return f"任务 {quest_id} 不存在"
    
    return "未知的检查类型"


@tool("decide_next_step")
def decide_next_step(
    current_scene: str,
    user_choice: str,
    player_state: dict
) -> str:
    """
    决定下一步的行动。根据当前场景、玩家选择和状态，决定后续剧情发展。
    
    Args:
        current_scene: 当前场景描述
        user_choice: 玩家的选择
        player_state: 玩家当前状态字典
    
    Returns:
        str: 下一步行动描述（生成对话/分支/完成任务等）
    """
    if _game_state is None:
        return "ERROR: 游戏状态未初始化"
    
    # 根据玩家状态和选择决定下一步
    turn_count = _game_state.turn_count
    charm = player_state.get("charm", 0)
    embarrassment = player_state.get("embarrassment", 0)
    money = player_state.get("money", 0)
    
    # 每3轮触发一次分支
    if (turn_count + 1) % 3 == 0:
        return "BRANCH: 生成分支剧情，让玩家面临重要选择"
    
    # 魅力值过高或过低时触发特殊事件
    if charm >= 80:
        return "SPECIAL: 林小美对玩家产生兴趣，触发约会事件"
    elif charm < 20:
        return "SPECIAL: 玩家魅力太低，林小美不想理会，触发挽回剧情"
    
    # 社死值过高时触发危机
    if embarrassment >= 70:
        return "CRISIS: 社死值过高，触发公开处刑剧情"
    
    # 没钱时触发打工剧情
    if money < 10:
        return "EVENT: 没钱了，需要打工赚钱"
    
    # 正常继续剧情
    return "CONTINUE: 继续普通剧情，根据玩家选择发展"


@tool("get_game_status")
def get_game_status() -> str:
    """
    获取当前游戏状态摘要。
    
    Returns:
        str: 游戏状态摘要
    """
    if _game_state is None:
        return "错误：游戏状态未初始化"
    
    player = _game_state.player
    active = _game_state.get_active_quests()
    
    status = f"""【玩家状态】
- 生命值: {player.hp}/{player.max_hp}
- 金币: {player.money}
- 魅力值: {player.charm}
- 社死值: {player.embarrassment}
- 体力: {player.energy}/{player.max_energy}
- 天数: 第{player.day}天
- 回合: {player.turn_count}

【进行中的任务】
{chr(10).join([f"- {q.name}" for q in active]) if active else "无"}"""
    
    return status


from game_state import QuestStatus


# 导出所有工具
TOOLS = [
    update_player_status,
    check_quest,
    decide_next_step,
    get_game_status
]
