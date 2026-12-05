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