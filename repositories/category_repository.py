
from sqlalchemy import select

from database.connection import get_session
from models.category import Category


class CategoryRepository:

    def get_all(self):
        with get_session() as session:
            statement = select(Category).order_by(Category.name)

            categories = session.scalars(statement).all()

            return [
                {
                    "id": category.id,
                    "name": category.name,
                    "color": category.color
                }
                for category in categories
            ]
