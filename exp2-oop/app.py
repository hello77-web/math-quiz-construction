# -*- coding: utf-8 -*-
"""
实验2：面向对象的软件构造 - Flask Web应用入口

本文件是Web应用的入口点，体现了依赖注入和面向对象设计思想。
通过构造函数注入策略对象，实现依赖反转。

运行端口：5002
"""

from flask import Flask, render_template, jsonify, request
from src.strategy import AdditionStrategy, SubtractionStrategy
from src.generator import ExerciseGenerator
from src.view import ExercisePrinter
import os

# ============================
# 依赖注入（Dependency Injection）
# ============================

# 创建运算策略实例
addition_strategy = AdditionStrategy()
subtraction_strategy = SubtractionStrategy()

# 将策略注入生成器
# 体现了依赖倒转原则：生成器依赖抽象策略接口，而非具体实现
exercise_generator = ExerciseGenerator([addition_strategy, subtraction_strategy])

# 创建打印视图实例
exercise_printer = ExercisePrinter()

# 创建Flask应用实例
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp2-oop-dev-key')


@app.route('/')
def index():
    """首页路由，渲染主页面"""
    return render_template('index.html')


@app.route('/api/generate')
def api_generate():
    """
    题目生成API接口。

    接口参数：
        count (int): 题目数量，默认50，范围1-200
        show_answer (int): 是否显示答案，0或1，默认0

    返回：
        JSON: {
            'questions': list[list[dict]],  # 题目二维数组（每行5题）
            'count': int,                    # 实际题目数量
            'add_count': int,                # 加法题数量
            'sub_count': int                 # 减法题数量
        }

    设计说明：
        使用了依赖注入的生成器和打印器，体现了面向对象的设计原则。
    """
    count = request.args.get('count', 50, type=int)
    show_answer = request.args.get('show_answer', 0, type=int)

    # 限制题目数量范围
    count = max(1, min(count, 200))

    # 使用生成器生成练习题
    exercise = exercise_generator.generate(count=count)

    # 使用打印器格式化为JSON
    questions = exercise_printer.format_as_json(exercise, show_answer=bool(show_answer))

    return jsonify({
        'questions': questions,
        'count': exercise.count,
        'add_count': exercise.add_count,
        'sub_count': exercise.sub_count,
        'strategies': exercise_generator.strategy_names
    })


if __name__ == '__main__':
    # 实验2使用5002端口
    print("=" * 50)
    print("  实验2：面向对象的软件构造 - 加减法口算练习")
    print("  设计模式：策略模式 + 迭代器模式")
    print(f"  使用策略：{exercise_generator.strategy_names}")
    print("  服务器启动中...")
    print(f"  访问地址: http://127.0.0.1:5002")
    print("=" * 50)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5002)
