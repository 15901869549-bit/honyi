"""
遥测数据 API
"""
from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Query

from common.response import success_response

router = APIRouter()


@router.get("/devices/{sn}/latest")
async def get_latest_telemetry(sn: str):
    """获取设备最新遥测数据"""
    telemetry = {
        "sn": sn,
        "timestamp": datetime.utcnow().isoformat(),
        "battery_percent": 85,
        "speed_ms": 1.5,
        "distance_to_leader_m": 0.8,
        "motor_temperature_c": 45,
        "cpu_temperature_c": 55,
        "location": {
            "longitude": 121.4737,
            "latitude": 31.2304,
            "accuracy": 0.5,
        },
    }
    return success_response(data=telemetry)


@router.get("/devices/{sn}/history")
async def get_telemetry_history(
    sn: str,
    metric: str = Query(..., description="指标名称: battery, speed, temperature"),
    start_time: Optional[datetime] = Query(None),
    end_time: Optional[datetime] = Query(None),
    interval: str = Query("1m", description="聚合间隔: 1s, 1m, 5m, 1h"),
):
    """
    获取设备遥测历史数据

    - 用于数字孪生仪表盘
    - 支持时间范围查询
    - 支持数据聚合
    """
    # 默认查询最近1小时
    if not end_time:
        end_time = datetime.utcnow()
    if not start_time:
        start_time = end_time - timedelta(hours=1)

    # TODO: 从 InfluxDB 查询时序数据
    # 模拟数据
    data_points = []
    current = start_time
    while current < end_time:
        data_points.append({
            "timestamp": current.isoformat(),
            "value": 80 + (current.minute % 10),  # 模拟数据
        })
        current += timedelta(minutes=1)

    return success_response(data={
        "sn": sn,
        "metric": metric,
        "start_time": start_time.isoformat(),
        "end_time": end_time.isoformat(),
        "data_points": data_points,
    })


@router.get("/devices/{sn}/dashboard")
async def get_device_dashboard(sn: str):
    """
    获取设备数字孪生仪表盘数据

    - 多指标实时展示
    - 历史曲线
    - 统计信息
    """
    dashboard = {
        "sn": sn,
        "realtime": {
            "battery": 85,
            "speed": 1.5,
            "motor_temp": 45,
            "cpu_temp": 55,
            "location": {"longitude": 121.4737, "latitude": 31.2304},
        },
        "statistics": {
            "today_runtime_hours": 6.5,
            "today_distance_km": 12.3,
            "avg_speed_ms": 1.2,
        },
        "alerts": [],
    }
    return success_response(data=dashboard)
