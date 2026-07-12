# 实验1：模块化软件构造 — 加减法口算练习

## 项目说明

本项目是"软件构造"课程的实验1，采用**模块化编程思想**实现一个100以内加减法口算练习Web应用。

核心特点：
- 使用**函数分解**实现模块化编程，每个函数承担**单一职责**
- 清晰的**项目文件结构**，代码分离到不同模块
- 完整的**单元测试**，覆盖边界值
- 通过**Flask Web框架**提供交互式前端界面

## 功能描述

1. 生成100以内的加减法口算题（可自定义数量）
2. 加法算式的和不超过100，减法算式的差不小于0
3. 无重复算式（加法考虑交换律）
4. 每行显示5个算式，整齐排列
5. Web页面展示，可切换显示/隐藏答案
6. 显示加法/减法数量统计

## 文件结构

```
exp1-modular/
├── app.py                        # Flask Web应用入口（路由、API）
├── src/
│   ├── __init__.py               # 包初始化
│   ├── question_generator.py     # 题目生成器模块
│   └── exercise_printer.py       # 格式化打印器模块
├── templates/
│   └── index.html                # Web页面模板
├── static/
│   ├── css/style.css             # 样式表（现代化UI）
│   └── js/main.js                # 前端交互脚本
├── tests/
│   └── test_generator.py         # unittest单元测试
├── run.bat                       # Windows一键运行脚本
└── .gitignore                    # Git忽略规则
```

## 模块设计说明

### 1. question_generator.py（题目生成器）

采用函数分解的模块化设计：

| 函数 | 职责 |
|------|------|
| `generate_question()` | 生成单道口算题，返回dict |
| `generate_exercise(count=50)` | 生成一套无重复练习题 |
| `is_duplicate(question, existing)` | 检查题目是否重复 |
| `ensure_no_duplicates(questions)` | 确保题目列表无重复 |

### 2. exercise_printer.py（格式化打印器）

| 函数 | 职责 |
|------|------|
| `format_exercise(questions, show_answer=False)` | 格式化为文本（每行5题） |
| `format_as_html(questions, show_answer=False)` | 格式化为HTML数据结构 |

### 3. app.py（Web应用入口）

Flask路由：
- `GET /` — 渲染主页面
- `GET /api/generate?count=50&show_answer=0` — 生成题目JSON API

## 运行方法

### 方式一：使用运行脚本（Windows）

双击 `run.bat` 即可启动服务器并自动打开浏览器。

### 方式二：手动运行

```bash
cd exp1-modular
python app.py
```

然后在浏览器中访问：**http://127.0.0.1:5001**

### 方式三：运行单元测试

```bash
cd exp1-modular
python -m pytest tests/test_generator.py -v
```

或使用unittest：

```bash
cd exp1-modular
python -m unittest tests.test_generator -v
```

## 测试说明

单元测试覆盖以下方面：

| 测试类别 | 测试内容 |
|----------|----------|
| 结构测试 | 生成题目包含所有必需字段 |
| 加法约束 | 加法结果不超过100 |
| 减法约束 | 减法结果不小于0 |
| 答案正确性 | 答案计算正确 |
| 去重测试 | 加法（考虑交换律）、减法去重 |
| 数量测试 | 生成指定数量题目 |
| 边界值测试 | 0+0、100+0、50-50、0-0等极端情况 |
| 格式化测试 | 文本和HTML格式输出正确 |

## 技术栈

- **后端**: Python 3.x + Flask
- **前端**: HTML5 + CSS3 + JavaScript (Fetch API)
- **测试**: unittest
- **端口**: 5001
