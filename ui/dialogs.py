import os
import time
import psutil
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QFrame, QScrollArea, QWidget
)

from core.models import RoutineItem
from core.tracker import ProcessWindowTracker
from core.utils import get_running_windows_processes, get_resource_path


class RoutineAddDialog(QDialog):
    """PySide6 기반 스마트 루틴 추가 다이얼로그"""
    def __init__(self, parent=None, on_save_callback=None):
        super().__init__(parent)
        self.on_save_callback = on_save_callback
        self.tracker = ProcessWindowTracker()
        self.picking = False
        self.pick_countdown = 0

        self.setWindowTitle("새 루틴 추가")
        self.setFixedSize(450, 600)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)

        icon_path = get_resource_path(os.path.join("resources", "icons", "timer_logo.svg"))
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.pick_timer = QTimer(self)
        self.pick_timer.setInterval(200)
        self.pick_timer.timeout.connect(self._check_pick_step)

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(22, 22, 22, 22)
        main_layout.setSpacing(10)

        title_lbl = QLabel("추적 루틴 신규 등록")
        title_lbl.setObjectName("HeaderTitle")
        main_layout.addWidget(title_lbl)

        # 스마트 감지 회색 카드 (DetectCard)
        detect_card = QFrame()
        detect_card.setObjectName("DetectCard")
        detect_layout = QVBoxLayout(detect_card)
        detect_layout.setContentsMargins(14, 12, 14, 12)
        detect_layout.setSpacing(8)

        info_lbl = QLabel("실행 중인 프로그램을 선택하거나 감지 버튼을 누르세요.")
        info_lbl.setStyleSheet("font-size: 11px; color: #9CA3AF;")
        detect_layout.addWidget(info_lbl)

        running_apps = get_running_windows_processes()
        if running_apps:
            scroll_area = QScrollArea()
            scroll_area.setFixedHeight(100)
            scroll_area.setWidgetResizable(True)
            scroll_content = QWidget()
            scroll_layout = QVBoxLayout(scroll_content)
            scroll_layout.setContentsMargins(2, 2, 2, 2)
            scroll_layout.setSpacing(6)

            for app_info in running_apps:
                proc = app_info["name"]
                t_title = app_info["title"]
                btn = QPushButton(f"{proc}  ({t_title})")
                btn.setObjectName("AppSelectButton")
                btn.clicked.connect(lambda _, p=proc: self._select_app_directly(p))
                scroll_layout.addWidget(btn)

            scroll_area.setWidget(scroll_content)
            detect_layout.addWidget(scroll_area)

        self.btn_pick = QPushButton("화면의 원하는 앱 창 클릭하여 감지")
        self.btn_pick.setObjectName("PickButton")
        self.btn_pick.setFixedHeight(34)
        self.btn_pick.clicked.connect(self._start_pick_app)
        detect_layout.addWidget(self.btn_pick)

        main_layout.addWidget(detect_card)

        # 목표 이름
        main_layout.addWidget(QLabel("목표 이름"))
        self.entry_name = QLineEdit()
        self.entry_name.setPlaceholderText("예: Code.exe")
        main_layout.addWidget(self.entry_name)

        # 대상 프로세스
        main_layout.addWidget(QLabel("대상 프로세스 파일명 (.exe)"))
        self.entry_target = QLineEdit()
        self.entry_target.setPlaceholderText("예: Code.exe")
        main_layout.addWidget(self.entry_target)

        # 루틴 유형
        main_layout.addWidget(QLabel("루틴 유형"))
        self.combo_type = QComboBox()
        self.combo_type.addItems(["목표 달성 (TARGET)", "시간 제한 (LIMIT)"])
        main_layout.addWidget(self.combo_type)

        # 목표 시간
        main_layout.addWidget(QLabel("목표 시간 (분 단위)"))
        self.entry_goal = QLineEdit("60")
        main_layout.addWidget(self.entry_goal)

        # 저장 버튼 및 상태 안내
        self.btn_save = QPushButton("저장하기")
        self.btn_save.setObjectName("PrimaryButton")
        self.btn_save.setFixedHeight(36)
        self.btn_save.clicked.connect(self._save_routine)
        main_layout.addWidget(self.btn_save)

        self.lbl_status = QLabel("")
        self.lbl_status.setAlignment(Qt.AlignCenter)
        self.lbl_status.setStyleSheet("font-size: 11px;")
        main_layout.addWidget(self.lbl_status)

    def _select_app_directly(self, process_name: str):
        self.entry_target.setText(process_name)
        self.entry_name.setText(process_name)
        self.lbl_status.setText(f"'{process_name}'이(가) 선택되었습니다.")
        self.lbl_status.setStyleSheet("color: #10B981;")

    def _start_pick_app(self):
        self.picking = True
        self.pick_countdown = 15
        self.btn_pick.setText("3초 내에 원하는 앱 창을 클릭하세요...")
        self.btn_pick.setStyleSheet("background-color: #F59E0B; color: #FFFFFF;")
        self.lbl_status.setText("다른 창을 클릭하여 활성화해 주세요.")
        self.lbl_status.setStyleSheet("color: #60A5FA;")
        self.pick_timer.start()

    def _check_pick_step(self):
        if not self.picking:
            self.pick_timer.stop()
            return

        info = self.tracker.get_active_window_info()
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
            self.pick_timer.stop()
            self.entry_target.setText(proc_name)
            self.entry_name.setText(proc_name)

            self.btn_pick.setText(f"감지됨: {proc_name}")
            self.btn_pick.setStyleSheet("background-color: #10B981; color: #FFFFFF;")
            self.lbl_status.setText(f"'{proc_name}' 프로그램이 선택되었습니다.")
            self.lbl_status.setStyleSheet("color: #10B981;")
            return

        self.pick_countdown -= 1
        if self.pick_countdown <= 0:
            self.picking = False
            self.pick_timer.stop()
            self.btn_pick.setText("화면의 원하는 앱 창 클릭하여 감지")
            self.btn_pick.setStyleSheet("")
            self.lbl_status.setText("감지 시간이 초과되었습니다. 다시 시도해 주세요.")
            self.lbl_status.setStyleSheet("color: #EF4444;")

    def _save_routine(self):
        name = self.entry_name.text().strip()
        target = self.entry_target.text().strip()
        type_str = "TARGET" if "목표 달성" in self.combo_type.currentText() else "LIMIT"
        goal_mins_str = self.entry_goal.text().strip()

        if not name or not target:
            self.lbl_status.setText("목표 이름과 대상 프로세스를 입력해 주세요.")
            self.lbl_status.setStyleSheet("color: #EF4444;")
            return
        try:
            goal_mins = int(goal_mins_str)
            if goal_mins <= 0:
                raise ValueError
        except ValueError:
            self.lbl_status.setText("목표 시간은 양의 정수(분)이어야 합니다.")
            self.lbl_status.setStyleSheet("color: #EF4444;")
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

        self.accept()
