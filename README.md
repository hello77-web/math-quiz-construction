# 软件构造加减法口算练习 - Python + Web 版

> 王岩（学号 20233071，班级 23040301）
> 技术栈：Python 3.13 + Flask + HTML/CSS/JavaScript

## 项目简介

本项目是"软件构造"课程的加减法口算练习题系统，包含 8 个递进式实验。每个实验在前一个实验基础上扩展，体现软件构造的核心概念。全部使用 Python 后端 + HTML/CSS/JS 前端实现，无需 Java 环境。

## 快速开始

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 进入任意实验目录运行
cd exp1-modular
python app.py

# 3. 浏览器自动打开 http://127.0.0.1:5001
```

或双击各实验目录下的 `run.bat` 一键启动。

## 实验列表

| 实验 | 目录 | 端口 | 核心内容 |
|------|------|------|---------|
| 1 | exp1-modular | 5001 | 模块化编程（函数分解、单一职责） |
| 2 | exp2-oop | 5002 | 面向对象（策略模式、迭代器模式、SOLID） |
| 3 | exp3-data | 5003 | 数据处理（CSV、正则、防御性编程、契约式） |
| 4 | exp4-ui | 5004 | 用户交互（Web菜单、状态机、AJAX交互） |
| 5 | exp5-refactor | 5005 | 软件重构（接口、工厂、参数对象、TDD、打包） |
| 6 | exp6-gui | 5006 | GUI构造（观察者模式、事件驱动、Canvas图表） |
| 7 | exp7-database | 5007 | 应用数据库（SQLite、DAO、E-R模型、统计分析） |
| 8 | exp8-reuse | 5008 | 基于复用（Word导出、图表、Web、移动端、工厂+适配器） |

## 技术选型说明

| 技术 | 用途 | 选择原因 |
|------|------|---------|
| Python 3.13 | 后端逻辑 | 语法简洁，OOP完整支持，内置sqlite3 |
| Flask | Web框架 | 轻量级，MVC清晰，适合教学 |
| HTML5/CSS3 | 前端界面 | 无需编译，浏览器直接运行 |
| JavaScript ES6+ | 前端逻辑 | 事件驱动、观察者模式原生支持 |
| Canvas API | 图表绘制 | 无需第三方库，自绘柱状图和饼图 |
| sqlite3 | 数据库 | Python内置，零配置 |
| python-docx | Word导出 | 纯Python生成.docx文件 |

## 项目结构

```
math-quiz-web/
├── README.md              # 本文件
├── 答辩指南.md             # 69项检查要点答辩话术
├── 上传指南.md             # Gitee/GitHub 推送步骤
├── requirements.txt       # Python依赖
├── .gitignore
├── exp1-modular/          # 11 files (5 py, 1 html, 1 css, 1 js)
├── exp2-oop/              # 20 files (14 py, 1 html, 1 css, 1 js)
├── exp3-data/             # 29 files (22 py, 1 html, 1 css, 1 js)
├── exp4-ui/               # 37 files (25 py, 5 html, 1 css, 3 js)
├── exp5-refactor/         # 47 files (35 py, 4 html, 1 css, 3 js)
├── exp6-gui/              # 32 files (21 py, 1 html, 1 css, 6 js)
├── exp7-database/         # 39 files (25 py, 5 html, 1 css, 3 js, 2 sql)
└── exp8-reuse/            # 43 files (27 py, 6 html, 2 css, 4 js)
```

共 **260 个文件**，其中 Python 源文件 174 个，HTML 模板 24 个，JS 文件 22 个。

## 测试

```bash
# 在任意实验目录下运行测试
python -m unittest discover -s tests -v
```

各实验测试数量：exp1(19) + exp2(42) + exp3(45) + exp4(32) + exp5(21) + exp6(13) + exp7(13) + exp8(20) = **205 个测试用例**。
