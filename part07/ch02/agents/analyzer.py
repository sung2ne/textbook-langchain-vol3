import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.tools import tool
from typing import TypedDict, List, Dict, Any, Annotated
from operator import add


class AnalysisState(TypedDict):
    code: str
    language: str
    analysis_results: Annotated[List[Dict], add]


@tool
def parse_python_code(code: str) -> Dict[str, Any]:
    """Python 코드를 파싱하여 구조를 분석합니다."""
    import ast

    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return {"error": f"구문 오류: {e}"}

    functions = []
    classes = []
    imports = []

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            functions.append({
                "name": node.name,
                "args": [arg.arg for arg in node.args.args],
                "line": node.lineno,
                "docstring": ast.get_docstring(node)
            })
        elif isinstance(node, ast.ClassDef):
            methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
            classes.append({
                "name": node.name,
                "line": node.lineno,
                "methods": methods,
                "docstring": ast.get_docstring(node)
            })
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imports.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            imports.append(f"{node.module}")

    lines = code.split("\n")

    return {
        "functions": functions,
        "classes": classes,
        "imports": imports,
        "total_lines": len(lines),
        "code_lines": len([l for l in lines if l.strip() and not l.strip().startswith("#")]),
        "comment_lines": len([l for l in lines if l.strip().startswith("#")])
    }


@tool
def calculate_metrics(code: str) -> Dict[str, Any]:
    """코드 메트릭을 계산합니다."""
    lines = code.split("\n")

    # 복잡도 계산
    complexity = 1
    control_flow = ["if ", "elif ", "else:", "for ", "while ", "try:", "except", "with "]

    for line in lines:
        stripped = line.strip()
        for keyword in control_flow:
            if stripped.startswith(keyword) or f" {keyword}" in stripped:
                complexity += 1

    # 중복 라인 검사
    non_empty = [l.strip() for l in lines if l.strip()]
    unique_lines = set(non_empty)
    duplication_ratio = 1 - (len(unique_lines) / len(non_empty)) if non_empty else 0

    # 평균 함수 길이 (대략적)
    func_count = code.count("def ")
    avg_func_length = len(non_empty) / func_count if func_count > 0 else 0

    return {
        "cyclomatic_complexity": complexity,
        "lines_of_code": len(non_empty),
        "duplication_ratio": round(duplication_ratio * 100, 2),
        "average_function_length": round(avg_func_length, 2),
        "function_count": func_count
    }


@tool
def check_style(code: str) -> List[Dict[str, Any]]:
    """코드 스타일을 검사합니다."""
    issues = []
    lines = code.split("\n")

    for i, line in enumerate(lines, 1):
        # 줄 길이
        if len(line) > 100:
            issues.append({
                "line": i,
                "type": "line_length",
                "message": f"줄이 너무 깁니다 ({len(line)}자)",
                "severity": "warning"
            })

        # 후행 공백
        if line.rstrip() != line:
            issues.append({
                "line": i,
                "type": "trailing_whitespace",
                "message": "후행 공백이 있습니다",
                "severity": "info"
            })

        # 탭 사용
        if "\t" in line:
            issues.append({
                "line": i,
                "type": "tab_usage",
                "message": "탭 대신 스페이스를 사용하세요",
                "severity": "info"
            })

        # 연속 빈 줄
        if i > 1 and not line.strip() and not lines[i - 2].strip():
            issues.append({
                "line": i,
                "type": "blank_lines",
                "message": "연속된 빈 줄이 있습니다",
                "severity": "info"
            })

    return issues


class CodeAnalyzerAgent:
    """코드 분석 에이전트"""

    def __init__(self, model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")):
        self.llm = ChatOpenAI(model=model_name)
        self.tools = [parse_python_code, calculate_metrics, check_style]

        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """당신은 코드 품질 분석 전문가입니다.
주어진 코드를 분석하고 다음 항목을 평가하세요:
1. 코드 구조와 설계
2. 복잡도와 유지보수성
3. 코드 스타일과 가독성
4. 개선 제안

분석 결과를 구조화된 형식으로 제공하세요."""),
            ("human", "다음 코드를 분석해주세요:\n\n```{language}\n{code}\n```")
        ])

    def analyze(self, state: AnalysisState) -> Dict:
        """코드 분석 수행"""
        code = state["code"]
        language = state["language"]

        results = []

        # 구조 분석
        if language == "python":
            structure = parse_python_code.invoke({"code": code})
            results.append({
                "category": "structure",
                "findings": structure,
                "agent": "analyzer"
            })

        # 메트릭 계산
        metrics = calculate_metrics.invoke({"code": code})
        results.append({
            "category": "metrics",
            "findings": metrics,
            "agent": "analyzer"
        })

        # 스타일 검사
        style_issues = check_style.invoke({"code": code})
        results.append({
            "category": "style",
            "findings": style_issues,
            "agent": "analyzer"
        })

        # LLM 종합 분석
        chain = self.prompt | self.llm
        llm_analysis = chain.invoke({"code": code, "language": language})

        results.append({
            "category": "llm_analysis",
            "findings": llm_analysis.content,
            "agent": "analyzer"
        })

        return {"analysis_results": results}
