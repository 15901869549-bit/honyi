"""
设备管理服务 - 主入口
提供设备注册、管理、远程控制等能力
"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI

from beanie import init_beanie
from motor.motor_asyncio import AsyncIOMotorClient

from common.config import get_settings
from common.database import db_lifespan
from common.logger import configure_logging, get_logger
from common.middleware import setup_exception_handlers, setup_middlewares
from common.response import success_response

from services.device.models import Device, DeviceRelation
from services.device.routers import router as device_router
from services.device.services.mqtt_client import mqtt_client

settings = get_settings()
logger = get_logger(__name__)


async def init_mongodb():
    """初始化 MongoDB 和 Beanie ODM"""
    client = AsyncIOMotorClient(settings.mongodb_uri)
    await init_beanie(
        database=client[settings.mongodb_db_name],
        document_models=[Device, DeviceRelation]
    )
    logger.info("Beanie ODM initialized")


async def init_mqtt():
    """初始化 MQTT 连接"""
    await mqtt_client.connect()

    # 注册消息处理器
    from services.device.services.message_handlers import (
        handle_heartbeat,
        handle_telemetry,
        handle_alarm,
        handle_binding_event,
    )

    mqtt_client.register_handler("state", "heartbeat", handle_heartbeat)
    mqtt_client.register_handler("telemetry", "", handle_telemetry)
    mqtt_client.register_handler("event", "alarm", handle_alarm)
    mqtt_client.register_handler("event", "binding", handle_binding_event)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动
    configure_logging(settings.log_level, settings.service_name)
    logger.info(f"Starting {settings.service_name} v{settings.service_version}")

    # 初始化数据库
    await init_mongodb()

    # 初始化 MQTT
    await init_mqtt()

    yield

    # 关闭
    logger.info(f"Shutting down {settings.service_name}")
    await mqtt_client.disconnect()


# 创建 FastAPI 应用
app = FastAPI(
    title="设备管理服务",
    description="IoT Fleet Platform - 设备全生命周期管理",
    version=settings.service_version,
    lifespan=lifespan,
)

# 配置中间件
setup_middlewares(app)
setup_exception_handlers(app)

# 注册路由
app.include_router(device_router)


@app.get("/health")
async def health_check():
    """健康检查接口"""
    return success_response(data={
        "service": settings.service_name,
        "version": settings.service_version,
        "status": "healthy"
    })


@app.get("/")
async def root():
    """根路径"""
    return success_response(data={
        "service": settings.service_name,
        "version": settings.service_version,
        "docs_url": "/docs"
    })


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.service_host,
        port=settings.service_port,
        reload=settings.debug
    )
