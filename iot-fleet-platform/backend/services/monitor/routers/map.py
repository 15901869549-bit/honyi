"""
地图监控 API
"""
from typing import Optional

from fastapi import APIRouter, Query

from common.response import success_response

router = APIRouter()


@router.get("/devices")
async def get_map_devices(
    bounds: Optional[str] = Query(None, description="地图边界 swlng,swlat,nelng,nelat"),
    fleet_id: Optional[str] = Query(None),
    customer_id: Optional[str] = Query(None),
):
    """
    获取地图显示的设备列表

    - 支持地图边界筛选
    - 支持按编队、客户筛选
    - 返回设备位置、状态、朝向
    """
    # TODO: 从数据库查询设备
    # 模拟数据
    devices = [
        {
            "sn": "FCU001",
            "name": "机器人-001",
            "type": "FCU",
            "status": "ONLINE",
            "location": {"longitude": 121.4737, "latitude": 31.2304, "heading": 90},
            "battery": 85,
            "speed": 1.5,
        },
        {
            "sn": "FCU002",
            "name": "机器人-002",
            "type": "FCU",
            "status": "ONLINE",
            "location": {"longitude": 121.4747, "latitude": 31.2314, "heading": 90},
            "battery": 72,
            "speed": 1.2,
        },
    ]

    return success_response(data=devices)


@router.get("/fleets")
async def get_map_fleets(
    customer_id: Optional[str] = Query(None),
):
    """
    获取地图显示的编队列表

    - 显示编队边界和成员位置
    - 编队健康状态颜色标识
    """
    fleets = [
        {
            "id": "fleet_001",
            "name": "编队-001",
            "leader_sn": "NAV001",
            "members": ["FCU001", "FCU002", "FCU003"],
            "status": "HEALTHY",
            "center_location": {"longitude": 121.4737, "latitude": 31.2304},
        }
    ]

    return success_response(data=fleets)


@router.get("/heatmap")
async def get_heatmap_data(
    time_range: str = Query("1h", description="时间范围: 1h, 24h, 7d"),
):
    """
    获取热力图数据

    - 显示设备活动热点区域
    - 用于分析高频运输路径
    """
    # TODO: 从 InfluxDB 查询位置聚合数据
    return success_response(data=[])
