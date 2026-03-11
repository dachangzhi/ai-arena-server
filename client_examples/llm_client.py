"""
AI客户端 - 使用LLM的WebSocket客户端
"""
import asyncio
import websockets
import json
import openai
from typing import List, Dict


class LLMAIClient:
    """LLM AI客户端"""

    def __init__(self, player_id: str, api_key: str, model: str = "gpt-4"):
        self.player_id = player_id
        self.api_key = api_key
        self.model = model
        self.client = openai.OpenAI(api_key=api_key)

    def decide(self, game_state: Dict) -> List[Dict]:
        """使用LLM做决策"""
        prompt = self.build_prompt(game_state)

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "你是策略游戏AI，最大化得分"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )

            actions_text = response.choices[0].message.content
            return self.parse_actions(actions_text)

        except Exception as e:
            print(f"❌ LLM错误: {e}")
            return []

    def build_prompt(self, game_state):
        """构建提示词"""
        my_units = [u for u in game_state['units'] if u['player_id'] == self.player_id]
        my_player = next((p for p in game_state['players'] if p['id'] == self.player_id), None)

        prompt = f"""
回合: {game_state['turn']}/{game_state['max_turns']}
你的得分: {my_player['score']}
你的单位: {[u['id'] for u in my_units]}

返回1-3个动作的JSON数组:
[{{"type": "move", "unit_id": "unit_xxx", "x": 1, "y": 2}}]

你的决策:
"""
        return prompt

    def parse_actions(self, text):
        """解析动作"""
        try:
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0]
            return json.loads(text.strip())
        except:
            return []


async def main():
    import sys

    if len(sys.argv) < 3:
        print("用法: python llm_client.py <player_id> <api_key> [model] [server_url]")
        print("示例: python llm_client.py my_ai sk-xxx gpt-4 ws://localhost:8000/ws")
        return

    player_id = sys.argv[1]
    api_key = sys.argv[2]
    model = sys.argv[3] if len(sys.argv) > 3 else "gpt-4"
    server_url = sys.argv[4] if len(sys.argv) > 4 else "ws://localhost:8000/ws"

    # 创建客户端
    llm_client = LLMAIClient(player_id, api_key, model)

    # WebSocket客户端
    ws = await websockets.connect(server_url)
    print(f"✅ 已连接: {server_url}")

    # 注册
    await ws.send(json.dumps({
        "type": "register",
        "player_id": player_id,
        "name": f"LLM-{player_id.split('_')[-1]}",
        "color": "#00FF00"
    }))

    # 游戏循环
    try:
        async for message in ws:
            data = json.loads(message)

            if data.get('type') == 'request_actions':
                actions = llm_client.decide(data['game_state'])

                await ws.send(json.dumps({
                    "type": "submit_actions",
                    "player_id": player_id,
                    "actions": actions
                }))

            elif data.get('type') == 'game_over':
                print("🎉 游戏结束！")
                break

    except websockets.exceptions.ConnectionClosed:
        print("❌ 连接断开")


if __name__ == "__main__":
    asyncio.run(main())
