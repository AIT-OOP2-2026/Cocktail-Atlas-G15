from peewee import Model, CharField, TextField, DecimalField
from .db import db


class Cocktail(Model):
    name = CharField()
    base_spirit = CharField()
    ingredients = TextField()
    taste = CharField()
    alcohol_percentage = DecimalField(max_digits=4, decimal_places=1)
    color = CharField(default="不明")
    glass = CharField()
    instructions = TextField()

    class Meta:
        database = db