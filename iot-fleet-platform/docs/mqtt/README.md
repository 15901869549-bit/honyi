# MQTT 通信协议规范

基于 PRD 3.2 章节定义，约定 FCU 与平台之间的 MQTT 通信协议。

## 连接配置

| 参数 | 值 | 说明 |
|------|------|------|
| 协议 | MQTT 3.1.1/5.0 | 建议使用 5.0 |
| Broker 地址 | mqtts://iot.example.com:8883 | 生产环境使用 TLS |
| 认证方式 | Client ID + Password | Client ID = 设备SN |
| KeepAlive | 60s | 心跳间隔 |
| Clean Session | false | 保持会话 |

## Topic 定义

### 设备上报 (FCU → Platform)

| Topic | 方向 | 描述 | 频率 |
|-------|------|------|------|
| `fcu/{sn}/register` | FCU → Platform | 设备注册请求 | 首次上电 |
| `fcu/{sn}/state/heartbeat` | FCU → Platform | 心跳与基础状态 | 10秒 |
| `fcu/{sn}/telemetry` | FCU → Platform | 高频遥测数据 | 1-5 Hz |
| `fcu/{sn}/event/binding` | FCU → Platform | 绑定关系事件 | 事件触发 |
| `fcu/{sn}/event/alarm` | FCU → Platform | 告警事件 | 事件触发 |
| `fcu/{sn}/cmd/{type}/response` | FCU → Platform | 指令响应 | 异步响应 |
| `fcu/{sn}/ota/status` | FCU → Platform | OTA升级状态 | 升级时上报 |

### 平台下发 (Platform → FCU)

| Topic | 方向 | 描述 |
|-------|------|------|
| `fcu/{sn}/cmd/{type}/request` | Platform → FCU | 平台指令请求 |
| `fcu/{sn}/ota/inform` | Platform → FCU | OTA升级通知 |

## 消息格式

### 1. 设备注册

**Topic**: `fcu/{sn}/register`

```json
{
  "sn": "FCU001",
  "hwVer": "1.0",
  "fwVer": "1.1",
  "timestamp": 1677654321
}
```

### 2. 心跳与基础状态

**Topic**: `fcu/{sn}/state/heartbeat`

**频率**: 10秒

```json
{
  "online": true,
  "mode": "FOLLOW",
  "battery": 85,
  "faultCode": 0,
  "timestamp": 1677654321
}
```

**字段说明**:

| 字段 | 类型 | 说明 |
|------|------|------|
| online | bool | 在线状态 |
| mode | enum | IDLE, FOLLOW, MANUAL, AUTO, CHARGING |
| battery | int | 电量百分比 0-100 |
| faultCode | int | 故障码，0表示无故障 |

### 3. 遥测数据

**Topic**: `fcu/{sn}/telemetry`

**频率**: 1-5 Hz

```json
{
  "timestamp": 1677654321000,
  "loc": {
    "longitude": 121.4737,
    "latitude": 31.2304,
    "altitude": 10.5,
    "heading": 90.0,
    "accuracy": 0.5
  },
  "speed": 1.5,
  "distanceToLeader": 0.8,
  "motorTemp": 45.2,
  "cpuTemp": 55.8,
  "voltage": 24.5,
  "current": 3.2
}
```

### 4. 告警事件

**Topic**: `fcu/{sn}/event/alarm`

```json
{
  "level": "ERROR",
  "code": "E_MOTOR_OVERHEAT",
  "message": "电机温度超过100°C",
  "data": {
    "temperature": 102.5,
    "threshold": 100
  },
  "timestamp": 1677654321000
}
```

**告警级别**:

| 级别 | 说明 |
|------|------|
| INFO | 提示 |
| WARNING | 警告 |
| ERROR | 错误 |
| CRITICAL | 严重 |

**告警代码规范**:

| 代码 | 说明 |
|------|------|
| E_MOTOR_OVERHEAT | 电机过热 |
| E_BATTERY_LOW | 电池电量低 |
| E_BATTERY_FAULT | 电池故障 |
| E_SENSOR_FAULT | 传感器故障 |
| E_CONNECTION_LOST | 连接丢失 |
| W_FORMATION_DEVIATION | 队形偏差 |

### 5. 绑定关系事件

**Topic**: `fcu/{sn}/event/binding`

```json
{
  "event": "PAIRED",
  "targetType": "NAV_MASTER",
  "targetSn": "NAV001",
  "timestamp": 1677654321000
}
```

**事件类型**:

| 类型 | 说明 |
|------|------|
| PAIRED | 已配对 |
| UNPAIRED | 已解绑 |
| FOLLOWING | 开始跟随 |
| STOPPED | 停止跟随 |

### 6. 平台指令请求

**Topic**: `fcu/{sn}/cmd/{type}/request`

```json
{
  "cmdId": "SET_MODE",
  "reqId": "req_123456",
  "params": {
    "mode": "IDLE"
  },
  "timestamp": 1677654321000,
  "timeout": 5000
}
```

**指令类型**:

| 指令 | 说明 | 参数 |
|------|------|------|
| SET_MODE | 切换模式 | mode: IDLE/FOLLOW/MANUAL/AUTO |
| LOCK | 锁定设备 | - |
| UNLOCK | 解锁设备 | - |
| REBOOT | 重启设备 | - |
| SET_PARAM | 设置参数 | key, value |
| TASK_ASSIGN | 分配任务 | taskId, waypoints |
| FLEET_JOIN | 加入编队 | fleetId |
| FLEET_LEAVE | 离开编队 | - |

### 7. 指令响应

**Topic**: `fcu/{sn}/cmd/{type}/response`

```json
{
  "reqId": "req_123456",
  "status": "SUCCESS",
  "result": {
    "previousMode": "FOLLOW",
    "currentMode": "IDLE"
  },
  "timestamp": 1677654321500
}
```

**响应状态**:

| 状态 | 说明 |
|------|------|
| SUCCESS | 执行成功 |
| FAILED | 执行失败 |
| TIMEOUT | 执行超时 |
| REJECTED | 拒绝执行 |

### 8. OTA升级通知

**Topic**: `fcu/{sn}/ota/inform`

```json
{
  "fwUrl": "https://ota.example.com/firmware/v1.2.bin",
  "fwVer": "1.2",
  "checksum": "sha256:xxxx",
  "fileSize": 1048576,
  "force": false
}
```

## QoS 等级

| Topic 类型 | QoS | 说明 |
|------------|-----|------|
| 心跳 | 0 | 允许丢失 |
| 遥测 | 0 | 高频数据允许丢失 |
| 告警 | 1 | 必须送达 |
| 指令请求 | 1 | 必须送达 |
| 指令响应 | 1 | 必须送达 |
| OTA通知 | 1 | 必须送达 |

## 认证流程

```
1. FCU 上电后调用 HTTP /api/v1/registration 注册
   - 获取 auth_token 和 MQTT 连接信息

2. FCU 使用以下信息连接 MQTT:
   - Client ID: 设备SN (如 "FCU001")
   - Username: 设备SN
   - Password: auth_token

3. EMQX 通过 HTTP Auth 插件验证设备
   - 调用后端 /auth/device 接口验证

4. 验证通过后建立连接
```
