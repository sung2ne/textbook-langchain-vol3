class PromptOptimizer:
    """프롬프트 최적화"""

    def __init__(self):
        self.token_estimates = {}

    def estimate_tokens(self, text: str) -> int:
        """토큰 수 추정 (대략적)"""
        # 영어: 약 4자당 1토큰
        # 한국어: 약 2자당 1토큰
        return len(text) // 2

    def compress_prompt(self, prompt: str, max_tokens: int) -> str:
        """프롬프트 압축"""

        current_tokens = self.estimate_tokens(prompt)

        if current_tokens <= max_tokens:
            return prompt

        # 압축 전략
        # 1. 불필요한 공백 제거
        prompt = " ".join(prompt.split())

        # 2. 중복 내용 제거
        lines = prompt.split("\n")
        unique_lines = []
        seen = set()
        for line in lines:
            normalized = line.strip().lower()
            if normalized not in seen:
                unique_lines.append(line)
                seen.add(normalized)
        prompt = "\n".join(unique_lines)

        # 3. 여전히 길면 잘라내기
        if self.estimate_tokens(prompt) > max_tokens:
            # 앞부분 유지
            words = prompt.split()
            while self.estimate_tokens(" ".join(words)) > max_tokens:
                words = words[:-1]
            prompt = " ".join(words) + "..."

        return prompt

    def create_few_shot_prompt(
        self,
        task: str,
        examples: List[Dict[str, str]],
        max_examples: int = 3
    ) -> str:
        """Few-shot 프롬프트 생성"""

        # 가장 관련성 높은 예시 선택
        selected_examples = examples[:max_examples]

        prompt_parts = [f"작업: {task}\n"]

        for i, ex in enumerate(selected_examples):
            prompt_parts.append(f"\n예시 {i+1}:")
            prompt_parts.append(f"입력: {ex['input']}")
            prompt_parts.append(f"출력: {ex['output']}")

        prompt_parts.append("\n이제 다음 입력에 대해 응답하세요:")

        return "\n".join(prompt_parts)


# 사용 예시
optimizer = PromptOptimizer()

long_prompt = "분석할 코드: " + "x = 1\n" * 1000
compressed = optimizer.compress_prompt(long_prompt, max_tokens=500)
print(f"원본: {optimizer.estimate_tokens(long_prompt)} 토큰")
print(f"압축: {optimizer.estimate_tokens(compressed)} 토큰")
