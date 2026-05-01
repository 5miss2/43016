# 抽奖活动系统 API 文档

## 基础信息
- **基础URL**: `http://localhost:5000`
- **数据格式**: JSON
- **认证方式**: JWT (Bearer Token)

## 认证模块 (/api/auth)

### 1. 用户注册
- **URL**: `POST /api/auth/register`
- **权限**: 公开
- **请求体**:
```json
{
  "username": "testuser",
  "password": "password123",
  "email": "test@example.com",
  "phone": "13800138000"
}
```
- **响应**:
```json
{
  "message": "注册成功",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "phone": "13800138000",
    "is_admin": false,
    "created_at": "2026-05-01T00:00:00"
  }
}
```

### 2. 用户登录
- **URL**: `POST /api/auth/login`
- **权限**: 公开
- **请求体**:
```json
{
  "username": "testuser",
  "password": "password123"
}
```
- **响应**:
```json
{
  "message": "登录成功",
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "phone": "13800138000",
    "is_admin": false,
    "created_at": "2026-05-01T00:00:00"
  }
}
```

### 3. 刷新Token
- **URL**: `POST /api/auth/refresh`
- **权限**: 需要登录 (Refresh Token)
- **请求头**: `Authorization: Bearer <refresh_token>`
- **响应**:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 4. 获取用户信息
- **URL**: `GET /api/auth/profile`
- **权限**: 需要登录
- **请求头**: `Authorization: Bearer <access_token>`
- **响应**:
```json
{
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@example.com",
    "phone": "13800138000",
    "is_admin": false,
    "created_at": "2026-05-01T00:00:00"
  }
}
```

### 5. 更新用户信息
- **URL**: `PUT /api/auth/profile`
- **权限**: 需要登录
- **请求头**: `Authorization: Bearer <access_token>`
- **请求体**:
```json
{
  "email": "newemail@example.com",
  "phone": "13900139000",
  "password": "newpassword123"
}
```

## 奖品管理模块 (/api/prizes)

### 1. 获取奖品列表
- **URL**: `GET /api/prizes`
- **权限**: 公开
- **查询参数**:
  - `page`: 页码 (默认1)
  - `per_page`: 每页数量 (默认10)
  - `is_active`: 是否激活 (可选，true/false)
- **响应**:
```json
{
  "prizes": [
    {
      "id": 1,
      "name": "一等奖 iPhone 15",
      "description": "最新款iPhone手机",
      "type": "physical",
      "image_url": "http://example.com/iphone.jpg",
      "total_stock": 10,
      "remaining_stock": 8,
      "probability": 0.01,
      "is_active": true,
      "sort_order": 1,
      "created_at": "2026-05-01T00:00:00"
    }
  ],
  "total": 10,
  "pages": 1,
  "current_page": 1
}
```

### 2. 获取单个奖品
- **URL**: `GET /api/prizes/<prize_id>`
- **权限**: 公开

### 3. 创建奖品 (管理员)
- **URL**: `POST /api/prizes`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **请求体**:
```json
{
  "name": "一等奖 iPhone 15",
  "description": "最新款iPhone手机",
  "type": "physical",
  "image_url": "http://example.com/iphone.jpg",
  "total_stock": 10,
  "remaining_stock": 10,
  "probability": 0.01,
  "is_active": true,
  "sort_order": 1
}
```

### 4. 更新奖品 (管理员)
- **URL**: `PUT /api/prizes/<prize_id>`
- **权限**: 需要管理员权限

### 5. 删除奖品 (管理员)
- **URL**: `DELETE /api/prizes/<prize_id>`
- **权限**: 需要管理员权限

## 抽奖规则模块 (/api/rules)

### 1. 获取规则列表
- **URL**: `GET /api/rules`
- **权限**: 公开

### 2. 获取单个规则
- **URL**: `GET /api/rules/<rule_id>`
- **权限**: 公开

### 3. 获取当前激活规则
- **URL**: `GET /api/rules/active`
- **权限**: 公开

### 4. 创建规则 (管理员)
- **URL**: `POST /api/rules`
- **权限**: 需要管理员权限
- **请求体**:
```json
{
  "name": "五一劳动节抽奖活动",
  "description": "五一劳动节特别抽奖活动",
  "start_time": "2026-05-01T00:00:00",
  "end_time": "2026-05-07T23:59:59",
  "daily_limit": 3,
  "total_limit": 10,
  "is_active": true,
  "winning_probability_adjustment": 1.0
}
```

### 5. 更新规则 (管理员)
- **URL**: `PUT /api/rules/<rule_id>`
- **权限**: 需要管理员权限

### 6. 删除规则 (管理员)
- **URL**: `DELETE /api/rules/<rule_id>`
- **权限**: 需要管理员权限

## 抽奖模块 (/api/lottery)

### 1. 参与抽奖
- **URL**: `POST /api/lottery/draw`
- **权限**: 需要登录
- **请求头**: `Authorization: Bearer <access_token>`
- **请求体**:
```json
{
  "rule_id": 1
}
```
- **响应 (中奖)**:
```json
{
  "participation_id": 1,
  "participation_time": "2026-05-01T10:00:00",
  "is_winner": true,
  "winning_record": {
    "id": 1,
    "user_id": 1,
    "prize_id": 1,
    "participation_id": 1,
    "winning_time": "2026-05-01T10:00:00",
    "status": "pending",
    "winning_code": "A1B2C3D4E5F6",
    "expire_time": "2026-05-31T10:00:00",
    "prize_name": "一等奖 iPhone 15",
    "prize_type": "physical"
  },
  "prize": {
    "id": 1,
    "name": "一等奖 iPhone 15",
    "description": "最新款iPhone手机",
    "type": "physical",
    "image_url": "http://example.com/iphone.jpg",
    "total_stock": 10,
    "remaining_stock": 7,
    "probability": 0.01,
    "is_active": true,
    "sort_order": 1
  }
}
```
- **响应 (未中奖)**:
```json
{
  "participation_id": 1,
  "participation_time": "2026-05-01T10:00:00",
  "is_winner": false,
  "message": "很遗憾，这次没有中奖，请再试一次！"
}
```

### 2. 检查参与次数限制
- **URL**: `GET /api/lottery/check-limit?rule_id=1`
- **权限**: 需要登录

### 3. 获取我的参与记录
- **URL**: `GET /api/lottery/my-participations`
- **权限**: 需要登录

## 记录管理模块 (/api/records)

### 1. 获取中奖记录列表
- **URL**: `GET /api/records/winning`
- **权限**: 需要登录 (管理员可查看全部，普通用户只能查看自己的)

### 2. 获取单个中奖记录
- **URL**: `GET /api/records/winning/<record_id>`
- **权限**: 需要登录

### 3. 取消中奖记录 (管理员)
- **URL**: `POST /api/records/winning/<record_id>/cancel`
- **权限**: 需要管理员权限

### 4. 获取核销记录列表 (管理员)
- **URL**: `GET /api/records/redemption`
- **权限**: 需要管理员权限

### 5. 核销奖品
- **URL**: `POST /api/records/redeem`
- **权限**: 需要登录 (管理员可核销任何记录，普通用户只能核销自己的)
- **请求体**:
```json
{
  "winning_code": "A1B2C3D4E5F6",
  "remarks": "现场核销"
}
```

### 6. 获取我的中奖记录
- **URL**: `GET /api/records/my-winnings`
- **权限**: 需要登录

## 数据统计模块 (/api/statistics)

### 1. 获取概览统计 (管理员)
- **URL**: `GET /api/statistics/overview`
- **权限**: 需要管理员权限
- **响应**:
```json
{
  "total": {
    "users": 100,
    "prizes": 10,
    "participations": 500,
    "winnings": 50,
    "redemptions": 30,
    "active_rules": 2
  },
  "stock": {
    "total": 100,
    "remaining": 70,
    "used": 30
  },
  "today": {
    "participations": 50,
    "winnings": 5,
    "redemptions": 3
  },
  "rates": {
    "winning_rate": 10.0,
    "redemption_rate": 60.0
  }
}
```

### 2. 获取奖品统计 (管理员)
- **URL**: `GET /api/statistics/prizes`
- **权限**: 需要管理员权限

### 3. 获取参与趋势 (管理员)
- **URL**: `GET /api/statistics/participation-trend?days=7`
- **权限**: 需要管理员权限

### 4. 获取用户统计 (管理员)
- **URL**: `GET /api/statistics/user-stats`
- **权限**: 需要管理员权限

### 5. 获取我的统计
- **URL**: `GET /api/statistics/my-stats`
- **权限**: 需要登录
- **响应**:
```json
{
  "my_statistics": {
    "total_participations": 20,
    "total_winnings": 3,
    "total_redemptions": 2,
    "pending_winnings": 1,
    "redeemed_winnings": 2,
    "winning_rate": 15.0,
    "redemption_rate": 66.67,
    "prizes_won": [
      {
        "id": 2,
        "name": "二等奖 iPad",
        "type": "physical",
        "winning_count": 1
      }
    ]
  }
}
```

## 错误响应格式
所有错误响应均采用以下格式：
```json
{
  "error": "错误描述信息"
}
```

## 状态码说明
- `200`: 请求成功
- `201`: 创建成功
- `400`: 请求参数错误
- `401`: 未授权 (需要登录)
- `403`: 权限不足
- `404`: 资源不存在
- `500`: 服务器内部错误
