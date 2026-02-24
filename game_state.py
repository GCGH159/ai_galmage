"""
游戏状态管理模块

管理玩家状态、任务系统、背包等
"""
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class QuestType(Enum):
    MAIN = "主线任务"
    SIDE = "支线任务"
    DAILY = "日常任务"


class QuestStatus(Enum):
    NOT_STARTED = "未开始"
    IN_PROGRESS = "进行中"
    COMPLETED = "已完成"
    FAILED = "失败"


@dataclass
class Quest:
    """任务类"""
    id: str
    name: str
    description: str
    quest_type: QuestType
    status: QuestStatus = QuestStatus.NOT_STARTED
    reward_money: int = 0
    reward_charm: int = 0
    required_turns: int = 0


@dataclass
class PlayerState:
    """玩家状态"""
    name: str = "李康"
    hp: int = 100
    max_hp: int = 100
    money: int = 100
    charm: int = 50
    iq: int = 80
    embarrassment: int = 0
    energy: int = 100
    max_energy: int = 100
    day: int = 1
    
    def take_damage(self, damage: int):
        """受到伤害"""
        self.hp = max(0, self.hp - damage)
    
    def heal(self, amount: int):
        """恢复血量"""
        self.hp = min(self.max_hp, self.hp + amount)
    
    def earn_money(self, amount: int):
        """赚钱"""
        self.money += amount
    
    def spend_money(self, amount: int) -> bool:
        """花钱，返回是否成功"""
        if self.money >= amount:
            self.money -= amount
            return True
        return False
    
    def add_charm(self, amount: int):
        """增加魅力"""
        self.charm = min(100, self.charm + amount)
    
    def reduce_charm(self, amount: int):
        """减少魅力"""
        self.charm = max(0, self.charm - amount)
    
    def add_embarrassment(self, amount: int):
        """增加社死值"""
        self.embarrassment = min(100, self.embarrassment + amount)
    
    def use_energy(self, amount: int) -> bool:
        """使用体力，返回是否足够"""
        if self.energy >= amount:
            self.energy -= amount
            return True
        return False
    
    def rest(self):
        """休息恢复体力"""
        self.energy = self.max_energy
        self.day += 1
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "name": self.name,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "money": self.money,
            "charm": self.charm,
            "iq": self.iq,
            "embarrassment": self.embarrassment,
            "energy": self.energy,
            "max_energy": self.max_energy,
            "day": self.day
        }


class GameState:
    """游戏状态管理类"""
    
    def __init__(self):
        self.player = PlayerState()
        self.quests: List[Quest] = []
        self.completed_quests: List[str] = []
        self.inventory: Dict[str, int] = {}
        self.dialogue_history: List[Dict[str, str]] = []
        self.current_scene: str = ""
        self.options: List[str] = []
        self.turn_count: int = 0
        self.branch_count: int = 0
        self.is_branch: bool = False
        self.last_event: Optional[Dict[str, Any]] = None
        
        self._init_quests()
    
    def _init_quests(self):
        """初始化任务列表"""
        self.quests = [
            Quest(
                id="main_1",
                name="命运的相遇",
                description="在小区车库第一次见到林小美，展示你的追爱计划",
                quest_type=QuestType.MAIN,
                reward_money=50,
                reward_charm=10,
                required_turns=1
            ),
            Quest(
                id="main_2",
                name="获取联系方式",
                description="想尽办法要到林小美的联系方式",
                quest_type=QuestType.MAIN,
                reward_money=100,
                reward_charm=20,
                required_turns=2
            ),
            Quest(
                id="side_1",
                name="物业八卦",
                description="从张大妈那里获取林小美的情报",
                quest_type=QuestType.SIDE,
                reward_money=30,
                reward_charm=5,
                required_turns=1
            ),
            Quest(
                id="side_2",
                name="搞定老丈人",
                description="帮李大爷修好他的假牙打印机",
                quest_type=QuestType.SIDE,
                reward_money=50,
                reward_charm=15,
                required_turns=2
            ),
            Quest(
                id="daily_1",
                name="日常巡逻",
                description="完成小区的日常巡逻任务",
                quest_type=QuestType.DAILY,
                reward_money=20,
                reward_charm=2,
                required_turns=1
            )
        ]
    
    def get_active_quests(self) -> List[Quest]:
        """获取进行中的任务"""
        return [q for q in self.quests if q.status == QuestStatus.IN_PROGRESS]
    
    def get_available_quests(self) -> List[Quest]:
        """获取可接的任务"""
        return [q for q in self.quests if q.status == QuestStatus.NOT_STARTED]
    
    def start_quest(self, quest_id: str) -> bool:
        """开始任务"""
        for quest in self.quests:
            if quest.id == quest_id:
                if quest.status == QuestStatus.NOT_STARTED:
                    quest.status = QuestStatus.IN_PROGRESS
                    return True
        return False
    
    def complete_quest(self, quest_id: str) -> bool:
        """完成任务"""
        for quest in self.quests:
            if quest.id == quest_id and quest.status == QuestStatus.IN_PROGRESS:
                quest.status = QuestStatus.COMPLETED
                self.completed_quests.append(quest_id)
                self.player.earn_money(quest.reward_money)
                self.player.add_charm(quest.reward_charm)
                self.last_event = {
                    "type": "quest_complete",
                    "quest_name": quest.name,
                    "rewards": {
                        "money": quest.reward_money,
                        "charm": quest.reward_charm
                    }
                }
                return True
        return False
    
    def add_item(self, item_id: str, count: int = 1):
        """添加物品到背包"""
        self.inventory[item_id] = self.inventory.get(item_id, 0) + count
    
    def remove_item(self, item_id: str, count: int = 1) -> bool:
        """从背包移除物品"""
        if self.inventory.get(item_id, 0) >= count:
            self.inventory[item_id] -= count
            if self.inventory[item_id] <= 0:
                del self.inventory[item_id]
            return True
        return False
    
    def reset(self):
        """重置游戏状态"""
        self.player = PlayerState()
        self.dialogue_history = []
        self.current_scene = ""
        self.options = []
        self.turn_count = 0
        self.branch_count = 0
        self.is_branch = False
        self.last_event = None
        self.inventory = {}
        
        for quest in self.quests:
            quest.status = QuestStatus.NOT_STARTED
        self.completed_quests = []
    
    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            "player": self.player.to_dict(),
            "quests": [
                {
                    "id": q.id,
                    "name": q.name,
                    "description": q.description,
                    "quest_type": q.quest_type.value,
                    "status": q.status.value
                }
                for q in self.quests
            ],
            "active_quests": [
                {
                    "id": q.id,
                    "name": q.name,
                    "description": q.description,
                    "quest_type": q.quest_type.value
                }
                for q in self.get_active_quests()
            ],
            "inventory": self.inventory,
            "turn_count": self.turn_count,
            "is_branch": self.is_branch,
            "last_event": self.last_event
        }
