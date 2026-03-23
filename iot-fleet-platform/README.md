# IoT Fleet Platform - 智能跟随机器人IOT平台

基于 PRD V1.0 的云端"智慧大脑"与"指挥中心"，支撑"1+N"智能跟随机器人编队运输场景。

## 项目结构

```
iot-fleet-platform/
├── docker-compose.yml          # 本地开发/单服务器部署配置
├── README.md                   # 项目说明
├── docs/                       # 架构文档
├── backend/                    # 后端服务
│   ├── requirements.txt        # Python 依赖
│   ├── common/                 # 公共模块
│   │   ├── config.py          # 配置管理
│   │   ├── database.py        # 数据库连接
│   │   ├── logger.py          # 结构化日志
│   │   ├── exceptions.py      # 异常定义
│   │   ├── response.py        # 响应格式
│   │   ├── middleware.py      # 中间件
│   │   └── models.py          # 基础模型
│   └── services/              # 微服务
│       ├── device/            # 设备管理服务 (Port: 8001)
│       │   ├── main.py
│       │   ├── Dockerfile
│       │   ├── models/
│       │   ├── routers/
│       │   └── services/
│       ├── monitor/           # 实时监控服务 (Port: 8002)
│       │   ├── main.py
│       │   ├── Dockerfile
│       │   ├── routers/
│       │   └── services/
│       └── alert/             # 告警中心服务 (Port: 8003)
│           ├── main.py
│           ├── Dockerfile
│           ├── routers/
│           └── services/
├── frontend/                  # 前端应用
│   └── web-admin/            # Web 管理后台
│       ├── package.json
│       ├── tsconfig.json
│       ├── vite.config.ts
│       ├── Dockerfile
│       └── src/
│           ├── main.tsx
│           ├── router.tsx
│           ├── components/
│           ├── pages/
│           └── ...
└── iot-hub/                  # IoT 接入层
    └── emqx/                 # EMQX MQTT Broker 配置
```

## 技术栈

| 层级 | 技术选型 | 说明 |
|------|----------|------|
| 前端 | React 18 + Ant Design 5 + TypeScript | 企业级中后台方案 |
| 后端 | Python 3.11 + FastAPI | 异步高性能 |
| 主数据库 | MongoDB 7.0 | 设备档案、业务数据 |
| 时序数据库 | InfluxDB 2.7 | 遥测数据、轨迹数据 |
| 缓存 | Redis 7 | 会话、缓存、轻量队列 |
| 消息队列 | MQTT (EMQX 5.x) | 设备接入 |
| 地图 | 高德地图 JS API | 地图服务 |
| 部署 | Docker Compose | 单服务器部署 |

## 快速开始

### 1. 环境要求

- Python 3.11+
- Node.js 20+
- Docker & Docker Compose (可选，用于中间件)

### 2. 安装依赖

```bash
# 后端依赖
cd backend
pip install -r requirements.txt

# 前端依赖
cd frontend/web-admin
npm install
```

### 3. 环境变量

创建 `.env` 文件：

```bash
# MongoDB
MONGODB_URI=mongodb://localhost:27017/iot_platform
MONGODB_DB_NAME=iot_platform

# InfluxDB
INFLUXDB_URL=http://localhost:8086
INFLUXDB_TOKEN=your-token
INFLUXDB_ORG=iot-fleet
INFLUXDB_BUCKET=telemetry

# Redis
REDIS_URI=redis://localhost:6379/0

# MQTT
EMQX_HOST=localhost
EMQX_PORT=1883

# 高德地图
GAODE_MAP_KEY=your_gaode_key
```

### 4. 启动服务

**方式一：使用 Docker Compose（推荐，需要服务器）**

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f
```

**方式二：本地开发启动**

```bash
# 1. 启动中间件（如果没有 Docker，需手动安装）
docker-compose up -d mongodb influxdb redis emqx

# 2. 启动后端服务
cd backend
python -m uvicorn services.device.main:app --port 8001 --reload
python -m uvicorn services.monitor.main:app --port 8002 --reload
python -m uvicorn services.alert.main:app --port 8003 --reload

# 3. 启动前端
cd frontend/web-admin
npm run dev
```

访问：
- 前端界面: http://localhost:3000
- 设备服务 API: http://localhost:8001/docs
- 监控服务 API: http://localhost:8002/docs
- 告警服务 API: http://localhost:8003/docs
- EMQX Dashboard: http://localhost:18083 (admin/admin123)

## 核心功能模块

### V1.0 基础监控（当前阶段）

| 功能 | 描述 | 状态 |
|------|------|------|
| 设备自动注册 | FCU 首次上电自动注册 | ✅ |
| 设备档案管理 | 设备信息 CRUD | ✅ |
| 实时地图监控 | 高德地图 + WebSocket | 🚧 |
| 设备远程控制 | MQTT 指令下发 | ✅ |
| 告警中心 | 告警规则 + 通知 | ✅ |

### V1.5 智能调度（下一阶段）

- 编队自动识别与管理
- 任务建模与自动分配
- 动态重调度

### V2.0 深度运维

- 数字孪生仪表盘
- 预测性维护
- OTA 升级管理

### V2.5 商业智能

- 运营效率分析
- 碳资产核算
- 租赁计费引擎

## API 文档

各服务的 Swagger UI：
- http://localhost:8001/docs (设备服务)
- http://localhost:8002/docs (监控服务)
- http://localhost:8003/docs (告警服务)

## 开发规范

### 代码结构

- 每个微服务独立目录，包含 main.py、Dockerfile、routers/、services/
- 公共代码放在 backend/common/
- 使用 Beanie ODM 操作 MongoDB
- 使用 Pydantic 进行数据验证

### 提交规范

```
feat: 新功能
fix: 修复
docs: 文档
test: 测试
refactor: 重构
chore: 构建/工具
```

## 部署架构

### 单服务器部署（V1.0）

```
┌─────────────────────────────────────────────────────────┐
│                    云服务器 (ECS)                         │
│                                                          │
│  ┌─────────┐  ┌─────────┐  ┌─────────┐  ┌─────────┐     │
│  │  Nginx  │  │  Device │  │ Monitor │  │  Alert  │     │
│  │  (80)   │  │ (8001)  │  │ (8002)  │  │ (8003)  │     │
│  └────┬────┘  └─────────┘  └─────────┘  └─────────┘     │
│       │                                                  │
│  ┌────┴────────────────────────────────────────────┐    │
│  │              Docker Compose 网络                  │    │
│  │                                                  │    │
│  │  ┌────────┐ ┌──────────┐ ┌───────┐ ┌─────────┐  │    │
│  │  │ MongoDB│ │ InfluxDB │ │ Redis │ │  EMQX   │  │    │
│  │  │(27017) │ │ (8086)   │ │(6379) │ │(1883)   │  │    │
│  │  └────────┘ └──────────┘ └───────┘ └─────────┘  │    │
│  └──────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
```

### K8s 部署（后期扩展）

后期可平滑迁移到 Kubernetes，通过 Helm Chart 管理部署。

## 文档索引

- [架构设计](docs/architecture/README.md)
- [API 规范](docs/api/README.md)
- [部署指南](docs/deployment/README.md)
- [MQTT 协议](docs/mqtt/README.md)

## License

MIT
