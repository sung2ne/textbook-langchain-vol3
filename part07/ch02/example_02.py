from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.tools import tool
from typing import TypedDict, List, Dict, Any, Annotated
from operator import add
import re


class SecurityState(TypedDict):
    code: str
    language: str
    security_results: Annotated[List[Dict], add]


# 보안 패턴 정의
SECURITY_PATTERNS = {
    "python": {
        "high": [
            (r"eval\s*\(", "eval() 사용 - 코드 인젝션 위험"),
            (r"exec\s*\(", "exec() 사용 - 코드 인젝션 위험"),
            (r"pickle\.loads\s*\(", "pickle 역직렬화 - 임의 코드 실행 위험"),
            (r"subprocess\.call\(.*shell\s*=\s*True", "shell=True - 명령 인젝션 위험"),
            (r"os\.system\s*\(", "os.system() - 명령 인젝션 위험"),
            (r"__import__\s*\(", "동적 임포트 - 보안 위험"),
        ],
        "medium": [
            (r"password\s*=\s*['\"]", "하드코딩된 비밀번호"),
            (r"secret\s*=\s*['\"]", "하드코딩된 시크릿"),
            (r"api_key\s*=\s*['\"]", "하드코딩된 API 키"),
            (r"input\s*\(", "사용자 입력 - 검증 필요"),
            (r"\.format\s*\(.*\)", "format() - SQL 인젝션 가능성"),
            (r"f['\"].*\{", "f-string - 인젝션 가능성"),
        ],
        "low": [
            (r"# TODO", "TODO 주석 - 미완성 코드"),
            (r"# FIXME", "FIXME 주석 - 수정 필요"),
            (r"print\s*\(", "print 문 - 프로덕션에서 제거 권장"),
            (r"debug\s*=\s*True", "디버그 모드 활성화"),
        ]
    }
}


@tool
def scan_security_patterns(code: str, language: str) -> List[Dict[str, Any]]:
    """보안 패턴을 스캔합니다."""
    vulnerabilities = []
    lines = code.split("\n")
    patterns = SECURITY_PATTERNS.get(language, {})

    for severity, pattern_list in patterns.items():
        for pattern, message in pattern_list:
            for i, line in enumerate(lines, 1):
                if re.search(pattern, line, re.IGNORECASE):
                    vulnerabilities.append({
                        "line": i,
                        "code": line.strip()[:50],
                        "pattern": pattern,
                        "message": message,
                        "severity": severity
                    })

    return vulnerabilities


@tool
def check_input_validation(code: str) -> List[Dict[str, Any]]:
    """입력 검증을 확인합니다."""
    issues = []
    lines = code.split("\n")

    input_functions = ["input(", "request.get", "request.form", "request.args"]
    validation_keywords = ["validate", "sanitize", "escape", "clean", "check", "assert", "if "]

    for i, line in enumerate(lines, 1):
        for func in input_functions:
            if func in line:
                # 주변 5줄 내에 검증 로직이 있는지 확인
                context_start = max(0, i - 3)
                context_end = min(len(lines), i + 3)
                context = " ".join(lines[context_start:context_end])

                has_validation = any(kw in context.lower() for kw in validation_keywords)

                if not has_validation:
                    issues.append({
                        "line": i,
                        "message": f"입력 검증이 누락된 것 같습니다: {line.strip()[:40]}",
                        "severity": "medium"
                    })

    return issues


@tool
def check_sensitive_data(code: str) -> List[Dict[str, Any]]:
    """민감한 데이터 노출을 확인합니다."""
    issues = []
    lines = code.split("\n")

    sensitive_patterns = [
        (r"[A-Za-z0-9+/]{40,}", "Base64 인코딩된 데이터 가능성"),
        (r"[a-f0-9]{32,}", "해시 또는 토큰 가능성"),
        (r"\d{3}-\d{2}-\d{4}", "주민등록번호 형식"),
        (r"\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}", "신용카드 번호 형식"),
        (r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", "이메일 주소"),
    ]

    for i, line in enumerate(lines, 1):
        # 주석이나 문자열 내부가 아닌지 확인
        if not line.strip().startswith("#"):
            for pattern, message in sensitive_patterns:
                if re.search(pattern, line):
                    issues.append({
                        "line": i,
                        "message": message,
                        "severity": "low",
                        "code": line.strip()[:50]
                    })

    return issues


class SecurityAgent:
    """보안 분석 에이전트"""

    def __init__(self, model_name: str = "gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.tools = [scan_security_patterns, check_input_validation, check_sensitive_data]

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 보안 분석 전문가입니다.
주어진 코드에서 다음 보안 문제를 검사하세요:
1. 인젝션 취약점 (SQL, 명령어, 코드)
2. 인증/권한 문제
3. 민감 데이터 노출
4. 안전하지 않은 라이브러리 사용

각 문제에 대해 심각도(high/medium/low)와 해결 방법을 제시하세요."""),
            ("human", "다음 코드의 보안을 분석해주세요:\n\n
