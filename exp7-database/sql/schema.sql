-- ============================================================
-- 实验7：应用数据库 - 数据物理设计（SQLite建表SQL）
-- ============================================================
-- 数据库：SQLite3
-- 字符编码：UTF-8
-- 外键约束：PRAGMA foreign_keys = ON
-- ============================================================

-- 开启外键约束
PRAGMA foreign_keys = ON;

-- ============================================================
-- 1. 学生表 students
-- 数据字典：
--   id          INTEGER  主键，自增
--   name        TEXT     学生姓名，非空
--   class_name  TEXT     班级名称
--   created_at  TEXT     注册时间，非空
-- ============================================================
CREATE TABLE IF NOT EXISTS students (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL,
    class_name  TEXT    DEFAULT '',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- ============================================================
-- 2. 题目表 questions
-- 数据字典：
--   id          INTEGER  主键，自增
--   operand1    INTEGER  操作数1，非空
--   operand2    INTEGER  操作数2，非空
--   operator    TEXT     运算符（'+'或'-'），非空
--   answer      INTEGER  正确答案，非空
--   difficulty  TEXT     难度等级（easy/medium/hard），默认medium
-- ============================================================
CREATE TABLE IF NOT EXISTS questions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    operand1    INTEGER NOT NULL,
    operand2    INTEGER NOT NULL,
    operator    TEXT    NOT NULL CHECK (operator IN ('+', '-')),
    answer      INTEGER NOT NULL,
    difficulty  TEXT    DEFAULT 'medium' CHECK (difficulty IN ('easy', 'medium', 'hard'))
);

-- ============================================================
-- 3. 练习卷表 exercises
-- 数据字典：
--   id          INTEGER  主键，自增
--   name        TEXT     练习名称
--   type        TEXT     类型（addition/subtraction/mixed），非空
--   created_at  TEXT     创建时间，非空
-- ============================================================
CREATE TABLE IF NOT EXISTS exercises (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    DEFAULT '',
    type        TEXT    NOT NULL CHECK (type IN ('addition', 'subtraction', 'mixed')),
    created_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
);

-- ============================================================
-- 4. 练习-题目关联表 exercise_questions（多对多）
-- 数据字典：
--   exercise_id  INTEGER  外键 -> exercises(id)
--   question_id  INTEGER  外键 -> questions(id)
--   联合主键 (exercise_id, question_id)
-- ============================================================
CREATE TABLE IF NOT EXISTS exercise_questions (
    exercise_id  INTEGER NOT NULL,
    question_id  INTEGER NOT NULL,
    PRIMARY KEY (exercise_id, question_id),
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

-- ============================================================
-- 5. 答题记录表 answers
-- 数据字典：
--   id            INTEGER  主键，自增
--   student_id    INTEGER  外键 -> students(id)
--   question_id   INTEGER  外键 -> questions(id)
--   user_answer   INTEGER  学生作答
--   is_correct    INTEGER  是否正确（0/1）
--   answered_at   TEXT     答题时间
-- ============================================================
CREATE TABLE IF NOT EXISTS answers (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    question_id   INTEGER NOT NULL,
    user_answer   INTEGER NOT NULL,
    is_correct    INTEGER NOT NULL CHECK (is_correct IN (0, 1)),
    answered_at   TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (question_id) REFERENCES questions(id) ON DELETE CASCADE
);

-- ============================================================
-- 6. 练习结果表 results
-- 数据字典：
--   id            INTEGER  主键，自增
--   student_id    INTEGER  外键 -> students(id)
--   exercise_id   INTEGER  外键 -> exercises(id)
--   score         REAL     得分（0-100）
--   total         INTEGER  总题数
--   completed_at  TEXT     完成时间
-- ============================================================
CREATE TABLE IF NOT EXISTS results (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id    INTEGER NOT NULL,
    exercise_id   INTEGER,
    score         REAL    NOT NULL,
    total         INTEGER NOT NULL,
    completed_at  TEXT    NOT NULL DEFAULT (datetime('now', 'localtime')),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE,
    FOREIGN KEY (exercise_id) REFERENCES exercises(id) ON DELETE SET NULL
);

-- ============================================================
-- 索引：加速常用查询
-- ============================================================
CREATE INDEX IF NOT EXISTS idx_answers_student ON answers(student_id);
CREATE INDEX IF NOT EXISTS idx_answers_question ON answers(question_id);
CREATE INDEX IF NOT EXISTS idx_results_student ON results(student_id);
CREATE INDEX IF NOT EXISTS idx_questions_operator ON questions(operator);
