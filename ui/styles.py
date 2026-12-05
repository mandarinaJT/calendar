
STYLESHEET = """
QMainWindow {
    background-color: #FAF8FA;
    color: #302832;
    font-family: "Segoe UI";
    font-size: 10pt;
}

QWidget {
    color: #302832;
    font-family: "Segoe UI";
}

QFrame#sidebar {
    background-color: #FFFFFF;
    border: none;
    border-right: 1px solid #F0E8EF;
}

QLabel#appTitle {
    font-size: 19pt;
    font-weight: 700;
    color: #D94F91;
}

QLabel#sectionTitle {
    font-size: 10pt;
    font-weight: 700;
    color: #A49AA2;
}

QLabel#pageTitle {
    font-size: 23pt;
    font-weight: 700;
    color: #302832;
}

QLabel#subtitle {
    color: #948A93;
    font-size: 10pt;
}

QPushButton {
    background-color: transparent;
    border: none;
    border-radius: 9px;
    padding: 9px 12px;
    text-align: left;
    color: #655B64;
}

QPushButton:hover {
    background-color: #FFF0F6;
    color: #D94F91;
}

QPushButton#primaryButton {
    background-color: #E66AA5;
    color: white;
    font-weight: 600;
    padding: 12px;
}

QPushButton#primaryButton:hover {
    background-color: #D94F91;
}

QPushButton#todayButton {
    border: 1px solid #F0D6E4;
    color: #D94F91;
    font-weight: 600;
}

QPushButton#todayButton:hover {
    background-color: #FFF0F6;
}

QFrame#contentCard {
    background-color: #FFFFFF;
    border: 1px solid #F0E8EF;
    border-radius: 14px;
}

QCalendarWidget {
    background-color: white;
    border: none;
}

QCalendarWidget QWidget {
    alternate-background-color: #FCF9FB;
}

QCalendarWidget QToolButton {
    color: #302832;
    background-color: transparent;
    border: none;
    border-radius: 7px;
    padding: 7px;
    font-weight: 600;
}

QCalendarWidget QToolButton:hover {
    background-color: #FFF0F6;
    color: #D94F91;
}

QCalendarWidget QSpinBox {
    border: 1px solid #F0E8EF;
    border-radius: 5px;
    padding: 4px;
    background-color: white;
}

QCalendarWidget QAbstractItemView {
    selection-background-color: #E66AA5;
    selection-color: white;
    color: #403740;
    background-color: white;
    outline: 0;
    font-size: 10pt;
}

QCalendarWidget QAbstractItemView:enabled {
    color: #403740;
}

QCalendarWidget QAbstractItemView:disabled {
    color: #C9C0C8;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QLabel#categoryDot {
    font-size: 14pt;
}

QLabel#emptyState {
    color: #A49AA2;
    font-size: 10pt;
}

QFrame#separator {
    background-color: #F0E8EF;
    border: none;
    max-height: 1px;
}

QLineEdit, QTextEdit, QComboBox, QDateTimeEdit {
    background-color: #FFFCFE;
    border: 1px solid #EDE2E9;
    border-radius: 8px;
    padding: 8px;
    color: #302832;
}

QLineEdit:focus, QTextEdit:focus,
QComboBox:focus, QDateTimeEdit:focus {
    border: 1px solid #E66AA5;
}

QComboBox::drop-down {
    border: none;
    width: 25px;
}

QPushButton:pressed {
    background-color: #F9DCEB;
}
"""
