DARK_QSS = """
QWidget {
    background-color: #20232A;
    color: #F8FAFC;
    font-family: 'Malgun Gothic', 'Segoe UI', sans-serif;
    font-size: 12px;
}

QDialog {
    background-color: #20232A;
}

QFrame#MiniCard {
    background-color: #2B2F3A;
    border-radius: 8px;
    border: 1px solid #3A4150;
}

QFrame#RoutineCard {
    background-color: #2B2F3A;
    border-radius: 6px;
    border: 1px solid #3E4654;
}

QFrame#DetectCard {
    background-color: #2B2F3A;
    border-radius: 8px;
    border: 1px solid #3E4654;
}

QLabel {
    background-color: transparent;
    padding: 1px;
}

QLabel#HeaderTitle {
    font-size: 14px;
    font-weight: bold;
    color: #F8FAFC;
}

QLabel#TimerDisplay {
    font-family: 'Consolas', 'Courier New', monospace;
    font-size: 30px;
    font-weight: bold;
    color: #E2E8F0;
}

QLabel#HeaderManageText {
    background-color: transparent;
    color: #9CA3AF;
    font-size: 11px;
    font-weight: 600;
    padding: 0px 2px;
}

QPushButton#IconToggleButton {
    background-color: #383E4B;
    color: #F8FAFC;
    border: 1px solid #4B5363;
    border-radius: 4px;
    font-size: 14px;
    padding: 0px;
    min-height: 24px;
}

QPushButton#IconToggleButton:hover {
    background-color: #474F5E;
    border: 1px solid #60A5FA;
}

QComboBox {
    background-color: #353B47;
    color: #F8FAFC;
    border: 1px solid #4B5363;
    border-radius: 4px;
    padding: 4px 8px;
    font-size: 12px;
    font-weight: bold;
    min-height: 22px;
}

QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 20px;
    border-left: none;
}

QComboBox QAbstractItemView {
    background-color: #282C34;
    color: #F8FAFC;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
    border: 1px solid #4B5363;
    font-size: 12px;
    padding: 4px;
}

QPushButton {
    background-color: #383E4B;
    color: #F8FAFC;
    border: 1px solid #4B5363;
    border-radius: 4px;
    padding: 5px 8px;
    font-size: 12px;
    font-weight: bold;
    min-height: 22px;
}

QPushButton:hover {
    background-color: #474F5E;
    border: 1px solid #60A5FA;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    border: none;
    color: #FFFFFF;
}

QPushButton#PrimaryButton:hover {
    background-color: #1D4ED8;
}

QPushButton#PickButton {
    background-color: #7C3AED;
    border: none;
    color: #FFFFFF;
}

QPushButton#PickButton:hover {
    background-color: #6D28D9;
}

QPushButton#DangerButton {
    background-color: #383E4B;
    color: #9CA3AF;
    border: 1px solid #4B5363;
    font-size: 11px;
    padding: 2px 4px;
}

QPushButton#DangerButton:hover {
    background-color: #DC2626;
    border: none;
    color: #FFFFFF;
}

QPushButton#ResetButton {
    background-color: #383E4B;
    color: #FBBF24;
    border: 1px solid #4B5363;
    font-size: 11px;
    padding: 2px 4px;
}

QPushButton#ResetButton:hover {
    background-color: #D97706;
    border: none;
    color: #FFFFFF;
}

QPushButton#AppSelectButton {
    background-color: #353B47;
    color: #F8FAFC;
    border: 1px solid #4B5363;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 11px;
    text-align: left;
    min-height: 24px;
}

QPushButton#AppSelectButton:hover {
    background-color: #474F5E;
    border: 1px solid #60A5FA;
}

QProgressBar {
    background-color: #353B47;
    border-radius: 3px;
    text-align: center;
    max-height: 6px;
}

QProgressBar::chunk {
    background-color: #3B82F6;
    border-radius: 3px;
}

QLineEdit {
    background-color: #282C34;
    color: #F8FAFC;
    border: 1px solid #4B5363;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 12px;
    min-height: 22px;
}

QLineEdit:focus {
    border: 1px solid #60A5FA;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QScrollBar:vertical {
    border: none;
    background: #20232A;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #3E4654;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #4E5768;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""
