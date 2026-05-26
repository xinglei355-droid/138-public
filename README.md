# 企业费用标准规则引擎系统 (MVP)

只为报销系统提供费用合规校验服务的最小可行产品。

## 技术栈

- **Python 3.11+**
- **FastAPI** - Web 框架
- **PostgreSQL 15** - 数据库
- **SQLAlchemy 2.0** - ORM
- **Alembic** - 数据库迁移
- **JWT** - 管理端认证
- **API Key** - 调用端认证（Mock）

## 核心功能

### 规则闭环
1. **配置规则草稿** - 财务管理员配置城市/职级/费用类型的金额上限
2. **发布规则版本** - 草稿发布为不可修改的版本
3. **启用某版本** - 激活指定版本用于校验
4. **提交费用校验** - 业务系统用 API Key 提交费用
5. **返回校验结果** - `pass` 或 `need_exception_approval`

### 企业级特征
- **规则版本不可变** - 发布后的 `rule_versions` 不可更新，只能创建新版本
- **可解释校验** - `validation_results` 记录 `rule_version_id`、输入金额、阈值、判断结果和解释文本

## 数据表 (5张)

| 表名 | 说明 |
|------|------|
| `users` | 用户表（财务管理员） |
| `expense_rules` | 规则草稿表 |
| `rule_versions` | 规则版本表（发布后不可变） |
| `validation_requests` | 校验请求记录表 |
| `validation_results` | 校验结果表（可解释） |

## API (9个)

### 管理端 API (需要 JWT)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/auth/login` | 登录获取 JWT |
| POST | `/api/v1/rules/drafts` | 创建规则草稿 |
| POST | `/api/v1/rules/{id}/publish` | 发布规则版本 |
| GET | `/api/v1/rules/versions` | 规则版本列表 |
| POST | `/api/v1/rules/versions/{id}/activate` | 启用某版本 |
| GET | `/api/v1/validation/result/{request_id}` | 查看校验结果 |
| GET | `/api/v1/validation/history` | 查看校验历史 |

### 调用端 API (需要 API Key)

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/validation/submit` | 提交费用校验 |

### 公开 API

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/health` | 健康检查 |

## 快速开始

### Docker 单文件启动

```bash
# 1. 构建镜像
docker build -t expense-rules-api .

# 2. 运行容器
docker run -d -p 18072:8000 --name docker-question-072 expense-rules-api

# 3. 等待服务启动（约 10-15 秒），然后访问 API 文档
# http://127.0.0.1:18072/docs
```

容器启动时会自动完成：
- 启动 PostgreSQL 数据库
- 创建数据库和用户
- 执行数据库迁移
- 初始化种子数据
- 启动 Web 服务

## 测试指南

### 运行测试

在容器运行后，可以执行以下命令运行测试：

```bash
# 运行所有测试
docker exec docker-question-072 pytest

# 运行指定测试文件
docker exec docker-question-072 pytest tests/test_health.py

# 显示详细输出
docker exec docker-question-072 pytest -v
```

### 测试文件结构

```
tests/
├── __init__.py
├── conftest.py           # pytest fixtures 配置
├── test_health.py        # 健康检查接口测试
├── test_auth.py          # 认证接口测试
└── test_validation.py    # 费用校验接口测试
```

## 默认账号

- **用户名**: `admin`
- **密码**: `admin123`

## Mock API Key

用于业务系统调用校验接口：
```
X-API-Key: expense-service-mock-key-2024
```

## 验收步骤

### 1. 登录获取 JWT

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

保存返回的 `access_token`。

### 2. 创建规则草稿 (住宿费)

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/rules/drafts" \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "深圳高级员工住宿费",
    "description": "深圳地区高级员工住宿标准",
    "expense_type": "accommodation",
    "conditions": {
      "city": "深圳",
      "employee_level": "高级",
      "expense_type": "accommodation",
      "limit_amount": 700.0
    }
  }'
```

保存返回的 `id`（规则草稿 ID）。

### 3. 发布规则版本

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/rules/<draft_id>/publish" \
  -H "Authorization: Bearer <your-token>"
```

保存返回的 `id`（版本 ID）。

### 4. 启用该版本

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/rules/versions/<version_id>/activate" \
  -H "Authorization: Bearer <your-token>"
```

### 5. 用 API Key 校验合规金额 (pass)

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/validation/submit" \
  -H "X-API-Key: expense-service-mock-key-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "expense_type": "accommodation",
    "city": "深圳",
    "employee_level": "高级",
    "amount": 650.0
  }'
```

**预期结果**: `result: "pass"`

### 6. 校验超标金额 (need_exception_approval)

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/validation/submit" \
  -H "X-API-Key: expense-service-mock-key-2024" \
  -H "Content-Type: application/json" \
  -d '{
    "expense_type": "accommodation",
    "city": "深圳",
    "employee_level": "高级",
    "amount": 900.0
  }'
```

**预期结果**: `result: "need_exception_approval"`

### 7. 未带 API Key 调用失败

```bash
curl -X POST "http://127.0.0.1:18072/api/v1/validation/submit" \
  -H "Content-Type: application/json" \
  -d '{
    "expense_type": "accommodation",
    "city": "深圳",
    "employee_level": "高级",
    "amount": 650.0
  }'
```

**预期结果**: HTTP 401 Unauthorized

### 8. 查看校验历史

```bash
curl -X GET "http://127.0.0.1:18072/api/v1/validation/history" \
  -H "Authorization: Bearer <your-token>"
```

## 规则匹配逻辑

规则按以下优先级匹配：
1. 精确匹配 `city` 和 `employee_level`（优先级最高）
2. 匹配 `city` 但 `employee_level` 为空
3. 匹配 `employee_level` 但 `city` 为空
4. 两者都为空（通用规则，优先级最低）

## 规则条件字段

```json
{
  "city": "北京",          // 可选，为空表示所有城市
  "employee_level": "高级", // 可选，为空表示所有职级
  "expense_type": "accommodation", // 必填: accommodation 或 entertainment
  "limit_amount": 800.0    // 必填，金额上限
}
```

## 项目结构

```
072_enterprise-system/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 入口
│   ├── config.py            # 配置管理
│   ├── database.py          # 数据库连接
│   ├── models.py            # SQLAlchemy 模型 (5张表)
│   ├── schemas.py           # Pydantic 模型
│   ├── auth.py              # 认证 (JWT + API Key)
│   ├── seed.py              # 种子数据
│   └── routes/
│       ├── __init__.py
│       ├── auth.py          # 认证路由
│       ├── rules.py         # 规则管理路由
│       ├── validation.py    # 校验路由
│       └── health.py        # 健康检查
├── tests/                    # 测试目录
│   ├── __init__.py
│   ├── conftest.py          # pytest fixtures 配置
│   ├── test_health.py       # 健康检查测试
│   ├── test_auth.py         # 认证测试
│   └── test_validation.py   # 费用校验测试
├── migrations/               # Alembic 迁移
│   ├── versions/
│   │   └── 001_initial_schema.py
│   └── env.py
├── start.sh                  # 容器启动脚本
├── Dockerfile
├── requirements.txt          # 生产依赖
├── requirements-dev.txt      # 开发/测试依赖
├── pytest.ini                # pytest 配置
├── alembic.ini
├── .env.example
└── README.md
```
