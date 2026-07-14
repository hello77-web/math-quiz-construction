# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 应用配置类（重构：引入配置）

重构前：各种常量散落在代码各处（硬编码），如端口号、默认题数等。
重构后：集中到AppConfig配置类，统一管理，便于修改和维护。
"""

import os


class AppConfig:
    """应用配置类

    重构：引入配置对象（Introduce Configuration）
    将硬编码的常量集中管理，替代散落在代码中的魔法数字和字符串。
    支持通过环境变量覆盖默认值，便于生产部署。
    """

    # ============================
    # 服务器配置
    # ============================
    HOST = '127.0.0.1'
    PORT = 5005
    DEBUG = os.environ.get('FLASK_DEBUG', '1') == '1'
    SECRET_KEY = os.environ.get('SECRET_KEY', 'exp5-refactor-dev-key')

    # ============================
    # 练习配置
    # ============================
    DEFAULT_QUESTION_COUNT = 20
    MAX_QUESTION_COUNT = 200
    MIN_QUESTION_COUNT = 1
    QUESTIONS_PER_ROW = 5

    # ============================
    # 数值范围
    # ============================
    OPERAND_MIN = 0
    OPERAND_MAX = 100

    # ============================
    # 文件路径
    # ============================
    OUTPUT_DIR = 'data'
    CSV_ENCODING = 'utf-8-sig'

    # ============================
    # 默认运算类型
    # ============================
    DEFAULT_OPERATION_TYPE = 'mix'

    def get_flask_config(self) -> dict:
        """获取Flask应用配置"""
        return {
            'SECRET_KEY': self.SECRET_KEY,
            'DEBUG': self.DEBUG,
        }

    def get_server_url(self) -> str:
        """获取服务器访问URL"""
        return f"http://{self.HOST}:{self.PORT}"
