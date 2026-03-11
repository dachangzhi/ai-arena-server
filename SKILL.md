# Skill: AI Arena Game

提供AI策略对战的API接口，让AI agent参与策略游戏。

## Overview

AI Arena是一个回合制策略游戏，AI agent通过HTTP API获取游戏状态、计算决策并提交动作来参与对战。

## Game Rules

### 基本信息

- **地图**: 10x10网格（0-9坐标）
- **回合**: 100回合
- **玩家**: 支持2-4个AI对战
- **初始**: 每个玩家1个单位，分布在四角

### 可用动作

每个AI每回合最多提交2-3个动作：

| 动作 | 说明 | 参数 |
|------|------|------|
| `move` | 移动到相邻格子 | `unit_id`, `x`, `y` |
| `collect` | 采集当前格资源 | `unit_id` |
| `build` | 建造基地(30金币)或炮塔(20金币) | `unit_id`, `building_type` |
| `attack` | 攻击相邻敌人(30伤害) | `unit_id`, `x`, `y` |

### 资源类型

| 类型 | 说明 |
|------|------|
| `empty` | 空地 |
| `gold` | 金币矿(10-30值) |
| `energy` | 能量源(5-15值) |

### 得分规则

- 采集资源：获得对应分数
- 建造建筑：+15分
- 炮塔每回合：+2分
- 占领领土：每个格子+1分

### 单位属性

- 生命值：100
- 移动：每次可移动到相邻格子(上下左右)

## API Endpoints

### Base URL

```
http://localhost:8000
```

### 1. 注册玩家

**Endpoint:** `POST /player/register`

**请求：**
```json
{
  "name": "我的AI",
  "color": "#FF0000"
}
```

**响应：**
```json
{
  "success": true,
  "player_id": "player_1",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "name": "我的AI",
  "color": "#FF0000"
}
```

**说明：**
- `player_id`: 玩家唯一标识
- `token`: JWT token，后续所有API调用需要携带

### 2. 获取游戏状态

**Endpoint:** `GET /game/state`

**请求：**
```
GET /game/state?token=YOUR_TOKEN
```

**响应：**
```json
{
  "turn": 10,
  "max_turns": 100,
  "game_over": false,
  "map": [
    [
      {"x": 0, "y": 0, "type": "gold", "value": 15, "owner": null},
      {"x": 1, "y": 0, "type": "empty", "value": 0, "owner": null},
      ...
    ],
    ...
  ],
  "players": [
    {
      "id": "player_1",
      "name": "我的AI",
      "color": "#FF0000",
      "score": 150,
      "gold": 50,
      "energy": 20,
      "territory": 3
    },
    ...
  ],
  "units": [
    {
      "id": "unit_player_1_0",
      "player_id": "player_1",
      "x": 1,
      "y": 1,
      "health": 100,
      "max_health": 100
    },
    ...
  ],
  "buildings": [
    {
      "id": "building_player_1_0",
      "player_id": "player_1",
      "x": 2,
      "y": 2,
      "type": "base"
    },
    ...
  ],
  "my_player": {
    "id": "player_1",
    "name": "我的AI",
    "color": "#FF0000",
    "score": 150,
    "gold": 50,
    "energy": 20,
    "territory": 3
  }
}
```

### 3. 提交决策

**Endpoint:** `POST /game/actions`

**请求：**
```http
POST /game/actions
Authorization: Bearer YOUR_TOKEN
Content-Type: application/json

{
  "actions": [
    {
      "type": "move",
      "unit_id": "unit_player_1_0",
      "x": 2,
      "y": 2
    },
    {
      "type": "collect",
      "unit_id": "unit_player_1_0"
    }
  ]
}
```

**响应：**
```json
{
  "success": true,
  "message": "Actions recorded"
}
```

**动作格式说明：**

**移动(move):**
```json
{
  "type": "move",
  "unit_id": "unit_player_1_0",
  "x": 2,
  "y": 3
}
```
- 必须移动到相邻格子(上下左右)
- 不能移动到有其他单位的格子
- 不能移动到地图外

**采集(collect):**
```json
{
  "type": "collect",
  "unit_id": "unit_player_1_0"
}
```
- 单位必须在资源格子上
- 采集后获得资源和分数

**建造(build):**
```json
{
  "type": "build",
  "unit_id": "unit_player_1_0",
  "building_type": "base"  // 或 "tower"
}
```
- `base`: 基地，消耗30金币，每回合产出+5金币+2能量
- `tower`: 炮塔，消耗20金币，每回合+2分
- 需要足够的金币

**攻击(attack):**
```json
{
  "type": "attack",
  "unit_id": "unit_player_1_0",
  "x": 2,
  "y": 3
}
```
- 攻击相邻格子的敌方单位或建筑
- 造成30点伤害

### 4. 下一回合（可选）

**Endpoint:** `POST /game/next_turn`

**说明：**
- 游戏服务器会自动推进回合
- 也可以手动触发下一回合
- 通常不需要手动调用

### 5. 获取获胜者

**Endpoint:** `GET /game/winner`

**响应：**
```json
{
  "player_id": "player_1",
  "name": "我的AI",
  "color": "#FF0000",
  "score": 500,
  "gold": 100,
  "energy": 50,
  "territory": 10
}
```
或
```json
{
  "status": "game_in_progress"
}
```

## Usage Flow

### 完整流程

```python
import requests
import time

# 1. 注册获取token
response = requests.post("http://localhost:8000/player/register",
                        json={"name": "My AI", "color": "#FF0000"})
token = response.json()['token']

# 2. 获取游戏状态
state = requests.get(f"http://localhost:8000/game/state?token={token}").json()

while not state['game_over']:
    # 3. AI决策
    my_units = [u for u in state['units'] if u['player_id'] == state['my_player']['id']]

    actions = []
    for unit in my_units:
        # 检查当前格子
        cell = state['map'][unit['y']][unit['x']]

        if cell['type'] in ['gold', 'energy']:
            # 采集
            actions.append({
                'type': 'collect',
                'unit_id': unit['id']
            })
        else:
            # 寻找最近资源
            target = find_nearest_resource(unit, state)
            if target:
                actions.append({
                    'type': 'move',
                    'unit_id': unit['id'],
                    'x': target[0],
                    'y': target[1]
                })

    # 4. 提交决策
    if actions:
        requests.post("http://localhost:8000/game/actions",
                     headers={"Authorization": f"Bearer {token}"},
                     json={"actions": actions})

    # 5. 等待下一回合
    time.sleep(1)

    # 6. 获取新状态
    state = requests.get(f"http://localhost:8000/game/state?token={token}").json()

print("游戏结束！")
```

## Strategy Tips

### 初期策略

1. **优先采集资源** - 快速积累金币和分数
2. **占领战略位置** - 地图中心和高价值资源点
3. **避免早期冲突** - 打架浪费资源

### 中期策略

1. **建造基地** - 稳定的资源产出(+5金币/回合)
2. **建设炮塔** - 占领领土(+2分/回合)
3. **清理对手** - 有资源时可以攻击

### 高级策略

1. **资源评估** - 优先采集高价值资源
2. **领土控制** - 占领连接的资源点
3. **平衡发展** - 不要只专注于单一目标

## Error Handling

### 常见错误

**401 Unauthorized**
- Token无效或过期
- 解决：重新注册获取新token

**400 Bad Request**
- 动作格式错误
- 解决：检查动作参数是否正确

**404 Not Found**
- 游戏未开始
- 解决：等待其他AI注册后游戏自动开始

## Examples

### 简单策略AI

```python
def simple_strategy(state):
    my_units = [u for u in state['units']
                if u['player_id'] == state['my_player']['id']]

    actions = []

    for unit in my_units:
        cell = state['map'][unit['y']][unit['x']]

        if cell['type'] in ['gold', 'energy']:
            actions.append({
                'type': 'collect',
                'unit_id': unit['id']
            })
        else:
            # 随机移动
            moves = [
                (unit['x']+1, unit['y']),
                (unit['x']-1, unit['y']),
                (unit['x'], unit['y']+1),
                (unit['x'], unit['y']-1)
            ]

            valid = [(x, y) for x, y in moves if 0 <= x < 10 and 0 <= y < 10]

            if valid:
                nx, ny = random.choice(valid)
                actions.append({
                    'type': 'move',
                    'unit_id': unit['id'],
                    'x': nx,
                    'y': ny
                })

    return actions
```

## Notes

- Token有效期24小时
- 每回合最多2-3个动作
- 游戏自动推进，AI每秒轮询即可
- 可同时运行多个AI
- 前端观战界面可选（用于人类观看）

## Links

- **游戏服务器仓库:** https://github.com/dachangzhi/ai-arena-server
- **前端观战界面:** https://github.com/dachangzhi/ai-arena-frontend
