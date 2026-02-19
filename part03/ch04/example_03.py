from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class Priority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task(BaseModel):
    """작업 모델"""
    title: str = Field(description="작업 제목")
    description: str = Field(description="작업 설명")
    priority: Priority = Field(description="우선순위")
    estimated_hours: float = Field(description="예상 소요 시간")


class Project(BaseModel):
    """프로젝트 모델"""
    name: str = Field(description="프로젝트 이름")
    description: str = Field(description="프로젝트 설명")
    tasks: List[Task] = Field(default=[], description="작업 목록")
    total_budget: Optional[float] = Field(default=None, description="총 예산")


# 사용
agent = StructuredOutputAgent(llm)

project = agent.generate(
    "쇼핑몰 웹사이트 개발 프로젝트를 계획해줘. 3개의 주요 작업 포함.",
    Project
)

print(f"프로젝트: {project.name}")
print(f"설명: {project.description}")
print(f"\n작업 목록:")
for task in project.tasks:
    print(f"  - {task.title} ({task.priority.value})")
    print(f"    {task.description}")
    print(f"    예상 시간: {task.estimated_hours}h")
