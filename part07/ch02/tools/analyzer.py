from langchain_core.tools import tool
from typing import List, Dict
import re


@tool
def calculate_complexity(code: str) -> Dict:
    """코드 복잡도를 계산합니다."""
    lines = code.split("\n")

    # 간단한 복잡도 측정
    control_keywords = ["if", "for", "while", "try", "except", "elif", "else"]
    complexity = 1  # 기본 복잡도

    for line in lines:
        for keyword in control_keywords:
            if f" {keyword} " in f" {line} " or re.match(rf"{keyword}\b", line.strip()):
                complexity += 1

    return {
        "cyclomatic_complexity": complexity,
        "lines_of_code": len([l for l in lines if l.strip()]),
        "blank_lines": len([l for l in lines if not l.strip()])
    }


@tool
def check_code_style(code: str, language: str) -> List[Dict]:
    """코드 스타일을 검사합니다."""
    issues = []
    lines = code.split("\n")

    for i, line in enumerate(lines):
        # 줄 길이 검사
        if len(line) > 120:
            issues.append({
                "line": i + 1,
                "issue": "줄이 너무 깁니다 (120자 초과)",
                "severity": "warning"
            })

        # 후행 공백
        if line.endswith(" "):
            issues.append({
                "line": i + 1,
                "issue": "후행 공백이 있습니다",
                "severity": "info"
            })

        # 탭/스페이스 혼용 (Python)
        if language == "python" and "\t" in line and "    " in line:
            issues.append({
                "line": i + 1,
                "issue": "탭과 스페이스가 혼용되었습니다",
                "severity": "warning"
            })

    return issues
