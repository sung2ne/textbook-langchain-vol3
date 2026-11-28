class ActionItemGenerator:
    """액션 아이템 생성기"""

    def __init__(self, model_name: str = os.getenv("OPENAI_MODEL", "gpt-6-luna")):
        self.llm = ChatOpenAI(model=model_name)

    def generate_action_items(self, findings: List[Dict]) -> List[Dict]:
        """발견 사항을 액션 아이템으로 변환"""

        if not findings:
            return []

        action_items = []

        # 심각도별 우선순위
        priority_map = {"error": "높음", "warning": "중간", "info": "낮음"}

        for i, finding in enumerate(findings):
            severity = finding.get("severity", "info")
            message = finding.get("message", "")
            suggestion = finding.get("suggestion", "")
            line = finding.get("line")

            action_item = {
                "id": i + 1,
                "priority": priority_map.get(severity, "낮음"),
                "issue": message,
                "action": suggestion or "검토 필요",
                "location": f"줄 {line}" if line else "전체",
                "status": "대기"
            }

            action_items.append(action_item)

        # 우선순위 순으로 정렬
        priority_order = {"높음": 0, "중간": 1, "낮음": 2}
        action_items.sort(key=lambda x: priority_order.get(x["priority"], 3))

        return action_items

    def format_action_items(self, items: List[Dict]) -> str:
        """액션 아이템 포맷팅"""

        if not items:
            return "### 액션 아이템\n\n✅ 필요한 조치가 없습니다.\n"

        lines = ["### 액션 아이템\n"]
        lines.append("| # | 우선순위 | 이슈 | 조치 | 위치 |")
        lines.append("|---|----------|------|------|------|")

        for item in items:
            priority_icon = {
                "높음": "🔴",
                "중간": "🟡",
                "낮음": "🟢"
            }.get(item["priority"], "⚪")

            lines.append(
                f"| {item['id']} | {priority_icon} {item['priority']} | "
                f"{item['issue']} | {item['action']} | {item['location']} |"
            )

        return "\n".join(lines) + "\n"

    def generate_llm_recommendations(self, findings: List[Dict]) -> str:
        """LLM으로 개선 권장사항 생성"""

        if not findings:
            return "특별한 권장사항이 없습니다."

        # 발견 사항 요약
        findings_text = "\n".join([
            f"- [{f.get('severity', 'info')}] {f.get('message', '')}"
            for f in findings[:10]
        ])

        messages = [
            SystemMessage(content="""당신은 시니어 소프트웨어 엔지니어입니다.
코드 리뷰 결과를 바탕으로 실질적인 개선 권장사항을 제시하세요.
한국어로 작성하고, 구체적이고 실행 가능한 조언을 제공하세요."""),
            HumanMessage(content=f"""발견된 이슈:
{findings_text}

이 코드를 개선하기 위한 3-5개의 핵심 권장사항을 제시해주세요.""")
        ]

        response = self.llm.invoke(messages)
        return response.content


# 사용 예시
action_generator = ActionItemGenerator()

findings = [
    {"severity": "error", "message": "eval() 사용", "suggestion": "ast.literal_eval 사용", "line": 30},
    {"severity": "warning", "message": "하드코딩된 비밀번호", "suggestion": "환경 변수 사용", "line": 45},
    {"severity": "info", "message": "docstring 누락", "suggestion": "함수 문서화 추가", "line": 10}
]

items = action_generator.generate_action_items(findings)
formatted = action_generator.format_action_items(items)
print(formatted)
