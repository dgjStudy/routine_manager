import sys
import ctypes
from typing import Dict, Any

from PySide6.QtCore import QThread, Signal

if sys.platform == "win32":
    import win32gui
    import win32process
    import psutil

    class LASTINPUTINFO(ctypes.Structure):
        _fields_ = [("cbSize", ctypes.c_uint), ("dwTime", ctypes.c_uint)]


class BaseTrackerProvider:
    """추적 인터페이스 추상 클래스"""
    def get_active_window_info(self) -> Dict[str, Any]:
        raise NotImplementedError


class ProcessWindowTracker(BaseTrackerProvider):
    """Windows OS 최상위 활성 창 프로세스 및 유휴 시간 추적 모듈"""
    
    def get_idle_seconds(self) -> float:
        if sys.platform != "win32":
            return 0.0
        try:
            lastInputInfo = LASTINPUTINFO()
            lastInputInfo.cbSize = ctypes.sizeof(LASTINPUTINFO)
            if ctypes.windll.user32.GetLastInputInfo(ctypes.byref(lastInputInfo)):
                millis = ctypes.windll.kernel32.GetTickCount() - lastInputInfo.dwTime
                return millis / 1000.0
        except Exception:
            pass
        return 0.0

    def get_active_window_info(self) -> Dict[str, Any]:
        idle_secs = self.get_idle_seconds()

        if sys.platform != "win32":
            return {"process_name": "unknown.exe", "title": "Non-Windows OS", "idle_seconds": idle_secs}
        
        try:
            hwnd = win32gui.GetForegroundWindow()
            if not hwnd:
                return {"process_name": "", "title": "Desktop / None", "idle_seconds": idle_secs}
            
            title = win32gui.GetWindowText(hwnd)
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            
            if pid > 0:
                process = psutil.Process(pid)
                process_name = process.name()
            else:
                process_name = ""
                
            return {
                "process_name": process_name,
                "title": title or "No Title",
                "idle_seconds": idle_secs
            }
        except Exception as e:
            return {
                "process_name": "",
                "title": f"Error: {str(e)}",
                "idle_seconds": idle_secs
            }


class TrackerWorkerThread(QThread):
    """PySide6 메인 루프를 위한 비동기 모니터링 QThread 백그라운드 작업자"""
    window_info_updated = Signal(dict)

    def __init__(self, interval_ms: int = 1000, parent=None):
        super().__init__(parent)
        self.interval_ms = interval_ms
        self.tracker = ProcessWindowTracker()
        self._running = True

    def run(self):
        while self._running:
            info = self.tracker.get_active_window_info()
            self.window_info_updated.emit(info)
            self.msleep(self.interval_ms)

    def stop(self):
        self._running = False
        self.wait()
