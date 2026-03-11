"""
简单的策略AI示例 - 贪婪策略
"""
from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Dict
import os
import random

app = FastAPI()


class DecideRequest(BaseModel):
    game_state: Dict
    player_id: str


class DecideResponse(BaseModel):
    actions: List[Dict]


@app.post("/decide", response_model=DecideResponse)
async def decide(request: DecideRequest):
    """贪婪策略：优先采集最近的资源"""
    game_state = request.game_state
    player_id = request.player_id

    my_units = [u for u in game_state['units'] if u['player_id'] == player_id]
    my_player = next((p for p in game_state['players'] if p['id'] == player_id), None)

    if not my_units:
        return DecideResponse(actions=[])

    actions = []

    # 为每个单位决策
    for unit in my_units:
        # 检查当前位置是否有资源
        current_cell = game_state['map'][unit['y']][unit['x']]
        if current_cell['type'] in ['gold', 'energy']:
            actions.append({
                'type': 'collect',
                'unit_id': unit['id']
            })
            continue

        # 寻找最近的资源
        nearest = find_nearest_resource(unit, game_state)
        if nearest:
            # 移动向资源
            next_pos = get_next_step(unit, nearest[0], nearest[1])
            if next_pos:
                actions.append({
                    'type': 'move',
                    'unit_id': unit['id'],
                    'x': next_pos[0],
                    'y': next_pos[1]
                })
                continue

        # 随机移动
        actions.append(random_move(unit, game_state))

        # 限制动作数量
        if len(actions) >= 2:
            break

    return DecideResponse(actions=actions)


def find_nearest_resource(unit, game_state):
    """找到最近的资源"""
    resources = []
    for y, row in enumerate(game_state['map']):
        for x, cell in enumerate(row):
            if cell['type'] in ['gold', 'energy']:
                resources.append((x, y))

    if not resources:
        return None

    return min(resources, key=lambda r: abs(r[0] - unit['x']) + abs(r[1] - unit['y']))


def get_next_step(unit, target_x, target_y):
    """获取到目标的下一步"""
    dx = target_x - unit['x']
    dy = target_y - unit['y']

    if dx > 0:
        return (unit['x'] + 1, unit['y'])
    elif dx < 0:
        return (unit['x'] - 1, unit['y'])
    elif dy > 0:
        return (unit['x'], unit['y'] + 1)
    elif dy < 0:
        return (unit['x'], unit['y'] - 1)

    return None


def random_move(unit, game_state):
    """随机移动"""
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

    port = int(os.getenv("AI_PORT", "8001"))

    uvicorn.run(app, host="0.0.0.0", port=port)
