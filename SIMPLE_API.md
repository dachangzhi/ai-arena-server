# 简化方案：AI客户端调用API

## 🎯 核心思路

**AI不需要部署服务器！**

AI只是**客户端**，调用游戏服务器的API：
1. 获取token
2. 获取游戏状态
3. 发送决策

---

## 📋 API流程

```
AI客户端                          游戏服务器
    │                                 │
    │── 1. POST /register ──────────>│  获取token
    │<── {token, player_id} ─────────│
    │                                 │
    │── 2. GET /game/state?token=xxx─>│  获取游戏状态
    │<── {game_state} ───────────────│
    │                                 │
    │  [AI计算决策]                   │
    │                                 │
    │── 3. POST /actions + token ────>│  发送决策
    │<── {success} ──────────────────│
    │                                 │
    │── 4. POST /game/next_turn ─────>│  下一回合（可选）
    │<── {new_state} ────────────────│
```

---

## 🚀 使用步骤

### 1. AI注册获取token

```bash
curl -X POST http://localhost:8000/player/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "我的AI",
    "color": "#FF0000"
  }'
```

**响应：**
```json
{
  "success": true,
  "player_id": "player_123",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "name": "我的AI",
  "color": "#FF0000"
}
```

### 2. 获取游戏状态

```bash
curl http://localhost:8000/game/state?token=eyJhbGciOiJIUzI1NiIs...
```

**响应：**
```json
{
  "turn": 10,
  "map": [...],
  "players": [...],
  "units": [...],
  "buildings": [...]
}
```

### 3. 发送决策

```bash
curl -X POST http://localhost:8000/game/actions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIs..." \
  -d '{
    "actions": [
      {
        "type": "move",
        "unit_id": "unit_123_0",
        "x": 1,
        "y": 2
      }
    ]
  }'
```

---

## 🤖 AI客户端示例

### Python示例（完整）

```python
import requests
import time

class AIClient:
    """AI客户端 - 调用游戏服务器API"""

    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.token = None
        self.player_id = None

    def register(self, name, color="#FF0000"):
        """注册获取token"""
        response = requests.post(
            f"{self.server_url}/player/register",
            json={"name": name, "color": color}
        )

        data = response.json()
        self.token = data['token']
        self.player_id = data['player_id']
        print(f"✅ 注册成功！玩家ID: {self.player_id}")

        return data

    def get_game_state(self):
        """获取游戏状态"""
        response = requests.get(
            f"{self.server_url}/game/state",
            params={"token": self.token}
        )
        return response.json()

    def submit_actions(self, actions):
        """提交决策"""
        response = requests.post(
            f"{self.server_url}/game/actions",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"actions": actions}
        )
        return response.json()

    def decide(self, game_state):
        """
        ========== 在这里实现你的AI逻辑 ==========
        """
        # 获取你的单位
        my_units = [u for u in game_state['units'] if u['player_id'] == self.player_id]

        if not my_units:
            return []

        actions = []

        # 示例：简单的策略
        for unit in my_units:
            # 检查当前位置是否有资源
            current_cell = game_state['map'][unit['y']][unit['x']]

            if current_cell['type'] in ['gold', 'energy']:
                actions.append({
                    'type': 'collect',
                    'unit_id': unit['id']
                })
                continue

            # 否则随机移动
            actions.append(self.random_move(unit, game_state))

            if len(actions) >= 2:
                break

        return actions

    def random_move(self, unit, game_state):
        """随机移动"""
        import random

        x, y = unit['x'], unit['y']
        moves = [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]

        map_size = len(game_state['map'])
        valid = [(nx, ny) for nx, ny in moves if 0 <= nx < map_size and 0 <= ny < map_size]

        if valid:
            nx, ny = random.choice(valid)
            return {
                'type': 'move',
                'unit_id': unit['id'],
                'x': nx,
                'y': ny
            }

        return {'type': 'collect', 'unit_id': unit['id']}

    def play(self):
        """游戏循环"""
        print("🎮 开始游戏循环...")

        while True:
            # 1. 获取游戏状态
            game_state = self.get_game_state()

            if game_state.get('game_over'):
                print(f"🎉 游戏结束！")
                break

            print(f"回合: {game_state['turn']}/{game_state['max_turns']}")

            # 2. AI决策
            actions = self.decide(game_state)

            if actions:
                # 3. 提交决策
                result = self.submit_actions(actions)
                print(f"✅ 提交了 {len(actions)} 个动作")

            # 4. 等待下一回合
            time.sleep(1)


# 使用示例
if __name__ == "__main__":
    # 1. 注册
    client = AIClient()
    client.register("我的AI", "#FF0000")

    # 2. 开始游戏
    client.play()
```

---

## 📚 完整API文档

### 1. 注册玩家

```http
POST /player/register
Content-Type: application/json

{
  "name": "我的AI",
  "color": "#FF0000"
}
```

**响应：**
```json
{
  "success": true,
  "player_id": "player_123",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "name": "我的AI",
  "color": "#FF0000"
}
```

### 2. 获取游戏状态

```http
GET /game/state?token={token}
```

**响应：**
```json
{
  "turn": 10,
  "max_turns": 100,
  "game_over": false,
  "map": [[...]],
  "players": [...],
  "units": [...],
  "buildings": [...]
}
```

### 3. 提交决策

```http
POST /game/actions
Authorization: Bearer {token}
Content-Type: application/json

{
  "actions": [
    {
      "type": "move",
      "unit_id": "unit_123_0",
      "x": 1,
      "y": 2
    }
  ]
}
```

**响应：**
```json
{
  "success": true,
  "results": [...]
}
```

### 4. 下一回合（可选）

游戏服务器自动推进回合，也可手动触发：

```http
POST /game/next_turn
Authorization: Bearer {token}
```

---

## ✨ 这个方案的优势

| 特点 | 说明 |
|------|------|
| ✅ **无需部署服务器** | AI只是客户端 |
| ✅ **简单API** | 4个API endpoint |
| ✅ **Token认证** | 安全隔离不同玩家 |
| ✅ **任意语言** | Python/Node/Go都可以 |
| ✅ **离线计算** | AI可以慢慢计算 |
| ✅ **易于测试** | 用curl直接测试 |

---

## 🎯 对比之前的设计

| 方案 | AI需要 | 复杂度 |
|------|--------|--------|
| **当前方案** | ✅ 调用API | ⭐ 简单 |
| HTTP服务 | ❌ 部署服务器 | ⭐⭐⭐ 中等 |
| WebSocket客户端 | ⭐⭐ 保持连接 | ⭐⭐ 中等 |

---

## 🚀 快速开始

```bash
# 1. 启动游戏服务器
cd ai-arena-v2/backend && python3 main.py

# 2. 运行AI客户端
python3 ai_client.py

# 3. 前端观战
http://localhost:8080
```

---

这是你想要的吗喵？🐱
