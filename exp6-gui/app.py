# -*- coding: utf-8 -*-
"""
实验6：GUI软件构造 - 程序入口

功能：
    - Flask提供REST API
    - 前端JavaScript实现观察者模式（Subject/Observer）
    - Canvas API自绘饼图和柱状图
    - 左侧导航栏 + 右侧内容区的GUI布局
    - 事件驱动编程（click/keydown/change/CustomEvent）

端口：5006
"""

import os
import sys
import uuid
import time
import threading

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify, request

from src.model import Question, Exercise
from src.strategy.operation_type import OperationType
from src.service.exercise_service import ExerciseService
from src.service.grading_service import GradingService
from src.service.practice_session import PracticeSession

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp6-gui-dev-key')

# 创建服务实例
exercise_service = ExerciseService()
grading_service = GradingService()

# 会话存储
sessions = {}
_sessions_lock = threading.Lock()
MAX_SESSIONS = 100
SESSION_TIMEOUT = 3600  # 会话超时时间（秒）


def _cleanup_expired_sessions():
    """清理过期的会话，防止内存泄漏"""
    now = time.time()
    expired = [sid for sid, s in sessions.items()
               if hasattr(s, '_created_at') and now - s._created_at > SESSION_TIMEOUT]
    for sid in expired:
        del sessions[sid]


def _create_session_id():
    """生成会话ID（使用完整UUID避免碰撞）"""
    return str(uuid.uuid4())

# ============================
# 页面路由
# ============================

@app.route('/')
def index():
    """单页应用入口"""
    return render_template('index.html',
                         types=exercise_service.get_available_types())


# ============================
# API 路由
# ============================

@app.route('/api/generate')
def api_generate():
    """生成练习题"""
    try:
        count = request.args.get('count', 10, type=int)
        op_type_str = request.args.get('type', 'mix', type=str)

        assert 1 <= count <= 200
        op_type = OperationType.from_string(op_type_str)

        exercise = exercise_service.generate_exercise(count=count, op_type=op_type)

        return jsonify({
            'success': True,
            'questions': exercise.to_display_list(),
            'count': exercise.count,
            'add_count': exercise.add_count,
            'sub_count': exercise.sub_count,
            'type': op_type.value,
            'type_name': op_type.display_name
        })
    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/practice/start', methods=['POST'])
def api_practice_start():
    """开始练习会话"""
    try:
        data = request.get_json() or {}

        if 'questions' in data and data['questions']:
            questions = []
            for qd in data['questions']:
                q = Question(qd['operand1'], qd['operand2'], qd['operator'])
                questions.append(q)
            exercise = Exercise(questions)
        else:
            count = data.get('count', 10)
            op_type_str = data.get('type', 'mix')
            op_type = OperationType.from_string(op_type_str)
            exercise = exercise_service.generate_exercise(count=count, op_type=op_type)

        # 创建练习会话（PracticeSession是被观察者）
        with _sessions_lock:
            _cleanup_expired_sessions()
            if len(sessions) >= MAX_SESSIONS:
                return jsonify({'success': False, 'error': '会话数已达上限，请稍后重试'}), 503
            session_id = _create_session_id()
            session = PracticeSession(exercise)
            session._created_at = time.time()
            sessions[session_id] = session

        return jsonify({
            'success': True,
            'session_id': session_id,
            'state': session.to_dict()
        })
    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/practice/submit', methods=['POST'])
def api_practice_submit():
    """提交答案

    后端PracticeSession在提交后通过notify通知观察者。
    前端收到响应后，通过JS端观察者模式分发事件。
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        session_id = data.get('session_id', '')
        answer_value = data.get('answer')

        if session_id not in sessions:
            return jsonify({'success': False, 'error': '会话不存在'}), 404
        if answer_value is None:
            return jsonify({'success': False, 'error': '缺少答案'}), 400

        session = sessions[session_id]
        if session.is_finished:
            return jsonify({'success': False, 'error': '练习已完成'}), 400

        # 类型转换
        try:
            user_answer = int(answer_value)
        except (ValueError, TypeError):
            user_answer = -999999

        # 提交答案（PracticeSession内部会notify观察者）
        answer = session.submit_answer(user_answer)

        question = answer.question
        if answer.is_correct:
            feedback = f"正确！{question.operand1} {question.operator} {question.operand2} = {user_answer}"
        else:
            feedback = (f"错误！{question.operand1} {question.operator} {question.operand2} "
                       f"= {answer.correct_answer}（你的答案：{user_answer}）")

        # 练习完成后自动清理会话，防止内存泄漏
        is_finished = session.is_finished
        if is_finished:
            with _sessions_lock:
                sessions.pop(session_id, None)

        return jsonify({
            'success': True,
            'is_correct': answer.is_correct,
            'correct_answer': answer.correct_answer,
            'user_answer': answer.user_answer,
            'time_used': answer.time_used,
            'feedback': feedback,
            'state': session.to_dict(),
            'is_finished': is_finished,
            # 事件类型供前端观察者分发
            'event_type': 'answer_correct' if answer.is_correct else 'answer_wrong',
        })
    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/practice/state/<session_id>')
def api_practice_state(session_id: str):
    """获取会话状态"""
    if session_id not in sessions:
        return jsonify({'success': False, 'error': '会话不存在'}), 404
    return jsonify({'success': True, 'state': sessions[session_id].to_dict()})


@app.route('/api/practice/result/<session_id>')
def api_practice_result(session_id: str):
    """获取练习结果"""
    if session_id not in sessions:
        return jsonify({'success': False, 'error': '会话不存在'}), 404

    session = sessions[session_id]
    result = session.get_result()

    return jsonify({
        'success': True,
        'result': result.to_dict()
    })


@app.route('/api/types')
def api_types():
    """获取可用类型"""
    return jsonify({
        'success': True,
        'types': exercise_service.get_available_types()
    })


# ============================
# 错误处理
# ============================

@app.errorhandler(404)
def not_found(e):
    return jsonify({'success': False, 'error': '请求的资源不存在'}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("  实验6：GUI软件构造 - 加减法口算练习")
    print("  特性：观察者模式 | 事件驱动 | Canvas图表")
    print("  服务器启动中...")
    print("  访问地址: http://127.0.0.1:5006")
    print("=" * 60)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5006)
