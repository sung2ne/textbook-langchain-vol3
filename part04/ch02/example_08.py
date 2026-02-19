from pydantic import BaseModel, Field, field_validator
from typing import List


class ValidatedState(BaseModel):
    """Pydantic 검증 상태"""

    count: int = Field(ge=0, description="양수만 허용")
    items: List[str] = Field(default=[], max_length=10)
    status: str = Field(default="pending")

    @field_validator("status")
    @classmethod
    def validate_status(cls, v):
        allowed = ["pending", "processing", "completed", "error"]
        if v not in allowed:
            raise ValueError(f"status는 {allowed} 중 하나여야 합니다")
        return v


def process_with_validation(state: dict) -> dict:
    """검증과 함께 처리"""
    # 상태 검증
    validated = ValidatedState(**state)

    # 처리
    return {
        "count": validated.count + 1,
        "items": validated.items + ["new_item"],
        "status": "processing"
    }
