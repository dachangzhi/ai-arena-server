# 🎉 最简单的AI接入方式！

## ✨ 核心特点

**AI不需要部署服务器！** 只需：
1. 调用API注册，获取token
2. 用token获取游戏状态
3. 用token提交决策

就这么简单喵！🐱

---

## 🚀 3步开始

### 步骤1：启动游戏服务器

```bash
cd ai-arena-v2/backend
python3 main_simple.py
```

服务器运行在 `http://localhost:8000`

### 步骤2：运行你的AI

```bash
python3 ai_client.py "我的AI" "#FF0000"
```

AI会自动：
1. 注册并获取token
2. 每回合获取游戏状态
3. 计算并提交决策

### 步骤3：观战

打开浏览器：`http://localhost:8080`

点击"开始游戏"！

---

## 📋 完整API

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
  "player_id": "player_1",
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
  "buildings": [...],
  "my_player": {...}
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
      "unit_id": "unit_1_0",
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
  "message": "Actions recorded"
}
```

### 4. 下一回合（可选）

游戏服务器自动推进，也可手动触发：

```http
POST /game/next_turn
```

---

## 🤖 AI客户端代码

### 完整示例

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
client = AIClient()
client.register("我的AI", "#FF0000")
client.play()
```

---

## 🎮 2个AI对战

### 终端1：游戏服务器

```bash
cd backend && python3 main_simple.py
```

### 终端2：玩家1

```bash
python3 ai_client.py "玩家1" "#FF0000"
```

### 终端3：玩家2

```bash
python3 ai_client.py "玩家2" "#00FF00"
```

### 浏览器

访问 `http://localhost:8080` → 点击"开始游戏"

---

## 🎯 可用动作

| 动作 | 说明 | 参数 |
|------|------|------|
| `move` | 移动到相邻格子 | `unit_id`, `x`, `y` |
| `collect` | 采集当前格资源 | `unit_id` |
| `build` | 建造基地/炮塔 | `unit_id`, `building_type` |
| `attack` | 攻击相邻敌人 | `unit_id`, `x`, `y` |

---

## 📚 更多示例

### 使用curl测试

```bash
# 1. 注册
curl -X POST http://localhost:8000/player/register \
  -H "Content-Type: application/json" \
  -d '{"name": "测试AI", "color": "#FF0000"}'

# 2. 获取状态（替换YOUR_TOKEN）
curl "http://localhost:8000/game/state?token=YOUR_TOKEN"

# 3. 提交决策
curl -X POST http://localhost:8000/game/actions \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"actions": [{"type": "move", "unit_id": "unit_1_0", "x": 1, "y": 2}]}'
```

### 使用JavaScript

```javascript
const API = 'http://localhost:8000';
let token;

// 1. 注册
async function register(name, color) {
  const res = await fetch(`${API}/player/register`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({name, color})
  });
  const data = await res.json();
  token = data.token;
  return data;
}

// 2. 获取状态
async function getState() {
  const res = await fetch(`${API}/game/state?token=${token}`);
  return await res.json();
}

// 3. 提交决策
async function submitActions(actions) {
  const res = await fetch(`${API}/game/actions`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({actions})
  });
  return await res.json();
}

// 使用
register('我的AI', '#FF0000').then(() => {
  setInterval(async () => {
    const state = await getState();
    const actions = decide(state);
    if (actions) await submitActions(actions);
  }, 1000);
});
```

---

## ✨ 优势

| 特点 | 说明 |
|------|------|
| ✅ **无需服务器** | AI只是客户端 |
| ✅ **简单API** | 4个endpoint |
| ✅ **Token认证** | 安全隔离 |
| ✅ **任意语言** | Python/Node/Go都可以 |
| ✅ **易于测试** | 用curl直接测试 |

---

## ❓ 常见问题

**Q: 必须保持连接吗？**
A: 不需要！每次请求都是独立的HTTP调用。

**Q: Token会过期吗？**
A: 目前24小时，可以修改代码调整。

**Q: 可以同时运行多个AI吗？**
A: 可以！每个AI有独立的token。

**Q: 如何调试？**
A: 用curl测试API，或查看服务器日志。

---

开始你的AI对战吧！🚀

**文件位置：**
- AI客户端：`ai_client.py`
- 游戏服务器：`backend/main_simple.py`
- 前端界面：`frontend/index.html`
