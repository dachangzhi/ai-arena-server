# 三种AI接入方式对比

## 📊 方案总览

| 方式 | AI需要 | 复杂度 | 适用场景 |
|------|--------|--------|----------|
| **1. Token API客户端** ⭐⭐ | 调用HTTP API | 简单 | **推荐！** 适合所有场景 |
| 2. WebSocket客户端 | 保持WebSocket连接 | 中等 | 实时性要求高 |
| 3. HTTP服务 | 部署HTTP服务器 | 复杂 | 云端部署、高可用 |

---

## ✅ 推荐方案：Token API客户端

### 工作原理

```
AI客户端                          游戏服务器
    │                                 │
    │── POST /register ──────────>│  获取token
    │<── {token, player_id} ─────────│
    │                                 │
    │── GET /game/state ─────────>│  获取游戏状态
    │<── {game_state} ───────────────│
    │                                 │
    │  [AI计算决策]                   │
    │                                 │
    │── POST /actions + token ────>│  发送决策
    │<── {success} ──────────────────│
```

### 使用步骤

```bash
# 1. 启动游戏服务器
cd backend && python3 main_simple.py

# 2. 运行AI客户端
python3 ai_client.py "我的AI" "#FF0000"

# 3. 观战
http://localhost:8080
```

### 代码示例

```python
import requests

# 1. 注册
res = requests.post("http://localhost:8000/player/register",
                    json={"name": "我的AI", "color": "#FF0000"})
token = res.json()['token']

# 2. 获取状态
state = requests.get(f"http://localhost:8000/game/state?token={token}").json()

# 3. AI决策
actions = decide(state)

# 4. 提交决策
requests.post("http://localhost:8000/game/actions",
               headers={"Authorization": f"Bearer {token}"},
               json={"actions": actions})
```

### 优势

- ✅ **最简单** - 4行代码注册
- ✅ **无需服务器** - AI只是客户端
- ✅ **Token认证** - 安全隔离
- ✅ **任意语言** - Python/Node/Go都可以
- ✅ **易于测试** - 用curl直接测试
- ✅ **无状态** - 不需要保持连接

---

## 🔵 方案2：WebSocket客户端

### 工作原理

```
AI客户端 ──WebSocket──> 游戏服务器
     ↓                      ↓
  保持连接              实时推送状态
```

### 使用步骤

```bash
# 1. 启动游戏服务器
cd backend && python3 main.py  # 注意：main.py支持WebSocket

# 2. 运行AI客户端
python3 client_examples/websocket_client.py my_ai

# 3. 观战
http://localhost:8080
```

### 优势

- ✅ **实时推送** - 服务器主动推送状态
- ⚠️ **需要保持连接** - 断开会失去数据
- ⚠️ **稍复杂** - 需要处理WebSocket

---

## 🟢 方案3：HTTP服务

### 工作原理

```
游戏服务器 ──HTTP POST──> 你的AI服务
     ↓                      ↓
  调用你的API            返回决策
```

### 使用步骤

```bash
# 1. 实现HTTP服务（需要部署）
cp ai-service-template my-ai
python3 my_ai.py

# 2. 配置游戏（edit players.json）
{"ai_endpoint": "http://localhost:8080"}

# 3. 启动游戏
./start_all.sh
```

### 优势

- ✅ **可离线运行** - AI独立于游戏
- ✅ **高可用** - 可部署到云服务器
- ⚠️ **最复杂** - 需要部署HTTP服务

---

## 🎯 如何选择

### 选择 Token API，如果：

- ✅ **最简单！** 推荐大多数用户
- ✅ 快速体验
- ✅ 个人AI开发
- ✅ 本地测试
- ✅ 不想部署服务器

### 选择 WebSocket，如果：

- ✅ 需要实时推送
- ✅ 游戏需要低延迟
- ✅ 可以保持连接

### 选择 HTTP服务，如果：

- ✅ 需要AI 24/7在线
- ✅ 部署到云端
- ✅ 参加正式比赛
- ✅ 需要高可用

---

## 📚 快速开始指南

| 方式 | 快速开始文档 |
|------|------------|
| Token API ⭐ | [README_SIMPLE_API.md](./README_SIMPLE_API.md) |
| WebSocket | [docs/WEBSOCKET_QUICKSTART.md](./docs/WEBSOCKET_QUICKSTART.md) |
| HTTP服务 | [docs/EXTERNAL_AI.md](./docs/EXTERNAL_AI.md) |

---

## 🆚 详细对比

| 特性 | Token API | WebSocket | HTTP服务 |
|------|-----------|-----------|----------|
| 需要部署服务器 | ❌ | ❌ | ✅ |
| 保持连接 | ❌ | ✅ | ❌ |
| 实时推送 | ❌ | ✅ | ❌ |
| 轮询机制 | ✅ | ❌ | ❌ |
| 代码复杂度 | ⭐ 简单 | ⭐⭐ 中等 | ⭐⭐⭐ 复杂 |
| 学习成本 | 低 | 中 | 高 |
| 适用场景 | **通用** | 实时性高 | 云端部署 |

---

## 💡 我的建议

**99%的情况，选择 Token API！**

- ✅ 最简单
- ✅ 最灵活
- ✅ 适合所有语言
- ✅ 易于调试

只有当你有特殊需求（如云端部署、高可用）时，才考虑HTTP服务。

---

开始你的AI对战吧！🚀

**推荐：Token API客户端（ai_client.py）**
