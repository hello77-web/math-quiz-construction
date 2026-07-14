# -*- coding: utf-8 -*-
"""
实验3：数据处理的软件构造 - Flask Web应用入口

功能：
    - 生成练习题并下载CSV
    - 上传CSV答案文件自动判题
    - 查看评分结果

设计：
    - 前后端分离：Flask提供API，前端用fetch调用
    - 表驱动编程：类型到策略的映射
    - 契约式编程：assert前置/后置条件
    - 防御性编程：异常处理和输入验证

运行端口：5003
"""

import os
import sys
import tempfile

# 确保 src 在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import (Flask, render_template, jsonify, request,
                   send_file, make_response)
from werkzeug.utils import secure_filename

from src.model import Question, Exercise, Answer, ExerciseResult
from src.strategy import AdditionStrategy, SubtractionStrategy
from src.generator import ExerciseGenerator
from src.data import CsvReader, CsvWriter, DataValidator
from src.service import ExerciseService, GradingService

# ============================
# 创建Flask应用实例
# ============================
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp3-data-dev-key')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 最大上传16MB
app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'data')

# 确保上传目录存在
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# ============================
# 依赖注入：创建服务实例
# ============================
exercise_service = ExerciseService()
grading_service = GradingService()


# ============================
# 路由
# ============================

@app.route('/')
def index():
    """首页路由"""
    return render_template('index.html')


@app.route('/api/generate')
def api_generate():
    """
    生成练习题API。

    参数：
        count (int): 题目数量，1-200，默认20
        type (str): 练习类型，add/sub/mix，默认mix

    返回：
        JSON: {
            questions: [{operand1, operand2, operator, answer, display}, ...],
            count: 题目数量,
            add_count: 加法题数,
            sub_count: 减法题数,
            type: 练习类型
        }
    """
    try:
        # 获取并验证参数
        count = request.args.get('count', 20, type=int)
        exercise_type = request.args.get('type', 'mix', type=str)

        # 防御性编程：参数验证
        count = DataValidator.validate_question_count(count)
        exercise_type = DataValidator.validate_exercise_type(exercise_type)

        # 生成练习题
        exercise = exercise_service.generate_exercise(
            count=count,
            exercise_type=exercise_type
        )

        # 转换为JSON格式
        questions_data = exercise.to_display_list(show_answer=True)

        return jsonify({
            'success': True,
            'questions': questions_data,
            'count': exercise.count,
            'add_count': exercise.add_count,
            'sub_count': exercise.sub_count,
            'type': exercise_type,
            'type_name': exercise_service.get_type_name(exercise_type)
        })

    except (ValueError, AssertionError) as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/download')
def api_download():
    """
    下载练习题CSV文件。

    参数：
        count (int): 题目数量
        type (str): 练习类型
        with_answers (int): 是否包含答案列，默认1

    返回：
        CSV文件下载
    """
    try:
        count = request.args.get('count', 20, type=int)
        exercise_type = request.args.get('type', 'mix', type=str)
        with_answers = request.args.get('with_answers', 1, type=int)

        count = DataValidator.validate_question_count(count)
        exercise_type = DataValidator.validate_exercise_type(exercise_type)

        # 生成练习题
        exercise = exercise_service.generate_exercise(
            count=count,
            exercise_type=exercise_type
        )

        # 写入临时CSV文件
        csv_writer = CsvWriter()
        temp_dir = tempfile.gettempdir()
        filename = f"exercise_{exercise_type}_{count}.csv"
        filepath = os.path.join(temp_dir, filename)

        csv_writer.write_exercise(
            filepath,
            exercise.get_all(),
            include_answers=bool(with_answers)
        )

        # 发送文件
        type_names = {
            'add': '加法',
            'sub': '减法',
            'mix': '加减混合'
        }
        download_name = f"口算练习_{type_names.get(exercise_type, '')}_{count}题.csv"

        return send_file(
            filepath,
            mimetype='text/csv',
            as_attachment=True,
            download_name=download_name
        )

    except (ValueError, AssertionError) as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/grade', methods=['POST'])
def api_grade():
    """
    上传CSV答案文件进行判题。

    接收包含用户答案的CSV文件，自动判题打分。

    返回：
        JSON: ExerciseResult的to_dict()结果
    """
    try:
        # 检查是否有文件上传
        if 'file' not in request.files:
            return jsonify({
                'success': False,
                'error': '未找到上传文件'
            }), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({
                'success': False,
                'error': '文件名为空'
            }), 400

        # 防御性编程：验证文件名
        filename = secure_filename(file.filename)
        if not filename.lower().endswith('.csv'):
            return jsonify({
                'success': False,
                'error': '文件格式不正确，请上传CSV文件'
            }), 400

        # 保存上传文件
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # 读取CSV中的题目和答案
        questions = CsvReader.read_questions(filepath)
        answers = CsvReader.read_answers(filepath)

        # 根据文件内容判断格式
        if answers and len(answers) > 0:
            # 文件包含答案列（7列格式）
            result = ExerciseResult(answers)
            saved_path = grading_service.save_result_to_csv(result, app.config['UPLOAD_FOLDER'])

            return jsonify({
                'success': True,
                'result': result.to_dict(),
                'saved_path': saved_path
            })

        elif questions and len(questions) > 0:
            # 文件只包含题目（5列格式），需要从请求中获取答案
            user_answers = []
            answer_param = request.form.get('answers', '')
            if answer_param:
                user_answers = [int(a.strip()) for a in answer_param.split(',') if a.strip()]

            if len(user_answers) != len(questions):
                return jsonify({
                    'success': False,
                    'error': f'答案数量({len(user_answers)})与题目数量({len(questions)})不匹配',
                    'question_count': len(questions)
                }), 400

            result, answers_list = grading_service.grade(questions, user_answers)
            saved_path = grading_service.save_result_to_csv(result, app.config['UPLOAD_FOLDER'])

            return jsonify({
                'success': True,
                'result': result.to_dict(),
                'saved_path': saved_path
            })

        else:
            return jsonify({
                'success': False,
                'error': 'CSV文件为空或格式不正确，无法解析任何题目'
            }), 400

    except FileNotFoundError as e:
        return jsonify({'success': False, 'error': f'文件错误: {str(e)}'}), 404
    except PermissionError as e:
        return jsonify({'success': False, 'error': f'权限错误: {str(e)}'}), 403
    except ValueError as e:
        return jsonify({'success': False, 'error': f'数据错误: {str(e)}'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': f'处理失败: {str(e)}'}), 500


@app.route('/api/grade-batch', methods=['POST'])
def api_grade_batch():
    """
    批量判题API（通过JSON提交答案）。

    接收JSON格式的题目和答案数据。

    请求体：
        {
            "questions": [{"operand1": 3, "operand2": 5, "operator": "+"}, ...],
            "answers": [8, 12, ...]
        }

    返回：
        JSON: 评分结果
    """
    try:
        data = request.get_json()

        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        questions_data = data.get('questions', [])
        user_answers = data.get('answers', [])

        if not questions_data:
            return jsonify({'success': False, 'error': '题目数据为空'}), 400
        if not user_answers:
            return jsonify({'success': False, 'error': '答案数据为空'}), 400
        if len(questions_data) != len(user_answers):
            return jsonify({
                'success': False,
                'error': f'题目数量({len(questions_data)})与答案数量({len(user_answers)})不匹配'
            }), 400

        # 重建Question对象
        questions = []
        for qd in questions_data:
            q = Question(
                operand1=qd['operand1'],
                operand2=qd['operand2'],
                operator=qd['operator']
            )
            questions.append(q)

        # 判题
        result, answers = grading_service.grade(questions, user_answers)
        saved_path = grading_service.save_result_to_csv(result, app.config['UPLOAD_FOLDER'])

        return jsonify({
            'success': True,
            'result': result.to_dict(),
            'saved_path': saved_path
        })

    except (ValueError, AssertionError, KeyError) as e:
        return jsonify({'success': False, 'error': f'数据错误: {str(e)}'}), 400


@app.route('/api/result/<path:filename>')
def api_view_result(filename):
    """
    查看已保存的结果文件。

    参数：
        filename: 文件名
    """
    try:
        filename = secure_filename(filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)

        if not os.path.exists(filepath):
            return jsonify({'success': False, 'error': '结果文件不存在'}), 404

        return send_file(filepath, mimetype='text/csv')

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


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

@app.errorhandler(413)
def too_large(e):
    """文件过大的错误处理"""
    return jsonify({'success': False, 'error': '文件过大，最大支持16MB'}), 413


@app.errorhandler(404)
def not_found(e):
    """404错误处理"""
    return jsonify({'success': False, 'error': '请求的资源不存在'}), 404


@app.errorhandler(500)
def server_error(e):
    """500错误处理"""
    return jsonify({'success': False, 'error': '服务器内部错误'}), 500


if __name__ == '__main__':
    print("=" * 60)
    print("  实验3：数据处理的软件构造 - 加减法口算练习")
    print("  功能：CSV数据存储 | 自动判题 | 数据验证")
    print("  软件构造要素：表驱动 | 契约式编程 | 防御性编程")
    print("  服务器启动中...")
    print(f"  访问地址: http://127.0.0.1:5003")
    print("=" * 60)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5003)
