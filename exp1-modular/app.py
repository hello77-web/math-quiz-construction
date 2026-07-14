# -*- coding: utf-8 -*-
"""
实验1：模块化软件构造 - Flask Web应用入口

本文件是Web应用的入口点，使用Flask框架提供Web服务。
将题目生成和格式化功能通过API暴露给前端页面。
"""

from flask import Flask, render_template, jsonify, request
from src.question_generator import generate_exercise
import os

# 创建Flask应用实例
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'exp1-modular-dev-key')


@app.route('/')
def index():
    """首页路由，渲染主页面"""
    return render_template('index.html')


@app.route('/api/generate')
def api_generate():
    """
    题目生成API接口。

    接口参数：
        count (int): 题目数量，默认50
        show_answer (int): 是否显示答案，0或1，默认0

    返回：
        JSON: {
            'questions': list[dict],  # 题目列表
            'count': int              # 实际题目数量
        }
    """
    # 获取请求参数
    count = request.args.get('count', 50, type=int)
    show_answer = request.args.get('show_answer', 0, type=int)

    # 限制题目数量范围
    count = max(1, min(count, 200))

    # 生成题目
    questions = generate_exercise(count=count)

    # 根据参数决定是否返回答案
    result = []
    for q in questions:
        item = {
            'operand1': q['operand1'],
            'operand2': q['operand2'],
            'operator': q['operator'],
        }
        if show_answer:
            item['answer'] = q['answer']
        result.append(item)

    return jsonify({
        'questions': result,
        'count': len(result)
    })


if __name__ == '__main__':
    # 实验1使用5001端口
    print("=" * 50)
    print("  实验1：模块化软件构造 - 加减法口算练习")
    print("  服务器启动中...")
    print(f"  访问地址: http://127.0.0.1:5001")
    print("=" * 50)
    app.run(debug=os.environ.get('FLASK_DEBUG', '1') == '1', host='127.0.0.1', port=5001)
