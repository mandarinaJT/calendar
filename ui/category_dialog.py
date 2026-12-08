
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QMessageBox,
    QColorDialog,
)

from ui.styles import STYLESHEET


class CategoryDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("Nova kategorija")
        self.setMinimumWidth(350)
        self.setStyleSheet(STYLESHEET)

        self.selected_color = QColor("#e78eb8")

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(12)

        title = QLabel("Nova kategorija")
        title.setStyleSheet(
            "font-size: 19pt; font-weight: 700; color: #e78eb8;"
        )
        layout.addWidget(title)

        layout.addWidget(QLabel("Naziv kategorije"))

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Npr. Posao, Fakultet...")
        self.name_input.setMinimumHeight(38)
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Boja kategorije"))

        color_layout = QHBoxLayout()

        self.color_preview = QPushButton()
        self.color_preview.setFixedSize(42, 32)
        self.update_color_preview()

        color_button = QPushButton("Izaberi boju")
        color_button.clicked.connect(self.choose_color)

        color_layout.addWidget(self.color_preview)
        color_layout.addWidget(color_button)
        color_layout.addStretch()

        layout.addLayout(color_layout)

        layout.addSpacing(10)

        buttons = QHBoxLayout()
        buttons.addStretch()

        cancel_button = QPushButton("Otkaži")
        cancel_button.clicked.connect(self.reject)

        save_button = QPushButton("Sačuvaj")
        save_button.setObjectName("primaryButton")
        save_button.clicked.connect(self.save_category)

        buttons.addWidget(cancel_button)
        buttons.addWidget(save_button)

        layout.addLayout(buttons)

    def update_color_preview(self):
        self.color_preview.setStyleSheet(
            f"""
            QPushButton {{
                background-color: {self.selected_color.name()};
                border: 1px solid #CCCCCC;
                border-radius: 6px;
            }}
            """
        )

    def choose_color(self):
        color = QColorDialog.getColor(
            self.selected_color,
            self,
            "Izaberi boju"
        )

        if color.isValid():
            self.selected_color = color
            self.update_color_preview()

    def save_category(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(
                self,
                "Nedostaje naziv",
                "Unesi naziv kategorije."
            )
            return

        self.accept()

    def get_data(self):
        return {
            "name": self.name_input.text().strip(),
            "color": self.selected_color.name()
        }
