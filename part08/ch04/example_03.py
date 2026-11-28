from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """애플리케이션 설정"""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"  # .env에 있는 다른 키(LANGSMITH_API_KEY 등)는 무시
    )

    # API 키
    openai_api_key: str

    # 서버 설정
    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4

    # 데이터베이스
    redis_url: str = "redis://localhost:6379"

    # 에이전트 설정 (모델 ID는 PART 07과 같은 OPENAI_MODEL 환경 변수에서 읽는다)
    default_model: str = Field("gpt-6-luna", validation_alias="OPENAI_MODEL")
    max_tokens: int = 4000

    # 제한
    rate_limit_per_minute: int = 60
    max_file_size: int = 100000

    # 기능 플래그
    enable_caching: bool = True
    enable_streaming: bool = True
    enable_human_review: bool = False


@lru_cache()
def get_settings() -> Settings:
    """설정 싱글톤"""
    return Settings()


# 환경별 설정
class DevelopmentSettings(Settings):
    """개발 환경 설정"""
    enable_human_review: bool = True
    rate_limit_per_minute: int = 1000


class ProductionSettings(Settings):
    """프로덕션 환경 설정"""
    workers: int = 8
    enable_caching: bool = True


def get_settings_for_env(env: str = "production") -> Settings:
    """환경별 설정 반환"""
    settings_map = {
        "development": DevelopmentSettings,
        "production": ProductionSettings
    }
    settings_class = settings_map.get(env, Settings)
    return settings_class()
