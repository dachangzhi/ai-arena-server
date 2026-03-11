"""
AI Arena v2 后端服务 - 支持Token认证的API客户端
"""
from fastapi import FastAPI, HTTPException, Header, Query, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import httpx
import asyncio
import json
import os
import jwt
from datetime import datetime, timedelta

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

# JWT密钥
JWT_SECRET = "your-secret-key-change-this-in-production"

# 游戏实例
game: Optional[GameState] = None
# 玩家注册信息（token验证用）
registered_players: dict = {}  # {token: player_info}
# 待执行的决策（按回合）
pending_actions_by_turn: dict = {}  # {turn: {player_id: actions}}
# 当前回合
current_turn: int = 0


class ActionRequest(BaseModel):
    player_id: str
    actions: List[dict]


class RegisterRequest(BaseModel):
    name: str
    color: str = "#FF0000"


class SubmitActionsRequest(BaseModel):
    actions: List[dict]


def create_token(player_id: str, player_data: dict) -> str:
    """创建JWT token"""
    payload = {
        'player_id': player_id,
        'name': player_data['name'],
        'color': player_data['color'],
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, JWT_SECRET, algorithm='HS256')


def verify_token(token: str) -> dict:
    """验证token"""
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=['HS256'])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


@app.get("/")
async def root():
    return {"message": "AI Arena v2 API", "status": "running"}


@app.post("/player/register")
async def register_player(request: RegisterRequest):
    """注册玩家，返回token"""
    global game

    # 生成player_id
    player_id = f"player_{len(registered_players) + 1}"

    # 创建token
    token = create_token(player_id, {
        'name': request.name,
        'color': request.color
    })

    # 保存玩家信息
    registered_players[token] = {
        'player_id': player_id,
        'name': request.name,
        'color': request.color
    }

    # 如果游戏已开始，添加玩家到游戏
    if game and not game.game_over:
        game.add_player(player_id, request.name, request.color)
        print(f"✅ 玩家 {request.name} 加入游戏")

    return {
        "success": True,
        "player_id": player_id,
        "token": token,
        "name": request.name,
        "color": request.color
    }


@app.post("/game/start")
async def start_game(map_size: int = 10, max_turns: int = 100):
    """开始新游戏"""
    global game, registered_players, current_turn

    game = GameState(map_size=map_size, max_turns=max_turns)
    current_turn = 0

    # 添加所有已注册的玩家
    if registered_players:
        print(f"📝 使用 {len(registered_players)} 个注册玩家")
        for token, player_data in registered_players.items():
            game.add_player(player_data['player_id'], player_data['name'], player_data['color'])
    else:
        # 如果没有注册玩家，使用默认AI
        game.add_player("ai_1", "Red AI", "#FF6B6B")
        game.add_player("ai_2", "Blue AI", "#4ECDC4")

    return game.get_state()


@app.get("/game/state")
async def get_game_state(token: str = Query(...)):
    """获取游戏状态（需要token）"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    # 验证token
    player_data = verify_token(token)

    # 添加当前玩家信息到响应
    state = game.get_state()
    state['my_player'] = next(
        (p for p in state['players'] if p['id'] == player_data['player_id']),
        None
    )

    return state


@app.post("/game/actions")
async def submit_actions(
    request: SubmitActionsRequest,
    authorization: str = Header(..., alias="Authorization")
):
    """提交决策（需要token）"""
    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    # 提取token
    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")

    token = authorization.split(" ")[1]

    # 验证token
    player_data = verify_token(token)
    player_id = player_data['player_id']

    # 保存决策（等到next_turn时执行）
    if current_turn not in pending_actions_by_turn:
        pending_actions_by_turn[current_turn] = {}

    pending_actions_by_turn[current_turn][player_id] = request.actions

    print(f"📝 玩家 {player_id} 提交了 {len(request.actions)} 个动作")

    return {"success": True, "message": "Actions recorded"}


@app.post("/game/next_turn")
async def next_turn():
    """进入下一回合"""
    global game, current_turn, pending_actions_by_turn

    if not game:
        raise HTTPException(status_code=404, detail="Game not started")

    # 进入下一回合
    game.next_turn()
    current_turn = game.turn

    # 执行当前回合的所有决策
    if current_turn - 1 in pending_actions_by_turn:
        for player_id, actions in pending_actions_by_turn[current_turn - 1].items():
            if actions:
                game.process_actions(player_id, actions)
                print(f"✅ 执行 {player_id} 的 {len(actions)} 个动作")

        # 清空已执行的决策
        del pending_actions_by_turn[current_turn - 1]

    return game.get_state()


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
        "players": list(registered_players.values()),
        "count": len(registered_players)
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
