"""
AI服务模板 - 玩家可以基于此创建自己的AI
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict
import os

app = FastAPI()

# 允许跨域
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class DecideRequest(BaseModel):
    game_state: Dict
    player_id: str


class DecideResponse(BaseModel):
    actions: List[Dict]


@app.get("/")
async def root():
    return {"message": "AI Player Service", "status": "running"}


@app.post("/decide", response_model=DecideResponse)
async def decide(request: DecideRequest):
    """
    AI决策接口

    game_state 包含：
    - turn: 当前回合
    - map: 地图信息 (10x10 网格)
    - players: 所有玩家信息
    - units: 所有单位信息
    - buildings: 所有建筑信息
    - actions_log: 最近动作日志

    返回动作列表：
    - type: 'move', 'collect', 'build', 'attack'
    - unit_id: 执行动作的单位ID
    - x, y: 目标坐标（move/attack需要）
    - building_type: 建筑类型（build需要）
    """
    game_state = request.game_state
    player_id = request.player_id

    # 获取当前玩家的单位
    my_units = [u for u in game_state['units'] if u['player_id'] == player_id]

    if not my_units:
        return DecideResponse(actions=[])

    # ========== 在这里实现你的AI策略 ==========
    actions = []

    for unit in my_units:
        # 示例：简单的随机移动
        actions.append(random_move(unit, game_state))

        # 限制动作数量
        if len(actions) >= 2:
            break

    return DecideResponse(actions=actions)


def random_move(unit, game_state):
    """随机移动到相邻格子"""
    import random

    x, y = unit['x'], unit['y']
    moves = [
        (x + 1, y),
        (x - 1, y),
        (x, y + 1),
        (x, y - 1)
    ]

    map_size = len(game_state['map'])
    valid_moves = [
        (nx, ny) for nx, ny in moves
        if 0 <= nx < map_size and 0 <= ny < map_size
    ]

    if valid_moves:
        nx, ny = random.choice(valid_moves)
        return {
            'type': 'move',
            'unit_id': unit['id'],
            'x': nx,
            'y': ny
        }

    return {
        'type': 'collect',
        'unit_id': unit['id']
    }


if __name__ == "__main__":
    import uvicorn

    # 从环境变量获取端口
    port = int(os.getenv("AI_PORT", "8001"))

    uvicorn.run(app, host="0.0.0.0", port=port)
