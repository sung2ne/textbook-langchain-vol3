class ReportFactory:
    """보고서 생성 팩토리"""

    @staticmethod
    def create_generator(format: ReportFormat) -> object:
        """형식에 맞는 생성기 반환"""

        generators = {
            ReportFormat.MARKDOWN: FullReportGenerator,
            ReportFormat.HTML: HTMLReportGenerator,
            ReportFormat.JSON: JSONReportGenerator
        }

        generator_class = generators.get(format)
        if not generator_class:
            raise ValueError(f"지원하지 않는 형식: {format}")

        return generator_class()

    @staticmethod
    def generate_all_formats(review_state: Dict) -> Dict[str, str]:
        """모든 형식으로 보고서 생성"""

        reports = {}

        for format in ReportFormat:
            generator = ReportFactory.create_generator(format)
            reports[format.value] = generator.generate(review_state)

        return reports


# 팩토리 사용 예시
# all_reports = ReportFactory.generate_all_formats(sample_state)
# for format, content in all_reports.items():
#     print(f"=== {format} ===")
#     print(content[:200], "...")
