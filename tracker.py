"""
tracker.py (Legacy Wrapper)
신규 모듈화 구조 적용으로 core/tracker.py로 이관되었습니다.
"""
from core.tracker import ProcessWindowTracker, BaseTrackerProvider

__all__ = ["ProcessWindowTracker", "BaseTrackerProvider"]
