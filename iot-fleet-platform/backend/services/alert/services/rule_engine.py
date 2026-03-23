"""
告警规则引擎
实时监控数据流，触发告警规则
"""
import asyncio
from typing import Dict, List, Optional

from common.logger import get_logger

logger = get_logger(__name__)


class Rule:
    """告警规则定义"""

    def __init__(
        self,
        rule_id: str,
        name: str,
        metric: str,
        operator: str,
        threshold: float,
        level: str,
        duration: int = 0,  # 持续多长时间触发（秒）
    ):
        self.rule_id = rule_id
        self.name = name
        self.metric = metric
        self.operator = operator
        self.threshold = threshold
        self.level = level
        self.duration = duration
        self.enabled = True

    def evaluate(self, value: float) -> bool:
        """评估规则条件"""
        if not self.enabled:
            return False

        if self.operator == ">":
            return value > self.threshold
        elif self.operator == ">=":
            return value >= self.threshold
        elif self.operator == "<":
            return value < self.threshold
        elif self.operator == "<=":
            return value <= self.threshold
        elif self.operator == "==":
            return value == self.threshold
        elif self.operator == "!=":
            return value != self.threshold
        return False


class RuleEngine:
    """
    规则引擎

    - 加载告警规则
    - 处理遥测数据流
    - 触发告警通知
    """

    def __init__(self):
        self.rules: Dict[str, Rule] = {}
        self.running = False
        self.process_task: Optional[asyncio.Task] = None
        self.data_queue: asyncio.Queue = asyncio.Queue()

    async def start(self):
        """启动规则引擎"""
        self.running = True

        # 加载规则
        await self.load_rules()

        # 启动处理任务
        self.process_task = asyncio.create_task(self._process_loop())

        logger.info("Rule engine started", rules_count=len(self.rules))

    async def stop(self):
        """停止规则引擎"""
        self.running = False

        if self.process_task:
            self.process_task.cancel()
            try:
                await self.process_task
            except asyncio.CancelledError:
                pass

        logger.info("Rule engine stopped")

    async def load_rules(self):
        """从数据库加载规则"""
        # TODO: 从 MongoDB 加载
        # 默认规则
        self.rules = {
            "rule_001": Rule(
                rule_id="rule_001",
                name="低电量告警",
                metric="battery_percent",
                operator="<",
                threshold=20,
                level="WARNING",
            ),
            "rule_002": Rule(
                rule_id="rule_002",
                name="电机过热告警",
                metric="motor_temperature_c",
                operator=">",
                threshold=80,
                level="ERROR",
            ),
            "rule_003": Rule(
                rule_id="rule_003",
                name="队形松散告警",
                metric="formation_deviation",
                operator=">",
                threshold=0.5,
                level="WARNING",
                duration=30,  # 持续30秒
            ),
        }

    async def feed_telemetry(self, device_sn: str, telemetry: dict):
        """
        接收遥测数据

        Args:
            device_sn: 设备序列号
            telemetry: 遥测数据字典
        """
        await self.data_queue.put({
            "device_sn": device_sn,
            "telemetry": telemetry,
            "timestamp": asyncio.get_event_loop().time(),
        })

    async def _process_loop(self):
        """数据处理循环"""
        while self.running:
            try:
                # 获取数据
                data = await asyncio.wait_for(
                    self.data_queue.get(),
                    timeout=1.0
                )

                # 评估规则
                await self._evaluate_rules(data)

            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error("Rule processing error", error=str(e))

    async def _evaluate_rules(self, data: dict):
        """评估所有规则"""
        device_sn = data["device_sn"]
        telemetry = data["telemetry"]

        for rule in self.rules.values():
            # 获取指标值
            metric_value = telemetry.get(rule.metric)
            if metric_value is None:
                continue

            # 评估规则
            if rule.evaluate(metric_value):
                logger.warning(
                    "Rule triggered",
                    rule_id=rule.rule_id,
                    device_sn=device_sn,
                    metric=rule.metric,
                    value=metric_value,
                    threshold=rule.threshold,
                )

                # 触发告警
                await self._trigger_alert(rule, device_sn, metric_value)

    async def _trigger_alert(self, rule: Rule, device_sn: str, value: float):
        """触发告警"""
        # TODO: 创建告警记录
        # TODO: 发送通知（WebSocket/短信/邮件）

        alert_data = {
            "rule_id": rule.rule_id,
            "device_sn": device_sn,
            "level": rule.level,
            "code": rule.name,
            "message": f"{rule.name}: {value}",
            "timestamp": asyncio.get_event_loop().time(),
        }

        logger.info("Alert triggered", alert=alert_data)

        # 发送到通知服务
        # await notification_service.send(alert_data)


# 全局规则引擎实例
rule_engine = RuleEngine()
