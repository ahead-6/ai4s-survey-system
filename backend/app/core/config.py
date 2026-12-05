"""配置 / Settings.

统一从环境变量读取，避免在代码里写死连接串。
变量清单见仓库根目录 ``.env.example``。
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """运行时配置（前缀 ``AI4S_``）。"""

    model_config = SettingsConfigDict(env_prefix="AI4S_", env_file=".env", extra="ignore")

    # 基础
    env: str = "dev"
    debug: bool = True
    cors_origins: list[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]

    # 存储（P2/P4 接入）
    database_url: str = "postgresql+asyncpg://ai4s:ai4s@postgres:5432/ai4s"
    redis_url: str = "redis://redis:6379/0"
    minio_endpoint: str = "minio:9000"
    minio_access_key: str = "minioadmin"
    minio_secret_key: str = "minioadmin"
    minio_bucket: str = "ai4s-artifacts"
    qdrant_url: str = "http://qdrant:6333"

    # 模型接入（LiteLLM 统一多模型接口）
    litellm_base_url: str = "http://localhost:4000"
    litellm_api_key: str = ""
    default_model: str = "deepseek-chat"

    # 编排与账本
    ledger_backend: str = "memory"          # memory | postgres
    require_plan_approval: bool = True
    max_parallel_steps: int = 3

    # 综述约束（作业硬指标）
    survey_min_pages: int = 5
    survey_min_references: int = 200


@lru_cache
def get_settings() -> Settings:
    """进程内单例配置。"""
    return Settings()
