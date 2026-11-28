from typing import TypedDict, List, Dict, Optional


class GameState(TypedDict):
    player: Dict  # 플레이어 정보
    location: str  # 현재 위치
    npcs: List[Dict]  # NPC 목록
    inventory: List[str]  # 인벤토리
    story_progress: List[str]  # 진행 상황
    current_event: Optional[Dict]


def story_master(state: GameState) -> dict:
    """스토리 진행"""
    pass


def npc_response(state: GameState) -> dict:
    """NPC 응답 생성"""
    pass


def combat_system(state: GameState) -> dict:
    """전투 처리"""
    pass
