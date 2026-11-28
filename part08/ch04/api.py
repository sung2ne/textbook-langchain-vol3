import asyncio
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import List, Optional
import uuid

app = FastAPI(title="Code Review Agent API")


class CodeFile(BaseModel):
    """코드 파일"""
    filename: str
    content: str
    language: str


class ReviewRequest(BaseModel):
    """리뷰 요청"""
    files: List[CodeFile]
    request: str = "코드 품질 및 보안 검토"
    callback_url: Optional[str] = None


class ReviewResponse(BaseModel):
    """리뷰 응답"""
    job_id: str
    status: str
    report: Optional[str] = None
    error: Optional[str] = None


# 작업 저장소 (실제로는 Redis 등 사용)
jobs = {}


@app.post("/reviews", response_model=ReviewResponse)
async def create_review(
    request: ReviewRequest,
    background_tasks: BackgroundTasks
):
    """리뷰 작업 생성"""

    job_id = str(uuid.uuid4())

    jobs[job_id] = {
        "status": "pending",
        "report": None
    }

    # 백그라운드 작업으로 처리
    background_tasks.add_task(
        process_review,
        job_id,
        request
    )

    return ReviewResponse(
        job_id=job_id,
        status="pending"
    )


@app.get("/reviews/{job_id}", response_model=ReviewResponse)
async def get_review(job_id: str):
    """리뷰 결과 조회"""

    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="작업을 찾을 수 없습니다")

    job = jobs[job_id]

    return ReviewResponse(
        job_id=job_id,
        status=job["status"],
        report=job["report"],
        error=job.get("error")
    )


async def process_review(job_id: str, request: ReviewRequest):
    """리뷰 처리"""

    try:
        jobs[job_id]["status"] = "processing"

        # 에이전트 호출 (실제 구현, PART 07 Ch 05의 main.py)
        # from main import CodeReviewAgent
        # agent = CodeReviewAgent()
        # files = [f.model_dump() for f in request.files]
        # report = await asyncio.to_thread(agent.review_files, files, request.request)

        # 시뮬레이션
        await asyncio.sleep(2)
        report = "# 코드 리뷰 보고서\n\n점수: 8.5/10"

        jobs[job_id]["status"] = "completed"
        jobs[job_id]["report"] = report

        # 콜백 호출 (있는 경우)
        if request.callback_url:
            import httpx
            async with httpx.AsyncClient() as client:
                await client.post(
                    request.callback_url,
                    json={"job_id": job_id, "status": "completed", "report": report}
                )

    except Exception as e:
        jobs[job_id]["status"] = "failed"
        jobs[job_id]["error"] = str(e)


# 헬스체크
@app.get("/health")
async def health_check():
    """헬스체크"""
    return {"status": "healthy"}


# 실행: uvicorn api:app --host 127.0.0.1 --port 8000
