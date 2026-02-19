# config.py
from dataclasses import dataclass, field
from typing import List
from enum import Enum


class ModelType(str, Enum):
    GPT4 = "gpt-4o"
    GPT4_MINI = "gpt-4o-mini"
    GPT35 = "gpt-3.5-turbo"


@dataclass
class AgentConfig:
    """에이전트 설정"""
    model: ModelType = ModelType.GPT4_MINI
    temperature: float = 0
    max_tokens: int = 2000


@dataclass
class ReviewConfig:
    """리뷰 설정"""
    auto_approve_threshold: float = 8.0
    require_human_for_security: bool = True
    max_file_size: int = 100000  # 바이트
    supported_languages: List[str] = field(
        default_factory=lambda: ["python", "javascript", "typescript"]
    )


@dataclass
class ReportConfig:
    """보고서 설정"""
    format: str = "markdown"
    include_summary: bool = True
    include_details: bool = True
    include_suggestions: bool = True


@dataclass
class Config:
    """전체 설정"""
    agent: AgentConfig = field(default_factory=AgentConfig)
    review: ReviewConfig = field(default_factory=ReviewConfig)
    report: ReportConfig = field(default_factory=ReportConfig)


def load_config() -> Config:
    """설정 로드"""
    return Config()


# 전역 설정 인스턴스
config = load_config()
