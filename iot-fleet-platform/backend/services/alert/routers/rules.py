"""
告警规则 API
"""
from typing import Optional

from fastapi import APIRouter, Query
from pydantic import BaseModel

from common.response import success_response

router = APIRouter()


class RuleCreateRequest(BaseModel):
    """创建告警规则请求"""
    name: str
    description: Optional[str] = None
    enabled: bool = True
    condition: dict  # 规则条件
    actions: list  # 触发动作


@router.get("")
async def list_rules(
    enabled: Optional[bool] = Query(None),
    page: int = Query(1, ge=1),
):
    """获取告警规则列表"""
    rules = [
        {
            "id": "rule_001",
            "name": "低电量告警",
            "description": "电池电量低于20%时触发告警",
            "enabled": True,
            "condition": {
                "metric": "battery_percent",
                "operator": "<",
                "threshold": 20,
            },
            "actions": [
                {"type": "alert", "level": "WARNING"},
                {"type": "notification", "channel": "websocket"},
            ],
        },
        {
            "id": "rule_002",
            "name": "设备离线告警",
            "description": "设备心跳超时5分钟触发告警",
            "enabled": True,
            "condition": {
                "metric": "last_heartbeat",
                "operator": "timeout",
                "threshold": 300,  # 5分钟
            },
            "actions": [
                {"type": "alert", "level": "ERROR"},
            ],
        },
    ]
    return success_response(data=rules)


@router.post("")
async def create_rule(request: RuleCreateRequest):
    """创建告警规则"""
    # TODO: 保存到数据库
    # TODO: 加载到规则引擎
    return success_response(data={"rule_id": "rule_new"}, message="规则创建成功")


@router.get("/{rule_id}")
async def get_rule_detail(rule_id: str):
    """获取规则详情"""
    rule = {
        "id": rule_id,
        "name": "低电量告警",
        "enabled": True,
        "condition": {
            "metric": "battery_percent",
            "operator": "<",
            "threshold": 20,
        },
        "actions": [],
    }
    return success_response(data=rule)


@router.put("/{rule_id}")
async def update_rule(rule_id: str, request: RuleCreateRequest):
    """更新告警规则"""
    return success_response(message="规则更新成功")


@router.delete("/{rule_id}")
async def delete_rule(rule_id: str):
    """删除告警规则"""
    return success_response(message="规则已删除")


@router.post("/{rule_id}/enable")
async def enable_rule(rule_id: str):
    """启用规则"""
    return success_response(message="规则已启用")


@router.post("/{rule_id}/disable")
async def disable_rule(rule_id: str):
    """禁用规则"""
    return success_response(message="规则已禁用")
