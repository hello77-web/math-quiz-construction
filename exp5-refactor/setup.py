# -*- coding: utf-8 -*-
"""
实验5：软件重构与交付 - 打包安装脚本

安装方式：
    pip install -e .          # 开发模式安装
    pip install .             # 正式安装
    python setup.py install   # 传统安装方式
"""

from setuptools import setup, find_packages

setup(
    name="math-quiz-exp5",
    version="1.0.0",
    description="加减法口算练习 - 实验5：软件重构与交付",
    author="软件构造课程",
    python_requires=">=3.8",
    packages=find_packages(),
    py_modules=["app"],
    install_requires=[
        "flask>=2.0.0",
    ],
    entry_points={
        "console_scripts": [
            "math-quiz=app:main",
        ],
    },
    include_package_data=True,
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
    ],
)
