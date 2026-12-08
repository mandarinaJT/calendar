import sys

from PySide6.QtWidgets import QApplication

from database.connection import initialize_database
from ui.main_window import MainWindow
from PySide6.QtGui import QFontDatabase, QFont
from pathlib import Path
from PySide6.QtGui import QIcon
from ui.resource_path import resource_path


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    icon_path = resource_path("assets/icon.ico")
    app.setWindowIcon(QIcon(str(icon_path)))
    

    print("Putanja:", icon_path)
    print("Apsolutna putanja:", Path(icon_path).resolve())
    print("Fajl postoji:", Path(icon_path).exists())
    print("Da li je fajl:", Path(icon_path).is_file())
    print(QIcon(str(icon_path)).isNull())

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
