import os
import sys
import ctypes
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication
from ui.timer_widget import MicroRoutineApp
from core.utils import get_resource_path

def main():
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("routine_manager.timer.app")
    except Exception:
        pass

    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    
    app = QApplication(sys.argv)
    
    icon_path = get_resource_path(os.path.join("resources", "icons", "timer_logo.svg"))
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
        
    timer_app = MicroRoutineApp()
    if os.path.exists(icon_path):
        timer_app.setWindowIcon(QIcon(icon_path))
    timer_app.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
