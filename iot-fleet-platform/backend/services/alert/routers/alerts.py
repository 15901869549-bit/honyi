"""
告警管理 API
"""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel

from common.response import success_response, paginated_response

router = APIRouter()


class AlertCreateRequest(BaseModel):
    """创建告警请求"""
    device_sn: str
    level: str  # INFO, WARNING, ERROR, CRITICAL
    code: str
    message: str
    metadata: Optional[dict] = None


@router.get("")
async def list_alerts(
    level: Optional[str] = Query(None, description="告警级别"),
    device_sn: Optional[str] = Query(None),
    status: Optional[str] = Query("active", description="告警状态: active, resolved"),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """
    获取告警列表

    - 支持按级别、设备、状态筛选
    - 支持时间范围查询
    """
    # 模拟数据
    alerts = [
        {
            "id": "alert_001",
            "device_sn": "FCU001",
            "level": "WARNING",
            "code": "LOW_BATTERY",
            "message": "设备电量低于20%",
            "status": "active",
            "created_at": "2026-03-23T10:00:00Z",
            "resolved_at": None,
        },
        {
            "id": "alert_002",
            "device_sn": "FCU002",
            "level": "ERROR",
            "code": "MOTOR_OVERHEAT",
            "message": "电机温度过高",
            "status": "active",
            "created_at": "2026-03-23T09:30:00Z",
            "resolved_at": None,
        },
    ]

    return paginated_response(
        items=alerts,
        total=len(alerts),
        page=page,
        page_size=page_size,
    )


@router.post("")
async def create_alert(request: AlertCreateRequest):
    """
    创建告警（由其他服务调用）

    - 通常由规则引擎或设备服务自动触发
    """
    # TODO: 保存到数据库
    # TODO: 触发通知（WebSocket/短信/邮件）
    return success_response(
        data={"alert_id": "alert_new"},
        message="告警已创建"
    )


@router.get("/{alert_id}")
async def get_alert_detail(alert_id: str):
    """获取告警详情"""
    alert = {
        "id": alert_id,
        "device_sn": "FCU001",
        "level": "WARNING",
        "code": "LOW_BATTERY",
        "message": "设备电量低于20%",
        "metadata": {
            "battery_percent": 15,
            "threshold": 20,
        },
        "status": "active",
        "created_at": "2026-03-23T10:00:00Z",
        "resolved_at": None,
        "resolved_by": None,
    }
    return success_response(data=alert)


@router.post("/{alert_id}/resolve")
async def resolve_alert(alert_id: str, resolved_by: str = "system"):
    """解决告警"""
    # TODO: 更新告警状态
    return success_response(message="告警已解决")


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: str, acknowledged_by: str):
    """确认告警（已知晓，正在处理）"""
    return success_response(message="告警已确认")


@router.get("/summary/dashboard")
async def get_alert_summary():
    """
    获取告警统计看板

    - 各级别告警数量
    - 趋势分析
    """
    summary = {
        "total_active": 5,
        "by_level": {
            "CRITICAL": 0,
            "ERROR": 2,
            "WARNING": 3,
            "INFO": 0,
        },
        "by_device_type": {
            "FCU": 4,
            "NAV_MASTER": 1,
        },
        "trend_24h": [
            {"hour": "10:00", "count": 2},
            {"hour": "11:00", "count": 3},
        ],
    }
    return success_response(data=summary)
