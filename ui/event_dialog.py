
from PySide6.QtCore import Qt, QDate, QTime, QDateTime
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QTextEdit,
    QComboBox,
    QDateTimeEdit,
    QPushButton,
    QMessageBox,
    QFrame,
)

from ui.styles import STYLESHEET


class EventDialog(QDialog):

    DELETE_REQUESTED = 2

    def __init__(
        self,
        categories,
        selected_date=None,
        event=None,
        parent=None
    ):
        super().__init__(parent)

        self.categories = categories
        self.event_data = event

        self.setWindowTitle(
            "Izmeni događaj" if event else "Novi događaj"
        )
        self.setMinimumWidth(420)
        self.setStyleSheet(STYLESHEET)

        self.setup_ui(selected_date)

    def setup_ui(self, selected_date):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        title = QLabel(
            "Izmeni događaj" if self.event_data else "Novi događaj"
        )
        title.setStyleSheet(
            "font-size: 19pt; font-weight: 700; color: #e78eb8;"
        )
        layout.addWidget(title)

        layout.addWidget(QLabel("Naziv događaja"))

        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText(
            "Npr. Predavanje, trening..."
        )
        self.title_input.setMinimumHeight(38)
        layout.addWidget(self.title_input)

        layout.addWidget(QLabel("Opis"))

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Dodaj opis...")
        self.description_input.setMaximumHeight(90)
        layout.addWidget(self.description_input)

        layout.addWidget(QLabel("Kategorija"))

        self.category_input = QComboBox()
        self.category_input.addItem("Bez kategorije", None)

        for category in self.categories:
            self.category_input.addItem(
                category["name"],
                category["id"]
            )

        layout.addWidget(self.category_input)

        layout.addWidget(QLabel("Početak"))

        self.start_input = QDateTimeEdit()
        self.start_input.setCalendarPopup(True)
        self.start_input.setDisplayFormat("dd.MM.yyyy. HH:mm")
        self.start_input.setMinimumHeight(38)
        layout.addWidget(self.start_input)

        layout.addWidget(QLabel("Završetak"))

        self.end_input = QDateTimeEdit()
        self.end_input.setCalendarPopup(True)
        self.end_input.setDisplayFormat("dd.MM.yyyy. HH:mm")
        self.end_input.setMinimumHeight(38)
        layout.addWidget(self.end_input)

        if self.event_data:
            self.load_event_data()
        else:
            date = selected_date or QDate.currentDate()

            self.start_input.setDateTime(
                QDateTime(date, QTime(9, 0))
            )
            self.end_input.setDateTime(
                QDateTime(date, QTime(10, 0))
            )

        separator = QFrame()
        separator.setObjectName("separator")
        layout.addWidget(separator)

        buttons = QHBoxLayout()

        if self.event_data:
            delete_button = QPushButton("Obriši")
            delete_button.setStyleSheet("""
                QPushButton {
                    color: #D94F65;
                    border: 1px solid #F0D6DC;
                    padding: 9px 14px;
                    border-radius: 8px;
                }
                QPushButton:hover {
                    background-color: #FFF0F1;
                }
            """)
            delete_button.clicked.connect(self.request_delete)
            buttons.addWidget(delete_button)

        buttons.addStretch()

        cancel_button = QPushButton("Otkaži")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton("Sačuvaj")
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self.save_event)

        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def load_event_data(self):
        self.title_input.setText(self.event_data["title"])
        self.description_input.setPlainText(
            self.event_data["description"] or ""
        )

        category_id = self.event_data.get("category_id")
        index = self.category_input.findData(category_id)
        self.category_input.setCurrentIndex(max(index, 0))

        start = self.event_data["start_at"]
        end = self.event_data["end_at"]

        self.start_input.setDateTime(
            QDateTime(
                QDate(start.year, start.month, start.day),
                QTime(start.hour, start.minute, start.second)
            )
        )

        self.end_input.setDateTime(
            QDateTime(
                QDate(end.year, end.month, end.day),
                QTime(end.hour, end.minute, end.second)
            )
        )

    def save_event(self):
        if not self.title_input.text().strip():
            QMessageBox.warning(
                self,
                "Nedostaje naziv",
                "Unesi naziv događaja."
            )
            return

        if (
            self.end_input.dateTime()
            <= self.start_input.dateTime()
        ):
            QMessageBox.warning(
                self,
                "Neispravno vreme",
                "Vreme završetka mora biti nakon vremena početka."
            )
            return

        self.accept()

    def request_delete(self):
        self.done(self.DELETE_REQUESTED)

    def get_data(self):
        return {
            "title": self.title_input.text().strip(),
            "description": (
                self.description_input.toPlainText().strip() or None
            ),
            "start_at": self.start_input.dateTime().toPython(),
            "end_at": self.end_input.dateTime().toPython(),
            "category_id": self.category_input.currentData()
        }
