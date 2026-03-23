"""
MQTT 客户端服务
管理与 EMQX 的消息收发
"""
import asyncio
import json
from typing import Callable, Dict, Optional

import paho.mqtt.client as mqtt

from common.config import get_settings
from common.logger import get_logger

logger = get_logger(__name__)


class MQTTClient:
    """
    MQTT 客户端封装

    Topic 约定:
    - 订阅: fcu/{sn}/+/+ (接收设备上报)
    - 发布: fcu/{sn}/cmd/{type}/request (下发指令)
    """

    def __init__(self):
        self.client: Optional[mqtt.Client] = None
        self.settings = get_settings()
        self.message_handlers: Dict[str, Callable] = {}
        self.connected = False

    async def connect(self):
        """连接 MQTT Broker"""
        if self.connected:
            return

        try:
            self.client = mqtt.Client(
                client_id=f"platform-service-{asyncio.current_task().get_name()}",
                protocol=mqtt.MQTTv311
            )

            # 设置回调
            self.client.on_connect = self._on_connect
            self.client.on_message = self._on_message
            self.client.on_disconnect = self._on_disconnect

            # 连接
            self.client.connect(
                host=self.settings.emqx_host,
                port=self.settings.emqx_port,
                keepalive=60
            )

            # 启动网络循环
            self.client.loop_start()

            # 等待连接成功
            for _ in range(10):
                if self.connected:
                    break
                await asyncio.sleep(0.1)

            logger.info(
                "MQTT client connected",
                host=self.settings.emqx_host,
                port=self.settings.emqx_port
            )

        except Exception as e:
            logger.error("MQTT connection failed", error=str(e))
            from common.exceptions import MQTTConnectionException
            raise MQTTConnectionException(
                self.settings.emqx_host,
                self.settings.emqx_port,
                str(e)
            )

    def _on_connect(self, client, userdata, flags, rc):
        """连接回调"""
        if rc == 0:
            self.connected = True
            logger.info("MQTT connected successfully")

            # 订阅设备上报主题
            self.client.subscribe("fcu/+/+/+", qos=1)
            self.client.subscribe("fcu/+/register", qos=1)
        else:
            logger.error("MQTT connection failed", return_code=rc)

    def _on_disconnect(self, client, userdata, rc):
        """断开连接回调"""
        self.connected = False
        logger.warning("MQTT disconnected", return_code=rc)

    def _on_message(self, client, userdata, msg):
        """消息接收回调"""
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode('utf-8'))

            logger.debug("MQTT message received", topic=topic)

            # 解析 topic
            # 格式: fcu/{sn}/{category}/{type}
            parts = topic.split('/')
            if len(parts) >= 3 and parts[0] == 'fcu':
                sn = parts[1]
                category = parts[2] if len(parts) > 2 else None
                msg_type = parts[3] if len(parts) > 3 else None

                # 分发处理
                asyncio.create_task(
                    self._handle_message(sn, category, msg_type, payload)
                )

        except json.JSONDecodeError:
            logger.error("Invalid JSON in MQTT message", topic=msg.topic)
        except Exception as e:
            logger.error("Error handling MQTT message", error=str(e))

    async def _handle_message(self, sn: str, category: str, msg_type: str, payload: dict):
        """处理接收到的消息"""
        handler_key = f"{category}/{msg_type}"

        if handler_key in self.message_handlers:
            try:
                await self.message_handlers[handler_key](sn, payload)
            except Exception as e:
                logger.error(
                    "Handler execution failed",
                    handler=handler_key,
                    sn=sn,
                    error=str(e)
                )
        else:
            logger.debug("No handler for message", handler_key=handler_key)

    def register_handler(self, category: str, msg_type: str, handler: Callable):
        """注册消息处理器"""
        handler_key = f"{category}/{msg_type}"
        self.message_handlers[handler_key] = handler
        logger.info("MQTT handler registered", handler_key=handler_key)

    async def publish_command(self, device_sn: str, command: str, params: dict = None):
        """
        向设备下发指令

        Args:
            device_sn: 设备序列号
            command: 指令类型 (SET_MODE, LOCK, UNLOCK, REBOOT)
            params: 指令参数
        """
        if not self.connected:
            logger.warning("MQTT not connected, cannot publish command")
            return

        topic = f"fcu/{device_sn}/cmd/{command.lower()}/request"

        message = {
            "cmdId": command,
            "reqId": f"req_{asyncio.get_event_loop().time()}",
            "params": params or {},
            "timestamp": asyncio.get_event_loop().time()
        }

        self.client.publish(
            topic=topic,
            payload=json.dumps(message),
            qos=1
        )

        logger.info(
            "Command published",
            device_sn=device_sn,
            command=command,
            topic=topic
        )

    async def disconnect(self):
        """断开连接"""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            self.connected = False
            logger.info("MQTT client disconnected")


# 全局 MQTT 客户端实例
mqtt_client = MQTTClient()
