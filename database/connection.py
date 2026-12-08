from pathlib import Path

from PySide6.QtCore import QStandardPaths

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from database.base import Base


engine = None
SessionLocal = None


def initialize_database():
    global engine, SessionLocal

    data_dir = Path(
        QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.AppDataLocation
        )
    )

    data_dir.mkdir(parents=True, exist_ok=True)

    database_path = data_dir / "calendar.db"

    engine = create_engine(
        f"sqlite:///{database_path.as_posix()}",
        echo=False
    )

    # Uključivanje podrške za strane ključeve u SQLite-u.
    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    SessionLocal = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    # Učitavanje modela pre kreiranja tabela.
    from models.event import Event
    from models.category import Category

    Base.metadata.create_all(bind=engine)

    seed_default_categories()
    seed_default_events()


def get_session():
    if SessionLocal is None:
        raise RuntimeError("Database has not been initialized.")

    return SessionLocal()


def seed_default_categories():
    from models.category import Category

    default_categories = [
        Category(name="Posao", color="#4A90E2"),
        Category(name="Fakultet", color="#50B86C"),
        Category(name="Lično", color="#E5A13D"),
        Category(name="Ostalo", color="#999999"),
        Category(name="Ljubav", color="#D4289B"),
    ]

    with get_session() as session:
        existing_names = {
            category.name
            for category in session.query(Category).all()
        }

        for category in default_categories:
            if category.name not in existing_names:
                session.add(category)

        session.commit()

def seed_default_events():
    from models.event import Event
    from datetime import datetime
    from repositories import category_repository

    cr = category_repository.CategoryRepository()

    ljubav = cr.get_by_name("Ljubav")
    default_events = [
        Event(
            title="Put za Niš",
            description="Neodloživ događaj",
            start_at=datetime(2026, 12, 10, 20, 0),
            end_at=datetime(2026, 12, 10, 23, 30),
            category_id=ljubav["id"]
            ),
        Event(
            title=":(:(:(:(",
            description=":(:(:(:(:(:(:(:(:(",
            start_at=datetime(2026, 12, 14, 7, 0),
            end_at=datetime(2026, 12, 14, 10, 30),
            category_id=ljubav["id"]
            ),
        Event(
            title="Tri meseca",
            description=":):):):)",
            start_at=datetime(2026, 12, 22, 0, 1),
            end_at=datetime(2026, 12, 22, 23, 59),
            category_id=ljubav["id"]
        ),
        Event(
            title="Let za Barcelonu",
            description="idemo u španiju",
            start_at=datetime(2027, 1, 2, 10, 30),
            end_at=datetime(2027, 1, 2, 12, 30),
            category_id=ljubav["id"]
            ),
    ]

    with get_session() as session:
        existing_titles = {
            event.title
            for event in session.query(Event).all()
        }
        for event in default_events:
            if event.title not in existing_titles:
                session.add(event)

        session.commit()