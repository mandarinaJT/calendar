
from datetime import date
from PySide6.QtCore import Qt, QPointF
from PySide6.QtGui import QColor, QBrush, QPen
from PySide6.QtWidgets import QCalendarWidget


class EventCalendar(QCalendarWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.event_colors = {}

    def set_event_colors(self, event_colors: dict):
        """
        event_colors:
        {
            date(2026, 12, 10): ["#4A90E2", "#E5A13D"],
            date(2026, 12, 11): ["#50B86C"]
        }
        """
        self.event_colors = event_colors
        self.updateCells()

    def paintCell(self, painter, rect, date):
        # Prvo nacrtaj standardnu ćeliju kalendara
        super().paintCell(painter, rect, date)

        colors = self.event_colors.get(
            date.toPython(), []
        )

        if not colors:
            return

        painter.save()
        painter.setRenderHint(
            painter.RenderHint.Antialiasing
        )

        # Prikazujemo najviše tri kružića
        visible_colors = colors[:3]
        has_more = len(colors) > 3

        radius = 3
        spacing = 7
        plus_width = 9 if has_more else 0

        total_width = (
            len(visible_colors) * radius * 2
            + (len(visible_colors) - 1) * spacing
            + (spacing if has_more else 0)
            + plus_width
        )

        start_x = rect.center().x() - total_width / 2
        center_y = rect.bottom() - 8

        painter.setPen(QPen(Qt.PenStyle.NoPen))

        for i, color in enumerate(visible_colors):
            x = start_x + radius + i * (radius * 2 + spacing)

            painter.setBrush(QBrush(QColor(color)))
            painter.drawEllipse(
                QPointF(x, center_y),
                radius,
                radius
            )

        if has_more:
            painter.setPen(QColor("#777777"))
            painter.drawText(
                int(start_x + len(visible_colors) * (radius * 2 + spacing)),
                int(center_y + 4),
                "+"
            )

        painter.restore()
