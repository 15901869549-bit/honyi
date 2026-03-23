"""
通用配置管理模块
支持环境变量和 .env 文件
"""
from functools import lru_cache
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    """数据库配置"""
    mongodb_uri: str = Field(default="mongodb://localhost:27017/iot_platform", alias="MONGODB_URI")
    mongodb_db_name: str = Field(default="iot_platform", alias="MONGODB_DB_NAME")

    influxdb_url: str = Field(default="http://localhost:8086", alias="INFLUXDB_URL")
    influxdb_token: str = Field(default="", alias="INFLUXDB_TOKEN")
    influxdb_org: str = Field(default="iot-fleet", alias="INFLUXDB_ORG")
    influxdb_bucket: str = Field(default="telemetry", alias="INFLUXDB_BUCKET")

    redis_uri: str = Field(default="redis://localhost:6379/0", alias="REDIS_URI")


class MQTTSettings(BaseSettings):
    """MQTT配置"""
    emqx_host: str = Field(default="localhost", alias="EMQX_HOST")
    emqx_port: int = Field(default=1883, alias="EMQX_PORT")
    emqx_username: str = Field(default="admin", alias="EMQX_USERNAME")
    emqx_password: str = Field(default="admin123", alias="EMQX_PASSWORD")
    emqx_ws_port: int = Field(default=8083, alias="EMQX_WS_PORT")


class ServiceSettings(BaseSettings):
    """服务通用配置"""
    service_name: str = Field(default="unknown-service", alias="SERVICE_NAME")
    service_version: str = Field(default="1.0.0", alias="SERVICE_VERSION")
    service_port: int = Field(default=8000, alias="SERVICE_PORT")
    service_host: str = Field(default="0.0.0.0", alias="SERVICE_HOST")

    log_level: str = Field(default="info", alias="LOG_LEVEL")
    debug: bool = Field(default=False, alias="DEBUG")

    # 安全配置
    secret_key: str = Field(default="your-secret-key-change-in-production", alias="SECRET_KEY")
    access_token_expire_minutes: int = Field(default=30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")

    # 高德地图配置
    gaode_map_key: str = Field(default="", alias="GAODE_MAP_KEY")


class Settings(DatabaseSettings, MQTTSettings, ServiceSettings):
    """全局配置聚合类"""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例（带缓存）"""
    return Settings()
