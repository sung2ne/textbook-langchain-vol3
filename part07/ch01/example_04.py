from langchain.tools import tool
from typing import List, Dict


@tool
def parse_code(code: str, language: str) -> Dict:
    """코드를 파싱하여 구조를 분석합니다."""
    lines = code.split("\n")
    functions = []
    classes = []

    for i, line in enumerate(lines):
        stripped = line.strip()
        if language == "python":
            if stripped.startswith("def "):
                func_name = stripped[4:stripped.find("(")]
                functions.append({"name": func_name, "line": i + 1})
            elif stripped.startswith("class "):
                class_name = stripped[6:stripped.find("(") if "(" in stripped else stripped.find(":")]
                classes.append({"name": class_name, "line": i + 1})

    return {
        "total_lines": len(lines),
        "functions": functions,
        "classes": classes,
        "language": language
    }


@tool
def calculate_complexity(code: str) -> Dict:
    """코드 복잡도를 계산합니다."""
    lines = code.split("\n")

    # 간단한 복잡도 측정
    control_keywords = ["if", "for", "while", "try", "except", "elif", "else"]
    complexity = 1  # 기본 복잡도

    for line in lines:
        for keyword in control_keywords:
            if f" {keyword} " in f" {line} " or line.strip().startswith(keyword):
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
            ("subprocess.call(shell=True", "shell=True는 명령 주입에 취약합니다"),
            ("password", "하드코딩된 비밀번호 가능성"),
            ("secret", "하드코딩된 시크릿 가능성"),
        ]
    }

    patterns = dangerous_patterns.get(language, [])

    for i, line in enumerate(lines):
        for pattern, message in patterns:
            if pattern in line.lower():
                vulnerabilities.append({
                    "line": i + 1,
                    "pattern": pattern,
                    "message": message,
                    "severity": "error" if pattern in ["eval(", "exec("] else "warning"
                })

    return vulnerabilities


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
