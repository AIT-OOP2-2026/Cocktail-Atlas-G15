from peewee import Model, ForeignKeyField, DateTimeField
from .db import db
from .user import User

class Order(Model):
    user = ForeignKeyField(User, backref='orders')
    order_date = DateTimeField()

    class Meta:
        database = db
