"""
实时监控服务 - 主入口
提供地图展示、数字孪生、编队监控等能力
"""
import sys
from contextlib import asynccontextmanager
from pathlib import Path

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI
from fastapi.websockets import WebSocket, WebSocketDisconnect

from common.config import get_settings
from common.database import db_lifespan
from common.logger import configure_logging, get_logger
from common.middleware import setup_exception_handlers, setup_middlewares
from common.response import success_response

from services.monitor.routers import router as monitor_router
from services.monitor.services.websocket_manager import ws_manager

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    configure_logging(settings.log_level, settings.service_name)
    logger.info(f"Starting {settings.service_name} v{settings.service_version}")

    # 启动 WebSocket 广播任务
    await ws_manager.start_broadcast_task()

    yield

    # 关闭
    logger.info(f"Shutting down {settings.service_name}")
    await ws_manager.stop()


app = FastAPI(
    title="实时监控服务",
    description="IoT Fleet Platform - 实时地图监控与数字孪生",
    version=settings.service_version,
    lifespan=lifespan,
)

setup_middlewares(app)
setup_exception_handlers(app)
app.include_router(monitor_router)


@app.get("/health")
async def health_check():
    return success_response(data={
        "service": settings.service_name,
        "version": settings.service_version,
        "status": "healthy"
    })


@app.websocket("/ws/realtime")
async def realtime_websocket(websocket: WebSocket):
    """
    WebSocket 实时数据推送
    前端地图实时显示设备位置
    """
    await ws_manager.connect(websocket)
    try:
        while True:
            # 接收前端消息（订阅/取消订阅）
            data = await websocket.receive_json()
            await ws_manager.handle_message(websocket, data)
    except WebSocketDisconnect:
        await ws_manager.disconnect(websocket)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.service_host,
        port=settings.service_port,
        reload=settings.debug
    )
