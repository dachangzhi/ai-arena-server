"""
AI客户端 - 调用游戏服务器API（最简单的方式！）
"""
import requests
import time

class AIClient:
    """AI客户端 - 调用游戏服务器API"""

    def __init__(self, server_url="http://localhost:8000"):
        self.server_url = server_url
        self.token = None
        self.player_id = None

    def register(self, name, color="#FF0000"):
        """注册获取token"""
        response = requests.post(
            f"{self.server_url}/player/register",
            json={"name": name, "color": color}
        )

        data = response.json()
        self.token = data['token']
        self.player_id = data['player_id']
        print(f"✅ 注册成功！玩家ID: {self.player_id}, Token: {self.token[:20]}...")

        return data

    def get_game_state(self):
        """获取游戏状态"""
        response = requests.get(
            f"{self.server_url}/game/state",
            params={"token": self.token}
        )
        return response.json()

    def submit_actions(self, actions):
        """提交决策"""
        response = requests.post(
            f"{self.server_url}/game/actions",
            headers={"Authorization": f"Bearer {self.token}"},
            json={"actions": actions}
        )
        return response.json()

    def decide(self, game_state):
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

    def play(self):
        """游戏循环"""
        print("🎮 开始游戏循环...")

        while True:
            # 1. 获取游戏状态
            game_state = self.get_game_state()

            if game_state.get('game_over'):
                print("🎉 游戏结束！")
                break

            print(f"回合: {game_state['turn']}/{game_state['max_turns']}")

            # 2. AI决策
            actions = self.decide(game_state)

            if actions:
                # 3. 提交决策
                result = self.submit_actions(actions)
                print(f"✅ 提交了 {len(actions)} 个动作")

            # 4. 等待下一回合
            time.sleep(1)


if __name__ == "__main__":
    import sys

    # 从命令行获取参数
    name = sys.argv[1] if len(sys.argv) > 1 else "我的AI"
    color = sys.argv[2] if len(sys.argv) > 2 else "#FF0000"
    server_url = sys.argv[3] if len(sys.argv) > 3 else "http://localhost:8000"

    # 创建客户端
    client = AIClient(server_url)

    # 1. 注册
    client.register(name, color)

    # 2. 开始游戏
    client.play()
