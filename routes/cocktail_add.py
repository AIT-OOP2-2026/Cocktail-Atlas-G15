from flask import Blueprint, redirect, render_template, request, url_for

from models import Cocktail
from models.db import db

from .cocktail import (
    FORM_FIELDS,
    TEXT_FIELDS,
    UNITS,
    read_cocktail_form,
    read_ingredient_rows,
    save_ingredients,
    validate_cocktail_form,
    validate_ingredient_rows,
)


cocktail_add_bp = Blueprint("cocktail_add", __name__, url_prefix="/cocktails")


@cocktail_add_bp.route("/add", methods=["GET", "POST"])
def add():
    values = dict.fromkeys(FORM_FIELDS, "")
    rows = []
    error = None

    if request.method == "POST":
        values = read_cocktail_form(request.form)
        try:
            rows = read_ingredient_rows(request.form)
            percentage = validate_cocktail_form(values)
            ingredients = validate_ingredient_rows(rows)
            if not ingredients:
                raise ValueError("材料を1行以上入力してください。")
        except ValueError as exc:
            error = str(exc)
        else:
            with db.atomic():
                cocktail = Cocktail.create(
                    **{field: values[field] for field in TEXT_FIELDS},
                    alcohol_percentage=percentage,
                    ingredients="",
                )
                save_ingredients(cocktail, ingredients)

            return redirect(url_for("cocktail.list"), code=303)

    return render_template(
        "cocktail_add.html",
        values=values,
        rows=rows,
        units=UNITS,
        legacy_ingredients="",
        error=error,
    ), 400 if error else 200