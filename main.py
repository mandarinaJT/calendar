import sys

from PySide6.QtWidgets import QApplication

from database.connection import initialize_database
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)

    app.setOrganizationName("CalendarApp")
    app.setApplicationName("MyCalendar")

    initialize_database()

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()