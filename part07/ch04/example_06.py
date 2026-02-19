class HTMLReportGenerator:
    """HTML 형식 보고서 생성기"""

    def generate(self, review_state: Dict) -> str:
        """HTML 보고서 생성"""

        score = review_state.get("overall_score", 0)
        code_analysis = review_state.get("code_analysis", [])
        security_findings = review_state.get("security_findings", [])

        # 점수에 따른 색상
        if score >= 8:
            score_color = "#4caf50"  # 녹색
        elif score >= 6:
            score_color = "#ff9800"  # 주황색
        else:
            score_color = "#f44336"  # 빨강색

        html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
    <meta charset="UTF-8">
    <title>코드 리뷰 보고서</title>
    <style>
        body {{
            font-family: 'Noto Sans KR', Arial, sans-serif;
            max-width: 800px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .card {{
            background: white;
            border-radius: 8px;
            padding: 20px;
            margin: 20px 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .score {{
            font-size: 48px;
            font-weight: bold;
            color: {score_color};
            text-align: center;
        }}
        .score-bar {{
            background: #e0e0e0;
            height: 20px;
            border-radius: 10px;
            overflow: hidden;
            margin: 10px 0;
        }}
        .score-fill {{
            background: {score_color};
            height: 100%;
            width: {score * 10}%;
            transition: width 0.5s ease;
        }}
        .finding {{
            padding: 10px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid;
        }}
        .finding.error {{
            background-color: #ffebee;
            border-color: #f44336;
        }}
        .finding.warning {{
            background-color: #fff3e0;
            border-color: #ff9800;
        }}
        .finding.info {{
            background-color: #e3f2fd;
            border-color: #2196f3;
        }}
        .badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
            color: white;
        }}
        .badge.error {{ background-color: #f44336; }}
        .badge.warning {{ background-color: #ff9800; }}
        .badge.info {{ background-color: #2196f3; }}
    </style>
</head>
<body>
    <div class="card">
        <h1>코드 리뷰 보고서</h1>
        <p>생성 시각: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>

    <div class="card">
        <h2>전체 점수</h2>
        <div class="score">{score:.1f}/10</div>
        <div class="score-bar">
            <div class="score-fill"></div>
        </div>
    </div>

    <div class="card">
        <h2>보안 분석</h2>
        {self._generate_findings_html(security_findings)}
    </div>

    <div class="card">
        <h2>코드 분석</h2>
        {self._generate_findings_html(code_analysis)}
    </div>
</body>
</html>"""

        return html

    def _generate_findings_html(self, findings: List[Dict]) -> str:
        """발견 사항 HTML 생성"""

        if not findings:
            return "<p>✅ 발견된 이슈가 없습니다.</p>"

        html_parts = []

        for f in findings:
            severity = f.get("severity", "info")
            message = f.get("message", "")
            line = f.get("line")
            suggestion = f.get("suggestion", "")

            line_info = f" (줄 {line})" if line else ""

            html_parts.append(f"""
            <div class="finding {severity}">
                <span class="badge {severity}">{severity.upper()}</span>
                <strong>{message}</strong>{line_info}
                {f'<p><em>제안: {suggestion}</em></p>' if suggestion else ''}
            </div>
            """)

        return "".join(html_parts)


# HTML 보고서 생성 테스트
html_generator = HTMLReportGenerator()

# html_report = html_generator.generate(sample_state)
# with open("report.html", "w", encoding="utf-8") as f:
#     f.write(html_report)
