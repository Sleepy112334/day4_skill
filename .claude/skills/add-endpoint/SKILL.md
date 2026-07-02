---
name: add-endpoint
description: "一键式 API 端点构造 — 自动完成路由、Schema、模型、接口文档和测试，适用于 FastAPI 项目"
when_to_use: "需要添加新的 API 端点时"
argument-hint: "<端点名称> <HTTP方法> <路径> [功能描述]"
---

# /add-endpoint — 一键式 API 端点构造

## 使用方式

在 Claude Code 中调用：

```
/add-endpoint <端点名称> <HTTP方法> <路径> [功能描述]
```

## 执行指令

```bash
python .claude/skills/add-endpoint/scripts/scaffold_endpoint.py "$ARGUMENTS" 2>&1
```

## 流程

1. **解析参数** — 端点名称、HTTP 方法、路径、功能描述
2. **创建 Schema** — 在 `backend/app/schemas/` 下添加请求/响应模型
3. **添加路由** — 在 `backend/app/api/` 下添加端点逻辑
4. **编写测试** — 在 `backend/tests/` 下添加测试用例
5. **同步文档** — 更新 docs/API.md
6. **运行测试验证** — `pytest backend/tests -q`

## 示例

输入：`/add-endpoint 搜索笔记 GET /notes/search 根据关键词搜索笔记内容`
输出：完整的前后端代码 + 测试 + 文档
