from fastapi import APIRouter

from .alerts import router as alerts_router
from .rules import router as rules_router

router = APIRouter(prefix="/api/v1")
router.include_router(alerts_router, prefix="/alerts", tags=["告警管理"])
router.include_router(rules_router, prefix="/rules", tags=["告警规则"])

__all__ = ["router"]