"""
编队管理 API
"""
from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel

from common.response import success_response

router = APIRouter()


class FormationCreateRequest(BaseModel):
    """创建编队请求"""
    name: str
    leader_sn: str
    member_sns: list[str]
    formation_type: str = "LINE"  # LINE, V_SHAPE, CUSTOM


@router.get("")
async def list_fleets(
    status: Optional[str] = Query(None, description="编队状态"),
    customer_id: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """获取编队列表"""
    fleets = [
        {
            "id": "fleet_001",
            "name": "运输编队-A",
            "leader": {"sn": "NAV001", "name": "领航器-001"},
            "members": [
                {"sn": "FCU001", "status": "ONLINE", "position": 1},
                {"sn": "FCU002", "status": "ONLINE", "position": 2},
            ],
            "status": "ACTIVE",
            "health_score": 95,
            "created_at": "2026-03-20T10:00:00Z",
        }
    ]
    return success_response(data=fleets)


@router.post("")
async def create_fleet(request: FormationCreateRequest):
    """创建新编队"""
    # TODO: 验证设备存在且空闲
    # TODO: 发送编队组建指令到设备
    return success_response(data={"fleet_id": "fleet_new"}, message="编队创建成功")


@router.get("/{fleet_id}")
async def get_fleet_detail(fleet_id: str):
    """获取编队详情"""
    fleet = {
        "id": fleet_id,
        "name": "运输编队-A",
        "leader": {"sn": "NAV001", "name": "领航器-001"},
        "members": [
            {"sn": "FCU001", "status": "ONLINE", "position": 1, "battery": 85},
            {"sn": "FCU002", "status": "ONLINE", "position": 2, "battery": 72},
        ],
        "formation": {
            "type": "LINE",
            "spacing_m": 1.5,
        },
        "health": {
            "score": 95,
            "warnings": [],
        },
        "current_task": None,
    }
    return success_response(data=fleet)


@router.post("/{fleet_id}/dissolve")
async def dissolve_fleet(fleet_id: str):
    """解散编队"""
    # TODO: 发送解散指令到所有成员
    return success_response(message="编队已解散")


@router.get("/{fleet_id}/health")
async def get_fleet_health(fleet_id: str):
    """
    获取编队健康状态

    - 队形偏差分析
    - 成员状态汇总
    """
    health = {
        "score": 95,
        "formation_deviation": {
            "average_m": 0.15,
            "max_m": 0.3,
            "status": "GOOD",
        },
        "members_status": {
            "online": 3,
            "offline": 0,
            "fault": 0,
        },
        "warnings": [],
    }
    return success_response(data=health)
