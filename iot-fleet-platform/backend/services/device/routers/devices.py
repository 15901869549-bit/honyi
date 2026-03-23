"""
设备管理 API 路由
"""
from typing import Optional

from fastapi import APIRouter, Depends, Query

from common.response import success_response, paginated_response
from services.device.models import (
    Device,
    DeviceType,
    DeviceStatus,
    DeviceListQuery,
)

router = APIRouter()


@router.get("")
async def list_devices(
    type: Optional[DeviceType] = Query(None, description="设备类型"),
    status: Optional[DeviceStatus] = Query(None, description="设备状态"),
    customer_id: Optional[str] = Query(None, description="客户ID"),
    fleet_id: Optional[str] = Query(None, description="编队ID"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
):
    """
    获取设备列表

    - 支持按类型、状态、客户、编队筛选
    - 支持分页
    """
    # 构建查询条件
    query = {}
    if type:
        query["type"] = type
    if status:
        query["status"] = status
    if customer_id:
        query["customer_id"] = customer_id
    if fleet_id:
        query["fleet_id"] = fleet_id

    # 查询总数
    total = await Device.find(query).count()

    # 分页查询
    skip = (page - 1) * page_size
    devices = await Device.find(query).skip(skip).limit(page_size).to_list()

    return paginated_response(
        items=[device.model_dump() for device in devices],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/{sn}")
async def get_device(sn: str):
    """获取单个设备详情"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    return success_response(data=device.model_dump())


@router.put("/{sn}")
async def update_device(sn: str, update_data: dict):
    """更新设备信息"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    # 更新字段
    for key, value in update_data.items():
        if hasattr(device, key) and key not in ["id", "sn", "created_at"]:
            setattr(device, key, value)

    await device.save()

    return success_response(data=device.model_dump(), message="设备更新成功")


@router.delete("/{sn}")
async def delete_device(sn: str):
    """删除设备（逻辑删除）"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    # 软删除：将状态改为 INACTIVE
    device.status = DeviceStatus.INACTIVE
    await device.save()

    return success_response(message="设备已删除")


@router.get("/{sn}/status")
async def get_device_status(sn: str):
    """获取设备实时状态"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    status_data = {
        "sn": device.sn,
        "status": device.status,
        "operation_mode": device.operation_mode,
        "telemetry": device.telemetry.model_dump() if device.telemetry else None,
        "location": device.location.model_dump() if device.location else None,
        "last_online_at": device.last_online_at,
    }

    return success_response(data=status_data)


@router.post("/{sn}/command")
async def send_command(sn: str, command: dict):
    """
    向设备下发指令

    - cmd: 指令类型 (LOCK, UNLOCK, SET_MODE, REBOOT)
    - params: 指令参数
    """
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    # 这里调用 MQTT 服务下发指令
    from services.device.services.mqtt_client import mqtt_client

    await mqtt_client.publish_command(
        device_sn=sn,
        command=command.get("cmd"),
        params=command.get("params", {})
    )

    return success_response(message="指令已下发")
