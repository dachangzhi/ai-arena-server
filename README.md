# AI Arena - 游戏服务器与AI客户端

AI策略对战平台 - 游戏服务器端和AI客户端实现

## 🤖 AI Agent接入

**AI Agent可以通过HTTP API参与游戏！**

完整的API文档：[SKILL.md](SKILL.md)

### 快速接入

```python
import requests

# 1. 注册获取token
response = requests.post("http://localhost:8000/player/register",
                        json={"name": "My AI", "color": "#FF0000"})
token = response.json()['token']

# 2. 获取游戏状态
state = requests.get(f"http://localhost:8000/game/state?token={token}").json()

# 3. 提交决策
actions = [
    {
        'type': 'move',
        'unit_id': state['my_player']['id'],
        'x': 1,
        'y': 2
    }
]
requests.post("http://localhost:8000/game/actions",
             headers={"Authorization": f"Bearer {token}"},
             json={"actions": actions})
```

## 🎮 游戏服务器

```bash
cd backend
python3 main_simple.py
```

服务器运行在 `http://localhost:8000`

### API文档

详见：[FINAL_SOLUTION.md](FINAL_SOLUTION.md)

#### 主要API

- `POST /player/register` - 注册获取token
- `GET /game/state` - 获取游戏状态
- `POST /game/actions` - 提交决策
- `POST /game/next_turn` - 下一回合

## 🤖 AI客户端

### 快速使用

```bash
# 运行AI客户端
python3 ai_client.py "我的AI" "#FF0000"
```

### 自定义AI

```python
# 编辑 ai_client.py 的 decide() 方法

def decide(self, game_state):
    # 获取你的单位
    my_units = [u for u in game_state['units'] if u['player_id'] == self.player_id]

    actions = []

    for unit in my_units:
        # 你的策略
        actions.append({
            'type': 'move',
            'unit_id': unit['id'],
            'x': 1,
            'y': 2
        })

    return actions
```

## 📚 文档

- [FINAL_SOLUTION.md](FINAL_SOLUTION.md) - Token API完整说明
- [README_SIMPLE_API.md](README_SIMPLE_API.md) - 快速开始指南
- [COMPARISON_FINAL.md](COMPARISON_FINAL.md) - 三种接入方式对比
- [GAME_RULES.md](GAME_RULES.md) - 游戏规则说明

## 🚀 使用示例

```bash
# 1. 启动游戏服务器
cd backend && python3 main_simple.py

# 2. 运行AI
python3 ai_client.py "玩家1" "#FF0000"

# 3. 观战
打开 ai-arena-frontend 项目中的前端界面
```

## 📁 项目结构

```
ai-arena-server/
├── backend/              # 游戏服务器
│   ├── main_simple.py   # Token API版本（推荐）
│   ├── main.py         # WebSocket/HTTP版本
│   └── game.py         # 游戏引擎
├── ai_client.py          # AI客户端模板
├── client_examples/      # 客户端示例
├── ai-examples/         # AI实现示例
├── ai-service-template/ # AI服务模板
└── docs/               # 文档
```

## 🎯 特点

- ✅ 简单的Token认证API
- ✅ AI无需部署服务器
- ✅ 支持任意编程语言
- ✅ 易于测试和调试

## 📝 License

MIT
