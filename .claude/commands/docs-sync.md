---
description: "自动同步 OpenAPI 定义与 docs/API.md 文档"
---

# /docs-sync — 同步 API 文档

## 执行指令

```bash
python -c "
import json, urllib.request
from backend.main import app
from fastapi.openapi.utils import get_openapi

openapi = get_openapi(
    title=app.title,
    version=app.version,
    description=app.description,
    routes=app.routes,
)

md = '# API 文档\n\n'
for path, methods in openapi['paths'].items():
    for method, detail in methods.items():
        md += f'## {method.upper()} {path}\n\n'
        md += f'{detail.get(\"summary\", detail.get(\"description\", \"\"))}\n\n'
        md += '| 参数 | 类型 | 说明 |\n|------|------|------|\n'
        for param in detail.get('parameters', []):
            md += f'| {param[\"name\"]} | {param[\"schema\"].get(\"type\", \"string\")} | {param.get(\"description\", \"\")} |\n'
        if 'requestBody' in detail:
            md += '\n**请求体:**\n\n```json\n' + json.dumps(detail['requestBody']['content'].get('application/json', {}).get('schema', {}), indent=2, ensure_ascii=False) + '\n```\n\n'
        md += '---\n\n'

with open('docs/API.md', 'w', encoding='utf-8') as f:
    f.write(md)
print('✅ docs/API.md 已同步')
" 2>&1
```

## 功能说明

- 从 FastAPI 路由定义自动生成 OpenAPI 文档
- 写入 `docs/API.md`
- 确保文档与实际接口保持同步
