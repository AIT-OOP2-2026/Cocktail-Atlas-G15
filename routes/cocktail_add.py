from decimal import Decimal, InvalidOperation

from flask import Blueprint, render_template, request, redirect, url_for
from models import Cocktail


cocktail_add_bp = Blueprint(
    "cocktail_add",
    __name__,
    url_prefix="/cocktails",
)


def parse_alcohol_percentage(raw_value: str) -> Decimal:
    try:
        return Decimal(raw_value)
    except (InvalidOperation, TypeError):
        return Decimal("0.0")


@cocktail_add_bp.route("/add", methods=["GET", "POST"])
def add():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        base_spirit = request.form.get("base_spirit", "").strip()

        ingredient = request.form.get("ingredients", "").strip()
        quantity = request.form.get("quantity", "").strip()
        ingredients = f"{ingredient} {quantity}".strip()

        taste = request.form.get("taste", "不明")
        alcohol_percentage = parse_alcohol_percentage(
            request.form.get("alcohol_percentage", "0.0")
        )
        color = request.form.get("color", "").strip() or "不明"
        glass = request.form.get("glass", "").strip()
        instructions = request.form.get(
            "instructions",
            request.form.get("instruction", ""),
        ).strip()

        Cocktail.create(
            name=name,
            base_spirit=base_spirit,
            ingredients=ingredients,
            taste=taste,
            alcohol_percentage=alcohol_percentage,
            color=color,
            glass=glass,
            instructions=instructions,
        )
        return redirect(url_for("cocktail_add.add"))

    return render_template("cocktail_add.html", title="新規カクテルの追加")