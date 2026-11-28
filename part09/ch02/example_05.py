# 도구 예시
from langchain_core.tools import tool


@tool
def get_today_schedule() -> str:
    """오늘 일정을 조회합니다."""
    # Google Calendar API 호출
    pass


@tool
def create_todo(title: str, due_date: str, priority: str) -> str:
    """할 일을 생성합니다."""
    # Notion/Todoist API 호출
    pass


@tool
def summarize_emails(count: int = 10) -> str:
    """최근 이메일을 요약합니다."""
    # Gmail API 호출, LLM 요약
    pass
