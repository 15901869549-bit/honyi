"""
结构化日志配置
使用 structlog 实现结构化日志输出
"""
import logging
import sys

import structlog
from structlog.processors import (
    TimeStamper,
    add_log_level,
    dict_tracebacks,
    format_exc_info,
)
from structlog.stdlib import ExtraAdder, filter_by_level


def configure_logging(log_level: str = "info", service_name: str = "unknown"):
    """
    配置结构化日志

    Args:
        log_level: 日志级别 (debug, info, warning, error, critical)
        service_name: 服务名称，用于日志标识
    """
    # 转换小写
    level = getattr(logging, log_level.upper(), logging.INFO)

    # 配置标准库 logging
    logging.basicConfig(
        format="%(message)s",
        stream=sys.stdout,
        level=level,
    )

    # 配置 structlog
    structlog.configure(
        processors=[
            filter_by_level,
            add_log_level,
            ExtraAdder(),
            TimeStamper(fmt="iso"),
            format_exc_info,
            dict_tracebacks,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(level),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

    # 获取 logger 并添加服务名上下文
    logger = structlog.get_logger()
    logger = logger.bind(service=service_name)

    return logger


def get_logger(name: str = None):
    """获取 logger 实例"""
    logger = structlog.get_logger()
    if name:
        logger = logger.bind(logger_name=name)
    return logger
