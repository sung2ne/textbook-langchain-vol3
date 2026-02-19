from dataclasses import dataclass
from typing import Dict, Any
import os


@dataclass
class ReviewConfig:
    """리뷰 설정"""
    # LLM 설정
    model_name: str = "gpt-4o-mini"
    temperature: float = 0

    # 분석 설정
    max_file_size: int = 100000  # 바이트
    supported_languages: tuple = ("python", "javascript", "typescript")

    # 리뷰 설정
    auto_approve_threshold: float = 8.0  # 이 점수 이상이면 자동 승인
    require_human_for_security: bool = True  # 보안 이슈 발견 시 사람 검토

    # 출력 설정
    report_format: str = "markdown"
    include_suggestions: bool = True


def create_config(overrides: Dict[str, Any] = None) -> ReviewConfig:
    """설정 생성"""
    config = ReviewConfig()

    if overrides:
        for key, value in overrides.items():
            if hasattr(config, key):
                setattr(config, key, value)

    return config


# 환경 변수에서 API 키 로드
def load_api_keys():
    """API 키 로드"""
    keys = {
        "openai": os.getenv("OPENAI_API_KEY"),
    }

    missing = [k for k, v in keys.items() if not v]
    if missing:
        print(f"경고: 다음 API 키가 설정되지 않았습니다: {missing}")

    return keys
