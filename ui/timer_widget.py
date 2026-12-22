import os
from typing import List, Optional
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QComboBox,
    QPushButton, QProgressBar, QFrame, QScrollArea
)

from core.models import RoutineItem
from core.config import ConfigManager
from core.tracker import TrackerWorkerThread
from core.utils import format_time, get_resource_path
from ui.styles import DARK_QSS
from ui.dialogs import RoutineAddDialog


class MicroRoutineApp(QWidget):
    """PySide6 기반 슬림 타이머 모드 메인 위젯"""
    def __init__(self):
        super().__init__()

        self.setWindowTitle("타이머 모드")
        self.setFixedSize(380, 110)
        self.setWindowFlags(self.windowFlags() | Qt.WindowStaysOnTopHint)
        self.setStyleSheet(DARK_QSS)

        icon_path = get_resource_path(os.path.join("resources", "icons", "timer_logo.svg"))
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.icon_settings = QIcon(get_resource_path(os.path.join("resources", "icons", "settings.svg")))
        self.icon_timer = QIcon(get_resource_path(os.path.join("resources", "icons", "timer.svg")))

        self.is_expanded = False
        self.config_manager = ConfigManager("config.json")
        self.routines: List[RoutineItem] = self.config_manager.load_routines()
        self.current_routine_id: Optional[int] = self.routines[0].id if self.routines else None

        self._init_ui()

        self.worker = TrackerWorkerThread(interval_ms=1000, parent=self)
        self.worker.window_info_updated.connect(self._on_window_info_updated)
        self.worker.start()

    def _init_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)

        # 1. 상단 미니 타이머 카드
        self.mini_card = QFrame()
        self.mini_card.setObjectName("MiniCard")
        mini_layout = QVBoxLayout(self.mini_card)
        mini_layout.setContentsMargins(12, 6, 12, 6)
        mini_layout.setSpacing(2)

        # 1) 헤더 바 (넓게 확보된 드롭다운 & TARGET/LIMIT 뱃지 & 관리/추가 버튼)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(6)

        self.combo_routines = QComboBox()
        self.combo_routines.setFixedWidth(175)
        self.combo_routines.currentTextChanged.connect(self._on_routine_selected)
        header_layout.addWidget(self.combo_routines)

        header_layout.addStretch()

        self.lbl_badge = QLabel("루틴 관리/추가")
        self.lbl_badge.setObjectName("HeaderManageText")
        header_layout.addWidget(self.lbl_badge)

        self.btn_toggle_expand = QPushButton()
        self.btn_toggle_expand.setObjectName("IconToggleButton")
        self.btn_toggle_expand.setIcon(self.icon_settings)
        self.btn_toggle_expand.setIconSize(QSize(16, 16))
        self.btn_toggle_expand.setFixedSize(28, 26)
        self.btn_toggle_expand.setToolTip("루틴 관리 및 추가 열기")
        self.btn_toggle_expand.clicked.connect(self._toggle_expand)
        header_layout.addWidget(self.btn_toggle_expand)

        mini_layout.addLayout(header_layout)

        # 2) 디지털 타이머 디스플레이 + 옆에 초기화 버튼 배치 (로딩바 바로 위)
        timer_row_layout = QHBoxLayout()
        timer_row_layout.setContentsMargins(0, 0, 0, 0)
        timer_row_layout.setSpacing(8)

        timer_row_layout.addStretch()

        self.lbl_timer_display = QLabel("00:00 / 00:00")
        self.lbl_timer_display.setObjectName("TimerDisplay")
        self.lbl_timer_display.setAlignment(Qt.AlignCenter)
        timer_row_layout.addWidget(self.lbl_timer_display)

        # 시계 UI 기준 시간 보여주는 UI 바로 옆, 로딩바 위 초기화 버튼
        self.btn_reset_current = QPushButton("초기화")
        self.btn_reset_current.setObjectName("ResetButton")
        self.btn_reset_current.setFixedSize(48, 22)
        self.btn_reset_current.clicked.connect(self._reset_current_routine)
        timer_row_layout.addWidget(self.btn_reset_current)

        timer_row_layout.addStretch()

        mini_layout.addLayout(timer_row_layout)

        # 3) 프로그레스 바 (로딩바)
        self.mini_progress = QProgressBar()
        self.mini_progress.setFixedHeight(5)
        self.mini_progress.setTextVisible(False)
        mini_layout.addWidget(self.mini_progress)

        # 4) 상태 안내 레이블
        footer_layout = QHBoxLayout()
        footer_layout.setContentsMargins(0, 2, 0, 0)

        self.lbl_status = QLabel("감지 중...")
        self.lbl_status.setStyleSheet("font-size: 11px; font-weight: 600; color: #9CA3AF;")
        footer_layout.addWidget(self.lbl_status)
        footer_layout.addStretch()

        mini_layout.addLayout(footer_layout)

        self.main_layout.addWidget(self.mini_card)

        # 2. 확장 목록 레이아웃
        self.expand_frame = QFrame()
        self.expand_frame.setStyleSheet("background-color: #20232A;")
        expand_layout = QVBoxLayout(self.expand_frame)
        expand_layout.setContentsMargins(10, 4, 10, 6)
        expand_layout.setSpacing(4)

        list_header = QHBoxLayout()
        lbl_list_title = QLabel("전체 루틴 목록")
        lbl_list_title.setStyleSheet("font-size: 12px; font-weight: 700;")
        list_header.addWidget(lbl_list_title)

        list_header.addStretch()

        btn_add = QPushButton("스마트 루틴 추가")
        btn_add.setObjectName("PrimaryButton")
        btn_add.clicked.connect(self._open_add_dialog)
        list_header.addWidget(btn_add)

        expand_layout.addLayout(list_header)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(self.scroll_content)
        self.scroll_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_layout.setSpacing(4)
        self.scroll_area.setWidget(self.scroll_content)

        expand_layout.addWidget(self.scroll_area)
        self.expand_frame.setVisible(False)

        self.main_layout.addWidget(self.expand_frame)

        self._refresh_routine_dropdown()
        self._build_routine_list()

    def _refresh_routine_dropdown(self):
        self.combo_routines.blockSignals(True)
        self.combo_routines.clear()

        if not self.routines:
            self.combo_routines.addItem("루틴 없음")
            self.current_routine_id = None
        else:
            names = [r.name for r in self.routines]
            self.combo_routines.addItems(names)
            curr_item = self._get_current_routine()
            if curr_item:
                self.combo_routines.setCurrentText(curr_item.name)
            else:
                self.current_routine_id = self.routines[0].id
                self.combo_routines.setCurrentText(self.routines[0].name)

        self.combo_routines.blockSignals(False)

    def _on_routine_selected(self, selected_name: str):
        for r in self.routines:
            if r.name == selected_name:
                self.current_routine_id = r.id
                break
        self._update_mini_card()

    def _get_current_routine(self) -> Optional[RoutineItem]:
        if not self.routines:
            return None
        for r in self.routines:
            if r.id == self.current_routine_id:
                return r
        return self.routines[0]

    def _toggle_expand(self):
        self.is_expanded = not self.is_expanded
        if self.is_expanded:
            self.setFixedSize(380, 480)
            self.expand_frame.setVisible(True)
            self.lbl_badge.setText("타이머 모드")
            self.btn_toggle_expand.setIcon(self.icon_timer)
            self.btn_toggle_expand.setToolTip("타이머 모드로 복귀")
        else:
            self.expand_frame.setVisible(False)
            self.setFixedSize(380, 110)
            self.lbl_badge.setText("루틴 관리/추가")
            self.btn_toggle_expand.setIcon(self.icon_settings)
            self.btn_toggle_expand.setToolTip("루틴 관리 및 추가 열기")

    def _build_routine_list(self):
        while self.scroll_layout.count():
            child = self.scroll_layout.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        for item in self.routines:
            card = QFrame()
            card.setObjectName("RoutineCard")
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(8, 6, 8, 6)
            card_layout.setSpacing(2)

            top_row = QHBoxLayout()
            name_lbl = QLabel(item.name)
            name_lbl.setStyleSheet("font-size: 12px; font-weight: 700;")
            top_row.addWidget(name_lbl)

            top_row.addStretch()

            reset_btn = QPushButton("초기화")
            reset_btn.setObjectName("ResetButton")
            reset_btn.setFixedSize(45, 20)
            reset_btn.clicked.connect(lambda _, r=item: self._reset_routine(r))
            top_row.addWidget(reset_btn)

            del_btn = QPushButton("삭제")
            del_btn.setObjectName("DangerButton")
            del_btn.setFixedSize(38, 20)
            del_btn.clicked.connect(lambda _, r=item: self._delete_routine(r))
            top_row.addWidget(del_btn)

            card_layout.addLayout(top_row)

            sub_lbl = QLabel(f"대상: {item.target} | {format_time(item.elapsed_seconds)} / {format_time(item.goal_seconds)}")
            sub_lbl.setStyleSheet("font-family: Consolas; font-size: 11px; color: #9CA3AF;")
            card_layout.addWidget(sub_lbl)

            self.scroll_layout.addWidget(card)

        self.scroll_layout.addStretch()

    def _reset_current_routine(self):
        curr = self._get_current_routine()
        if curr:
            self._reset_routine(curr)

    def _reset_routine(self, item: RoutineItem):
        item.elapsed_seconds = 0
        self.config_manager.save_routines(self.routines)
        self._update_mini_card()
        self._build_routine_list()

    def _open_add_dialog(self):
        dialog = RoutineAddDialog(self, on_save_callback=self._add_routine)
        dialog.exec()

    def _add_routine(self, new_item: RoutineItem):
        self.routines.append(new_item)
        self.current_routine_id = new_item.id
        self.config_manager.save_routines(self.routines)
        self._refresh_routine_dropdown()
        self._build_routine_list()

    def _delete_routine(self, item: RoutineItem):
        self.routines = [r for r in self.routines if r.id != item.id]
        if self.current_routine_id == item.id:
            self.current_routine_id = self.routines[0].id if self.routines else None
        self.config_manager.save_routines(self.routines)
        self._refresh_routine_dropdown()
        self._build_routine_list()

    def _update_mini_card(self):
        curr_item = self._get_current_routine()
        if not curr_item:
            self.lbl_timer_display.setText("00:00 / 00:00")
            self.lbl_status.setText("관리/추가 버튼으로 루틴을 등록하세요")
            self.lbl_status.setStyleSheet("color: #9CA3AF;")
            self.mini_progress.setValue(0)
            return

        self.lbl_timer_display.setText(
            f"{format_time(curr_item.elapsed_seconds)} / {format_time(curr_item.goal_seconds)}"
        )
        self.mini_progress.setValue(int(curr_item.progress_ratio * 100))

    def _on_window_info_updated(self, info: dict):
        curr_proc = info.get("process_name", "")
        idle_secs = info.get("idle_seconds", 0.0)
        is_idle_over_10s = (idle_secs >= 10.0)

        for item in self.routines:
            is_matched = (curr_proc.lower() == item.target.lower()) if curr_proc else False
            is_active = is_matched and not is_idle_over_10s

            if is_active:
                item.elapsed_seconds += 1
                self.config_manager.save_routines(self.routines)

        self._update_mini_card()

        curr_item = self._get_current_routine()
        if curr_item:
            is_matched = (curr_proc.lower() == curr_item.target.lower()) if curr_proc else False
            
            if curr_item.is_goal_reached:
                status_txt = "목표 달성 완료" if curr_item.type == "TARGET" else "시간 초과 경고"
                status_clr = "#10B981" if curr_item.type == "TARGET" else "#EF4444"
            elif is_matched and is_idle_over_10s:
                status_txt = f"유휴 감지 ({int(idle_secs)}초 미입력 일시정지)"
                status_clr = "#F59E0B"
            elif is_matched:
                status_txt = "작업 진행 중 (집계 중)"
                status_clr = "#3B82F6"
            else:
                proc_display = curr_proc[:15] if curr_proc else "없음"
                status_txt = f"대기 중 (현재: {proc_display})"
                status_clr = "#9CA3AF"

            self.lbl_status.setText(status_txt)
            self.lbl_status.setStyleSheet(f"font-size: 11px; font-weight: 600; color: {status_clr};")

    def closeEvent(self, event):
        self.worker.stop()
        self.config_manager.save_routines(self.routines)
        event.accept()
