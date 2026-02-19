class FullReportGenerator:
    """전체 보고서 생성기"""

    def __init__(self, config: ReportConfig = None):
        self.config = config or ReportConfig()
        self.generator = ReportGenerator()
        self.template = ReportTemplate(self.config)

    def generate(self, review_state: Dict) -> str:
        """전체 보고서 생성"""

        code_files = review_state.get("code_files", [])
        code_analysis = review_state.get("code_analysis", [])
        security_findings = review_state.get("security_findings", [])
        documentation = review_state.get("documentation", {})
        score = review_state.get("overall_score", 0)
        comments = review_state.get("reviewer_comments", [])
        human_feedback = review_state.get("human_feedback")

        # 메타데이터
        metadata = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "files": [f["filename"] for f in code_files]
        }

        # 보고서 조립
        sections = []

        # 헤더
        sections.append(self.template.generate_header("코드 리뷰 보고서", metadata))

        # 점수
        sections.append(generate_score_visualization(score))

        # 요약
        if self.config.include_summary:
            findings = {
                "code_analysis": code_analysis,
                "security_findings": security_findings,
                "overall_score": score
            }
            summary = self.generator.generate_summary(findings)
            sections.append(f"## 요약\n\n{summary}\n")

        # 상세 분석
        if self.config.include_details:
            sections.append(self.generator.generate_security_section(security_findings))
            sections.append(self.generator.generate_code_section(code_analysis))
            sections.append(self.generator.generate_documentation_section(documentation))

        # 리뷰 코멘트
        if comments:
            sections.append("### 리뷰 코멘트\n")
            for comment in comments:
                sections.append(f"- {comment}\n")

        # 휴먼 피드백
        if human_feedback:
            sections.append(f"\n### 사람 검토 피드백\n\n{human_feedback}\n")

        # 푸터
        sections.append(self.template.generate_footer())

        return "\n".join(sections)


# 전체 보고서 생성 테스트
full_generator = FullReportGenerator()

sample_state = {
    "code_files": [
        {"filename": "main.py", "content": "...", "language": "python"},
        {"filename": "utils.py", "content": "...", "language": "python"}
    ],
    "code_analysis": [
        {"category": "style", "severity": "warning", "message": "줄 길이 초과", "line": 25, "suggestion": "80자 이내로"},
        {"category": "complexity", "severity": "warning", "message": "함수가 너무 깁니다", "line": 50, "suggestion": "함수 분리 권장"}
    ],
    "security_findings": [
        {"category": "security", "severity": "error", "message": "eval() 사용", "line": 30, "suggestion": "ast.literal_eval 사용"},
        {"category": "security", "severity": "warning", "message": "하드코딩된 비밀번호", "line": 45, "suggestion": "환경 변수 사용"}
    ],
    "documentation": {
        "main.py": "함수 5개 중 3개 문서화됨",
        "utils.py": "함수 3개 중 3개 문서화됨"
    },
    "overall_score": 6.5,
    "reviewer_comments": [
        "[코디네이터] 2개 파일 분석 시작",
        "[리뷰어] 보안 이슈로 인해 점수 차감"
    ],
    "human_feedback": "eval() 사용은 반드시 수정해야 합니다."
}

# report = full_generator.generate(sample_state)
# print(report)
