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

### 1. 获取奖品类型列表
- **URL**: `GET /api/prizes/types`
- **权限**: 公开
- **响应**:
```json
{
  "types": [
    {"value": "physical", "label": "实物奖品"},
    {"value": "virtual", "label": "虚拟奖品"},
    {"value": "coupon", "label": "优惠券"},
    {"value": "none", "label": "无奖品（谢谢参与）"}
  ]
}
```

### 2. 获取奖品列表
- **URL**: `GET /api/prizes`
- **权限**: 公开
- **查询参数**:
  - `page`: 页码 (默认1，范围1-...)
  - `per_page`: 每页数量 (默认10，范围1-100)
  - `is_active`: 是否激活 (可选，true/false)
  - `has_stock`: 是否有库存 (可选，true/false)
  - `type`: 奖品类型 (可选，如：physical, virtual, coupon, none)
  - `keyword`: 关键词搜索 (可选，搜索名称和描述)
  - `sort_by`: 排序字段 (可选，默认sort_order，可选值：sort_order, id, name, total_stock, remaining_stock, probability, created_at)
  - `sort_order`: 排序方向 (可选，默认asc，可选值：asc, desc)
- **响应**:
```json
{
  "prizes": [
    {
      "id": 1,
      "name": "一等奖 iPhone 15",
      "description": "最新款iPhone手机",
      "type": "physical",
      "type_label": "实物奖品",
      "image_url": "http://example.com/iphone.jpg",
      "total_stock": 10,
      "remaining_stock": 8,
      "used_stock": 2,
      "stock_usage_rate": 20.0,
      "probability": 0.01,
      "probability_percent": 1.0,
      "is_active": true,
      "is_deleted": false,
      "has_stock": true,
      "sort_order": 1,
      "created_at": "2026-05-01T00:00:00",
      "updated_at": "2026-05-01T12:00:00"
    }
  ],
  "total": 10,
  "pages": 1,
  "current_page": 1,
  "per_page": 10,
  "has_next": false,
  "has_prev": false
}
```

### 3. 获取单个奖品
- **URL**: `GET /api/prizes/<prize_id>`
- **权限**: 公开
- **响应**:
```json
{
  "prize": {
    "id": 1,
    "name": "一等奖 iPhone 15",
    "description": "最新款iPhone手机",
    "type": "physical",
    "type_label": "实物奖品",
    "image_url": "http://example.com/iphone.jpg",
    "total_stock": 10,
    "remaining_stock": 8,
    "used_stock": 2,
    "stock_usage_rate": 20.0,
    "probability": 0.01,
    "probability_percent": 1.0,
    "is_active": true,
    "is_deleted": false,
    "has_stock": true,
    "sort_order": 1,
    "created_at": "2026-05-01T00:00:00",
    "updated_at": "2026-05-01T12:00:00"
  }
}
```

### 4. 创建奖品 (管理员)
- **URL**: `POST /api/prizes`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **请求体参数说明**:
  - `name`: 奖品名称 (必填，最多100字符)
  - `description`: 奖品描述 (可选，最多5000字符)
  - `type`: 奖品类型 (可选，默认physical，可选值：physical, virtual, coupon, none)
  - `image_url`: 图片URL (可选，最多255字符)
  - `total_stock`: 总库存 (可选，默认0，非负整数)
  - `remaining_stock`: 剩余库存 (可选，默认等于total_stock，非负整数且≤total_stock)
  - `probability`: 中奖概率 (可选，默认0.0，范围0-1)
  - `is_active`: 是否激活 (可选，默认true)
  - `sort_order`: 排序顺序 (可选，默认0，整数)
- **请求体示例**:
```json
{
  "name": "一等奖 iPhone 15",
  "description": "最新款iPhone手机，256GB深空灰色",
  "type": "physical",
  "image_url": "http://example.com/iphone15.jpg",
  "total_stock": 10,
  "remaining_stock": 10,
  "probability": 0.01,
  "is_active": true,
  "sort_order": 1
}
```
- **成功响应 (201)**:
```json
{
  "message": "奖品创建成功",
  "prize": {
    "id": 1,
    "name": "一等奖 iPhone 15",
    "type": "physical",
    "type_label": "实物奖品",
    "total_stock": 10,
    "remaining_stock": 10,
    "used_stock": 0,
    "stock_usage_rate": 0.0,
    "probability": 0.01,
    "probability_percent": 1.0,
    "is_active": true,
    "is_deleted": false,
    "has_stock": true,
    "sort_order": 1,
    "created_at": "2026-05-01T00:00:00",
    "updated_at": "2026-05-01T00:00:00"
  }
}
```
- **错误响应 (400)**:
```json
{
  "errors": [
    "奖品名称不能为空",
    "无效的奖品类型，有效值为: physical, virtual, coupon, none",
    "总库存必须是非负整数",
    "剩余库存不能大于总库存",
    "中奖概率必须在0到1之间"
  ]
}
```

### 5. 更新奖品 (管理员)
- **URL**: `PUT /api/prizes/<prize_id>`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **请求体**: 支持部分字段更新，同创建奖品参数
- **重要说明**:
  - 更新`total_stock`时，如果新值小于已使用的库存数量（total_stock - remaining_stock），会报错
  - 同时更新`total_stock`和`remaining_stock`时，会先计算新的剩余库存（新total_stock - 已使用数量），然后根据提供的`remaining_stock`进行验证
- **请求体示例**:
```json
{
  "name": "一等奖 iPhone 15 Pro",
  "description": "升级为Pro版本",
  "total_stock": 15,
  "probability": 0.015,
  "is_active": true
}
```
- **错误响应示例 (当total_stock小于已使用库存时)**:
```json
{
  "errors": [
    "总库存不能小于已使用的库存数量 (3)"
  ]
}
```

### 6. 删除奖品 (管理员)
- **URL**: `DELETE /api/prizes/<prize_id>`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **重要说明**:
  - 采用软删除机制，不会物理删除数据
  - 如果奖品有待核销的中奖记录（status='pending'），无法删除
- **成功响应 (200)**:
```json
{
  "message": "奖品删除成功（软删除）",
  "details": {
    "prize_id": 1,
    "prize_name": "一等奖 iPhone 15",
    "total_winnings_associated": 5
  }
}
```
- **错误响应 (400，当有待核销记录时)**:
```json
{
  "error": "该奖品有 3 个待核销的中奖记录，无法删除",
  "details": {
    "total_winnings": 5,
    "pending_winnings": 3
  }
}
```

### 7. 恢复已删除的奖品 (管理员)
- **URL**: `POST /api/prizes/<prize_id>/restore`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **说明**: 恢复已软删除的奖品
- **响应**:
```json
{
  "message": "奖品恢复成功",
  "prize": {
    "id": 1,
    "name": "一等奖 iPhone 15",
    "is_active": true,
    "is_deleted": false
  }
}
```

### 8. 获取库存预警 (管理员)
- **URL**: `GET /api/prizes/stock-alert`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **查询参数**:
  - `threshold`: 库存预警阈值 (可选，默认5，非负整数)
- **响应**:
```json
{
  "threshold": 5,
  "low_stock": {
    "count": 2,
    "prizes": [
      {
        "id": 1,
        "name": "一等奖 iPhone 15",
        "remaining_stock": 3,
        "total_stock": 10
      },
      {
        "id": 2,
        "name": "二等奖 iPad",
        "remaining_stock": 4,
        "total_stock": 20
      }
    ]
  },
  "out_of_stock": {
    "count": 1,
    "prizes": [
      {
        "id": 3,
        "name": "三等奖 AirPods",
        "remaining_stock": 0,
        "total_stock": 50
      }
    ]
  }
}
```

### 9. 批量更新奖品 (管理员)
- **URL**: `POST /api/prizes/batch-update`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **支持的批量更新字段**:
  - `is_active`: 是否激活
  - `sort_order`: 排序顺序
  - `probability`: 中奖概率
- **请求体**:
```json
{
  "prize_ids": [1, 2, 3],
  "updates": {
    "is_active": true,
    "sort_order": 10,
    "probability": 0.05
  }
}
```
- **响应**:
```json
{
  "message": "批量更新完成，成功更新 3 个奖品",
  "updated_count": 3,
  "updated_prizes": [
    {"id": 1, "name": "一等奖", "is_active": true},
    {"id": 2, "name": "二等奖", "is_active": true},
    {"id": 3, "name": "三等奖", "is_active": true}
  ],
  "errors": null
}
```
- **部分成功响应**:
```json
{
  "message": "批量更新完成，成功更新 2 个奖品",
  "updated_count": 2,
  "updated_prizes": [...],
  "errors": [
    "奖品ID 4 不存在",
    "奖品ID 5: 中奖概率必须在0到1之间"
  ]
}
```

### 10. 获取奖品统计 (管理员)
- **URL**: `GET /api/prizes/statistics`
- **权限**: 需要管理员权限
- **请求头**: `Authorization: Bearer <access_token>`
- **响应**:
```json
{
  "overview": {
    "total_prizes": 10,
    "active_prizes": 8,
    "inactive_prizes": 2,
    "prizes_with_stock": 7,
    "prizes_out_of_stock": 3
  },
  "stock_overview": {
    "total_stock": 1000,
    "total_remaining": 650,
    "total_used": 350,
    "usage_rate": 35.0
  },
  "type_statistics": [
    {
      "type": "physical",
      "type_label": "实物奖品",
      "count": 5,
      "total_stock": 500,
      "remaining_stock": 300,
      "used_stock": 200
    },
    {
      "type": "virtual",
      "type_label": "虚拟奖品",
      "count": 3,
      "total_stock": 300,
      "remaining_stock": 250,
      "used_stock": 50
    },
    {
      "type": "coupon",
      "type_label": "优惠券",
      "count": 1,
      "total_stock": 200,
      "remaining_stock": 100,
      "used_stock": 100
    },
    {
      "type": "none",
      "type_label": "无奖品（谢谢参与）",
      "count": 1,
      "total_stock": 0,
      "remaining_stock": 0,
      "used_stock": 0
    }
  ]
}
```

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
