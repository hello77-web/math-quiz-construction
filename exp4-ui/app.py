# -*- coding: utf-8 -*-
"""
实验4：用户交互的软件构造 - 程序唯一入口（app.py）

所有功能整合在一个程序，通过Web界面导航选择。

功能：
    - 主页导航 (/)
    - 生成练习 (/generate)
    - 交互练习 (/practice)
    - 查看成绩 (/result)
    - API接口: 生成题目、提交答案、获取状态

软件构造要素：
    - 状态机控制页面流转（MenuController）
    - 交互练习逐题批改（InteractivePracticeService）
    - 表驱动编程、契约式编程、防御性编程

运行端口：5004
"""

import os
import sys

# 确保 src 在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import (Flask, render_template, jsonify, request, session, redirect, url_for)

from src.model import Question, Exercise, Answer, ExerciseResult
from src.service import ExerciseService, GradingService, InteractivePracticeService
from src.controller import MenuController, MenuState
from src.data import DataValidator

# ============================
# 创建Flask应用实例
# ============================
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp4-ui-dev-key')  # 用于session

# ============================
# 依赖注入：创建服务实例
# ============================
exercise_service = ExerciseService()
grading_service = GradingService()
practice_service = InteractivePracticeService()

# ============================
# 页面路由
# ============================

@app.route('/')
def index():
    """主页/导航页面 - 状态: MAIN"""
    controller = MenuController(MenuState.MAIN)
    return render_template('index.html',
                         state=MenuState.MAIN.value,
                         transition_info=controller.get_transition_info(),
                         types=exercise_service.get_available_types())


@app.route('/generate')
def generate_page():
    """生成练习页面 - 状态: GENERATE"""
    controller = MenuController(MenuState.GENERATE)
    return render_template('generate.html',
                         state=MenuState.GENERATE.value,
                         transition_info=controller.get_transition_info(),
                         types=exercise_service.get_available_types())


@app.route('/practice')
def practice_page():
    """交互练习页面 - 状态: PRACTICE"""
    controller = MenuController(MenuState.PRACTICE)
    return render_template('practice.html',
                         state=MenuState.PRACTICE.value,
                         transition_info=controller.get_transition_info())


@app.route('/result')
def result_page():
    """成绩页面 - 状态: RESULT"""
    session_id = request.args.get('session_id', '')
    controller = MenuController(MenuState.RESULT)
    return render_template('result.html',
                         state=MenuState.RESULT.value,
                         transition_info=controller.get_transition_info(),
                         session_id=session_id)


# ============================
# API 路由 - 题目生成
# ============================

@app.route('/api/generate')
def api_generate():
    """
    生成练习题API。

    参数：
        count (int): 题目数量
        type (str): 练习类型 add/sub/mix
    """
    try:
        count = request.args.get('count', 20, type=int)
        exercise_type = request.args.get('type', 'mix', type=str)

        count = DataValidator.validate_question_count(count)
        exercise_type = DataValidator.validate_exercise_type(exercise_type)

        exercise = exercise_service.generate_exercise(count=count, exercise_type=exercise_type)

        return jsonify({
            'success': True,
            'questions': exercise.to_display_list(),
            'count': exercise.count,
            'add_count': exercise.add_count,
            'sub_count': exercise.sub_count,
            'type': exercise_type,
            'type_name': exercise_service.get_type_name(exercise_type)
        })

    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/download')
def api_download():
    """下载练习题CSV文件"""
    from flask import send_file
    import tempfile
    from src.data import CsvWriter

    try:
        count = request.args.get('count', 20, type=int)
        exercise_type = request.args.get('type', 'mix', type=str)
        count = DataValidator.validate_question_count(count)
        exercise_type = DataValidator.validate_exercise_type(exercise_type)

        exercise = exercise_service.generate_exercise(count=count, exercise_type=exercise_type)
        csv_writer = CsvWriter()
        temp_dir = tempfile.gettempdir()
        filename = f"exercise_{exercise_type}_{count}.csv"
        filepath = os.path.join(temp_dir, filename)
        csv_writer.write_exercise(filepath, exercise.get_all(), include_answers=True)

        type_names = {'add': '加法', 'sub': '减法', 'mix': '加减混合'}
        download_name = f"口算练习_{type_names.get(exercise_type, '')}_{count}题.csv"

        return send_file(filepath, mimetype='text/csv',
                         as_attachment=True, download_name=download_name)
    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


# ============================
# API 路由 - 交互练习
# ============================

@app.route('/api/practice/start', methods=['POST'])
def api_practice_start():
    """
    开始交互练习。

    请求体：
        { "questions": [...] }  或 {"count": 20, "type": "mix"}

    返回：
        { "session_id": "xxx", "state": {...} }
    """
    try:
        data = request.get_json() or {}

        # 支持两种方式：传入题目列表 或 指定数量和类型生成
        if 'questions' in data and data['questions']:
            questions = []
            for qd in data['questions']:
                q = Question(qd['operand1'], qd['operand2'], qd['operator'])
                questions.append(q)
            exercise = Exercise(questions)
        else:
            count = data.get('count', 20)
            exercise_type = data.get('type', 'mix')
            count = DataValidator.validate_question_count(count)
            exercise_type = DataValidator.validate_exercise_type(exercise_type)
            exercise = exercise_service.generate_exercise(count=count, exercise_type=exercise_type)

        # 创建练习会话
        session_id = practice_service.create_session(exercise)
        state = practice_service.get_session_state(session_id)

        return jsonify({
            'success': True,
            'session_id': session_id,
            'state': state
        })

    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/practice/submit', methods=['POST'])
def api_practice_submit():
    """
    提交当前题目答案。

    请求体：
        { "session_id": "xxx", "answer": 42 }

    返回：
        {
            "is_correct": true/false,
            "correct_answer": 42,
            "user_answer": 42,
            "feedback": "正确!",
            "state": {...},
            "is_finished": false
        }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        session_id = data.get('session_id', '')
        answer_value = data.get('answer')

        if not session_id:
            return jsonify({'success': False, 'error': '缺少session_id'}), 400
        if answer_value is None:
            return jsonify({'success': False, 'error': '缺少answer'}), 400

        # 验证答案格式
        user_answer = DataValidator.validate_answer_format(answer_value)

        # 提交答案
        answer, session_state = practice_service.submit_answer(session_id, user_answer)

        # 构建反馈信息
        question = answer.question
        if answer.is_correct:
            feedback = f"正确！{question.operand1} {question.operator} {question.operand2} = {user_answer}"
        else:
            feedback = (f"错误！{question.operand1} {question.operator} {question.operand2} "
                       f"= {answer.correct_answer}（你的答案：{user_answer}）")

        return jsonify({
            'success': True,
            'is_correct': answer.is_correct,
            'correct_answer': answer.correct_answer,
            'user_answer': answer.user_answer,
            'feedback': feedback,
            'state': session_state.to_dict(),
            'is_finished': session_state.is_finished,
        })

    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/practice/state/<session_id>')
def api_practice_state(session_id: str):
    """获取练习会话的当前状态"""
    state = practice_service.get_session_state(session_id)
    if state is None:
        return jsonify({'success': False, 'error': '会话不存在'}), 404
    return jsonify({'success': True, 'state': state})


@app.route('/api/practice/result/<session_id>')
def api_practice_result(session_id: str):
    """获取练习结果"""
    session_data = practice_service.get_session(session_id)
    if session_data is None:
        return jsonify({'success': False, 'error': '会话不存在'}), 404

    result = session_data.get_result()
    result_dict = result.to_dict()

    # 保存结果到CSV
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    saved_path = grading_service.save_result_to_csv(result, data_dir)

    result_dict['saved_path'] = saved_path

    return jsonify({
        'success': True,
        'result': result_dict
    })


# ============================
# API 路由 - 批量判题（兼容exp3功能）
# ============================

@app.route('/api/grade-batch', methods=['POST'])
def api_grade_batch():
    """
    批量判题API（兼容实验3的在线答题功能）。
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        questions_data = data.get('questions', [])
        user_answers = data.get('answers', [])

        if not questions_data or not user_answers:
            return jsonify({'success': False, 'error': '题目数据或答案数据为空'}), 400
        if len(questions_data) != len(user_answers):
            return jsonify({'success': False,
                          'error': f'数量不匹配：题目{len(questions_data)}道，答案{len(user_answers)}个'}), 400

        questions = []
        for qd in questions_data:
            q = Question(operand1=qd['operand1'], operand2=qd['operand2'],
                        operator=qd['operator'])
            questions.append(q)

        result, answers = grading_service.grade(questions, user_answers)

        data_dir = os.path.join(os.path.dirname(__file__), 'data')
        saved_path = grading_service.save_result_to_csv(result, data_dir)

        return jsonify({
            'success': True,
            'result': result.to_dict(),
            'saved_path': saved_path
        })

    except (ValueError, AssertionError, KeyError) as e:
        return jsonify({'success': False, 'error': f'数据错误: {str(e)}'}), 400


@app.route('/api/types')
def api_types():
    """获取可用的练习类型列表"""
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
    print("  实验4：用户交互的软件构造 - 加减法口算练习")
    print("  唯一入口：app.py")
    print("  功能：Web导航 | 交互练习 | 即时批改 | 成绩统计")
    print("  软件构造：状态机 | 交互设计 | 前后端分离")
    print("  服务器启动中...")
    print(f"  访问地址: http://127.0.0.1:5004")
    print("=" * 60)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5004)
