from datetime import datetime, timedelta

from sqlalchemy import select

from database.connection import get_session
from models.event import Event
from models.category import Category
from sqlalchemy.orm import joinedload

class EventRepository:

    def create(self, title: str, start_at: datetime, end_at: datetime,
               description: str | None = None,
               location: str | None = None,
               category_id: int | None = None):

        with get_session() as session:
            event = Event(
                title=title,
                start_at=start_at,
                end_at=end_at,
                description=description,
                location=location,
                category_id=category_id
            )

            session.add(event)
            session.commit()
            session.refresh(event)

            return event.id

    def get_all(self):
        with get_session() as session:
            statement = select(Event).order_by(Event.start_at)

            return list(session.scalars(statement).all())

    def get_by_id(self, event_id: int):
        with get_session() as session:
            return session.get(Event, event_id)

    def get_for_date(self, selected_date):
        start_of_day = datetime.combine(
            selected_date,
            datetime.min.time()
        )

        end_of_day = start_of_day + timedelta(days=1)

        with get_session() as session:
            statement = (
                select(Event, Category)
                .outerjoin(Category, Event.category_id == Category.id)
                .where(
                    Event.start_at < end_of_day,
                    Event.end_at > start_of_day
                )
                .order_by(Event.start_at)
            )

            results = session.execute(statement).all()

            return [
                {
                    "id": event.id,
                    "title": event.title,
                    "description": event.description,
                    "start_at": event.start_at,
                    "end_at": event.end_at,
                    "category_id": event.category_id,
                    "category_name": category.name if category else None,
                    "category_color": category.color if category else "#E66AA5"
                }
                for event, category in results
            ]
        
    def get_calendar_events(self):
        with get_session() as session:
            statement = select(Event).options(
                joinedload(Event.category)
            )

            events = session.scalars(statement).all()

            return [
                {
                    "start_at": event.start_at,
                    "end_at": event.end_at,
                    "category_color": (
                        event.category.color
                        if event.category else None
                    )
                }
                for event in events
            ]
        
    def update_event(self, event_id: int, **data):
        with get_session() as session:
            event = session.get(Event, event_id)

            if event is None:
                return False

            for key, value in data.items():
                setattr(event, key, value)

            session.commit()
            return True
        
    def delete(self, event_id: int):
        with get_session() as session:
            event = session.get(Event, event_id)

            if event is not None:
                session.delete(event)
                session.commit()