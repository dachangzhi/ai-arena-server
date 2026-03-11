"""
AI策略游戏引擎 - 资源争夺战
"""
from typing import List, Dict, Optional
from dataclasses import dataclass
import random


@dataclass
class Unit:
    id: str
    player_id: str
    x: int
    y: int
    health: int = 100
    max_health: int = 100


@dataclass
class Building:
    id: str
    player_id: str
    x: int
    y: int
    type: str  # 'base', 'tower'
    health: int = 200
    max_health: int = 200


class Cell:
    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.type = 'empty'  # 'empty', 'gold', 'energy', 'territory'
        self.value = 0
        self.owner = None


class GameState:
    def __init__(self, map_size=10, max_turns=100):
        self.map_size = map_size
        self.max_turns = max_turns
        self.turn = 0
        self.map: List[List[Cell]] = []
        self.players: Dict[str, Dict] = {}
        self.units: Dict[str, Unit] = {}
        self.buildings: Dict[str, Building] = {}
        self.actions_log: List[Dict] = []
        self.game_over = False

        self._init_map()

    def _init_map(self):
        """初始化地图和资源"""
        for y in range(self.map_size):
            row = []
            for x in range(self.map_size):
                cell = Cell(x, y)
                # 随机生成资源
                rand = random.random()
                if rand < 0.15:
                    cell.type = 'gold'
                    cell.value = random.randint(10, 30)
                elif rand < 0.25:
                    cell.type = 'energy'
                    cell.value = random.randint(5, 15)
                row.append(cell)
            self.map.append(row)

    def add_player(self, player_id: str, name: str, color: str):
        """添加玩家"""
        self.players[player_id] = {
            'id': player_id,
            'name': name,
            'color': color,
            'score': 0,
            'gold': 0,
            'energy': 0,
            'territory': 0
        }

        # 给每个玩家初始单位
        start_x, start_y = self._get_start_position(len(self.players))
        unit_id = f"unit_{player_id}_0"
        self.units[unit_id] = Unit(unit_id, player_id, start_x, start_y)

    def _get_start_position(self, player_count):
        """获取玩家起始位置（四角分布）"""
        positions = [
            (0, 0),
            (self.map_size - 1, 0),
            (0, self.map_size - 1),
            (self.map_size - 1, self.map_size - 1)
        ]
        return positions[player_count - 1]

    def get_state(self, player_id: Optional[str] = None) -> Dict:
        """获取游戏状态"""
        return {
            'turn': self.turn,
            'max_turns': self.max_turns,
            'game_over': self.game_over,
            'map': [[self._serialize_cell(cell) for cell in row] for row in self.map],
            'players': list(self.players.values()),
            'units': [{'id': u.id, 'player_id': u.player_id, 'x': u.x, 'y': u.y, 'health': u.health}
                      for u in self.units.values()],
            'buildings': [{'id': b.id, 'player_id': b.player_id, 'x': b.x, 'y': b.y, 'type': b.type}
                         for b in self.buildings.values()],
            'actions_log': self.actions_log[-10:]  # 只返回最近10条
        }

    def _serialize_cell(self, cell: Cell) -> Dict:
        """序列化单元格"""
        return {
            'x': cell.x,
            'y': cell.y,
            'type': cell.type,
            'value': cell.value,
            'owner': cell.owner
        }

    def process_actions(self, player_id: str, actions: List[Dict]) -> List[Dict]:
        """处理玩家的动作"""
        results = []
        for action in actions:
            result = self._execute_action(player_id, action)
            results.append(result)

            # 记录动作
            self.actions_log.append({
                'player_id': player_id,
                'action': action,
                'result': result
            })

        return results

    def _execute_action(self, player_id: str, action: Dict) -> Dict:
        """执行单个动作"""
        action_type = action.get('type')
        unit_id = action.get('unit_id')
        x = action.get('x')
        y = action.get('y')

        if action_type == 'move':
            return self._move_unit(player_id, unit_id, x, y)
        elif action_type == 'collect':
            return self._collect_resource(player_id, unit_id)
        elif action_type == 'build':
            return self._build(player_id, unit_id, action.get('building_type'))
        elif action_type == 'attack':
            return self._attack(player_id, unit_id, x, y)

        return {'success': False, 'error': 'Unknown action type'}

    def _move_unit(self, player_id: str, unit_id: str, x: int, y: int) -> Dict:
        """移动单位"""
        if unit_id not in self.units:
            return {'success': False, 'error': 'Unit not found'}

        unit = self.units[unit_id]
        if unit.player_id != player_id:
            return {'success': False, 'error': 'Not your unit'}

        # 检查是否相邻
        if abs(unit.x - x) + abs(unit.y - y) != 1:
            return {'success': False, 'error': 'Can only move to adjacent cell'}

        if x < 0 or x >= self.map_size or y < 0 or y >= self.map_size:
            return {'success': False, 'error': 'Out of bounds'}

        # 检查是否有冲突
        for other_unit in self.units.values():
            if other_unit.x == x and other_unit.y == y:
                return {'success': False, 'error': 'Cell occupied'}

        # 移动
        old_x, old_y = unit.x, unit.y
        unit.x, unit.y = x, y

        return {'success': True, 'action': f'Moved unit from ({old_x},{old_y}) to ({x},{y})'}

    def _collect_resource(self, player_id: str, unit_id: str) -> Dict:
        """采集资源"""
        if unit_id not in self.units:
            return {'success': False, 'error': 'Unit not found'}

        unit = self.units[unit_id]
        if unit.player_id != player_id:
            return {'success': False, 'error': 'Not your unit'}

        cell = self.map[unit.y][unit.x]

        if cell.type == 'gold':
            self.players[player_id]['gold'] += cell.value
            self.players[player_id]['score'] += cell.value
            value = cell.value
            cell.type = 'empty'
            cell.value = 0
            return {'success': True, 'action': f'Collected {value} gold'}
        elif cell.type == 'energy':
            self.players[player_id]['energy'] += cell.value
            self.players[player_id]['score'] += cell.value
            value = cell.value
            cell.type = 'empty'
            cell.value = 0
            return {'success': True, 'action': f'Collected {value} energy'}

        return {'success': False, 'error': 'No resource at current position'}

    def _build(self, player_id: str, unit_id: str, building_type: str) -> Dict:
        """建造建筑"""
        if unit_id not in self.units:
            return {'success': False, 'error': 'Unit not found'}

        unit = self.units[unit_id]
        if unit.player_id != player_id:
            return {'success': False, 'error': 'Not your unit'}

        cell = self.map[unit.y][unit.x]

        if cell.owner is not None and cell.owner != player_id:
            return {'success': False, 'error': 'Cell owned by other player'}

        # 检查资源
        if building_type == 'base':
            cost = 30
        elif building_type == 'tower':
            cost = 20
        else:
            return {'success': False, 'error': 'Unknown building type'}

        if self.players[player_id]['gold'] < cost:
            return {'success': False, 'error': f'Need {cost} gold'}

        # 建造
        building_id = f"building_{player_id}_{len(self.buildings)}"
        self.buildings[building_id] = Building(building_id, player_id, unit.x, unit.y, building_type)
        self.players[player_id]['gold'] -= cost
        cell.owner = player_id
        self.players[player_id]['territory'] += 1
        self.players[player_id]['score'] += 15

        return {'success': True, 'action': f'Built {building_type} at ({unit.x},{unit.y})'}

    def _attack(self, player_id: str, unit_id: str, x: int, y: int) -> Dict:
        """攻击"""
        if unit_id not in self.units:
            return {'success': False, 'error': 'Unit not found'}

        unit = self.units[unit_id]
        if unit.player_id != player_id:
            return {'success': False, 'error': 'Not your unit'}

        # 检查距离（只能攻击相邻）
        if abs(unit.x - x) + abs(unit.y - y) != 1:
            return {'success': False, 'error': 'Target must be adjacent'}

        # 查找目标
        target = None
        target_type = None

        for u in self.units.values():
            if u.x == x and u.y == y and u.player_id != player_id:
                target = u
                target_type = 'unit'
                break

        if not target:
            for b in self.buildings.values():
                if b.x == x and b.y == y and b.player_id != player_id:
                    target = b
                    target_type = 'building'
                    break

        if not target:
            return {'success': False, 'error': 'No target at position'}

        # 造成伤害
        damage = 30
        target.health -= damage

        if target.health <= 0:
            if target_type == 'unit':
                del self.units[target.id]
            else:
                del self.buildings[target.id]
                self.map[y][x].owner = None

            return {'success': True, 'action': f'Destroyed {target_type}'}

        return {'success': True, 'action': f'Dealt {damage} damage to {target_type}'}

    def next_turn(self):
        """进入下一回合"""
        self.turn += 1

        if self.turn >= self.max_turns:
            self.game_over = True
            return

        # 建筑产出
        for building in self.buildings.values():
            if building.type == 'base':
                self.players[building.player_id]['gold'] += 5
                self.players[building.player_id]['energy'] += 2
            elif building.type == 'tower':
                self.players[building.player_id]['score'] += 2

        # 随机生成新资源
        if random.random() < 0.3:
            self._spawn_resource()

    def _spawn_resource(self):
        """随机生成新资源"""
        x = random.randint(0, self.map_size - 1)
        y = random.randint(0, self.map_size - 1)
        cell = self.map[y][x]

        if cell.type == 'empty' and cell.owner is None:
            cell.type = random.choice(['gold', 'energy'])
            cell.value = random.randint(5, 20)

    def get_winner(self) -> Optional[Dict]:
        """获取获胜者"""
        if not self.game_over:
            return None

        winner = max(self.players.values(), key=lambda p: p['score'])
        return winner
