import sys

from PySide6.QtWidgets import QApplication

from database.connection import initialize_database
from ui.main_window import MainWindow
from PySide6.QtGui import QFontDatabase, QFont
from pathlib import Path


def main():
    app = QApplication(sys.argv)

    app.setOrganizationName("CalendarApp")
    app.setApplicationName("MyCalendar")

    initialize_database()

    BASE_DIR = Path(__file__).resolve().parent

    font_path = BASE_DIR / "assets" / "fonts" / "Chillax-Variable.ttf"

    font_id = QFontDatabase.addApplicationFont(str(font_path))

    if font_id != -1:
        families = QFontDatabase.applicationFontFamilies(font_id)

        print("Dostupne font familije:", families)

        font_family = families[0]

        font = QFont(font_family, 10)
        app.setFont(font)

    else:
        print("Greška pri učitavanju fonta!")


    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()