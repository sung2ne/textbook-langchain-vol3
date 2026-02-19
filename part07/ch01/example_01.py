from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from enum import Enum


class AgentRole(str, Enum):
    """에이전트 역할"""
    COORDINATOR = "coordinator"      # 작업 조율
    ANALYZER = "analyzer"            # 코드 분석
    SECURITY = "security"            # 보안 검사
    DOCUMENTER = "documenter"        # 문서화
    REVIEWER = "reviewer"            # 최종 검토


@dataclass
class Agent:
    """에이전트 정의"""
    role: AgentRole
    name: str
    description: str
    tools: List[str]


# 에이전트 정의
AGENTS = [
    Agent(
        role=AgentRole.COORDINATOR,
        name="코디네이터",
        description="작업을 분배하고 결과를 취합합니다",
        tools=["task_manager"]
    ),
    Agent(
        role=AgentRole.ANALYZER,
        name="코드 분석가",
        description="코드 품질과 구조를 분석합니다",
        tools=["code_parser", "complexity_calculator", "style_checker"]
    ),
    Agent(
        role=AgentRole.SECURITY,
        name="보안 전문가",
        description="보안 취약점을 검사합니다",
        tools=["vulnerability_scanner", "pattern_matcher"]
    ),
    Agent(
        role=AgentRole.DOCUMENTER,
        name="문서 작성자",
        description="문서를 생성합니다",
        tools=["doc_generator", "example_creator"]
    ),
    Agent(
        role=AgentRole.REVIEWER,
        name="리뷰어",
        description="최종 검토를 수행합니다",
        tools=["report_generator"]
    )
]
