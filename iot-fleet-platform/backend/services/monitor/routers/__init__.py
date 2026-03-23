from fastapi import APIRouter

from .map import router as map_router
from .fleet import router as fleet_router
from .telemetry import router as telemetry_router

router = APIRouter(prefix="/api/v1")
router.include_router(map_router, prefix="/map", tags=["地图监控"])
router.include_router(fleet_router, prefix="/fleet", tags=["编队管理"])
router.include_router(telemetry_router, prefix="/telemetry", tags=["遥测数据"])

__all__ = ["router"]