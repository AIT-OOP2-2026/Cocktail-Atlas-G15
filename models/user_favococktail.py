from peewee import Model, ForeignKeyField
from .db import db
from .user import User
from .cocktail import Cocktail


# ユーザーとお気に入りカクテルを結びつけるテーブル
class UserFavococktail(Model):
    user = ForeignKeyField(User, backref='favorites', on_delete='CASCADE')
    cocktail = ForeignKeyField(Cocktail, backref='favorited_by', on_delete='CASCADE')

    class Meta:
        database = db
        table_name = 'user_favococktail'
        # 同じユーザーが同じカクテルを二重に登録しないようにする
        indexes = (
            (('user', 'cocktail'), True),
        )
