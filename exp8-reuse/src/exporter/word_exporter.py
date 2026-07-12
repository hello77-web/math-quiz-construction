# -*- coding: utf-8 -*-
"""
实验8：基于复用的软件构造 - Word导出器

使用 python-docx 库将练习题导出为 Word（.docx）格式。
包含标题、题目表格、答案页。
"""

import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from .exercise_exporter import ExerciseExporter
from ..model.exercise import Exercise


class WordExporter(ExerciseExporter):
    """Word格式导出器

    使用 python-docx 生成 .docx 文件，包含：
    - 标题（练习名称、类型、题数）
    - 题目表格（序号 + 算式）
    - 答案页（序号 + 答案）
    """

    def export(self, exercise: Exercise, file_path: str) -> str:
        """将练习题导出为Word文档

        Args:
            exercise: 练习题集合
            file_path: 输出文件路径
        Returns:
            实际保存的文件路径
        """
        doc = Document()

        # 设置默认字体
        style = doc.styles['Normal']
        font = style.font
        font.name = '宋体'
        font.size = Pt(12)

        # ============================
        # 1. 标题
        # ============================
        title = doc.add_heading('口算练习题', level=0)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # 练习信息
        info = doc.add_paragraph()
        info.alignment = WD_ALIGN_PARAGRAPH.CENTER
        info.add_run(f'类型：{exercise.type}  |  题数：{exercise.count}  '
                     f'加法：{exercise.add_count}  减法：{exercise.sub_count}')
        doc.add_paragraph('')

        # ============================
        # 2. 题目表格
        # ============================
        doc.add_heading('一、题目', level=1)

        table = doc.add_table(rows=1, cols=2)
        table.style = 'Table Grid'
        table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 表头
        header_cells = table.rows[0].cells
        header_cells[0].text = '序号'
        header_cells[1].text = '题目'

        # 题目行
        for i, question in enumerate(exercise, 1):
            row_cells = table.add_row().cells
            row_cells[0].text = str(i)
            row_cells[1].text = question.to_question_expression()

        doc.add_page_break()

        # ============================
        # 3. 答案页
        # ============================
        doc.add_heading('二、答案', level=1)

        answer_table = doc.add_table(rows=1, cols=2)
        answer_table.style = 'Table Grid'
        answer_table.alignment = WD_TABLE_ALIGNMENT.CENTER

        # 表头
        ans_header = answer_table.rows[0].cells
        ans_header[0].text = '序号'
        ans_header[1].text = '正确答案'

        # 答案行
        for i, question in enumerate(exercise, 1):
            row_cells = answer_table.add_row().cells
            row_cells[0].text = str(i)
            row_cells[1].text = str(question.answer)

        # 保存文件
        doc.save(file_path)
        return file_path

    def get_format(self) -> str:
        return 'word'

    def get_file_extension(self) -> str:
        return '.docx'
