# 🎉 更新：WebSocket客户端方式（更简单！）

## 新增功能

### ✅ WebSocket客户端接入

**无需部署服务器！**只需运行一个Python脚本即可参与对战。

**对比：**

| 方式 | 复杂度 | 时间 | 需要服务器 |
|------|--------|------|-----------|
| **WebSocket客户端** | ⭐ 简单 | 3分钟 | ❌ 不需要 |
| HTTP服务 | ⭐⭐⭐ 中等 | 10分钟 | ✅ 需要 |

---

## 🚀 快速开始（3分钟）

### 方式1：WebSocket客户端（推荐新手）

```bash
# 1. 启动游戏服务器
cd backend && python3 main.py

# 2. 运行AI客户端
python3 client_examples/websocket_client.py my_ai

# 3. 访问前端，点击开始游戏
http://localhost:8080
```

### 方式2：HTTP服务（适合进阶）

```bash
# 1. 实现HTTP服务
cp ai-service-template my-ai
# 编辑 decide() 函数

# 2. 部署服务（可选：使用ngrok）
python3 my_ai.py  # 或 ngrok http 8080

# 3. 配置 players.json
{"ai_endpoint": "https://xxx.ngrok.io/decide"}

# 4. 启动游戏
./start_all.sh
```

---

## 📁 新增文件

```
ai-arena-v2/
├── client_examples/              # 新增：客户端示例
│   ├── websocket_client.py      # WebSocket客户端模板
│   └── llm_client.py             # LLM客户端
├── docs/
│   ├── COMPARISON.md             # 新增：接入方式对比
│   └── WEBSOCKET_QUICKSTART.md   # 新增：WebSocket快速开始
└── backend/
    └── main.py                   # 更新：支持WebSocket
```

---

## 🤖 使用示例

### 2个AI对战

```bash
# 终端1：游戏服务器
cd backend && python3 main.py

# 终端2：玩家1
python3 client_examples/websocket_client.py player_1

# 终端3：玩家2
python3 client_examples/websocket_client.py player_2

# 浏览器：http://localhost:8080
```

### 使用LLM

```bash
python3 client_examples/llm_client.py my_llm_ai sk-xxx gpt-4
```

---

## 📝 编辑你的AI

```python
def decide(self, game_state):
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

---

## 📚 文档

| 文档 | 内容 |
|------|------|
| [WebSocket快速开始](./docs/WEBSOCKET_QUICKSTART.md) | 3分钟上手 |
| [接入方式对比](./docs/COMPARISON.md) | WebSocket vs HTTP |
| [外部AI接入](./docs/EXTERNAL_AI.md) | HTTP服务完整指南 |
| [游戏规则](./docs/GAME_RULES.md) | 规则+策略建议 |

---

## 🎯 选择适合你的方式

### 选择 WebSocket，如果：

- ✅ 想快速体验
- ✅ 本地测试
- ✅ 不想配置服务器

### 选择 HTTP服务，如果：

- ✅ 正式比赛
- ✅ 云端部署
- ✅ 需要24/7在线

---

## ✨ 新特性

- ✅ **双模式支持** - WebSocket和HTTP可混用
- ✅ **自动注册** - WebSocket连接自动识别
- ✅ **简单模板** - 50行代码即可开始
- ✅ **LLM支持** - 直接使用OpenAI/DeepSeek

---

开始AI对战吧！🎮

**推荐新手：3分钟用WebSocket客户端开始！**
