DARK_QSS = """
QWidget {
    background-color: #0F172A;
    color: #F8FAFC;
    font-family: 'Malgun Gothic', 'Segoe UI', sans-serif;
    font-size: 12px;
}

QDialog {
    background-color: #0F172A;
}

QFrame#MiniCard {
    background-color: #1E293B;
    border-radius: 8px;
}

QFrame#RoutineCard {
    background-color: #1E293B;
    border-radius: 6px;
    border: 1px solid #334155;
}

QFrame#DetectCard {
    background-color: #1E293B;
    border-radius: 8px;
    border: 1px solid #334155;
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
    color: #60A5FA;
}

QLabel#HeaderBadge {
    background-color: #2563EB;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: bold;
    border-radius: 4px;
    padding: 3px 6px;
}

QComboBox {
    background-color: #334155;
    color: #F8FAFC;
    border: 1px solid #475569;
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
    background-color: #1E293B;
    color: #F8FAFC;
    selection-background-color: #2563EB;
    selection-color: #FFFFFF;
    border: 1px solid #475569;
    font-size: 12px;
    padding: 4px;
}

QPushButton {
    background-color: #334155;
    color: #F8FAFC;
    border: none;
    border-radius: 4px;
    padding: 5px 12px;
    font-size: 12px;
    font-weight: bold;
    min-height: 22px;
}

QPushButton:hover {
    background-color: #475569;
}

QPushButton#PrimaryButton {
    background-color: #2563EB;
    color: #FFFFFF;
}

QPushButton#PrimaryButton:hover {
    background-color: #1D4ED8;
}

QPushButton#PickButton {
    background-color: #7C3AED;
    color: #FFFFFF;
}

QPushButton#PickButton:hover {
    background-color: #6D28D9;
}

QPushButton#DangerButton {
    background-color: #334155;
    color: #94A3B8;
    font-size: 11px;
    padding: 2px 6px;
}

QPushButton#DangerButton:hover {
    background-color: #DC2626;
    color: #FFFFFF;
}

QPushButton#ResetButton {
    background-color: #334155;
    color: #F59E0B;
    font-size: 11px;
    padding: 2px 6px;
}

QPushButton#ResetButton:hover {
    background-color: #D97706;
    color: #FFFFFF;
}

QPushButton#AppSelectButton {
    background-color: #334155;
    color: #F8FAFC;
    border: 1px solid #475569;
    border-radius: 4px;
    padding: 6px 10px;
    font-size: 11px;
    text-align: left;
    min-height: 24px;
}

QPushButton#AppSelectButton:hover {
    background-color: #475569;
    border: 1px solid #60A5FA;
}

QProgressBar {
    background-color: #334155;
    border-radius: 3px;
    text-align: center;
    max-height: 6px;
}

QProgressBar::chunk {
    background-color: #3B82F6;
    border-radius: 3px;
}

QLineEdit {
    background-color: #1E293B;
    color: #F8FAFC;
    border: 1px solid #334155;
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
    background: #0F172A;
    width: 6px;
    border-radius: 3px;
}

QScrollBar::handle:vertical {
    background: #334155;
    border-radius: 3px;
}

QScrollBar::handle:vertical:hover {
    background: #475569;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
"""
