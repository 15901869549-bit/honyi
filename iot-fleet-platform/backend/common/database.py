"""
数据库连接管理模块
支持 MongoDB、InfluxDB、Redis
"""
from contextlib import asynccontextmanager
from typing import Optional

from influxdb_client import InfluxDBClient
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from redis.asyncio import Redis

from common.config import get_settings
from common.logger import get_logger

logger = get_logger(__name__)

# 全局连接实例（单例模式）
_mongo_client: Optional[AsyncIOMotorClient] = None
_mongo_db: Optional[AsyncIOMotorDatabase] = None
_influx_client: Optional[InfluxDBClient] = None
_redis_client: Optional[Redis] = None


class DatabaseManager:
    """数据库连接管理器"""

    @staticmethod
    async def init_mongodb() -> AsyncIOMotorDatabase:
        """初始化 MongoDB 连接"""
        global _mongo_client, _mongo_db

        settings = get_settings()

        if _mongo_client is None:
            logger.info("Initializing MongoDB connection", uri=settings.mongodb_uri)
            _mongo_client = AsyncIOMotorClient(
                settings.mongodb_uri,
                maxPoolSize=50,
                minPoolSize=10,
                serverSelectionTimeoutMS=5000,
            )
            _mongo_db = _mongo_client[settings.mongodb_db_name]

            # 验证连接
            await _mongo_client.admin.command('ping')
            logger.info("MongoDB connected successfully")

        return _mongo_db

    @staticmethod
    def init_influxdb() -> InfluxDBClient:
        """初始化 InfluxDB 连接"""
        global _influx_client

        settings = get_settings()

        if _influx_client is None:
            logger.info("Initializing InfluxDB connection", url=settings.influxdb_url)
            _influx_client = InfluxDBClient(
                url=settings.influxdb_url,
                token=settings.influxdb_token,
                org=settings.influxdb_org,
            )
            logger.info("InfluxDB connected successfully")

        return _influx_client

    @staticmethod
    async def init_redis() -> Redis:
        """初始化 Redis 连接"""
        global _redis_client

        settings = get_settings()

        if _redis_client is None:
            logger.info("Initializing Redis connection", uri=settings.redis_uri)
            _redis_client = Redis.from_url(
                settings.redis_uri,
                decode_responses=True,
                encoding="utf-8",
            )
            await _redis_client.ping()
            logger.info("Redis connected successfully")

        return _redis_client

    @staticmethod
    async def close_all():
        """关闭所有数据库连接"""
        global _mongo_client, _influx_client, _redis_client

        if _mongo_client:
            _mongo_client.close()
            logger.info("MongoDB connection closed")
            _mongo_client = None

        if _influx_client:
            _influx_client.close()
            logger.info("InfluxDB connection closed")
            _influx_client = None

        if _redis_client:
            await _redis_client.close()
            logger.info("Redis connection closed")
            _redis_client = None


# 便捷获取函数
def get_mongodb() -> AsyncIOMotorDatabase:
    """获取 MongoDB 数据库实例"""
    if _mongo_db is None:
        raise RuntimeError("MongoDB not initialized. Call init_mongodb() first.")
    return _mongo_db


def get_influxdb() -> InfluxDBClient:
    """获取 InfluxDB 客户端实例"""
    if _influx_client is None:
        raise RuntimeError("InfluxDB not initialized. Call init_influxdb() first.")
    return _influx_client


def get_redis() -> Redis:
    """获取 Redis 客户端实例"""
    if _redis_client is None:
        raise RuntimeError("Redis not initialized. Call init_redis() first.")
    return _redis_client


@asynccontextmanager
async def db_lifespan(app):
    """
    FastAPI lifespan 上下文管理器
    用于在服务启动/关闭时管理数据库连接
    """
    # 启动时初始化
    settings = get_settings()
    await DatabaseManager.init_mongodb()
    DatabaseManager.init_influxdb()
    await DatabaseManager.init_redis()

    logger.info(
        "All database connections initialized",
        service=settings.service_name
    )

    yield

    # 关闭时清理
    await DatabaseManager.close_all()
