-- ============================================================
-- 实验7：应用数据库 - 常用查询SQL（CRUD + 统计分析）
-- ============================================================

-- ==================== 一、CRUD 基本操作 ====================

-- 1. 新增学生
INSERT INTO students (name, class_name) VALUES ('张三', '计算机一班');

-- 2. 查询所有学生
SELECT id, name, class_name, created_at FROM students ORDER BY created_at DESC;

-- 3. 更新学生信息
UPDATE students SET class_name = '计算机二班' WHERE id = 1;

-- 4. 删除学生（级联删除答题记录）
DELETE FROM students WHERE id = 1;

-- 5. 新增题目
INSERT INTO questions (operand1, operand2, operator, answer, difficulty)
VALUES (15, 23, '+', 38, 'easy');

-- 6. 查询所有加法题目
SELECT * FROM questions WHERE operator = '+' ORDER BY id;

-- ==================== 二、统计查询 ====================

-- 7. 错误率最高的题目TOP10（发现普遍存在的问题）
SELECT
    q.id,
    q.operand1, q.operator, q.operand2, q.answer,
    COUNT(a.id) AS total_answers,
    SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) AS wrong_count,
    ROUND(100.0 * SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS error_rate
FROM questions q
JOIN answers a ON a.question_id = q.id
GROUP BY q.id
ORDER BY error_rate DESC, wrong_count DESC
LIMIT 10;

-- 8. 学生成绩排名
SELECT
    s.id, s.name, s.class_name,
    COUNT(r.id) AS exercise_count,
    AVG(r.score) AS avg_score,
    MAX(r.score) AS best_score,
    MIN(r.score) AS worst_score
FROM students s
LEFT JOIN results r ON r.student_id = s.id
GROUP BY s.id
ORDER BY avg_score DESC NULLS LAST;

-- 9. 学生成绩趋势（某学生历次练习得分）
SELECT
    r.id, r.score, r.total, r.completed_at
FROM results r
WHERE r.student_id = ?
ORDER BY r.completed_at ASC;

-- 10. 班级平均分统计
SELECT
    s.class_name,
    COUNT(DISTINCT s.id) AS student_count,
    AVG(r.score) AS avg_score,
    SUM(r.total) AS total_questions
FROM students s
LEFT JOIN results r ON r.student_id = s.id
WHERE s.class_name != ''
GROUP BY s.class_name
ORDER BY avg_score DESC NULLS LAST;

-- 11. 运算类型正确率对比（加法 vs 减法）
SELECT
    q.operator,
    COUNT(a.id) AS total_answers,
    SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS correct_count,
    SUM(CASE WHEN a.is_correct = 0 THEN 1 ELSE 0 END) AS wrong_count,
    ROUND(100.0 * SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS accuracy
FROM answers a
JOIN questions q ON a.question_id = q.id
GROUP BY q.operator;

-- 12. 某学生的错题列表
SELECT
    q.operand1, q.operator, q.operand2, q.answer AS correct_answer,
    a.user_answer, a.answered_at
FROM answers a
JOIN questions q ON a.question_id = q.id
WHERE a.student_id = ? AND a.is_correct = 0
ORDER BY a.answered_at DESC;

-- 13. 练习次数最多的题目
SELECT
    q.id, q.operand1, q.operator, q.operand2,
    COUNT(a.id) AS times_answered
FROM questions q
JOIN answers a ON a.question_id = q.id
GROUP BY q.id
ORDER BY times_answered DESC
LIMIT 10;

-- 14. 按难度统计正确率
SELECT
    q.difficulty,
    COUNT(a.id) AS total,
    SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) AS correct,
    ROUND(100.0 * SUM(CASE WHEN a.is_correct = 1 THEN 1 ELSE 0 END) / COUNT(a.id), 1) AS accuracy
FROM answers a
JOIN questions q ON a.question_id = q.id
GROUP BY q.difficulty
ORDER BY q.difficulty;
