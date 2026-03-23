"""
MQTT 消息处理器
处理设备上报的各类消息
"""
from datetime import datetime

from common.logger import get_logger
from services.device.models import (
    Device,
    DeviceStatus,
    OperationMode,
    DeviceLocation,
    DeviceTelemetry,
)

logger = get_logger(__name__)


async def handle_heartbeat(sn: str, payload: dict):
    """
    处理设备心跳消息

    PRD: fcu/{sn}/state/heartbeat
    {"online": true, "mode": "FOLLOW", "battery": 85, "faultCode": 0}
    """
    logger.debug("Handling heartbeat", sn=sn, payload=payload)

    device = await Device.find_one(Device.sn == sn)
    if not device:
        logger.warning("Heartbeat from unknown device", sn=sn)
        return

    # 更新设备状态
    device.status = DeviceStatus.ONLINE if payload.get("online") else DeviceStatus.OFFLINE
    device.operation_mode = OperationMode(payload.get("mode", "IDLE"))
    device.last_online_at = datetime.utcnow()

    # 更新遥测数据
    if device.telemetry is None:
        device.telemetry = DeviceTelemetry()

    if "battery" in payload:
        device.telemetry.battery_percent = payload["battery"]

    await device.save()
    logger.debug("Heartbeat processed", sn=sn)


async def handle_telemetry(sn: str, payload: dict):
    """
    处理高频遥测数据

    PRD: fcu/{sn}/telemetry
    {"timestamp": 1677654321, "loc": {"x":1.1,"y":2.2}, "speed": 1.5, "distanceToLeader": 0.8}
    """
    logger.debug("Handling telemetry", sn=sn)

    device = await Device.find_one(Device.sn == sn)
    if not device:
        return

    # 更新位置信息（如果有GPS坐标）
    loc = payload.get("loc")
    if loc and isinstance(loc, dict):
        # 这里假设 loc 包含经纬度，实际可能需要坐标转换
        if "longitude" in loc and "latitude" in loc:
            device.location = DeviceLocation(
                longitude=loc["longitude"],
                latitude=loc["latitude"],
                altitude=loc.get("altitude"),
                timestamp=datetime.utcnow()
            )

    # 更新遥测数据
    if device.telemetry is None:
        device.telemetry = DeviceTelemetry()

    if "speed" in payload:
        device.telemetry.speed_ms = payload["speed"]
    if "distanceToLeader" in payload:
        device.telemetry.distance_to_leader_m = payload["distanceToLeader"]

    await device.save()

    # TODO: 同时写入 InfluxDB 用于历史查询


async def handle_alarm(sn: str, payload: dict):
    """
    处理设备告警

    PRD: fcu/{sn}/event/alarm
    {"level": "ERROR", "code": "E_MOTOR_OVERHEAT", "msg": "电机温度超过100°C"}
    """
    logger.warning("Device alarm received", sn=sn, payload=payload)

    device = await Device.find_one(Device.sn == sn)
    if not device:
        return

    # 更新设备状态为故障
    device.status = DeviceStatus.FAULT
    await device.save()

    # TODO: 创建告警记录到 Alert Service
    # TODO: 发送通知（WebSocket/短信/邮件）


async def handle_binding_event(sn: str, payload: dict):
    """
    处理设备绑定关系事件

    PRD: fcu/{sn}/event/binding
    {"event": "PAIRED", "targetType": "NAV_MASTER", "targetSn": "NAV001"}
    """
    logger.info("Binding event received", sn=sn, payload=payload)

    event_type = payload.get("event")
    target_sn = payload.get("targetSn")

    device = await Device.find_one(Device.sn == sn)
    if not device:
        return

    if event_type == "PAIRED":
        # 查找目标设备
        target = await Device.find_one(Device.sn == target_sn)
        if target:
            device.leader_device_id = str(target.id)
            await device.save()
            logger.info("Device paired", sn=sn, leader=target_sn)

    elif event_type == "UNPAIRED":
        device.leader_device_id = None
        await device.save()
        logger.info("Device unpaired", sn=sn)
