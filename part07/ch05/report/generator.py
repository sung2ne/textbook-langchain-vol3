from datetime import datetime
from report.templates import ReportConfig, ReportTemplate
import os
from typing import Dict, List
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage


class ReportGenerator:
    """보고서 생성기"""

    def __init__(self, model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")):
        self.llm = ChatOpenAI(model=model_name)
        self.template = ReportTemplate()

    def generate_summary(self, findings: Dict) -> str:
        """요약 생성"""

        code_analysis = findings.get("code_analysis", [])
        security_findings = findings.get("security_findings", [])
        score = findings.get("overall_score", 0)

        # 통계 계산
        total_issues = len(code_analysis) + len(security_findings)
        errors = sum(1 for f in code_analysis + security_findings if f.get("severity") == "error")
        warnings = sum(1 for f in code_analysis + security_findings if f.get("severity") == "warning")

        # LLM으로 요약 생성
        messages = [
            SystemMessage(content="""당신은 코드 리뷰 보고서를 작성하는 전문가입니다.
분석 결과를 바탕으로 간결하고 명확한 요약을 작성하세요.
한국어로 작성하세요."""),
            HumanMessage(content=f"""분석 결과:
- 전체 이슈: {total_issues}개
- 에러: {errors}개
- 경고: {warnings}개
- 점수: {score:.1f}/10

주요 발견 사항:
{self._format_top_findings(code_analysis + security_findings)}

3-5문장으로 요약해주세요.""")
        ]

        response = self.llm.invoke(messages)
        return response.content

    def _format_top_findings(self, findings: List[Dict], limit: int = 5) -> str:
        """주요 발견 사항 포맷팅"""

        # 심각도 순으로 정렬
        severity_order = {"error": 0, "warning": 1, "info": 2}
        sorted_findings = sorted(
            findings,
            key=lambda x: severity_order.get(x.get("severity", "info"), 3)
        )

        lines = []
        for f in sorted_findings[:limit]:
            lines.append(f"- [{f.get('severity', 'info').upper()}] {f.get('message', '')}")

        return "\n".join(lines) if lines else "- 발견된 이슈 없음"

    def generate_code_section(self, findings: List[Dict]) -> str:
        """코드 분석 섹션 생성"""

        if not findings:
            return "### 코드 분석\n\n✅ 코드 품질 이슈가 발견되지 않았습니다.\n"

        lines = ["### 코드 분석\n"]

        # 카테고리별 그룹화
        by_category = {}
        for f in findings:
            cat = f.get("category", "기타")
            if cat not in by_category:
                by_category[cat] = []
            by_category[cat].append(f)

        for category, items in by_category.items():
            lines.append(f"\n#### {category.title()}\n")

            for item in items[:self.template.config.max_findings_per_category]:
                severity = item.get("severity", "info")
                message = item.get("message", "")
                line = item.get("line")
                suggestion = item.get("suggestion")

                icon = {"error": "❌", "warning": "⚠️", "info": "ℹ️"}.get(severity, "•")
                line_info = f" (줄 {line})" if line else ""

                lines.append(f"{icon} **{message}**{line_info}")

                if suggestion and self.template.config.include_suggestions:
                    lines.append(f"   - 제안: {suggestion}")

                lines.append("")

        return "\n".join(lines)

    def generate_security_section(self, findings: List[Dict]) -> str:
        """보안 분석 섹션 생성"""

        if not findings:
            return "### 보안 분석\n\n✅ 보안 취약점이 발견되지 않았습니다.\n"

        lines = ["### 보안 분석\n"]

        # 심각도별 정렬
        severity_order = {"error": 0, "warning": 1, "info": 2}
        sorted_findings = sorted(
            findings,
            key=lambda x: severity_order.get(x.get("severity", "info"), 3)
        )

        for item in sorted_findings:
            severity = item.get("severity", "info")
            message = item.get("message", "")
            line = item.get("line")
            suggestion = item.get("suggestion")

            icon = {"error": "🔴", "warning": "🟡", "info": "🔵"}.get(severity, "•")
            line_info = f" (줄 {line})" if line else ""

            lines.append(f"{icon} **{message}**{line_info}")

            if suggestion and self.template.config.include_suggestions:
                lines.append(f"   - 해결 방법: {suggestion}")

            lines.append("")

        return "\n".join(lines)

    def generate_documentation_section(self, docs: Dict[str, str]) -> str:
        """문서화 현황 섹션 생성"""

        if not docs:
            return "### 문서화 현황\n\n문서화 정보가 없습니다.\n"

        lines = ["### 문서화 현황\n"]

        for filename, status in docs.items():
            lines.append(f"- **{filename}**: {status}")

        return "\n".join(lines) + "\n"

    def generate_metrics_section(self, metrics: Dict) -> str:
        """메트릭 섹션 생성"""

        if not self.template.config.include_metrics:
            return ""

        lines = ["### 코드 메트릭\n"]

        if "complexity" in metrics:
            lines.append(f"- 순환 복잡도: {metrics['complexity']}")

        if "lines_of_code" in metrics:
            lines.append(f"- 코드 라인: {metrics['lines_of_code']}")

        if "test_coverage" in metrics:
            lines.append(f"- 테스트 커버리지: {metrics['test_coverage']}%")

        if "duplication" in metrics:
            lines.append(f"- 중복 코드: {metrics['duplication']}%")

        return "\n".join(lines) + "\n" if len(lines) > 1 else ""


def generate_score_visualization(score: float) -> str:
    """점수 시각화"""

    # 점수 바 생성
    filled = int(score)
    empty = 10 - filled

    bar = "█" * filled + "░" * empty

    # 등급 결정
    if score >= 9:
        grade = "A+"
        color = "🟢"
    elif score >= 8:
        grade = "A"
        color = "🟢"
    elif score >= 7:
        grade = "B"
        color = "🟡"
    elif score >= 6:
        grade = "C"
        color = "🟠"
    else:
        grade = "D"
        color = "🔴"

    return f"""
## 전체 점수

{color} **{score:.1f}/10** ({grade})

```
{bar} {score:.1f}
```

"""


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
