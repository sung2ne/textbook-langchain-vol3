from langchain_core.tools import tool
from typing import List, Dict
import re


@tool
def scan_vulnerabilities(code: str, language: str) -> List[Dict]:
    """보안 취약점을 스캔합니다."""
    vulnerabilities = []
    lines = code.split("\n")

    dangerous_patterns = {
        "python": [
            ("eval(", "eval() 사용은 위험합니다"),
            ("exec(", "exec() 사용은 위험합니다"),
            ("pickle.loads", "신뢰할 수 없는 pickle 데이터는 위험합니다"),
            ("shell=True", "shell=True는 명령 주입에 취약합니다"),
            ("password", "하드코딩된 비밀번호 가능성"),
            ("secret", "하드코딩된 시크릿 가능성"),
        ]
    }

    patterns = dangerous_patterns.get(language, [])

    for i, line in enumerate(lines):
        for pattern, message in patterns:
            if pattern.lower() in line.lower():
                vulnerabilities.append({
                    "line": i + 1,
                    "pattern": pattern,
                    "message": message,
                    "severity": "error" if pattern in ["eval(", "exec("] else "warning"
                })

    return vulnerabilities
