from .db import db
from .user import User
from .product import Product
from .order import Order
from .cocktail import Cocktail, CocktailIngredient
from .user_favococktail import UserFavococktail


MODELS = [
    User,
    Product,
    Order,
    Cocktail,
    CocktailIngredient,
    UserFavococktail,
]


def initialize_database():
    db.connect()
    try:
        db.create_tables(MODELS, safe=True)

        columns = db.get_columns(Cocktail._meta.table_name)
        if not any(column.name == "color" for column in columns):
            db.execute_sql(
                "ALTER TABLE cocktail "
                "ADD COLUMN color VARCHAR(255) NOT NULL DEFAULT '不明'"
            )
    finally:
        db.close()