"""
基于LLM的AI玩家示例
使用OpenAI/DeepSeek等API进行决策
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
import os
import json
import openai

app = FastAPI()


class DecideRequest(BaseModel):
    game_state: Dict
    player_id: str


class DecideResponse(BaseModel):
    actions: List[Dict]


@app.post("/decide", response_model=DecideResponse)
async def decide(request: DecideRequest):
    """使用LLM做决策"""
    game_state = request.game_state
    player_id = request.player_id

    # 配置API
    api_key = os.getenv("LLM_API_KEY")
    api_base = os.getenv("LLM_API_BASE", "https://api.openai.com/v1")
    model = os.getenv("LLM_MODEL", "gpt-4")

    if not api_key:
        raise HTTPException(status_code=500, detail="LLM_API_KEY not set")

    client = openai.OpenAI(api_key=api_key, base_url=api_base)

    # 构建提示词
    prompt = build_prompt(game_state, player_id)

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": "You are a strategic game AI. Make decisions to maximize your score."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=500
        )

        # 解析LLM返回的动作
        actions_text = response.choices[0].message.content
        actions = parse_actions(actions_text, player_id, game_state)

        return DecideResponse(actions=actions)

    except Exception as e:
        print(f"LLM error: {e}")
        return DecideResponse(actions=[])


def build_prompt(game_state, player_id):
    """构建游戏状态提示词"""
    my_units = [u for u in game_state['units'] if u['player_id'] == player_id]
    my_player = next((p for p in game_state['players'] if p['id'] == player_id), None)

    # 找到最近的资源
    resources = []
    for y, row in enumerate(game_state['map']):
        for x, cell in enumerate(row):
            if cell['type'] in ['gold', 'energy']:
                resources.append(f"{cell['type']} at ({x},{y})")

    prompt = f"""
You are playing a strategy game. Current turn: {game_state['turn']}/{game_state['max_turns']}

Your player: {my_player['name']}
Score: {my_player['score']}
Gold: {my_player['gold']}
Energy: {my_player['energy']}

Your units:
{json.dumps(my_units, indent=2)}

Available resources nearby:
{', '.join(resources[:10])}

Action types:
- move: move unit to adjacent cell (up/down/left/right)
- collect: collect resource at current cell
- build: build a base (30 gold) or tower (20 gold)
- attack: attack enemy unit or building

Return a JSON array of 1-3 actions:
Example: [{{"type": "move", "unit_id": "unit_ai_1_0", "x": 1, "y": 0}}]

Your actions (JSON only):
"""
    return prompt


def parse_actions(text, player_id, game_state):
    """解析LLM返回的JSON动作"""
    try:
        # 提取JSON
        if "```json" in text:
            text = text.split("```json")[1].split("```")[0]
        elif "```" in text:
            text = text.split("```")[1].split("```")[0]

        actions = json.loads(text.strip())

        # 验证动作
        valid_actions = []
        for action in actions:
            if action.get('type') in ['move', 'collect', 'build', 'attack']:
                valid_actions.append(action)

        return valid_actions

    except Exception as e:
        print(f"Parse error: {e}")
        return []


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("AI_PORT", "8003"))

    uvicorn.run(app, host="0.0.0.0", port=port)
