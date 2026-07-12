# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 程序唯一入口

重构要点：
    1. 使用ServiceFactory创建服务（工厂模式 + 依赖注入）
    2. 使用GenerateRequest参数对象
    3. 使用OperationType枚举（以多态替代条件）
    4. 使用AppConfig配置类
    5. 端口5005

运行方式：
    python app.py
    pip install -e .  (安装为可执行包后，命令行直接运行 math-quiz)
"""

import os
import sys

# 确保 src 在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify, request, send_file
import tempfile

from src.config.app_config import AppConfig
from src.factory.service_factory import ServiceFactory
from src.model import Question, Exercise, GenerateRequest
from src.strategy.operation_type import OperationType
from src.controller import MenuController, MenuState
from src.data import DataValidator, CsvWriter

# ============================
# 创建配置和Flask应用
# ============================
config = AppConfig()
app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# ============================
# 重构：通过工厂模式创建服务（依赖注入）
# ============================
exercise_service = ServiceFactory.create_exercise_service()
grading_service = ServiceFactory.create_grading_service()
practice_service = ServiceFactory.create_practice_service()


# ============================
# 页面路由
# ============================

@app.route('/')
def index():
    """主页"""
    controller = MenuController(MenuState.MAIN)
    return render_template('base.html',
                         state=MenuState.MAIN.value,
                         transition_info=controller.get_transition_info(),
                         types=exercise_service.get_available_types())


@app.route('/generate')
def generate_page():
    """生成练习页面"""
    controller = MenuController(MenuState.GENERATE)
    return render_template('generate.html',
                         state=MenuState.GENERATE.value,
                         transition_info=controller.get_transition_info(),
                         types=exercise_service.get_available_types())


@app.route('/practice')
def practice_page():
    """交互练习页面"""
    controller = MenuController(MenuState.PRACTICE)
    return render_template('practice.html',
                         state=MenuState.PRACTICE.value,
                         transition_info=controller.get_transition_info())


@app.route('/result')
def result_page():
    """成绩页面"""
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
    """生成练习题API

    重构：使用GenerateRequest参数对象 + OperationType枚举
    """
    try:
        count = request.args.get('count', config.DEFAULT_QUESTION_COUNT, type=int)
        exercise_type = request.args.get('type', config.DEFAULT_OPERATION_TYPE, type=str)

        count = DataValidator.validate_question_count(count)
        op_type = OperationType.from_string(exercise_type)

        # 重构：使用参数对象封装生成请求
        gen_request = GenerateRequest(
            count=count,
            op_type=op_type,
            min_value=config.OPERAND_MIN,
            max_value=config.OPERAND_MAX
        )
        exercise = exercise_service.generate_exercise(gen_request)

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


@app.route('/api/download')
def api_download():
    """下载练习题CSV文件"""
    try:
        count = request.args.get('count', config.DEFAULT_QUESTION_COUNT, type=int)
        exercise_type = request.args.get('type', config.DEFAULT_OPERATION_TYPE, type=str)
        count = DataValidator.validate_question_count(count)
        op_type = OperationType.from_string(exercise_type)

        gen_request = GenerateRequest(count=count, op_type=op_type)
        exercise = exercise_service.generate_exercise(gen_request)

        csv_writer = CsvWriter()
        temp_dir = tempfile.gettempdir()
        filename = f"exercise_{op_type.value}_{count}.csv"
        filepath = os.path.join(temp_dir, filename)
        csv_writer.write_exercise(filepath, exercise.get_all(), include_answers=True)

        type_names = {'add': '加法', 'sub': '减法', 'mix': '加减混合'}
        download_name = f"口算练习_{type_names.get(op_type.value, '')}_{count}题.csv"

        return send_file(filepath, mimetype='text/csv',
                        as_attachment=True, download_name=download_name)
    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


# ============================
# API 路由 - 交互练习
# ============================

@app.route('/api/practice/start', methods=['POST'])
def api_practice_start():
    """开始交互练习"""
    try:
        data = request.get_json() or {}

        if 'questions' in data and data['questions']:
            questions = []
            for qd in data['questions']:
                q = Question(qd['operand1'], qd['operand2'], qd['operator'])
                questions.append(q)
            exercise = Exercise(questions)
        else:
            count = data.get('count', config.DEFAULT_QUESTION_COUNT)
            exercise_type = data.get('type', config.DEFAULT_OPERATION_TYPE)
            count = DataValidator.validate_question_count(count)
            op_type = OperationType.from_string(exercise_type)
            gen_request = GenerateRequest(count=count, op_type=op_type)
            exercise = exercise_service.generate_exercise(gen_request)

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
    """提交当前题目答案"""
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

        user_answer = DataValidator.validate_answer_format(answer_value)
        answer, session_state = practice_service.submit_answer(session_id, user_answer)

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
    """获取练习会话状态"""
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

    data_dir = os.path.join(os.path.dirname(__file__), config.OUTPUT_DIR)
    saved_path = grading_service.save_result_to_csv(result, data_dir)
    result_dict['saved_path'] = saved_path

    return jsonify({'success': True, 'result': result_dict})


@app.route('/api/grade-batch', methods=['POST'])
def api_grade_batch():
    """批量判题API"""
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

        data_dir = os.path.join(os.path.dirname(__file__), config.OUTPUT_DIR)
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


# ============================
# 入口：先运行测试（TDD），再启动应用
# ============================

def run_tests_before_start():
    """TDD：启动应用前先运行测试"""
    print("=" * 60)
    print("  [TDD] 运行测试套件...")
    print("=" * 60)
    try:
        import subprocess
        test_runner = os.path.join(os.path.dirname(__file__), 'tests', 'run_tests.py')
        result = subprocess.run(
            [sys.executable, test_runner],
            capture_output=True, text=True, timeout=30
        )
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        if result.returncode == 0:
            print("  [TDD] 所有测试通过！\n")
            return True
        else:
            print("  [TDD] 部分测试未通过，但仍继续启动应用。\n")
            return False
    except Exception as e:
        print(f"  [TDD] 测试运行异常: {e}\n")
        return False


def main():
    """程序入口函数（供打包后的命令行调用）"""
    # TDD：先运行测试
    run_tests_before_start()

    print("=" * 60)
    print("  实验5：软件重构与交付 - 加减法口算练习")
    print("  重构特性：接口提取 | 工厂模式 | 参数对象 | 多态替代条件")
    print("  打包支持：pip install -e .")
    print("  服务器启动中...")
    print(f"  访问地址: {config.get_server_url()}")
    print("=" * 60)
    app.run(debug=config.DEBUG, host=config.HOST, port=config.PORT)


if __name__ == '__main__':
    main()
