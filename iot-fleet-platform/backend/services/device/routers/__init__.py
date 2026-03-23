from fastapi import APIRouter

from .devices import router as device_router
from .registration import router as registration_router

# 主路由
router = APIRouter(prefix="/api/v1")

# 注册子路由
router.include_router(device_router, prefix="/devices", tags=["设备管理"])
router.include_router(registration_router, prefix="/registration", tags=["设备注册"])

__all__ = ["router"]