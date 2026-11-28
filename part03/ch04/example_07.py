from typing import List


class OutputFormatter:
    """출력 포맷 변환기"""

    @staticmethod
    def to_markdown(data: dict) -> str:
        """딕셔너리를 마크다운으로"""
        lines = []
        for key, value in data.items():
            if isinstance(value, list):
                lines.append(f"**{key}**:")
                for item in value:
                    lines.append(f"  - {item}")
            else:
                lines.append(f"**{key}**: {value}")
        return "\n".join(lines)

    @staticmethod
    def to_table(data: List[dict]) -> str:
        """딕셔너리 리스트를 테이블로"""
        if not data:
            return ""

        # 헤더
        headers = list(data[0].keys())
        lines = [" | ".join(headers)]
        lines.append(" | ".join(["---"] * len(headers)))

        # 행
        for row in data:
            values = [str(row.get(h, "")) for h in headers]
            lines.append(" | ".join(values))

        return "\n".join(lines)

    @staticmethod
    def to_yaml(data: dict) -> str:
        """딕셔너리를 YAML로"""
        import yaml
        return yaml.dump(data, allow_unicode=True, default_flow_style=False)


# 사용
data = {
    "name": "프로젝트A",
    "status": "진행중",
    "tasks": ["설계", "개발", "테스트"]
}

print("=== Markdown ===")
print(OutputFormatter.to_markdown(data))

print("\n=== YAML ===")
print(OutputFormatter.to_yaml(data))
