
from PySide6.QtCore import Qt, QDate
from PySide6.QtWidgets import QDialog
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QFrame,
    QLabel,
    QPushButton,
    QCalendarWidget,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QSizePolicy,
)

from PySide6.QtGui import QIcon
from pathlib import Path

from ui.styles import STYLESHEET, CALENDAR_STYLE
from repositories.event_repository import EventRepository
from repositories.category_repository import CategoryRepository
from ui.event_dialog import EventDialog
from ui.category_dialog import CategoryDialog
from datetime import datetime
from models.event import Event
from ui.event_calendar import EventCalendar
from ui.clickable_label import ClickableLabel
from ui.resource_path import resource_path

from PySide6.QtCore import QEvent
from PySide6.QtGui import QCursor
from PySide6.QtWidgets import QWidget

import random

from pathlib import Path
from PySide6.QtCore import QTimer, QSize
from PySide6.QtGui import QMovie

MONTHS = [
    "januar", "februar", "mart", "april",
    "maj", "jun", "jul", "avgust",
    "septembar", "oktobar", "novembar", "decembar"
]

DAYS = [
    "ponedeljak", "utorak", "sreda", "četvrtak",
    "petak", "subota", "nedelja"
]


class CategoryRow(QFrame):

    def __init__(self, category, parent=None):
        super().__init__(parent)

        self.category = category
        self.setObjectName("categoryRow")
        self.setMouseTracking(True)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(5, 4, 5, 4)
        layout.setSpacing(9)

        dot = QLabel("●")
        dot.setStyleSheet(
            f"color: {category['color']}; font-size: 13pt;"
        )

        name = QLabel(category["name"])
        name.setStyleSheet("color: #655B64;")

        self.delete_button = QPushButton("×")
        self.delete_button.setObjectName("deleteCategoryButton")  # OVO NEDOSTAJE
        self.delete_button.setFixedSize(24, 24)
        self.delete_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )
        self.delete_button.setStyleSheet("""
            QPushButton#deleteCategoryButton {
                color: #D94F65;
                background-color: transparent;
                border: none;
                font-family: Arial;
                font-size: 20px;
                font-weight: bold;
                padding: 0px;
            }

            QPushButton#deleteCategoryButton:hover {
                color: white;
                background-color: #D94F65;
                border-radius: 6px;
            }
        """)

        self.delete_button.hide()

        layout.addWidget(dot)
        layout.addWidget(name)
        layout.addStretch()
        layout.addWidget(self.delete_button)

    def enterEvent(self, event):
        self.delete_button.show()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.delete_button.hide()
        super().leaveEvent(event)


class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Kalendarche")
        self.resize(1250, 800)
        self.setMinimumSize(950, 650)
        self.setStyleSheet(STYLESHEET)
        self.event_repository = EventRepository()
        self.category_repository = CategoryRepository()
        self.active_popups = []
        self.setWindowIcon(QIcon(str(resource_path("assets/icon.ico"))))
        
        self.setup_ui()

    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = self.create_sidebar()
        main_layout.addWidget(self.sidebar)

        content = self.create_content()
        main_layout.addWidget(content, 1)

        self.update_selected_date()

    # --------------------------------------------------
    # SIDEBAR
    # --------------------------------------------------

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(230)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(20, 25, 20, 20)
        layout.setSpacing(15)

        title = QLabel("Kalendarche")
        title.setObjectName("appTitle")
        layout.addWidget(title)

        layout.addSpacing(10)

        add_button = QPushButton("+  Novi događaj")
        add_button.setObjectName("primaryButton")
        add_button.clicked.connect(self.show_add_event_message)
        layout.addWidget(add_button)

        layout.addSpacing(20)

        separator = QFrame()
        separator.setObjectName("separator")
        layout.addWidget(separator)

        category_header = QHBoxLayout()

        category_title = QLabel("KATEGORIJE")
        category_title.setObjectName("sectionTitle")

        category_header.addWidget(category_title)
        category_header.addStretch()

        layout.addLayout(category_header)

        self.category_list_layout = QVBoxLayout()
        self.category_list_layout.setSpacing(5)

        layout.addLayout(self.category_list_layout)

        add_category_button = QPushButton("+  Dodaj kategoriju")
        add_category_button.setObjectName("categoryButton")
        add_category_button.setCursor(Qt.CursorShape.PointingHandCursor)
        add_category_button.setStyleSheet("""
            QPushButton {
                color: #e78eb8;
                background: transparent;
                border: none;
                text-align: left;
                padding: 7px 4px;
            }
            QPushButton:hover {
                background-color: #FFF0F6;
                border-radius: 6px;
            }
        """)
        add_category_button.clicked.connect(self.show_add_category_dialog)

        layout.addWidget(add_category_button)

        self.refresh_categories()

        layout.addStretch()


        footer = ClickableLabel("Klikni me")
        footer.setObjectName("subtitleClickable")
        footer.setCursor(Qt.CursorShape.PointingHandCursor)
        footer.clicked.connect(self.show_pametna_gif)
        layout.addWidget(footer)
        
        footer2 = QLabel("Pametna")
        footer2.setObjectName("subtitlePametna")
        layout.addWidget(footer2)

        return sidebar

    def add_category(self, layout, color, name):
        row = QHBoxLayout()
        row.setSpacing(10)

        dot = QLabel("●")
        dot.setStyleSheet(f"color: {color}; font-size: 13pt;")

        label = QLabel(name)
        label.setStyleSheet("color: #655B64;")

        row.addWidget(dot)
        row.addWidget(label)
        row.addStretch()

        layout.addLayout(row)

    # --------------------------------------------------
    # MAIN CONTENT
    # --------------------------------------------------

    def create_content(self):
        content = QWidget()

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 25, 30, 25)
        layout.setSpacing(20)

        # Header
        header = QHBoxLayout()

        header_labels = QVBoxLayout()

        self.page_title = QLabel("Mesečni kalendar")
        self.page_title.setObjectName("pageTitle")

        self.page_subtitle = QLabel("Ogranizovana")
        self.page_subtitle.setObjectName("subtitle")

        header_labels.addWidget(self.page_title)
        header_labels.addWidget(self.page_subtitle)

        header.addLayout(header_labels)
        header.addStretch()

        

        self.today_button = QPushButton("Danas")
        self.today_button.setObjectName("todayButton")
        self.today_button.setProperty("todaySelected", True)
        self.today_button.clicked.connect(self.select_today)

        header.addWidget(self.today_button)

        layout.addLayout(header)

        # Calendar and daily schedule
        body = QHBoxLayout()
        body.setSpacing(20)

        calendar_card = self.create_calendar_card()
        body.addWidget(calendar_card, 3)

        schedule_card = self.create_schedule_card()
        body.addWidget(schedule_card, 2)

        layout.addLayout(body, 1)

        return content

    # --------------------------------------------------
    # CALENDAR
    # --------------------------------------------------

    def create_calendar_card(self):
        card = QFrame()
        card.setObjectName("contentCard")
        card.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        calendar_header = QHBoxLayout()

        calendar_header.addStretch()

        layout.addLayout(calendar_header)

        self.calendar = EventCalendar()
        self.calendar.setStyleSheet(CALENDAR_STYLE)
        self.calendar.setGridVisible(False)
        self.calendar.setFirstDayOfWeek(Qt.DayOfWeek.Monday)
        self.calendar.setVerticalHeaderFormat(
            QCalendarWidget.VerticalHeaderFormat.NoVerticalHeader
        )
        self.calendar.setNavigationBarVisible(False)
        self.calendar.setDateEditEnabled(False)

        self.update_calendar_event_colors()
        self.calendar.selectionChanged.connect(
            self.update_today_button_style,
        )
        self.calendar.selectionChanged.connect(
            self.update_selected_date
        )
        self.year_selector = YearSelector(
            self.calendar.yearShown()
        )

        self.month_picker = MonthPicker(
            self.calendar.monthShown()
        )

        self.month_picker.month_input.currentIndexChanged.connect(
            self.change_calendar_month
        )

        self.year_selector.previous_button.clicked.connect(
            lambda: self.change_calendar_year_down(
                self.year_selector.year - 1
            )
        )
        
        self.year_selector.next_button.clicked.connect(
            lambda: self.change_calendar_year_up(
                self.year_selector.year + 1
            )
        )

        self.calendar.currentPageChanged.connect(
            self.sync_date_pickers
        )

        

        picker_layout = QHBoxLayout()

        picker_layout.addWidget(self.month_picker)
        picker_layout.addWidget(self.year_selector)
        picker_layout.addStretch()

        layout.addLayout(picker_layout)
        layout.addWidget(self.calendar)

        self.install_card_hover(card)
        return card

    # --------------------------------------------------
    # DAILY SCHEDULE
    # --------------------------------------------------

    def create_schedule_card(self):
        card = QFrame()
        card.setObjectName("contentCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(15)

        self.schedule_title = QLabel()
        self.schedule_title.setStyleSheet(
            "font-size: 13pt; font-weight: 700;"
        )

        self.schedule_subtitle = QLabel()
        self.schedule_subtitle.setObjectName("subtitle")

        layout.addWidget(self.schedule_title)
        layout.addWidget(self.schedule_subtitle)

        separator = QFrame()
        separator.setObjectName("separator")
        layout.addWidget(separator)

        self.schedule_content = QVBoxLayout()
        self.schedule_content.setAlignment(Qt.AlignmentFlag.AlignTop)

        layout.addLayout(self.schedule_content, 1)

        self.install_card_hover(card)
        return card
    # --------------------------------------------------
    # DATE HANDLING
    # --------------------------------------------------

    def update_selected_date(self):
        selected_date = self.calendar.selectedDate()

        day_name = DAYS[selected_date.dayOfWeek() - 1]
        month_name = MONTHS[selected_date.month() - 1]

        self.schedule_title.setText(
            f"{selected_date.day()}. {month_name}"
        )

        self.schedule_subtitle.setText(
            f"{day_name.capitalize()}, {selected_date.year()}."
        )

        self.render_events(selected_date)


    def render_events(self, selected_date):
        # Uklanjamo prethodno prikazane događaje.
        while self.schedule_content.count():
            item = self.schedule_content.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        events = self.event_repository.get_for_date(
            selected_date.toPython()
        )

        if not events:
            empty_label = QLabel(
                "Još nema događaja za ovaj dan."
            )
            empty_label.setObjectName("emptyState")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.schedule_content.addStretch()
            self.schedule_content.addWidget(empty_label)
            self.schedule_content.addStretch()
            return

        
        for event in events:
            event_card = QFrame()
            event_card.setStyleSheet(f"""
                QFrame {{
                    background-color: #FFF5F9;
                    border: none;
                    border-left: 4px solid {event['category_color']};
                    border-radius: 7px;
                }}
            """)

            event_layout = QVBoxLayout(event_card)
            event_layout.setContentsMargins(12, 9, 10, 9)
            event_layout.setSpacing(5)

            event_title = QLabel(event["title"])
            event_title.setStyleSheet(
                "font-weight: 700; font-size: 10pt; "
                "background: transparent;"
            )

            start = event["start_at"].strftime("%H:%M")
            end = event["end_at"].strftime("%H:%M")

            event_time = QLabel(f"{start} – {end}")
            event_time.setStyleSheet(
                "color: #948A93; font-size: 9pt; "
                "background: transparent;"
            )

            event_layout.addWidget(event_title)
            event_layout.addWidget(event_time)

            if event["category_name"]:
                category_label = QLabel(event["category_name"])
                category_label.setStyleSheet(
                    f"color: {event['category_color']}; "
                    "font-size: 9pt; background: transparent;"
                )
                event_layout.addWidget(category_label)

            actions = QHBoxLayout()
            actions.addStretch()

            edit_button = QPushButton("Izmeni")
            edit_button.clicked.connect(
                lambda checked=False, e=event: self.edit_event(e)
            )

            delete_button = QPushButton("Obriši")
            delete_button.setStyleSheet("color: #D94F65;")
            delete_button.clicked.connect(
                lambda checked=False, event_id=event["id"]:
                    self.delete_event(event_id)
            )

            actions.addWidget(edit_button)
            actions.addWidget(delete_button)

            event_layout.addLayout(actions)
            self.schedule_content.addWidget(event_card)


        self.schedule_content.addStretch()

    def update_today_button_style(self):
        is_today = self.calendar.selectedDate() == QDate.currentDate()

        self.today_button.setProperty("todaySelected", is_today)

        self.today_button.style().unpolish(self.today_button)
        self.today_button.style().polish(self.today_button)
        self.today_button.update()

    def edit_event(self, event):
        categories = self.category_repository.get_all()

        dialog = EventDialog(
            categories=categories,
            event=event,
            parent=self
        )

        result = dialog.exec()

        if result == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            try:
                success = self.event_repository.update_event(
                    event["id"], **data
                )

                if success:
                    new_date = data["start_at"].date()

                    self.calendar.setSelectedDate(
                        QDate(new_date.year, new_date.month, new_date.day)
                    )

                    # Obavezno osvežavanje rasporeda
                    self.update_calendar_event_colors()
                    self.update_selected_date()
                    

            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Greška",
                    f"Događaj nije izmenjen:\n{error}"
                )

        elif result == EventDialog.DELETE_REQUESTED:
            self.delete_event(event["id"])

    def delete_event(self, event_id):
        confirmation = QMessageBox.question(
            self,
            "Brisanje događaja",
            "Da li sigurno želiš da obrišeš ovaj događaj?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation == QMessageBox.StandardButton.Yes:
            try:
                self.event_repository.delete(event_id)
                self.update_calendar_event_colors()
                self.update_selected_date()

            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Greška",
                    f"Događaj nije obrisan:\n{error}"
                )



    def show_add_event_message(self):
        categories = self.category_repository.get_all()

        dialog = EventDialog(
            categories=categories,
            selected_date=self.calendar.selectedDate(),
            parent=self
        )

        if dialog.exec():
            data = dialog.get_data()

            try:
                self.event_repository.create(**data)
                self.update_calendar_event_colors()
                self.update_selected_date()

            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Greška",
                    f"Događaj nije sačuvan:\n{error}"
                )

    def select_today(self):
        self.calendar.setSelectedDate(QDate.currentDate())

    # --------------------------------------------------
    # NAVIGATION
    # --------------------------------------------------

    def show_month_view(self):
        self.page_title.setText("Mesečni kalendar")
        self.page_subtitle.setText(
            "Ogranizovana"
        )

    def show_day_view(self):
        self.page_title.setText("Dnevni raspored")
        self.page_subtitle.setText(
            "Ogranizovana"
        )

    # # --------------------------------------------------
    # # CATEGORY
    # # --------------------------------------------------
    def refresh_categories(self):
        while self.category_list_layout.count():
            item = self.category_list_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        categories = self.category_repository.get_all()

        for category in categories:
            row = CategoryRow(category)

            row.delete_button.clicked.connect(
                lambda checked=False, c=category:
                    self.delete_category(c)
            )

            self.category_list_layout.addWidget(row)


    def show_add_category_dialog(self):
        dialog = CategoryDialog(self)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            data = dialog.get_data()

            try:
                self.category_repository.create(**data)

                self.refresh_categories()

            except Exception as error:
                QMessageBox.critical(
                    self,
                    "Greška",
                    f"Kategorija nije sačuvana:\n{error}"
                )


    def delete_category(self, category):
        confirmation = QMessageBox.question(
            self,
            "Brisanje kategorije",
            f'Da li sigurno želiš da obrišeš kategoriju '
            f'"{category["name"]}"?',
            QMessageBox.StandardButton.Yes |
            QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            self.category_repository.delete(category["id"])

            self.refresh_categories()
            self.update_selected_date()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Greška",
                f"Kategorija nije obrisana:\n{error}"
            )

    def change_calendar_month(self, index):
        year = self.calendar.yearShown()
        month = index + 1

        self.calendar.setCurrentPage(year, month)

    def sync_date_pickers(self, year, month):
        self.year_selector.year = year
        self.year_selector.year_label.setText(str(year))

        self.month_picker.month_input.blockSignals(True)
        self.month_picker.month_input.setCurrentIndex(month - 1)
        self.month_picker.month_input.blockSignals(False)

    def change_calendar_year_up(self, year):
        self.calendar.setCurrentPage(year, 1)
        self.calendar.setSelectedDate(QDate(year, 1, 1))

    def change_calendar_year_down(self, year):
        self.calendar.setCurrentPage(year, 1)
        self.calendar.setSelectedDate(QDate(year, 12, 1))

    def update_calendar_event_colors(self):
        events = self.event_repository.get_calendar_events()

        date_colors = {}

        for event in events:
            color = event["category_color"]

            if not color:
                continue

            start_date = event["start_at"].date()
            end_date = event["end_at"].date()

            current_date = start_date

            while current_date <= end_date:
                date_colors.setdefault(current_date, set()).add(color)
                current_date = current_date.fromordinal(
                    current_date.toordinal() + 1
                )

        self.calendar.set_event_colors({
            event_date: sorted(colors)
            for event_date, colors in date_colors.items()
        })

    def install_card_hover(self, card):
        widgets = [card] + card.findChildren(QWidget)

        for widget in widgets:
            widget.installEventFilter(self)
            widget._hover_card = card


    def eventFilter(self, watched, event):
        card = getattr(watched, "_hover_card", None)

        if card and event.type() in (
            QEvent.Type.Enter,
            QEvent.Type.Leave
        ):
            hovered = card.rect().contains(
                card.mapFromGlobal(QCursor.pos())
            )

            card.setProperty("hovered", hovered)

            card.style().unpolish(card)
            card.style().polish(card)
            card.update()

        return super().eventFilter(watched, event)

    def show_pametna_gif(self):
        parent = self.centralWidget()

        popup = QLabel(parent)
        popup.setFixedSize(180, 180)
        popup.setScaledContents(True)

        assets_dir = Path(__file__).resolve().parent.parent / "assets"

        gif_paths = [
            assets_dir / "Dance Cat GIF.gif",
            assets_dir / "Dance Dancing GIF.gif",
            assets_dir / "Happy Dance GIF.gif",
            assets_dir / "Cat Meme GIF.gif",
            assets_dir / "Cat Sticker GIF.gif",
            assets_dir / "Cat Tongue GIF.gif",
            assets_dir / "Dance Dancing GIF (1).gif",
        ]

        gif_path = random.choice(gif_paths)

        movie = QMovie(str(gif_path))
        movie.setScaledSize(QSize(180, 180))

        popup.setMovie(movie)

        max_x = max(0, parent.width() - popup.width())
        max_y = max(0, parent.height() - popup.height())

        x = random.randint(0, max_x)
        y = random.randint(0, max_y)

        popup.move(x, y)
        popup.raise_()
        popup.show()

        movie.start()

        # Zadrži reference dok se GIF prikazuje
        self.active_popups.append((popup, movie))

        def remove_popup():
            movie.stop()
            popup.deleteLater()

            self.active_popups = [
                item for item in self.active_popups
                if item[0] != popup
            ]

        QTimer.singleShot(3000, remove_popup)

from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout, QPushButton, QLabel, QComboBox
from PySide6.QtCore import Qt

class YearSelector(QWidget):
    def __init__(self, year, parent=None):
        super().__init__(parent)

        self.year = year

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.year_label = QLabel(str(self.year))
        self.year_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.previous_button = QPushButton("‹")
        self.next_button = QPushButton("›")

        for button in (self.previous_button, self.next_button):
            button.setFixedSize(32, 32)
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setStyleSheet("""
                QPushButton {
                    background-color: #FCE8F1;
                    color: #e78eb8;
                    border: 1px solid #F3C8DC;
                    border-radius: 8px;
                    font-size: 20px;
                    font-weight: bold;
                }

                QPushButton:hover {
                    background-color: #F7D5E5;
                }

                QPushButton:pressed {
                    background-color: #EFBBD3;
                }
            """)

        self.year_label.setStyleSheet("""
            QLabel {
                color: #493D46;
                font-size: 14px;
                font-weight: bold;
            }
        """)

        layout.addWidget(self.previous_button)
        layout.addWidget(self.year_label)
        layout.addWidget(self.next_button)

    def update_year(self):
        self.year_label.setText(str(self.year))

class MonthPicker(QWidget):

    def __init__(self, month, parent=None):
        super().__init__(parent)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.month_input = QComboBox()
        self.month_input.addItems([
            "Januar", "Februar", "Mart", "April",
            "Maj", "Jun", "Jul", "Avgust",
            "Septembar", "Oktobar", "Novembar", "Decembar"
        ])

        self.month_input.setCurrentIndex(month - 1)

        self.month_input.setStyleSheet("""
            QComboBox {
                background-color: #FCE8F1;
                color: #e78eb8;
                border: 1px solid #F3C8DC;
                border-radius: 8px;
                padding: 7px 12px;
                min-width: 110px;
                font-weight: bold;
            }

            QComboBox::hover {
                background-color: #F7D5E5;
            }

            QComboBox::drop-down {
                border: none;
                width: 25px;
            }

            QComboBox QAbstractItemView {
                background-color: white;
                color: #493D46;
                selection-background-color: #FCE8F1;
                selection-color: #e78eb8;
            }
        """)

        layout.addWidget(self.month_input)


    
    # def show_add_event_message(self):
    #     QMessageBox.information(
    #         self,
    #         "Novi događaj",
    #         "Dijalog za dodavanje događaja "
    #         "implementiraćemo u sledećem koraku."
    #     )

