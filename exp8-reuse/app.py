# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - Flask Web应用

路由设计：
    页面路由：
        /          首页（功能导航）
        /export    导出页面（选择格式，点击导出）
        /practice  在线练习页面
        /mobile    移动端练习页面（响应式设计）
        /charts    图表展示页面

    API路由：
        /api/exercise    获取练习题（通过适配器适配为Web/Mobile格式）
        /api/export      导出文件（通过工厂方法创建导出器）
        /api/grade       批改答案
        /api/charts      获取图表数据

端口：5008
"""

import os
import sys
import time

# 确保 src 在 Python 路径中
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template, jsonify, request, send_file
from werkzeug.utils import secure_filename

from src.service.exercise_service import ExerciseService
from src.service.grading_service import GradingService
from src.factory.exporter_factory import ExporterFactory
from src.adapter.web_exercise_adapter import WebExerciseAdapter
from src.adapter.mobile_exercise_adapter import MobileExerciseAdapter
from src.model.question import Question
from src.model.exercise import Exercise

# ============================
# 创建Flask应用
# ============================
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp8-reuse-dev-key')

# 创建服务实例
exercise_service = ExerciseService()
grading_service = GradingService()

# 导出文件存放目录
EXPORT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exports')
os.makedirs(EXPORT_DIR, exist_ok=True)


# ============================
# 页面路由
# ============================

@app.route('/')
def index():
    """首页：功能导航"""
    formats = ExporterFactory.get_supported_formats()
    return render_template('index.html', formats=formats)


@app.route('/export')
def export_page():
    """导出页面"""
    formats = ExporterFactory.get_supported_formats()
    types = exercise_service.get_available_types()
    return render_template('export.html', formats=formats, types=types)


@app.route('/practice')
def practice():
    """在线练习页面"""
    types = exercise_service.get_available_types()
    return render_template('practice.html', types=types)


@app.route('/mobile')
def mobile():
    """移动端练习页面（响应式设计）"""
    types = exercise_service.get_available_types()
    return render_template('mobile.html', types=types)


@app.route('/charts')
def charts():
    """图表展示页面"""
    return render_template('charts.html')


# ============================
# API 路由 - 练习题获取（通过适配器）
# ============================

@app.route('/api/exercise', methods=['GET'])
def api_get_exercise():
    """获取练习题（通过适配器适配为目标格式）

    查询参数：
        type: 练习类型（addition/subtraction/mixed）
        count: 题目数量
        platform: 目标平台（web/mobile），默认web
    """
    try:
        count = request.args.get('count', 10, type=int)
        exercise_type = request.args.get('type', 'mixed', type=str)
        platform = request.args.get('platform', 'web', type=str)

        # 生成练习题
        exercise = exercise_service.generate_exercise(count=count, exercise_type=exercise_type)

        # 通过适配器模式适配为目标格式
        if platform == 'mobile':
            adapter = MobileExerciseAdapter(exercise)
        else:
            adapter = WebExerciseAdapter(exercise)

        data = adapter.adapt()
        return jsonify({'success': True, 'data': data})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400


@app.route('/api/grade', methods=['POST'])
def api_grade():
    """批改答案"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        questions_data = data.get('questions', [])
        user_answers = data.get('answers', [])

        if not questions_data or not user_answers:
            return jsonify({'success': False, 'error': '题目或答案数据为空'}), 400
        if len(questions_data) != len(user_answers):
            return jsonify({'success': False, 'error': '题目与答案数量不匹配'}), 400

        # 构建Question对象
        questions = []
        for qd in questions_data:
            q = Question(
                operand1=qd['operand1'],
                operand2=qd['operand2'],
                operator=qd['operator'],
                answer=qd.get('answer')
            )
            questions.append(q)

        # 批改
        result, answers = grading_service.grade(questions, user_answers)

        return jsonify({
            'success': True,
            'result': result.to_dict()
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================
# API 路由 - 导出（通过工厂方法）
# ============================

@app.route('/api/export', methods=['POST'])
def api_export():
    """导出文件（通过工厂方法模式创建导出器）

    请求体：
        {
            'format': 'word'/'csv'/'html',
            'type': 'addition'/'subtraction'/'mixed',
            'count': 10
        }
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'error': '请求体为空'}), 400

        format_name = data.get('format', 'word')
        exercise_type = data.get('type', 'mixed')
        count = data.get('count', 10)

        # 生成练习题
        exercise = exercise_service.generate_exercise(count=count, exercise_type=exercise_type)

        # 工厂方法模式：根据格式创建导出器
        exporter = ExporterFactory.create_exporter(format_name)

        # 生成文件名和路径
        timestamp = time.strftime('%Y%m%d_%H%M%S')
        filename = f"exercise_{exercise_type}_{count}_{timestamp}{exporter.get_file_extension()}"
        filepath = os.path.join(EXPORT_DIR, filename)

        # 执行导出
        saved_path = exporter.export(exercise, filepath)

        return jsonify({
            'success': True,
            'message': f'导出成功：{filename}',
            'filename': filename,
            'format': format_name,
            'download_url': f'/api/download/{filename}'
        })
    except ValueError as e:
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/download/<filename>')
def api_download(filename: str):
    """下载导出的文件"""
    # 安全处理：防止路径遍历攻击
    safe_filename = secure_filename(filename)
    if not safe_filename or safe_filename != filename:
        return jsonify({'success': False, 'error': '无效的文件名'}), 400
    filepath = os.path.join(EXPORT_DIR, safe_filename)
    if not os.path.exists(filepath):
        return jsonify({'success': False, 'error': '文件不存在'}), 404
    return send_file(filepath, as_attachment=True, download_name=safe_filename)


# ============================
# API 路由 - 图表数据
# ============================

@app.route('/api/charts', methods=['GET'])
def api_charts():
    """获取图表数据

    生成模拟的练习统计数据，供前端Canvas绘制柱状图和饼图。
    """
    # 模拟各题正确率数据
    question_labels = [f"第{i+1}题" for i in range(10)]
    accuracy_data = [95, 88, 76, 92, 65, 81, 70, 85, 58, 90]

    # 整体正确率（饼图）
    correct = 78
    wrong = 22

    # 运算类型对比
    operator_data = [
        {'label': '加法', 'accuracy': 85, 'color': '#667eea'},
        {'label': '减法', 'accuracy': 71, 'color': '#764ba2'}
    ]

    return jsonify({
        'success': True,
        'bar_chart': {
            'title': '各题正确率',
            'labels': question_labels,
            'data': accuracy_data
        },
        'pie_chart': {
            'title': '整体正确率',
            'correct': correct,
            'wrong': wrong
        },
        'operator_comparison': operator_data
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
# 入口
# ============================

def main():
    print("=" * 60)
    print("  实验8：基于复用的软件构造 - 加减法口算练习")
    print("  设计模式：工厂方法模式 | 适配器模式")
    print("  框架：Flask | 导出：python-docx | 图表：Canvas")
    print("  服务器启动中...")
    print("  访问地址: http://127.0.0.1:5008")
    print("=" * 60)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5008)


if __name__ == '__main__':
    main()
