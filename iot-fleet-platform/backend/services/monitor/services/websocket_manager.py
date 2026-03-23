"""
WebSocket 连接管理器
实现实时数据推送到前端地图
"""
import asyncio
import json
from typing import Dict, List, Set

from fastapi import WebSocket

from common.logger import get_logger

logger = get_logger(__name__)


class WebSocketManager:
    """
    WebSocket 管理器

    - 管理多个客户端连接
    - 支持订阅/取消订阅特定设备/编队
    - 广播实时位置更新
    """

    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.subscriptions: Dict[WebSocket, Set[str]] = {}  # 客户端订阅的设备SN列表
        self.broadcast_task: asyncio.Task = None
        self.running = False

    async def connect(self, websocket: WebSocket):
        """接受新连接"""
        await websocket.accept()
        self.active_connections.append(websocket)
        self.subscriptions[websocket] = set()  # 初始订阅为空
        logger.info("WebSocket connected", total_connections=len(self.active_connections))

    async def disconnect(self, websocket: WebSocket):
        """断开连接"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        if websocket in self.subscriptions:
            del self.subscriptions[websocket]
        logger.info("WebSocket disconnected", total_connections=len(self.active_connections))

    async def handle_message(self, websocket: WebSocket, data: dict):
        """处理客户端消息"""
        msg_type = data.get("type")

        if msg_type == "subscribe":
            # 订阅设备
            device_sns = data.get("devices", [])
            self.subscriptions[websocket].update(device_sns)
            await websocket.send_json({
                "type": "subscribed",
                "devices": list(self.subscriptions[websocket])
            })

        elif msg_type == "unsubscribe":
            # 取消订阅
            device_sns = data.get("devices", [])
            self.subscriptions[websocket].difference_update(device_sns)
            await websocket.send_json({
                "type": "unsubscribed",
                "devices": list(self.subscriptions[websocket])
            })

        elif msg_type == "subscribe_area":
            # 订阅地图区域（边界框）
            bounds = data.get("bounds")  # [swlng, swlat, nelng, nelat]
            logger.info("Client subscribed to area", bounds=bounds)

    async def broadcast(self, message: dict):
        """广播消息给所有连接"""
        disconnected = []

        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.append(connection)

        # 清理断开的连接
        for conn in disconnected:
            await self.disconnect(conn)

    async def broadcast_device_update(self, device_sn: str, data: dict):
        """
        向订阅了该设备的客户端推送更新
        """
        message = {
            "type": "device_update",
            "sn": device_sn,
            "data": data,
            "timestamp": asyncio.get_event_loop().time()
        }

        for connection, subscriptions in self.subscriptions.items():
            if device_sn in subscriptions or "*" in subscriptions:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass

    async def _broadcast_loop(self):
        """后台广播任务 - 定期推送设备位置更新"""
        while self.running:
            try:
                # TODO: 从 Redis/消息队列获取最新设备位置
                # 模拟推送
                if self.active_connections:
                    await self.broadcast({
                        "type": "heartbeat",
                        "timestamp": asyncio.get_event_loop().time(),
                        "active_connections": len(self.active_connections)
                    })

                await asyncio.sleep(2)  # 每2秒广播一次

            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Broadcast loop error", error=str(e))
                await asyncio.sleep(5)

    async def start_broadcast_task(self):
        """启动后台广播任务"""
        if self.broadcast_task is None:
            self.running = True
            self.broadcast_task = asyncio.create_task(self._broadcast_loop())
            logger.info("WebSocket broadcast task started")

    async def stop(self):
        """停止管理器"""
        self.running = False
        if self.broadcast_task:
            self.broadcast_task.cancel()
            try:
                await self.broadcast_task
            except asyncio.CancelledError:
                pass

        # 关闭所有连接
        for connection in self.active_connections[:]:
            await self.disconnect(connection)

        logger.info("WebSocket manager stopped")


# 全局管理器实例
ws_manager = WebSocketManager()
