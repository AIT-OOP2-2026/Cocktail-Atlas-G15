from peewee import CharField, DecimalField, ForeignKeyField, Model, TextField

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


class CocktailIngredient(Model):
    cocktail = ForeignKeyField(Cocktail, backref="ingredient_rows")
    name = CharField()
    quantity = DecimalField(max_digits=7, decimal_places=2, null=True)
    unit = CharField()

    class Meta:
        database = db