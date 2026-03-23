"""
设备数据模型定义
对应 PRD 中的 Device 实体
"""
from datetime import datetime
from enum import Enum
from typing import Optional

from beanie import Document, Indexed
from pydantic import BaseModel, Field

from common.models import BaseDocument


class DeviceType(str, Enum):
    """设备类型"""
    FCU = "FCU"              # 跟随控制器（机器人）
    NAV_MASTER = "NAV_MASTER"  # 领航器
    UWB_BASE = "UWB_BASE"     # UWB基站


class DeviceStatus(str, Enum):
    """设备状态"""
    INACTIVE = "INACTIVE"      # 未激活
    ACTIVE = "ACTIVE"          # 已激活
    ONLINE = "ONLINE"          # 在线
    OFFLINE = "OFFLINE"        # 离线
    FAULT = "FAULT"            # 故障
    MAINTENANCE = "MAINTENANCE" # 维护中
    UPGRADING = "UPGRADING"    # 升级中


class OperationMode(str, Enum):
    """运行模式"""
    IDLE = "IDLE"              # 空闲
    FOLLOW = "FOLLOW"          # 跟随模式
    MANUAL = "MANUAL"          # 手动模式
    AUTO = "AUTO"              # 自动模式
    CHARGING = "CHARGING"      # 充电中


class DeviceSpecs(BaseModel):
    """设备规格信息"""
    max_load_kg: Optional[float] = None     # 最大载重(kg)
    max_speed_ms: Optional[float] = None    # 最大速度(m/s)
    battery_capacity_wh: Optional[float] = None  # 电池容量(Wh)
    wheel_count: Optional[int] = None       # 轮子数量


class DeviceLocation(BaseModel):
    """设备位置信息"""
    longitude: float = Field(..., description="经度")
    latitude: float = Field(..., description="纬度")
    altitude: Optional[float] = None
    accuracy: Optional[float] = None        # 定位精度
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DeviceTelemetry(BaseModel):
    """设备遥测数据快照"""
    battery_percent: Optional[float] = Field(None, ge=0, le=100)
    speed_ms: Optional[float] = None
    distance_to_leader_m: Optional[float] = None
    motor_temperature_c: Optional[float] = None
    cpu_temperature_c: Optional[float] = None


class Device(BaseDocument):
    """
    设备主数据模型

    对应 MongoDB Collection: devices
    """
    # 设备标识
    sn: Indexed(str, unique=True) = Field(..., description="设备序列号")
    name: Optional[str] = Field(None, description="设备名称")
    type: DeviceType = Field(..., description="设备类型")

    # 版本信息
    hardware_version: Optional[str] = Field(None, description="硬件版本")
    firmware_version: Optional[str] = Field(None, description="固件版本")

    # 状态信息
    status: DeviceStatus = Field(default=DeviceStatus.INACTIVE)
    operation_mode: Optional[OperationMode] = None

    # 关联关系
    customer_id: Optional[str] = None        # 所属客户
    site_id: Optional[str] = None            # 所属园区
    fleet_id: Optional[str] = None           # 所属编队
    leader_device_id: Optional[str] = None   # 跟随的领队设备

    # 位置信息（最新）
    location: Optional[DeviceLocation] = None

    # 遥测数据（最新）
    telemetry: Optional[DeviceTelemetry] = None

    # 规格参数
    specs: Optional[DeviceSpecs] = None

    # 电子围栏
    geo_fence_id: Optional[str] = None

    # 认证信息
    auth_token: Optional[str] = None         # 设备认证令牌
    auth_token_expires_at: Optional[datetime] = None

    # 时间戳
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    last_online_at: Optional[datetime] = None
    activated_at: Optional[datetime] = None

    class Settings:
        name = "devices"
        indexes = [
            "sn",
            "type",
            "status",
            "customer_id",
            "fleet_id",
            [("location.longitude", 1), ("location.latitude", 1)],  # 地理索引
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "sn": "FCU001",
                "name": "跟随机器人-001",
                "type": "FCU",
                "hardware_version": "1.0",
                "firmware_version": "1.1",
                "status": "ONLINE",
                "operation_mode": "FOLLOW",
            }
        }


class DeviceRelation(Document):
    """
    设备关系模型
    用于记录设备间的绑定关系（如FCU与领航器）
    """
    source_device_id: str = Field(..., description="源设备ID")
    target_device_id: str = Field(..., description="目标设备ID")
    relation_type: str = Field(..., description="关系类型: PAIRED, FOLLOWING, etc.")
    metadata: Optional[dict] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    expired_at: Optional[datetime] = None

    class Settings:
        name = "device_relations"


class DeviceRegistrationRequest(BaseModel):
    """设备注册请求"""
    sn: str = Field(..., min_length=3, max_length=50)
    type: DeviceType
    hardware_version: Optional[str] = None
    firmware_version: Optional[str] = None


class DeviceRegistrationResponse(BaseModel):
    """设备注册响应"""
    sn: str
    status: DeviceStatus
    auth_token: str
    mqtt_broker: str
    mqtt_port: int


class DeviceHeartbeat(BaseModel):
    """设备心跳数据"""
    sn: str
    online: bool = True
    mode: OperationMode = OperationMode.IDLE
    battery: Optional[float] = Field(None, ge=0, le=100)
    fault_code: int = 0
    location: Optional[DeviceLocation] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class DeviceListQuery(BaseModel):
    """设备列表查询参数"""
    type: Optional[DeviceType] = None
    status: Optional[DeviceStatus] = None
    customer_id: Optional[str] = None
    fleet_id: Optional[str] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)
