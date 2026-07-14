# -*- coding: utf-8 -*-
"""
实验7：应用数据库 - Flask Web应用

路由设计：
    页面路由：
        /            首页（学生注册/登录 + 功能导航）
        /practice    在线练习页面
        /statistics  统计分析页面
        /students    学生管理页面

    API路由：
        /api/students              GET  获取学生列表
        /api/students/register     POST 注册学生
        /api/students/<id>         DELETE 删除学生
        /api/questions             GET  获取练习题
        /api/submit                POST 提交答案（存入数据库）
        /api/statistics/error-rate  GET 错题率统计
        /api/statistics/ranking    GET 成绩排名
        /api/statistics/operator   GET 运算类型正确率
        /api/statistics/class      GET 班级统计
        /api/statistics/overview   GET 系统概览

端口：5007
"""

import os
import sys

# 确保 src 在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify, request

from src.database.db_connection import DatabaseConnection
from src.database.db_initializer import DatabaseInitializer
from src.database.student_dao import StudentDAO
from src.database.question_dao import QuestionDAO
from src.database.answer_dao import AnswerDAO
from src.database.result_dao import ResultDAO
from src.service.exercise_service import ExerciseService
from src.service.grading_service import GradingService
from src.service.statistics_service import StatisticsService
from src.model.question import Question
from src.model.exercise import Exercise

# ============================
# 创建Flask应用并初始化数据库
# ============================
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp7-database-dev-key')

# 初始化数据库（建表 + 示例数据）
# 支持通过环境变量 QUIZ_DB_PATH 自定义数据库路径
db_path = os.environ.get('QUIZ_DB_PATH',
                         os.path.join(os.path.dirname(os.path.abspath(__file__)), 'quiz.db'))
db = DatabaseConnection(db_path)
initializer = DatabaseInitializer()
initializer.initialize(insert_sample_data=True)

# 创建服务实例
exercise_service = ExerciseService()
grading_service = GradingService()
statistics_service = StatisticsService()
student_dao = StudentDAO()
question_dao = QuestionDAO()
answer_dao = AnswerDAO()
result_dao = ResultDAO()


# ============================
# 页面路由
# ============================

@app.route('/')
def index():
    """首页：学生注册/登录 + 功能导航"""
    students = student_dao.find_all()
    overview = statistics_service.get_overview()
    return render_template('index.html', students=students, overview=overview)


@app.route('/practice')
def practice():
    """在线练习页面"""
    students = student_dao.find_all()
    types = exercise_service.get_available_types()
    return render_template('practice.html', students=students, types=types)


@app.route('/statistics')
def statistics():
    """统计分析页面"""
    return render_template('statistics.html')


@app.route('/students')
def students():
    """学生管理页面"""
    all_students = student_dao.find_all()
    return render_template('students.html', students=all_students)


# ============================
# API 路由 - 学生管理
# ============================

@app.route('/api/students', methods=['GET'])
def api_get_students():
    """获取学生列表"""
    students = student_dao.find_all()
    return jsonify({'success': True, 'students': students})


@app.route('/api/students/register', methods=['POST'])
def api_register_student():
    """注册学生"""
    data = request.get_json()
    if not data or not data.get('name'):
        return jsonify({'success': False, 'error': '姓名不能为空'}), 400
    name = data['name'].strip()
    class_name = data.get('class_name', '').strip()
    try:
        student_id = student_dao.insert(name, class_name)
        return jsonify({'success': True, 'student_id': student_id, 'message': f'学生{name}注册成功'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/students/<int:student_id>', methods=['DELETE'])
def api_delete_student(student_id: int):
    """删除学生"""
    try:
        student_dao.delete_by_id(student_id)
        return jsonify({'success': True, 'message': '删除成功'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/students/<int:student_id>/stats', methods=['GET'])
def api_student_stats(student_id: int):
    """获取学生使用记录统计"""
    stats = student_dao.get_student_stats(student_id)
    if stats is None:
        return jsonify({'success': False, 'error': '学生不存在'}), 404
    wrong_answers = answer_dao.find_wrong_by_student(student_id)
    trend = result_dao.find_trend_by_student(student_id)
    return jsonify({
        'success': True,
        'stats': stats,
        'wrong_answers': wrong_answers,
        'trend': trend
    })


# ============================
# API 路由 - 练习和提交
# ============================

@app.route('/api/questions', methods=['GET'])
def api_get_questions():
    """获取练习题"""
    try:
        count = request.args.get('count', 10, type=int)
        exercise_type = request.args.get('type', 'mixed', type=str)

        # 输入校验：限制题目数量范围
        count = max(1, min(count, 200))

        exercise = exercise_service.generate_exercise(
            count=count,
            exercise_type=exercise_type,
            use_db=True
        )

        # 将题目保存到数据库（确保有ID）
        question_ids = exercise_service.save_questions_to_db(exercise.get_all())
        questions_data = exercise.to_display_list()
        for q_data, qid in zip(questions_data, question_ids):
            q_data['id'] = qid

        return jsonify({
            'success': True,
            'questions': questions_data,
            'count': exercise.count,
            'type': exercise_type,
            'type_name': exercise_service.get_type_name(exercise_type)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/submit', methods=['POST'])
def api_submit():
    """提交答案并存入数据库"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        student_id = data.get('student_id')
        questions_data = data.get('questions', [])
        user_answers = data.get('answers', [])

        if not student_id:
            return jsonify({'success': False, 'error': '缺少student_id'}), 400
        if not questions_data or not user_answers:
            return jsonify({'success': False, 'error': '题目或答案数据为空'}), 400
        if len(questions_data) != len(user_answers):
            return jsonify({'success': False, 'error': '题目与答案数量不匹配'}), 400

        # 构建Question对象列表
        questions = []
        for qd in questions_data:
            q = Question(
                operand1=qd['operand1'],
                operand2=qd['operand2'],
                operator=qd['operator'],
                answer=qd.get('answer'),
                question_id=qd.get('id')
            )
            questions.append(q)

        # 批改
        result, answers = grading_service.grade(questions, user_answers)

        # 存入数据库
        grading_service.save_to_database(
            student_id=student_id,
            exercise_id=None,
            questions=questions,
            answers=answers,
            result=result
        )

        return jsonify({
            'success': True,
            'result': result.to_dict(),
            'message': f'答题完成！得分：{result.score}分'
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================
# API 路由 - 统计分析
# ============================

@app.route('/api/statistics/overview', methods=['GET'])
def api_stats_overview():
    """系统概览统计"""
    return jsonify({'success': True, 'overview': statistics_service.get_overview()})


@app.route('/api/statistics/error-rate', methods=['GET'])
def api_stats_error_rate():
    """错题率统计API"""
    limit = request.args.get('limit', 10, type=int)
    limit = max(1, min(limit, 100))
    data = statistics_service.get_high_error_questions(limit)
    return jsonify({'success': True, 'data': data})


@app.route('/api/statistics/ranking', methods=['GET'])
def api_stats_ranking():
    """成绩排名API"""
    limit = request.args.get('limit', 20, type=int)
    limit = max(1, min(limit, 100))
    data = statistics_service.get_student_ranking(limit)
    return jsonify({'success': True, 'data': data})


@app.route('/api/statistics/operator', methods=['GET'])
def api_stats_operator():
    """运算类型正确率API"""
    data = statistics_service.get_operator_accuracy()
    return jsonify({'success': True, 'data': data})


@app.route('/api/statistics/class', methods=['GET'])
def api_stats_class():
    """班级统计API"""
    data = statistics_service.get_class_stats()
    return jsonify({'success': True, 'data': data})


@app.route('/api/statistics/difficulty', methods=['GET'])
def api_stats_difficulty():
    """难度统计API"""
    data = statistics_service.get_difficulty_stats()
    return jsonify({'success': True, 'data': data})


@app.route('/api/statistics/trend/<int:student_id>', methods=['GET'])
def api_stats_trend(student_id: int):
    """学生成绩趋势API"""
    data = statistics_service.get_student_trend(student_id)
    return jsonify({'success': True, 'data': data})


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
# 入口
# ============================

def main():
    print("=" * 60)
    print("  实验7：应用数据库 - 加减法口算练习")
    print("  特性：SQLite数据库 | DAO模式 | 统计分析")
    print("  服务器启动中...")
    print("  访问地址: http://127.0.0.1:5007")
    print("=" * 60)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5007)


if __name__ == '__main__':
    main()
