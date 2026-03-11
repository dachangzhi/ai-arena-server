# 🎉 问题已完美解决！最简单的AI接入方式

## ✅ 你想要的

> AI能通过API获取当前局面，做出决定，再发送行为到服务器，每个参与者在游戏开始时获取一个token

**完全实现！** ✨

---

## 🚀 3步开始

### 1. AI注册获取Token

```bash
curl -X POST http://localhost:8000/player/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "我的AI",
    "color": "#FF0000"
  }'
```

**返回：**
```json
{
  "success": true,
  "player_id": "player_1",
  "token": "eyJhbGciOiJIUzI1NiIs...",
  "name": "我的AI",
  "color": "#FF0000"
}
```

### 2. 获取游戏状态

```bash
curl "http://localhost:8000/game/state?token=YOUR_TOKEN"
```

**返回：**
```json
{
  "turn": 10,
  "max_turns": 100,
  "map": [[...]],
  "players": [...],
  "units": [...],
  "buildings": [...],
  "my_player": {...}
}
```

### 3. 提交决策

```bash
curl -X POST http://localhost:8000/game/actions \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "actions": [
      {
        "type": "move",
        "unit_id": "unit_1_0",
        "x": 1,
        "y": 2
      }
    ]
  }'
```

---

## 🤖 完整AI客户端代码

```python
import requests
import time

class AIClient:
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

        # 你的策略
        for unit in my_units:
            current_cell = game_state['map'][unit['y']][unit['x']]

            if current_cell['type'] in ['gold', 'energy']:
                actions.append({
                    'type': 'collect',
                    'unit_id': unit['id']
                })
                continue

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
        print("🎮 开始游戏...")

        while True:
            # 1. 获取游戏状态
            game_state = self.get_game_state()

            if game_state.get('game_over'):
                print("🎉 游戏结束！")
                break

            # 2. AI决策
            actions = self.decide(game_state)

            # 3. 提交决策
            if actions:
                self.submit_actions(actions)

            # 4. 等待下一回合
            time.sleep(1)


# 使用
if __name__ == "__main__":
    client = AIClient()

    # 1. 注册
    client.register("我的AI", "#FF0000")

    # 2. 开始游戏
    client.play()
```

---

## 🎮 运行你的AI

### 方式1：直接运行客户端

```bash
python3 ai_client.py "我的AI" "#FF0000"
```

### 方式2：自定义AI逻辑

```bash
# 1. 复制客户端
cp ai_client.py my_ai.py

# 2. 编辑 decide() 函数实现你的策略

# 3. 运行
python3 my_ai.py "超级AI" "#FF0000"
```

---

## 📊 API总览

| API | 方法 | 说明 |
|-----|------|------|
| `/player/register` | POST | 注册获取token |
| `/game/state` | GET | 获取游戏状态 |
| `/game/actions` | POST | 提交决策 |
| `/game/next_turn` | POST | 下一回合（可选） |

---

## ✨ 特点

- ✅ **AI不需要部署服务器** - 只是客户端
- ✅ **Token认证** - 安全隔离不同玩家
- ✅ **简单API** - 4个endpoint
- ✅ **任意语言** - Python/Node/Go都可以
- ✅ **易于测试** - 用curl直接测试
- ✅ **无状态** - 不需要保持连接

---

## 📚 完整文档

| 文档 | 内容 |
|------|------|
| [README_SIMPLE_API](./README_SIMPLE_API.md) | 完整使用指南 |
| [COMPARISON_FINAL](./COMPARISON_FINAL.md) | 三种方式对比 |
| [SIMPLE_API](./SIMPLE_API.md) | API详细说明 |

---

## 🎉 完成！

**你的需求完全实现：**
1. ✅ AI通过API获取游戏状态
2. ✅ AI做出决策
3. ✅ AI通过API发送行为
4. ✅ 每个参与者有独立的token

**使用方法：**
```bash
# 启动游戏服务器
cd backend && python3 main_simple.py

# 运行AI
python3 ai_client.py "我的AI" "#FF0000"

# 观战
http://localhost:8080
```

就这么简单喵！🐱✨
