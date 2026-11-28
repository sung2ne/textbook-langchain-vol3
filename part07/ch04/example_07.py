import json
from datetime import datetime
from typing import Dict


class JSONReportGenerator:
    """JSON 형식 보고서 생성기"""

    def generate(self, review_state: Dict) -> str:
        """JSON 보고서 생성"""

        report = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "version": "1.0",
                "files_reviewed": len(review_state.get("code_files", []))
            },
            "summary": {
                "overall_score": review_state.get("overall_score", 0),
                "total_issues": (
                    len(review_state.get("code_analysis", [])) +
                    len(review_state.get("security_findings", []))
                ),
                "errors": sum(
                    1 for f in (
                        review_state.get("code_analysis", []) +
                        review_state.get("security_findings", [])
                    )
                    if f.get("severity") == "error"
                ),
                "warnings": sum(
                    1 for f in (
                        review_state.get("code_analysis", []) +
                        review_state.get("security_findings", [])
                    )
                    if f.get("severity") == "warning"
                )
            },
            "security": {
                "findings": review_state.get("security_findings", []),
                "has_critical_issues": any(
                    f.get("severity") == "error"
                    for f in review_state.get("security_findings", [])
                )
            },
            "code_quality": {
                "findings": review_state.get("code_analysis", [])
            },
            "documentation": review_state.get("documentation", {}),
            "review": {
                "comments": review_state.get("reviewer_comments", []),
                "human_feedback": review_state.get("human_feedback")
            }
        }

        return json.dumps(report, ensure_ascii=False, indent=2)


# JSON 보고서 테스트
json_generator = JSONReportGenerator()
# json_report = json_generator.generate(sample_state)
# print(json_report)
