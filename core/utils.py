import os
import psutil
from typing import List

if os.name == "nt":
    import win32gui
    import win32process


def format_time(seconds: int) -> str:
    """초 단위를 HH:MM:SS 또는 MM:SS 형태의 문자열로 변환"""
    hrs = seconds // 3600
    mins = (seconds % 3600) // 60
    secs = seconds % 60
    if hrs > 0:
        return f"{hrs:02d}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def get_running_windows_processes() -> List[dict]:
    """현재 실행 중인 주요 사용자 창 응용 프로그램 목록 반환"""
    results = []
    if os.name != "nt":
        return results

    def enum_windows_callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd).strip()
            if title and title not in ["Program Manager", "Settings", "NVIDIA GeForce Overlay"]:
                _, pid = win32process.GetWindowThreadProcessId(hwnd)
                try:
                    p = psutil.Process(pid)
                    proc_name = p.name()
                    my_pid = os.getpid()
                    if pid != my_pid and proc_name.lower() not in ["explorer.exe", "searchhost.exe"]:
                        results.append({
                            "name": proc_name,
                            "title": title[:25]
                        })
                except Exception:
                    pass
        return True

    try:
        win32gui.EnumWindows(enum_windows_callback, None)
    except Exception:
        pass

    seen = set()
    unique_results = []
    for item in results:
        if item["name"].lower() not in seen:
            seen.add(item["name"].lower())
            unique_results.append(item)
    return unique_results[:8]
