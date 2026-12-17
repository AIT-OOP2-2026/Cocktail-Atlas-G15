from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import Cocktail, CocktailIngredient
from models.db import db


cocktail_bp = Blueprint("cocktail", __name__, url_prefix="/cocktails")

UNITS = ("mL", "g", "枚", "個", "滴", "小さじ", "適量")
TEXT_FIELDS = ("name", "base_spirit", "taste", "color", "glass", "instructions")
FORM_FIELDS = (*TEXT_FIELDS, "alcohol_percentage")


def read_cocktail_form(form):
    values = {field: form.get(field, "").strip() for field in FORM_FIELDS}
    values["taste"] = values["taste"] or "不明"
    values["color"] = values["color"] or "不明"
    return values


def validate_cocktail_form(values):
    required = ("name", "base_spirit", "glass", "instructions")
    if any(not values[field] for field in required):
        raise ValueError("カクテル名、ベースのお酒、グラス、作り方を入力してください。")

    try:
        percentage = Decimal(values["alcohol_percentage"])
    except InvalidOperation:
        raise ValueError("度数を数値で入力してください。") from None

    if not percentage.is_finite() or not 0 <= percentage <= 100:
        raise ValueError("度数は0〜100の範囲で入力してください。")

    if percentage != percentage.quantize(Decimal("0.1")):
        raise ValueError("度数は小数第1位までで入力してください。")

    return percentage


def read_ingredient_rows(form):
    names = form.getlist("ingredient_name")
    quantities = form.getlist("ingredient_quantity")
    units = form.getlist("ingredient_unit")

    if not len(names) == len(quantities) == len(units):
        raise ValueError("材料の入力欄がそろっていません。")

    return [
        {"name": name.strip(), "quantity": quantity.strip(), "unit": unit}
        for name, quantity, unit in zip(names, quantities, units)
    ]


def validate_ingredient_rows(rows):
    ingredients = []

    for number, row in enumerate(rows, start=1):
        name = row["name"]
        raw_quantity = row["quantity"]
        unit = row["unit"]

        if not name and not raw_quantity:
            continue

        if not name:
            raise ValueError(f"材料の{number}行目に材料名を入力してください。")
        if unit not in UNITS:
            raise ValueError(f"材料の{number}行目の単位を選び直してください。")

        if unit == "適量":
            if raw_quantity:
                raise ValueError(f"材料の{number}行目は「適量」なので数量を空欄にしてください。")
            quantity = None
        else:
            try:
                quantity = Decimal(raw_quantity)
            except InvalidOperation:
                raise ValueError(f"材料の{number}行目の数量を数値で入力してください。") from None

            if not quantity.is_finite() or not Decimal("0.01") <= quantity <= Decimal("99999.99"):
                raise ValueError(f"材料の{number}行目の数量は0.01〜99999.99で入力してください。")
            if quantity != quantity.quantize(Decimal("0.01")):
                raise ValueError(f"材料の{number}行目の数量は小数第2位までで入力してください。")

        ingredients.append({"name": name, "quantity": quantity, "unit": unit})

    return ingredients


def save_ingredients(cocktail, ingredients):
    CocktailIngredient.delete().where(
        CocktailIngredient.cocktail == cocktail.id
    ).execute()

    for ingredient in ingredients:
        CocktailIngredient.create(cocktail=cocktail, **ingredient)


@cocktail_bp.route("/")
def list():
    cocktails = Cocktail.select().order_by(Cocktail.name, Cocktail.id)
    return render_template("cocktail_list.html", cocktails=cocktails)


@cocktail_bp.route("/<int:cocktail_id>")
def detail(cocktail_id):
    cocktail = Cocktail.get_or_none(Cocktail.id == cocktail_id)
    if cocktail is None:
        abort(404)

    ingredients = tuple(cocktail.ingredient_rows.order_by(CocktailIngredient.id))
    return render_template(
        "cocktail_detail.html",
        cocktail=cocktail,
        ingredients=ingredients,
    )


@cocktail_bp.route("/edit/<int:cocktail_id>", methods=["GET", "POST"])
def edit(cocktail_id):
    cocktail = Cocktail.get_or_none(Cocktail.id == cocktail_id)
    if cocktail is None:
        abort(404)

    saved_rows = tuple(cocktail.ingredient_rows.order_by(CocktailIngredient.id))
    legacy_ingredients = cocktail.ingredients if not saved_rows else ""
    values = {field: getattr(cocktail, field) for field in FORM_FIELDS}
    rows = [
        {
            "name": row.name,
            "quantity": "" if row.quantity is None else format(row.quantity, "f"),
            "unit": row.unit,
        }
        for row in saved_rows
    ]
    error = None

    if request.method == "POST":
        values = read_cocktail_form(request.form)
        try:
            rows = read_ingredient_rows(request.form)
            percentage = validate_cocktail_form(values)
            ingredients = validate_ingredient_rows(rows)
            if not ingredients and not legacy_ingredients:
                raise ValueError("材料を1行以上入力してください。")
        except ValueError as exc:
            error = str(exc)
        else:
            with db.atomic():
                for field in TEXT_FIELDS:
                    setattr(cocktail, field, values[field])
                cocktail.alcohol_percentage = percentage
                cocktail.save()
                if ingredients:
                    save_ingredients(cocktail, ingredients)

            return redirect(
                url_for("cocktail.detail", cocktail_id=cocktail.id),
                code=303,
            )

    return render_template(
        "cocktail_edit.html",
        cocktail=cocktail,
        values=values,
        rows=rows,
        units=UNITS,
        legacy_ingredients=legacy_ingredients,
        error=error,
    ), 400 if error else 200


@cocktail_bp.route("/delete/<int:cocktail_id>", methods=["POST"])
def delete(cocktail_id):
    with db.atomic():
        CocktailIngredient.delete().where(
            CocktailIngredient.cocktail == cocktail_id
        ).execute()
        deleted = Cocktail.delete().where(Cocktail.id == cocktail_id).execute()
        if deleted == 0:
            abort(404)

    return redirect(url_for("cocktail.list"), code=303)