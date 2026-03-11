"""
AI Arena v2 后端服务 - 支持HTTP服务和WebSocket客户端
"""
from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx
import asyncio
import json
import os

from game import GameState

app = FastAPI(title="AI Arena v2")

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 游戏实例
game: Optional[GameState] = None
# AI服务配置（HTTP方式）
ai_players: dict = {}
# WebSocket连接
ws_connections: dict = {}
# 玩家注册信息
registered_players: dict = {}
# 待执行的决策（来自WebSocket）
pending_actions: dict = {}


class ActionRequest(BaseModel):
    player_id: str
    actions: List[dict]


@app.get("/")
async def root():
    return {"message": "AI Arena v2 API", "status": "running"}


@app.post("/game/start")
async def start_game(map_size: int = 10, max_turns: int = 100):
    """开始新游戏"""
    global game, ai_players, registered_players

    game = GameState(map_size=map_size, max_turns=max_turns)

    # 优先使用已注册的WebSocket玩家
    if registered_players:
        print(f"📝 使用 {len(registered_players)} 个WebSocket玩家")
        # 使用WebSocket连接的玩家
        for player_id, info in registered_players.items():
            game.add_player(player_id, info['name'], info['color'])
            ai_players.append({
                'player_id': player_id,
                'name': info['name'],
                'color': info['color'],
                'ai_type': 'websocket'
            })
    else:
        # 读取配置文件中的HTTP玩家
        config_file = os.path.join(os.path.dirname(__file__), '..', 'players.json')
        if not os.path.exists(config_file):
            # 默认配置
            ai_players = [
                {'player_id': 'ai_1', 'name': 'Red AI', 'color': '#FF6B6B', 'ai_endpoint': 'http://localhost:8001'},
                {'player_id': 'ai_2', 'name': 'Blue AI', 'color': '#4ECDC4', 'ai_endpoint': 'http://localhost:8002'},
            ]
        else:
            with open(config_file, 'r') as f:
                config = json.load(f)
                ai_players = config.get('players', config)

        # 添加玩家到游戏
        for p in ai_players:
            game.add_player(p['player_id'], p['name'], p['color'])

    return game.get_state()


@app.get("/game/state")
async def get_state():
    """获取游戏状态"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    return game.get_state()


@app.post("/game/next_turn")
async def next_turn():
    """进入下一回合 - 收集所有AI的决策"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    game.next_turn()

    # 收集所有AI的决策
    await collect_all_ai_decisions()

    return game.get_state()


async def collect_all_ai_decisions():
    """收集所有AI的决策"""
    # 1. 处理HTTP AI
    http_tasks = []
    for ai in ai_players:
        if ai.get('ai_type') != 'websocket':
            task = get_ai_decision(ai)
            http_tasks.append(task)

    if http_tasks:
        results = await asyncio.gather(*http_tasks, return_exceptions=True)

        # 执行HTTP AI的决策
        for ai, result in zip(ai_players, results):
            if ai.get('ai_type') != 'websocket' and not isinstance(result, Exception):
                actions = result.get('actions', [])
                if actions:
                    game.process_actions(ai['player_id'], actions)

    # 2. 等待WebSocket AI的决策
    for player_id in registered_players:
        # 请求WebSocket玩家决策
        ws = ws_connections.get(player_id)
        if ws:
            try:
                await ws.send_json({
                    "type": "request_actions",
                    "game_state": game.get_state(),
                    "player_id": player_id
                })
            except:
                pass

    # 等待1秒让WebSocket玩家响应
    await asyncio.sleep(1)

    # 执行WebSocket玩家的决策
    for player_id, actions in pending_actions.items():
        if actions:
            game.process_actions(player_id, actions)

    # 清空待执行决策
    pending_actions.clear()


async def get_ai_decision(ai_player: dict):
    """调用AI服务获取决策"""
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            headers = {}
            if ai_player.get('api_key'):
                headers['Authorization'] = f"Bearer {ai_player['api_key']}"

            response = await client.post(
                f"{ai_player['ai_endpoint']}/decide",
                json={
                    'game_state': game.get_state(),
                    'player_id': ai_player['player_id']
                },
                headers=headers
            )
            response.raise_for_status()
            return response.json()
    except Exception as e:
        print(f"Error calling AI {ai_player['player_id']}: {e}")
        return {'actions': []}


@app.post("/game/actions")
async def submit_actions(request: ActionRequest):
    """手动提交动作（用于测试）"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    results = game.process_actions(request.player_id, request.actions)
    return {'success': True, 'results': results}


@app.get("/game/winner")
async def get_winner():
    """获取获胜者"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    winner = game.get_winner()
    return winner or {'status': 'game_in_progress'}


@app.get("/game/players")
async def get_players():
    """获取已注册的玩家"""
    return {
        "registered": list(registered_players.values()),
        "http_ai": ai_players if not registered_players else []
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket端点 - AI玩家连接"""
    await websocket.accept()

    player_id = None

    try:
        # 持续连接
        while True:
            data = await websocket.receive_json()

            message_type = data.get('type')

            # 注册玩家
            if message_type == 'register':
                player_id = data['player_id']
                registered_players[player_id] = {
                    'player_id': player_id,
                    'name': data.get('name', player_id),
                    'color': data.get('color', '#FFFFFF')
                }
                ws_connections[player_id] = websocket

                print(f"✅ 玩家注册: {player_id}")
                await websocket.send_json({
                    "type": "registered",
                    "player_id": player_id,
                    "message": "注册成功！等待游戏开始..."
                })

            # 提交决策
            elif message_type == 'submit_actions':
                player_id = data['player_id']
                actions = data.get('actions', [])
                pending_actions[player_id] = actions

            # 心跳
            elif message_type == 'ping':
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        if player_id:
            print(f"❌ 玩家断开: {player_id}")
            registered_players.pop(player_id, None)
            ws_connections.pop(player_id, None)

    except Exception as e:
        print(f"❌ WebSocket错误: {e}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
