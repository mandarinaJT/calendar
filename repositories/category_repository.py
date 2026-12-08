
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

    def get_by_id(self, category_id):
        with get_session() as session:
            statement = select(Category).where(Category.id == category_id)

            category = session.scalar(statement)

            if category is None:
                return None

            return {
                "id": category.id,
                "name": category.name,
                "color": category.color
            }

    def get_by_name(self, category_name):
        with get_session() as session:
            statement = select(Category).where(Category.name == category_name)
        
            category = session.scalar(statement)
        
            if category is None:
                return None
        
            return {
                "id": category.id,
                "name": category.name,
                "color": category.color
            }

    def create(self, name: str, color: str):
    
            with get_session() as session:
                category = Category(
                    name=name,
                    color=color
                )
    
                session.add(category)
                session.commit()
                session.refresh(category)
    
                return category.id

    def update_event(self, category_id: int, **data):
            with get_session() as session:
                category = session.get(category, category_id)
    
                if category is None:
                    return False
    
                for key, value in data.items():
                    setattr(category, key, value)
    
                session.commit()
                return True

    def delete(self, category_id: int):
            with get_session() as session:
                category = session.get(Category, category_id)
    
                if category is not None:
                    session.delete(category)
                    session.commit()

