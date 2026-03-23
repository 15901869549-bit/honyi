"""
统一响应格式定义
"""
from typing import Any, Dict, Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ResponseModel(BaseModel, Generic[T]):
    """通用响应模型"""
    success: bool = Field(..., description="请求是否成功")
    data: Optional[T] = Field(None, description="响应数据")
    message: str = Field("", description="提示信息")
    error: Optional[Dict[str, Any]] = Field(None, description="错误信息")


class PaginationParams(BaseModel):
    """分页参数"""
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")


class PaginationInfo(BaseModel):
    """分页信息"""
    total: int = Field(..., description="总记录数")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    total_pages: int = Field(..., description="总页数")


class PaginatedResponse(BaseModel, Generic[T]):
    """分页响应模型"""
    success: bool = True
    data: List[T] = Field(default_factory=list, description="数据列表")
    pagination: PaginationInfo = Field(..., description="分页信息")


def success_response(data: Any = None, message: str = "") -> Dict[str, Any]:
    """构建成功响应"""
    return {
        "success": True,
        "data": data,
        "message": message,
        "error": None,
    }


def error_response(
    code: str,
    message: str,
    detail: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """构建错误响应"""
    return {
        "success": False,
        "data": None,
        "message": message,
        "error": {
            "code": code,
            "message": message,
            "detail": detail or {},
        },
    }


def paginated_response(
    items: List[T],
    total: int,
    page: int,
    page_size: int
) -> PaginatedResponse[T]:
    """构建分页响应"""
    total_pages = (total + page_size - 1) // page_size

    return PaginatedResponse(
        success=True,
        data=items,
        pagination=PaginationInfo(
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages,
        ),
    )
