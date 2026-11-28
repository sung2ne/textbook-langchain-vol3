import os
import uuid
from typing import List, Dict, Optional

from dotenv import load_dotenv

# .env의 OPENAI_API_KEY·OPENAI_MODEL을 노드 모듈을 import하기 전에 읽음
# (노드의 모델 기본값은 import할 때 정해짐)
load_dotenv()

from config import load_config
from state import create_initial_state, CodeFile
from workflow.graph import create_workflow


class CodeReviewAgent:
    """코드 리뷰 에이전트 메인 클래스"""

    def __init__(self, config=None):
        self.config = config or load_config()
        self.workflow = create_workflow(self.config)

    def review_files(
        self,
        files: List[Dict],
        request: str = "코드 품질 및 보안 검토",
        thread_id: Optional[str] = None
    ) -> str:
        """파일들을 리뷰하고 보고서 반환"""

        # 입력 검증
        validated_files = self._validate_files(files)

        if not validated_files:
            return "리뷰할 파일이 없습니다."

        # 초기 상태 생성
        initial_state = create_initial_state(
            code_files=validated_files,
            review_request=request
        )

        # 같은 thread_id로 다시 실행하면 add 리듀서가 앞 리뷰의 발견 사항에
        # 이어 붙이므로, 따로 주지 않으면 리뷰마다 새 ID를 씀
        thread_id = thread_id or str(uuid.uuid4())

        # 워크플로우 실행
        result = self.workflow.run(initial_state, thread_id)

        return result.get("final_report", "보고서 생성 실패")

    def review_directory(
        self,
        directory: str,
        request: str = "코드 품질 및 보안 검토",
        extensions: List[str] = None
    ) -> str:
        """디렉토리의 파일들을 리뷰"""

        extensions = extensions or [".py", ".js", ".ts"]
        files = []

        for root, dirs, filenames in os.walk(directory):
            for filename in filenames:
                if any(filename.endswith(ext) for ext in extensions):
                    filepath = os.path.join(root, filename)
                    try:
                        with open(filepath, "r", encoding="utf-8") as f:
                            content = f.read()

                        # 파일 크기 검사
                        if len(content) > self.config.review.max_file_size:
                            continue

                        language = self._detect_language(filename)
                        files.append({
                            "filename": filename,
                            "content": content,
                            "language": language
                        })
                    except Exception as e:
                        print(f"파일 읽기 실패: {filepath} - {e}")

        return self.review_files(files, request)

    def review_with_feedback(
        self,
        files: List[Dict],
        request: str = "코드 검토",
        feedback_callback=None
    ) -> str:
        """피드백을 받으며 리뷰"""

        validated_files = self._validate_files(files)
        initial_state = create_initial_state(validated_files, request)
        thread_id = str(uuid.uuid4())

        # 휴먼 리뷰 포함 실행
        for status in self.workflow.run_with_human_review(initial_state, thread_id):
            if status["status"] == "awaiting_human_review":
                feedback = feedback_callback(status) if feedback_callback else None
                # 피드백 업데이트 (비어 있으면 대기 루프가 끝나지 않으므로 기본 문구)
                self.workflow.update_feedback(feedback or "검토 완료", thread_id)
            elif status["status"] == "completed":
                return status["result"].get("final_report", "")

        return "리뷰 실패"

    def _validate_files(self, files: List[Dict]) -> List[CodeFile]:
        """파일 검증"""
        validated = []

        for f in files:
            if not all(k in f for k in ["filename", "content", "language"]):
                continue

            # 언어 지원 확인
            if f["language"] not in self.config.review.supported_languages:
                continue

            # 파일 크기 확인
            if len(f["content"]) > self.config.review.max_file_size:
                continue

            validated.append(CodeFile(
                filename=f["filename"],
                content=f["content"],
                language=f["language"]
            ))

        return validated

    def _detect_language(self, filename: str) -> str:
        """파일명으로 언어 감지"""
        ext_map = {
            ".py": "python",
            ".js": "javascript",
            ".ts": "typescript",
            ".jsx": "javascript",
            ".tsx": "typescript"
        }

        for ext, lang in ext_map.items():
            if filename.endswith(ext):
                return lang

        return "unknown"


def main():
    """CLI 진입점"""
    import argparse

    parser = argparse.ArgumentParser(description="AI 코드 리뷰 에이전트")
    parser.add_argument("path", help="리뷰할 파일 또는 디렉토리")
    parser.add_argument("--request", "-r", default="코드 품질 및 보안 검토", help="리뷰 요청")
    parser.add_argument("--output", "-o", default="report.md", help="보고서 출력 파일")

    args = parser.parse_args()

    agent = CodeReviewAgent()

    if os.path.isdir(args.path):
        report = agent.review_directory(args.path, args.request)
    elif os.path.isfile(args.path):
        with open(args.path, "r", encoding="utf-8") as f:
            content = f.read()

        filename = os.path.basename(args.path)
        language = agent._detect_language(filename)

        report = agent.review_files([{
            "filename": filename,
            "content": content,
            "language": language
        }], args.request)
    else:
        print(f"경로를 찾을 수 없습니다: {args.path}")
        return

    # 보고서 저장
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(report)

    print(f"보고서가 저장되었습니다: {args.output}")


if __name__ == "__main__":
    main()
