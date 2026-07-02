#!/usr/bin/env python3
"""
add-endpoint: 一键式 API 端点构造
自动完成路由、Schema、模型、接口文档和测试。
"""

import sys
import re
from pathlib import Path
from typing import Optional

REPO_ROOT = Path(__file__).resolve().parents[3]
SCHEMAS_DIR = REPO_ROOT / "backend" / "app" / "schemas"
API_DIR = REPO_ROOT / "backend" / "app" / "api"
TESTS_DIR = REPO_ROOT / "backend" / "tests"
DOCS_DIR = REPO_ROOT / "docs"


def to_snake(name: str) -> str:
    """Convert to snake_case."""
    s = re.sub(r"[\s-]+", "_", name)
    s = re.sub(r"([A-Z])", r"_\1", s).lower().strip("_")
    return s


def to_pascal(name: str) -> str:
    """Convert to PascalCase."""
    return "".join(w.capitalize() for w in re.split(r"[\s_-]+", name))


def pluralize(name: str) -> str:
    """Simple plural."""
    if name.endswith("s"):
        return name
    return name + "s"


def parse_args() -> dict:
    """Parse command-line arguments."""
    if len(sys.argv) < 4:
        print("用法: python scaffold_endpoint.py <端点名称> <HTTP方法> <路径> [功能描述]")
        print("示例: python scaffold_endpoint.py 搜索笔记 GET /notes/search 根据关键词搜索笔记内容")
        sys.exit(1)

    return {
        "name": sys.argv[1],
        "method": sys.argv[2].upper(),
        "path": sys.argv[3],
        "description": sys.argv[4] if len(sys.argv) > 4 else "",
    }


def infer_model_name(path: str, name: str) -> str:
    """Infer the model/resource name from path or given name."""
    parts = path.strip("/").split("/")
    # Use the first non-parameter segment as the resource name
    for part in parts:
        if not part.startswith("{"):
            return to_snake(part)
    return to_snake(name)


def build_schema_content(resource: str, description: str) -> str:
    """Generate Pydantic schema file content."""
    resource_pascal = to_pascal(resource)
    description_comment = f"\n# {description}" if description else ""

    return f'''from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class {resource_pascal}Base(BaseModel):
    """{description or f"{resource_pascal} base schema"}."""
    pass


class {resource_pascal}Create({resource_pascal}Base):
    """Schema for creating a {resource}."""
    pass


class {resource_pascal}Update(BaseModel):
    """Schema for updating a {resource}."""
    pass


class {resource_pascal}Response({resource_pascal}Base):
    """Schema for {resource} response."""
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    model_config = {{"from_attributes": True}}
{description_comment}
'''


def build_route_content(
    resource: str,
    method: str,
    path: str,
    description: str,
) -> str:
    """Generate API route file content."""
    resource_snake = to_snake(resource)
    resource_pascal = to_pascal(resource)
    path_vars = re.findall(r"\{(\w+)\}", path)

    # Determine which existing module to add to
    router_resource = infer_model_name(path, resource)
    router_file = API_DIR / f"{router_resource}.py"

    if router_file.exists():
        return None, f"append to {router_resource}.py"  # signal to append

    # Build route function
    func_name = f"{method.lower()}_{resource_snake}"
    if path_vars:
        func_name += f"_{'_'.join(path_vars)}"

    response_model = f"{resource_pascal}Response"

    status_line = ""
    if method == "POST":
        status_line = ", status_code=201"
    elif method == "DELETE":
        status_line = ", status_code=204"

    params = []
    for pv in path_vars:
        params.append(f"    {pv}: int,")

    body_param = ""
    create_schema = f"{resource_pascal}Create"
    update_schema = f"{resource_pascal}Update"

    if method == "POST":
        body_param = f"    payload: {create_schema},"
    elif method in ("PUT", "PATCH"):
        body_param = f"    payload: {update_schema},"

    body_usage = ""
    if body_param:
        if method == "POST":
            body_usage = f"    db_{resource_snake} = {resource_pascal}(**payload.model_dump())"
        elif method in ("PUT", "PATCH"):
            body_usage = f"""    db_{resource_snake} = db.query({resource_pascal}).filter({resource_pascal}.id == {path_vars[0]}).first()
    if not db_{resource_snake}:
        raise HTTPException(status_code=404, detail="{resource_pascal} not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(db_{resource_snake}, key, value)
    db.commit()
    db.refresh(db_{resource_snake})
    return db_{resource_snake}"""

    ret_stmt = f"return db_{resource_snake}" if method != "DELETE" else "return None"

    return f'''from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from backend.app.database import get_db
from backend.app.models.{router_resource} import {resource_pascal}
from backend.app.schemas.{router_resource} import {create_schema}, {update_schema}, {response_model}

router = APIRouter()


@router.{method.lower()}("{path}", response_model{"" if method == "DELETE" else "=List[" + response_model + "]" if method == "GET" and "{" not in path else "=" + response_model}}{status_line})
def {func_name}(
{chr(10).join(params)}{"," if params and body_param else ""}
{body_param}
    db: Session = Depends(get_db),
):
    """{description or f"{method} {path}"}"""
{body_usage if body_usage else f"    # TODO: implement {method} {path}"}
    {ret_stmt}
'''


def main():
    args = parse_args()
    name = args["name"]
    method = args["method"]
    path = args["path"]
    description = args["description"]

    resource = infer_model_name(path, name)

    print(f"🚀 开始创建 API 端点: {method} {path}")
    print(f"   资源名: {resource}")
    if description:
        print(f"   功能描述: {description}")
    print()

    # Step 1: Create Schema
    print("📄 [1/5] 创建 Schema...")
    schema_content = build_schema_content(resource, description)
    schema_file = SCHEMAS_DIR / f"{resource}.py"
    if schema_file.exists():
        print(f"   ⏭️  已存在: {schema_file.relative_to(REPO_ROOT)}")
    else:
        schema_file.write_text(schema_content, encoding="utf-8")
        print(f"   ✅ 创建: {schema_file.relative_to(REPO_ROOT)}")

    # Step 2: Add Route
    print("📄 [2/5] 添加路由...")
    route_result = build_route_content(resource, method, path, description)
    if route_result is None:
        print(f"   ⏭️  路由文件已存在，请在现有文件中手动添加端点 (command 会处理)")
    elif isinstance(route_result, tuple):
        print(f"   ⏭️  {route_result[1]}")
    else:
        route_file = API_DIR / f"{resource}.py"
        route_file.write_text(route_result, encoding="utf-8")
        print(f"   ✅ 创建: {route_file.relative_to(REPO_ROOT)}")

    # Step 3: Add Tests
    print("📄 [3/5] 编写测试...")
    test_file = TESTS_DIR / f"test_{resource}.py"
    if test_file.exists():
        print(f"   ⏭️  已存在: {test_file.relative_to(REPO_ROOT)}")
    else:
        test_content = build_test_content(resource, method, path, description)
        test_file.write_text(test_content, encoding="utf-8")
        print(f"   ✅ 创建: {test_file.relative_to(REPO_ROOT)}")

    # Step 4: Sync Docs
    print("📄 [4/5] 同步文档...")
    docs_file = DOCS_DIR / "API.md"
    with open(docs_file, "a", encoding="utf-8") as f:
        f.write(f"\n## {method} {path}\n\n")
        f.write(f"{description}\n\n")
        f.write("| 参数 | 类型 | 说明 |\n")
        f.write("|------|------|------|\n")
        path_vars = re.findall(r"\{(\w+)\}", path)
        for pv in path_vars:
            f.write(f"| {pv} | integer |  |\n")
        f.write("\n---\n")
    print(f"   ✅ 文档已更新: {docs_file.relative_to(REPO_ROOT)}")

    # Step 5: Run Tests
    print("📄 [5/5] 运行测试验证...")
    import subprocess
    r = subprocess.run(
        ["python", "-m", "pytest", str(TESTS_DIR), "-q", "--tb=short"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )
    if r.returncode == 0:
        print(f"   ✅ 测试全部通过")
    else:
        print(f"   ❌ 测试存在失败")
    print(f"\n{r.stdout}")
    if r.stderr:
        print(f"stderr:\n{r.stderr}")

    print(f"\n✨ 端点 {method} {path} 创建完成！")


def build_test_content(resource: str, method: str, path: str, description: str) -> str:
    """Generate test file content."""
    resource_snake = to_snake(resource)
    resource_pascal = to_pascal(resource)

    # Determine test endpoint URL
    test_path = path
    test_path = re.sub(r"\{(\w+)\}", "1", test_path)

    return f'''"""Tests for {resource} endpoints."""

import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.app.database import Base, engine


client = TestClient(app)


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def test_create_{resource_snake}():
    """Test POST creates a new {resource}."""
    response = client.post("{re.sub(r"/\{.*", "", path)}/", json={{"title": "Test {resource_pascal}", "content": "Hello"}})
    assert response.status_code == 201 or response.status_code == 200
    assert "id" in response.json()


def test_list_{resource_snake}():
    """Test GET lists all {resource}s."""
    response = client.get("{path.replace('/{', '/').split('/{')[0] if '{' in path else path}/")
    assert response.status_code == 200
'''
    # Note: for full tests, user should customize this file


if __name__ == "__main__":
    main()
