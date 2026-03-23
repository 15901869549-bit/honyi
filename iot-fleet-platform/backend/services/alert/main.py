"""
告警中心服务 - 主入口
提供告警规则、告警通知、告警历史管理
"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI

from common.config import get_settings
from common.database import db_lifespan
from common.logger import configure_logging, get_logger
from common.middleware import setup_exception_handlers, setup_middlewares
from common.response import success_response

from services.alert.routers import router as alert_router

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    configure_logging(settings.log_level, settings.service_name)
    logger.info(f"Starting {settings.service_name} v{settings.service_version}")

    # 启动告警规则引擎
    from services.alert.services.rule_engine import rule_engine
    await rule_engine.start()

    yield

    # 关闭
    logger.info(f"Shutting down {settings.service_name}")
    await rule_engine.stop()


app = FastAPI(
    title="告警中心服务",
    description="IoT Fleet Platform - 告警管理与通知",
    version=settings.service_version,
    lifespan=lifespan,
)

setup_middlewares(app)
setup_exception_handlers(app)
app.include_router(alert_router)


@app.get("/health")
async def health_check():
    return success_response(data={
        "service": settings.service_name,
        "version": settings.service_version,
        "status": "healthy"
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.service_host,
        port=settings.service_port,
        reload=settings.debug
    )
