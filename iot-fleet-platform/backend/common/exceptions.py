"""
全局异常定义与处理
"""
from enum import Enum
from typing import Any, Dict, Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse


class ErrorCode(str, Enum):
    """错误码枚举"""
    # 通用错误 (1000-1999)
    UNKNOWN_ERROR = "1000"
    VALIDATION_ERROR = "1001"
    NOT_FOUND = "1002"
    UNAUTHORIZED = "1003"
    FORBIDDEN = "1004"
    RATE_LIMIT = "1005"

    # 设备相关错误 (2000-2999)
    DEVICE_NOT_FOUND = "2000"
    DEVICE_OFFLINE = "2001"
    DEVICE_ALREADY_REGISTERED = "2002"
    DEVICE_REGISTRATION_FAILED = "2003"

    # 任务相关错误 (3000-3999)
    TASK_NOT_FOUND = "3000"
    TASK_INVALID_STATE = "3001"
    NO_AVAILABLE_ROBOT = "3002"

    # MQTT相关错误 (4000-4999)
    MQTT_CONNECTION_ERROR = "4000"
    MQTT_PUBLISH_ERROR = "4001"


class AppException(Exception):
    """
    应用自定义异常基类

    Attributes:
        code: 错误码
        message: 错误信息
        detail: 详细错误信息
        status_code: HTTP 状态码
    """

    def __init__(
        self,
        code: ErrorCode = ErrorCode.UNKNOWN_ERROR,
        message: str = "Unknown error",
        detail: Optional[Dict[str, Any]] = None,
        status_code: int = 500,
    ):
        self.code = code
        self.message = message
        self.detail = detail or {}
        self.status_code = status_code
        super().__init__(self.message)

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            "success": False,
            "error": {
                "code": self.code,
                "message": self.message,
                "detail": self.detail,
            },
        }


class DeviceNotFoundException(AppException):
    """设备不存在异常"""
    def __init__(self, device_sn: str):
        super().__init__(
            code=ErrorCode.DEVICE_NOT_FOUND,
            message=f"Device {device_sn} not found",
            detail={"device_sn": device_sn},
            status_code=404,
        )


class DeviceAlreadyRegisteredException(AppException):
    """设备已注册异常"""
    def __init__(self, device_sn: str):
        super().__init__(
            code=ErrorCode.DEVICE_ALREADY_REGISTERED,
            message=f"Device {device_sn} already registered",
            detail={"device_sn": device_sn},
            status_code=409,
        )


class MQTTConnectionException(AppException):
    """MQTT连接异常"""
    def __init__(self, host: str, port: int, reason: str = None):
        super().__init__(
            code=ErrorCode.MQTT_CONNECTION_ERROR,
            message=f"Failed to connect to MQTT broker at {host}:{port}",
            detail={"host": host, "port": port, "reason": reason},
            status_code=503,
        )


class ValidationException(AppException):
    """参数校验异常"""
    def __init__(self, message: str, detail: Dict[str, Any] = None):
        super().__init__(
            code=ErrorCode.VALIDATION_ERROR,
            message=message,
            detail=detail,
            status_code=400,
        )


# FastAPI 全局异常处理器
async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """处理自定义应用异常"""
    return JSONResponse(
        status_code=exc.status_code,
        content=exc.to_dict(),
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """处理 FastAPI HTTPException"""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": ErrorCode.UNKNOWN_ERROR,
                "message": exc.detail,
            },
        },
    )


async def generic_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """处理通用异常"""
    from common.logger import get_logger
    logger = get_logger(__name__)

    logger.error(
        "Unhandled exception",
        error=str(exc),
        path=request.url.path,
        method=request.method,
    )

    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": ErrorCode.UNKNOWN_ERROR,
                "message": "Internal server error",
            },
        },
    )
