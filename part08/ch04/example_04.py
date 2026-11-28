from datetime import datetime
from fastapi import Security, HTTPException
from fastapi.security import APIKeyHeader
from typing import Optional
import hashlib
import secrets


api_key_header = APIKeyHeader(name="X-API-Key")


class SecurityManager:
    """보안 관리자"""

    def __init__(self):
        self.api_keys = {}  # 실제로는 데이터베이스 사용
        self.rate_limits = {}

    def generate_api_key(self, user_id: str) -> str:
        """API 키 생성"""

        key = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(key.encode()).hexdigest()

        self.api_keys[key_hash] = {
            "user_id": user_id,
            "created_at": datetime.now().isoformat()
        }

        return key

    def validate_api_key(self, key: str) -> Optional[str]:
        """API 키 검증"""

        key_hash = hashlib.sha256(key.encode()).hexdigest()

        if key_hash in self.api_keys:
            return self.api_keys[key_hash]["user_id"]

        return None

    def check_rate_limit(self, user_id: str, limit: int = 60) -> bool:
        """요청 제한 확인"""

        now = datetime.now()
        minute_key = now.strftime("%Y%m%d%H%M")
        rate_key = f"{user_id}:{minute_key}"

        current = self.rate_limits.get(rate_key, 0)

        if current >= limit:
            return False

        self.rate_limits[rate_key] = current + 1
        return True


security_manager = SecurityManager()


async def verify_api_key(api_key: str = Security(api_key_header)):
    """API 키 검증 의존성"""

    user_id = security_manager.validate_api_key(api_key)

    if not user_id:
        raise HTTPException(status_code=401, detail="유효하지 않은 API 키")

    if not security_manager.check_rate_limit(user_id):
        raise HTTPException(status_code=429, detail="요청 제한 초과")

    return user_id


# FastAPI에서 사용 (from fastapi import Depends)
# @app.post("/reviews")
# async def create_review(
#     request: ReviewRequest,
#     user_id: str = Depends(verify_api_key)
# ):
#     ...
