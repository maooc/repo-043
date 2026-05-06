# BE-050 客户主数据 MDM 合并去重系统 (MVP)

制造企业客户数据治理核心闭环：录入来源客户 → 识别疑似重复 → 人工确认合并成主客户。

## 技术栈

- Python 3.11
- Django 5.0
- Django REST Framework 3.15
- PostgreSQL 15
- JWT 认证

## 数据表 (6张)

| 表名 | 说明 |
|------|------|
| `users` | 用户表（admin/steward/viewer 三种角色）|
| `master_customers` | 主客户表（合并后生成的黄金记录）|
| `source_customer_records` | 来源客户记录（CRM/ERP/售后/手动）|
| `duplicate_candidates` | 疑似重复候选 |
| `merge_requests` | 合并请求（状态机 pending/approved/rejected/merged）|
| `audit_logs` | 审计日志 |

## API 路由表 (17个)

| # | 方法 | 路径 | 说明 | 认证 |
|---|------|------|------|------|
| 1 | POST | `/api/token/` | 登录获取 JWT Token | 否 |
| 2 | POST | `/api/token/refresh/` | 刷新 Token | 否 |
| 3 | GET | `/api/health/` | 健康检查 | 否 |
| 4 | POST | `/api/source-customers/` | 创建来源客户 | 是 |
| 5 | GET | `/api/source-customers/` | 来源客户列表（支持过滤/搜索/分页） | 是 |
| 6 | GET | `/api/source-customers/{id}/` | 来源客户详情 | 是 |
| 7 | POST | `/api/duplicate-candidates/detect/` | 触发重复识别 | 是 |
| 8 | GET | `/api/duplicate-candidates/` | 疑似重复列表 | 是 |
| 9 | GET | `/api/duplicate-candidates/{id}/` | 候选详情（含两条记录对比） | 是 |
| 10 | POST | `/api/merge-requests/create_request/` | 创建合并请求 | 是 |
| 11 | POST | `/api/merge-requests/{id}/review/` | 审批合并请求（approve/reject） | 是 |
| 12 | POST | `/api/merge-requests/{id}/execute/` | 执行合并 | 是 |
| 13 | GET | `/api/merge-requests/` | 合并请求列表 | 是 |
| 14 | GET | `/api/merge-requests/{id}/` | 合并请求详情 | 是 |
| 15 | GET | `/api/master-customers/` | 主客户列表 | 是 |
| 16 | GET | `/api/master-customers/{id}/` | 主客户详情 | 是 |
| 17 | GET | `/api/audit-logs/` | 审计日志（合并过程全留痕） | 是 |

## API 文档

启动后访问：
- Swagger UI: http://127.0.0.1:18043/api/docs/
- ReDoc: http://127.0.0.1:18043/api/redoc/
- OpenAPI Schema: http://127.0.0.1:18043/api/schema/

## 测试账号

| 用户名 | 密码 | 角色 | 说明 |
|--------|------|------|------|
| `admin` | `admin123` | admin | 系统管理员，可登录 Django Admin |
| `steward` | `steward123` | steward | 数据管理员 |
| `viewer` | `viewer123` | viewer | 只读查看者 |

## 启动方式

### Docker

```bash
docker build -t mdm-system .
docker run -d -p 18043:8000 --name docker-question-043 mdm-system
```

自动执行：
1. 启动 PostgreSQL 数据库
2. 执行数据库迁移
3. 初始化种子数据（测试账号 + 示例来源客户）
4. 启动 Django 开发服务器

访问地址：
- Web API: http://127.0.0.1:18043/
- Django Admin: http://127.0.0.1:18043/admin/
- API 文档: http://127.0.0.1:18043/api/docs/

### 健康检查

```bash
curl -fsS http://127.0.0.1:18043/api/health/
```

### 登录获取 Token

```bash
curl -X POST http://127.0.0.1:18043/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"steward","password":"steward123"}'
```

响应示例：
```json
{
  "access": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refresh": "..."
}
```

后续请求携带 Header：`Authorization: Bearer <access_token>`

## 验收步骤示例

### 步骤 1: 登录获取 Token

```bash
curl -X POST http://127.0.0.1:18043/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"steward","password":"steward123"}'
```

### 步骤 2: 创建两条相似来源客户

```bash
curl -X POST http://127.0.0.1:18043/api/source-customers/ \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{
    "source_system": "CRM",
    "customer_name": "上海汽车集团股份有限公司",
    "tax_id": "9131000013