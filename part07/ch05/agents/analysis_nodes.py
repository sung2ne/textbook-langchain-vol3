from typing import Dict
from state import ReviewState


# 이전 장에서 구현한 에이전트들 임포트
# from agents.analyzer import CodeAnalyzerAgent
# from agents.security import SecurityAgent
# from agents.documenter import DocumenterAgent


class AnalysisNodes:
    """분석 에이전트들을 노드로 래핑"""

    def __init__(self):
        # 에이전트 초기화 (이전 장의 구현 사용)
        self.code_analyzer = None  # CodeAnalyzerAgent()
        self.security_agent = None  # SecurityAgent()
        self.documenter = None  # DocumenterAgent()

    def code_analysis_node(self, state: ReviewState) -> Dict:
        """코드 분석 노드"""

        findings = []

        for code_file in state["code_files"]:
            # 간단한 분석 (실제로는 CodeAnalyzerAgent 사용)
            content = code_file["content"]
            lines = content.split("\n")

            # 줄 길이 검사
            for i, line in enumerate(lines):
                if len(line) > 100:
                    findings.append({
                        "category": "style",
                        "severity": "warning",
                        "message": f"줄이 너무 깁니다 ({len(line)}자)",
                        "line": i + 1,
                        "suggestion": "줄을 80-100자 이내로 줄이세요"
                    })

            # 복잡도 검사
            complexity = content.count("if ") + content.count("for ") + content.count("while ")
            if complexity > 10:
                findings.append({
                    "category": "complexity",
                    "severity": "warning",
                    "message": f"복잡도가 높습니다 (분기점: {complexity})",
                    "line": None,
                    "suggestion": "함수를 더 작은 단위로 분리하세요"
                })

        return {"code_analysis": findings}

    def security_analysis_node(self, state: ReviewState) -> Dict:
        """보안 분석 노드"""

        findings = []

        dangerous_patterns = [
            ("eval(", "eval() 사용은 코드 주입에 취약합니다"),
            ("exec(", "exec() 사용은 코드 주입에 취약합니다"),
            ("shell=True", "shell=True는 명령 주입에 취약합니다"),
            ("pickle.loads", "신뢰할 수 없는 pickle 데이터는 위험합니다"),
            ("password", "하드코딩된 비밀번호가 있을 수 있습니다"),
            ("secret", "하드코딩된 시크릿이 있을 수 있습니다"),
            ("api_key", "API 키가 노출되어 있을 수 있습니다"),
        ]

        for code_file in state["code_files"]:
            content = code_file["content"].lower()
            lines = code_file["content"].split("\n")

            for pattern, message in dangerous_patterns:
                if pattern.lower() in content:
                    # 해당 줄 번호 찾기
                    for i, line in enumerate(lines):
                        if pattern.lower() in line.lower():
                            severity = "error" if pattern in ["eval(", "exec("] else "warning"
                            findings.append({
                                "category": "security",
                                "severity": severity,
                                "message": message,
                                "line": i + 1,
                                "suggestion": "보안 검토가 필요합니다"
                            })

        # 보안 이슈가 있으면 휴먼 리뷰 필요
        has_security_issues = any(f["severity"] == "error" for f in findings)

        return {
            "security_findings": findings,
            "requires_human_review": has_security_issues
        }

    def documentation_node(self, state: ReviewState) -> Dict:
        """문서화 분석 노드"""

        docs = {}

        for code_file in state["code_files"]:
            content = code_file["content"]
            filename = code_file["filename"]

            # 함수 추출 (간단한 파싱)
            functions = []
            lines = content.split("\n")

            for i, line in enumerate(lines):
                if line.strip().startswith("def "):
                    # 함수 이름 추출
                    func_start = line.find("def ") + 4
                    func_end = line.find("(")
                    if func_end > func_start:
                        func_name = line[func_start:func_end]

                        # docstring 확인
                        has_docstring = False
                        if i + 1 < len(lines):
                            next_line = lines[i + 1].strip()
                            if next_line.startswith('"""') or next_line.startswith("'''"):
                                has_docstring = True

                        functions.append({
                            "name": func_name,
                            "line": i + 1,
                            "has_docstring": has_docstring
                        })

            # 문서화 현황 요약
            documented = sum(1 for f in functions if f["has_docstring"])
            total = len(functions)

            docs[filename] = f"함수 {total}개 중 {documented}개 문서화됨"

        return {"documentation": docs}


# 노드 인스턴스 생성
analysis_nodes = AnalysisNodes()
