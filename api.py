"""
后端API服务 - Flask + LangChain

提供游戏API接口，支持SSE流式输出
"""
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import json

app = Flask(__name__)
CORS(app)

# 导入游戏模块
from game_state import GameState
from agents.character_agent import CharacterAgent

# 初始化游戏状态和Agent
game_state = GameState()
character_agent = CharacterAgent()
character_agent.set_game_state(game_state)


@app.route('/api/start', methods=['POST'])
def start_game():
    """开始新游戏 - SSE流式输出"""
    global game_state, character_agent
    
    # 重置游戏
    game_state.reset()
    character_agent.reset_memory()
    
    # 初始任务
    game_state.start_quest("main_1")
    game_state.start_quest("daily_1")
    
    def generate():
        # 生成开场对话
        for chunk in character_agent.generate_dialogue(game_state.to_dict()):
            yield f"data: {json.dumps({'type': 'scene', 'content': chunk})}\n\n"
        
        # 生成选项
        options = character_agent.generate_options(
            game_state.dialogue_history[-1]["content"] if game_state.dialogue_history else "",
            game_state.to_dict()
        )
        game_state.options = options
        
        # 发送选项
        yield f"data: {json.dumps({'type': 'options', 'content': options})}\n\n"
        
        # 发送游戏状态
        yield f"data: {json.dumps({'type': 'state', 'content': game_state.to_dict()})}\n\n"
        
        yield f"data: {json.dumps({'type': 'done'})}\n\n"
    
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/select', methods=['POST'])
def select_option():
    """选择选项 - SSE流式输出"""
    global game_state, character_agent
    
    data = request.json
    option = data.get('option', '')
    
    # 添加用户选择到对话历史
    game_state.dialogue_history.append({"role": "user", "content": option})
    
    # 检查是否分支
    should_branch = (game_state.turn_count + 1) % 3 == 0
    
    def generate():
        if should_branch:
            # 生成分支场景
            for chunk in character_agent.generate_branch(game_state.to_dict()):
                yield f"data: {json.dumps({'type': 'scene', 'content': chunk})}\n\n"
            
            game_state.is_branch = True
            game_state.branch_count += 1
        else:
            # 生成后续对话（会自动更新状态）
            for chunk in character_agent.generate_response(game_state.to_dict(), option):
                yield f"data: {json.dumps({'type': 'scene', 'content': chunk})}\n\n"
        
        # 获取对话历史
        last_ai_content = ""
        for msg in reversed(game_state.dialogue_history):
            if msg.get("role") == "ai":
                last_ai_content = msg.get("content", "")
                break
        
        # 更新对话历史
        game_state.dialogue_history.append({"role": "ai", "content": last_ai_content})
        
        # 生成选项
        options = character_agent.generate_options(last_ai_content, game_state.to_dict())
        game_state.options = options
        
        # 发送选项
        yield f"data: {json.dumps({'type': 'options', 'content': options})}\n\n"
        
        # 发送更新后的游戏状态
        yield f"data: {json.dumps({'type': 'state', 'content': game_state.to_dict()})}\n\n"
        
        yield f"data: {json.dumps({'type': 'done', 'content': {'turn': game_state.turn_count + 1, 'is_branch': should_branch}})}\n\n"
    
    game_state.turn_count += 1
    
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/state', methods=['GET'])
def get_state():
    """获取当前游戏状态"""
    return jsonify(game_state.to_dict())


@app.route('/api/quest/<quest_id>/start', methods=['POST'])
def start_quest(quest_id):
    """开始任务"""
    success = game_state.start_quest(quest_id)
    return jsonify({"success": success, "state": game_state.to_dict()})


@app.route('/api/quest/<quest_id>/complete', methods=['POST'])
def complete_quest(quest_id):
    """完成任务"""
    success = game_state.complete_quest(quest_id)
    return jsonify({"success": success, "state": game_state.to_dict()})


if __name__ == '__main__':
    print("=" * 50)
    print("游戏API服务启动中...")
    print("访问地址: http://localhost:8000")
    print("=" * 50)
    app.run(host='0.0.0.0', port=8000, debug=True)
