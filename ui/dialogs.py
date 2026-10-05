import os
import time
import psutil
import customtkinter as ctk
from core.models import RoutineItem
from core.utils import get_running_windows_processes

class RoutineAddDialog(ctk.CTkToplevel):
    """루틴 추가 및 설정을 위한 GUI 다이얼로그 창"""
    def __init__(self, parent, on_save_callback=None):
        super().__init__(parent)
        self.parent = parent
        self.on_save_callback = on_save_callback
        self.picking = False

        self.title("➕ 새 루틴 추가")
        self.geometry("440x600")
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        lbl_title = ctk.CTkLabel(
            self, 
            text="새 추적 루틴 추가", 
            font=ctk.CTkFont(family="Malgun Gothic", size=16, weight="bold")
        )
        lbl_title.pack(anchor="w", padx=20, pady=(16, 5))

        detect_frame = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=8)
        detect_frame.pack(fill="x", padx=20, pady=(5, 10))

        lbl_detect_info = ctk.CTkLabel(
            detect_frame,
            text="👇 실행 중인 프로그램을 클릭하거나 자동 감지를 누르세요",
            font=ctk.CTkFont(family="Malgun Gothic", size=11),
            text_color="#94A3B8"
        )
        lbl_detect_info.pack(padx=12, pady=(8, 4))

        running_apps = get_running_windows_processes()
        if running_apps:
            apps_scroll = ctk.CTkScrollableFrame(detect_frame, height=75, fg_color="transparent")
            apps_scroll.pack(fill="x", padx=8, pady=(0, 6))

            for app_info in running_apps:
                proc = app_info["name"]
                t_title = app_info["title"]
                btn_app = ctk.CTkButton(
                    apps_scroll,
                    text=f"📱 {proc} ({t_title})",
                    anchor="w",
                    height=24,
                    fg_color="#334155",
                    hover_color="#475569",
                    font=ctk.CTkFont(family="Malgun Gothic", size=10),
                    command=lambda p=proc: self._select_app_directly(p)
                )
                btn_app.pack(fill="x", pady=2)

        self.btn_pick_app = ctk.CTkButton(
            detect_frame,
            text="🎯 화면의 원하는 앱 창 클릭하여 자동 감지",
            fg_color="#8B5CF6",
            hover_color="#7C3AED",
            font=ctk.CTkFont(family="Malgun Gothic", size=11, weight="bold"),
            command=self._start_pick_app
        )
        self.btn_pick_app.pack(fill="x", padx=12, pady=(4, 8))

        lbl_name = ctk.CTkLabel(self, text="목표 이름", font=ctk.CTkFont(family="Malgun Gothic", size=12))
        lbl_name.pack(anchor="w", padx=20, pady=(5, 2))
        self.entry_name = ctk.CTkEntry(self, placeholder_text="예: Code.exe", font=ctk.CTkFont(family="Malgun Gothic", size=13))
        self.entry_name.pack(fill="x", padx=20, pady=(0, 10))

        lbl_target = ctk.CTkLabel(self, text="대상 프로세스 파일명 (.exe)", font=ctk.CTkFont(family="Malgun Gothic", size=12))
        lbl_target.pack(anchor="w", padx=20, pady=(5, 2))
        
        self.entry_target = ctk.CTkEntry(self, placeholder_text="예: Code.exe", font=ctk.CTkFont(family="Consolas", size=13))
        self.entry_target.pack(fill="x", padx=20, pady=(0, 10))

        lbl_type = ctk.CTkLabel(self, text="루틴 유형", font=ctk.CTkFont(family="Malgun Gothic", size=12))
        lbl_type.pack(anchor="w", padx=20, pady=(5, 2))
        self.option_type = ctk.CTkOptionMenu(
            self, 
            values=["목표 달성 (TARGET)", "시간 제한 (LIMIT)"],
            font=ctk.CTkFont(family="Malgun Gothic", size=12)
        )
        self.option_type.pack(fill="x", padx=20, pady=(0, 10))

        lbl_goal = ctk.CTkLabel(self, text="목표 시간 (분 단위)", font=ctk.CTkFont(family="Malgun Gothic", size=12))
        lbl_goal.pack(anchor="w", padx=20, pady=(5, 2))
        self.entry_goal = ctk.CTkEntry(self, placeholder_text="60", font=ctk.CTkFont(family="Malgun Gothic", size=13))
        self.entry_goal.insert(0, "60")
        self.entry_goal.pack(fill="x", padx=20, pady=(0, 15))

        btn_save = ctk.CTkButton(
            self, 
            text="저장하기", 
            command=self._save_routine,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            font=ctk.CTkFont(family="Malgun Gothic", size=13, weight="bold")
        )
        btn_save.pack(fill="x", padx=20, pady=(0, 10))

        self.lbl_status = ctk.CTkLabel(self, text="", font=ctk.CTkFont(family="Malgun Gothic", size=11))
        self.lbl_status.pack()

    def _select_app_directly(self, process_name: str):
        self.entry_target.delete(0, "end")
        self.entry_target.insert(0, process_name)
        
        self.entry_name.delete(0, "end")
        self.entry_name.insert(0, process_name)
        
        self.lbl_status.configure(text=f"'{process_name}'이(가) 선택되었습니다!", text_color="#10B981")

    def _start_pick_app(self):
        self.picking = True
        self.btn_pick_app.configure(text="⏳ 3초 내에 원하는 앱 창을 클릭하세요!", fg_color="#F59E0B")
        self.lbl_status.configure(text="다른 창을 클릭하여 활성화해 주세요...", text_color="#60A5FA")
        self._check_pick_loop(countdown=15)

    def _check_pick_loop(self, countdown: int):
        if not self.picking:
            return

        info = self.parent.tracker.get_active_window_info()
        proc_name = info.get("process_name", "")

        my_pid = os.getpid()
        is_self = False
        try:
            if proc_name and psutil.Process(my_pid).name().lower() == proc_name.lower():
                is_self = True
        except Exception:
            pass

        if proc_name and not is_self and proc_name.lower() not in ["python.exe", "pythonw.exe"]:
            self.picking = False
            self.entry_target.delete(0, "end")
            self.entry_target.insert(0, proc_name)
            
            self.entry_name.delete(0, "end")
            self.entry_name.insert(0, proc_name)

            self.btn_pick_app.configure(text=f"✓ 감지됨: {proc_name}", fg_color="#10B981")
            self.lbl_status.configure(text=f"'{proc_name}' 프로그램이 선택되었습니다!", text_color="#10B981")
            return

        if countdown <= 0:
            self.picking = False
            self.btn_pick_app.configure(text="🎯 화면의 원하는 앱 창 클릭하여 자동 감지", fg_color="#8B5CF6")
            self.lbl_status.configure(text="감지 시간이 초과되었습니다. 다시 시도해 주세요.", text_color="#EF4444")
            return

        self.after(200, lambda: self._check_pick_loop(countdown - 1))

    def _save_routine(self):
        name = self.entry_name.get().strip()
        target = self.entry_target.get().strip()
        type_str = "TARGET" if "목표 달성" in self.option_type.get() else "LIMIT"
        goal_mins_str = self.entry_goal.get().strip()

        if not name or not target:
            self.lbl_status.configure(text="목표 이름과 대상 프로세스를 입력해 주세요.", text_color="#EF4444")
            return
        try:
            goal_mins = int(goal_mins_str)
            if goal_mins <= 0:
                raise ValueError
        except ValueError:
            self.lbl_status.configure(text="목표 시간은 양의 정수(분)이어야 합니다.", text_color="#EF4444")
            return

        new_item = RoutineItem(
            id=int(time.time()),
            name=name,
            target=target,
            type=type_str,
            goal_seconds=goal_mins * 60,
            elapsed_seconds=0
        )

        if self.on_save_callback:
            self.on_save_callback(new_item)

        self.destroy()
