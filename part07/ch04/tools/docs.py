from langchain_core.tools import tool
from typing import List, Dict
import re


@tool
def generate_docstring(code: str, function_name: str) -> str:
    """함수에 대한 docstring을 생성합니다."""
    # 간단한 템플릿 기반 생성
    return f'''"""
    {function_name} 함수입니다.

    Args:
        파라미터 설명을 추가하세요.

    Returns:
        반환값 설명을 추가하세요.

    Example:
        >>> {function_name}()
    """'''
