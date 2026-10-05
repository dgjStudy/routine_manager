import sys
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from ui.timer_widget import MicroRoutineApp

def main():
    # 고해상도 모니터 High DPI 스케일링 깨짐 방지 정책 설정
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    timer_app = MicroRoutineApp()
    timer_app.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
