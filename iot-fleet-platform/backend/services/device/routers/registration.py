"""
设备注册 API 路由
处理 FCU 首次上电自动注册
"""
from datetime import datetime

from fastapi import APIRouter

from common.config import get_settings
from common.exceptions import DeviceAlreadyRegisteredException
from common.logger import get_logger
from common.response import success_response
from services.device.models import (
    Device,
    DeviceStatus,
    DeviceRegistrationRequest,
    DeviceRegistrationResponse,
)
from services.device.services.auth import generate_device_token

router = APIRouter()
logger = get_logger(__name__)


@router.post("", response_model=dict)
async def register_device(request: DeviceRegistrationRequest):
    """
    设备自动注册接口

    - FCU 首次上电后调用
    - 自动生成认证令牌
    - 返回 MQTT 连接信息
    """
    logger.info("Device registration request", sn=request.sn, type=request.type)

    # 检查设备是否已注册
    existing = await Device.find_one(Device.sn == request.sn)

    if existing and existing.status != DeviceStatus.INACTIVE:
        logger.warning("Device already registered", sn=request.sn)
        raise DeviceAlreadyRegisteredException(request.sn)

    # 生成认证令牌
    auth_token = generate_device_token(request.sn)
    settings = get_settings()

    if existing:
        # 重新激活已注销设备
        existing.status = DeviceStatus.ACTIVE
        existing.auth_token = auth_token
        existing.auth_token_expires_at = datetime.utcnow()
        existing.hardware_version = request.hardware_version
        existing.firmware_version = request.firmware_version
        existing.activated_at = datetime.utcnow()
        await existing.save()
        device = existing
    else:
        # 创建设备记录
        device = Device(
            sn=request.sn,
            type=request.type,
            status=DeviceStatus.ACTIVE,
            hardware_version=request.hardware_version,
            firmware_version=request.firmware_version,
            auth_token=auth_token,
            activated_at=datetime.utcnow(),
        )
        await device.insert()

    logger.info("Device registered successfully", sn=request.sn)

    # 返回注册响应
    response = DeviceRegistrationResponse(
        sn=device.sn,
        status=device.status,
        auth_token=device.auth_token,
        mqtt_broker=settings.emqx_host,
        mqtt_port=settings.emqx_port,
    )

    return success_response(
        data=response.model_dump(),
        message="设备注册成功"
    )


@router.post("/{sn}/activate")
async def activate_device(sn: str):
    """激活设备（从 INACTIVE 转为 ACTIVE）"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    device.status = DeviceStatus.ACTIVE
    device.activated_at = datetime.utcnow()
    await device.save()

    return success_response(message="设备已激活")


@router.post("/{sn}/refresh-token")
async def refresh_device_token(sn: str):
    """刷新设备认证令牌"""
    device = await Device.find_one(Device.sn == sn)

    if not device:
        from common.exceptions import DeviceNotFoundException
        raise DeviceNotFoundException(sn)

    # 生成新令牌
    new_token = generate_device_token(sn)
    device.auth_token = new_token
    device.auth_token_expires_at = datetime.utcnow()
    await device.save()

    return success_response(
        data={"auth_token": new_token},
        message="令牌已刷新"
    )
