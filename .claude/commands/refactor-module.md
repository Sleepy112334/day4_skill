---
description: "智能递归重构模块：lint + 测试验证全流程"
argument-hint: <模块路径>
---

# /refactor-module — 智能模块重构

## 步骤

1. **代码分析**
   - 读取指定路径下的所有 Python 文件
   - 识别人可优化的模式（长函数、重复代码等）

2. **执行重构**
   ```bash
   ruff check $ARGUMENTS --fix 2>&1
   black $ARGUMENTS 2>&1
   ```

3. **运行测试验证**
   ```bash
   python -m pytest backend/tests -q --tb=short 2>&1
   ```

4. **输出变更清单**
   - 列出所有修改的文件和变更摘要
