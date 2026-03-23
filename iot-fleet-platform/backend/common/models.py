"""
基础数据模型定义
"""
from datetime import datetime
from typing import Optional

from beanie import Document
from pydantic import BaseModel, Field


class BaseDocument(Document):
    """
    基础文档模型
    所有 MongoDB 文档模型的基类
    """
    id: Optional[str] = Field(None, alias="_id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        populate_by_name = True
        json_encoders = {
            datetime: lambda v: v.isoformat()
        }


class TimestampMixin(BaseModel):
    """时间戳混入类"""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class AuditMixin(BaseModel):
    """审计信息混入类"""
    created_by: Optional[str] = None
    updated_by: Optional[str] = None
