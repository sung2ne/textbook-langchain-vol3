from dataclasses import dataclass
from typing import List, Dict, Optional
from enum import Enum
from datetime import datetime


class ReportFormat(str, Enum):
    """보고서 형식"""
    MARKDOWN = "markdown"
    HTML = "html"
    JSON = "json"


@dataclass
class ReportSection:
    """보고서 섹션"""
    title: str
    content: str
    level: int = 2  # 헤딩 레벨


@dataclass
class ReportConfig:
    """보고서 설정"""
    format: ReportFormat = ReportFormat.MARKDOWN
    include_summary: bool = True
    include_details: bool = True
    include_suggestions: bool = True
    include_metrics: bool = True
    max_findings_per_category: int = 10


class ReportTemplate:
    """보고서 템플릿"""

    def __init__(self, config: ReportConfig = None):
        self.config = config or ReportConfig()

    def generate_header(self, title: str, metadata: Dict) -> str:
        """보고서 헤더 생성"""

        timestamp = metadata.get("timestamp", datetime.now().isoformat())
        files = metadata.get("files", [])

        if self.config.format == ReportFormat.MARKDOWN:
            return f"""# {title}

> 생성 시각: {timestamp}
> 검토 파일: {', '.join(files)}

---
"""
        elif self.config.format == ReportFormat.HTML:
            return f"""<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        .header {{ border-bottom: 2px solid #333; padding-bottom: 20px; }}
        .section {{ margin: 20px 0; }}
        .finding {{ padding: 10px; margin: 5px 0; border-radius: 5px; }}
        .error {{ background-color: #ffebee; }}
        .warning {{ background-color: #fff3e0; }}
        .info {{ background-color: #e3f2fd; }}
    </style>
</head>
<body>
<div class="header">
    <h1>{title}</h1>
    <p>생성 시각: {timestamp}</p>
    <p>검토 파일: {', '.join(files)}</p>
</div>
"""
        else:
            return ""

    def generate_footer(self) -> str:
        """보고서 푸터 생성"""

        if self.config.format == ReportFormat.HTML:
            return "</body></html>"
        return "\n---\n*AI 코드 리뷰 에이전트에 의해 자동 생성됨*"


# 사용 예시
template = ReportTemplate(ReportConfig(format=ReportFormat.MARKDOWN))
header = template.generate_header("코드 리뷰 보고서", {
    "timestamp": "2024-01-15 14:30:00",
    "files": ["main.py", "utils.py"]
})
print(header)
