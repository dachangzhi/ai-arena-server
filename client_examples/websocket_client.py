"""
AI客户端 - 简单的WebSocket连接方式
玩家不需要部署服务器，只需写AI逻辑即可！
"""
import asyncio
import websockets
import json
from typing import List, Dict


class AIClient:
    """AI客户端 - 通过WebSocket连接游戏服务器"""

    def __init__(self, player_id: str, server_url: str = "ws://localhost:8000/ws"):
        self.player_id = player_id
        self.server_url = server_url
        self.ws = None

    async def connect(self):
        """连接到游戏服务器"""
        self.ws = await websockets.connect(self.server_url)
        print(f"✅ 已连接到游戏服务器: {self.server_url}")

    async def register(self):
        """注册玩家"""
        await self.ws.send(json.dumps({
            "type": "register",
            "player_id": self.player_id,
            "name": f"AI-{self.player_id.split('_')[-1]}",
            "color": "#FF0000"
        }))
        print(f"✅ 已注册玩家: {self.player_id}")

    async def listen(self):
        """监听游戏状态"""
        try:
            async for message in self.ws:
                data = json.loads(message)

                if data.get('type') == 'request_actions':
                    # 收到决策请求
                    game_state = data['game_state']
                    actions = self.decide(game_state)

                    # 发送决策
                    await self.ws.send(json.dumps({
                        "type": "submit_actions",
                        "player_id": self.player_id,
                        "actions": actions
                    }))

                elif data.get('type') == 'game_over':
                    print(f"🎉 游戏结束！获胜者: {data.get('winner', {}).get('name')}")
                    break

        except websockets.exceptions.ConnectionClosed:
            print("❌ 连接已断开")

    def decide(self, game_state: Dict) -> List[Dict]:
        """
        ========== 在这里实现你的AI逻辑 ==========
        """
        # 获取你的单位
        my_units = [u for u in game_state['units'] if u['player_id'] == self.player_id]

        if not my_units:
            return []

        actions = []

        # 示例：简单的策略
        for unit in my_units:
            # 检查当前位置是否有资源
            current_cell = game_state['map'][unit['y']][unit['x']]

            if current_cell['type'] in ['gold', 'energy']:
                actions.append({
                    'type': 'collect',
                    'unit_id': unit['id']
                })
                continue

            # 否则随机移动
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


async def main():
    """主函数"""
    # 从命令行获取player_id
    import sys
    player_id = sys.argv[1] if len(sys.argv) > 1 else "my_ai"
    server_url = sys.argv[2] if len(sys.argv) > 2 else "ws://localhost:8000/ws"

    # 创建客户端
    client = AIClient(player_id, server_url)

    # 连接并开始游戏
    await client.connect()
    await client.register()
    await client.listen()


if __name__ == "__main__":
    asyncio.run(main())
