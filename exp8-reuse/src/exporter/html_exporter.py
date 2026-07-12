# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - HTML导出器

将练习题导出为独立的HTML文件，可直接在浏览器中打开查看。
"""

import os
from .exercise_exporter import ExerciseExporter
from ..model.exercise import Exercise


class HtmlExporter(ExerciseExporter):
    """HTML格式导出器"""

    def export(self, exercise: Exercise, file_path: str) -> str:
        """将练习题导出为HTML文件

        Args:
            exercise: 练习题集合
            file_path: 输出文件路径
        Returns:
            实际保存的文件路径
        """
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)

        # 构建题目HTML
        questions_html = ""
        for i, question in enumerate(exercise, 1):
            questions_html += f"""
            <tr>
                <td class="num">{i}</td>
                <td class="question">{question.operand1} {question.operator} {question.operand2} = </td>
            </tr>"""

        # 构建答案HTML
        answers_html = ""
        for i, question in enumerate(exercise, 1):
            answers_html += f"""
            <tr>
                <td class="num">{i}</td>
                <td class="answer">{question.answer}</td>
            </tr>"""

        html_content = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>口算练习题</title>
    <style>
        body {{
            font-family: 'Microsoft YaHei', sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 40px 20px;
            background: #f5f5f5;
        }}
        h1 {{
            text-align: center;
            color: #333;
            margin-bottom: 10px;
        }}
        .info {{
            text-align: center;
            color: #666;
            margin-bottom: 30px;
            font-size: 14px;
        }}
        h2 {{
            color: #667eea;
            border-bottom: 2px solid #667eea;
            padding-bottom: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 30px;
            background: #fff;
            box-shadow: 0 2px 8px rgba(0,0,0,0.06);
            border-radius: 8px;
            overflow: hidden;
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid #eee;
        }}
        th {{
            background: #667eea;
            color: #fff;
        }}
        .num {{
            width: 60px;
            color: #999;
            text-align: center;
        }}
        .question {{
            font-size: 18px;
            font-family: 'Courier New', monospace;
        }}
        .answer {{
            font-size: 18px;
            font-weight: 600;
            color: #667eea;
        }}
    </style>
</head>
<body>
    <h1>口算练习题</h1>
    <div class="info">
        类型：{exercise.type} | 题数：{exercise.count} |
        加法：{exercise.add_count} | 减法：{exercise.sub_count}
    </div>

    <h2>一、题目</h2>
    <table>
        <thead><tr><th>序号</th><th>题目</th></tr></thead>
        <tbody>{questions_html}
        </tbody>
    </table>

    <h2>二、答案</h2>
    <table>
        <thead><tr><th>序号</th><th>正确答案</th></tr></thead>
        <tbody>{answers_html}
        </tbody>
    </table>
</body>
</html>"""

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        return file_path

    def get_format(self) -> str:
        return 'html'

    def get_file_extension(self) -> str:
        return '.html'
