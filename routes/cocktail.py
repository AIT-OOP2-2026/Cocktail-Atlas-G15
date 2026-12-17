from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, redirect, render_template, request, url_for

from models import Cocktail


cocktail_bp = Blueprint("cocktail", __name__, url_prefix="/cocktails")

TEXT_FIELDS = (
    "name",
    "base_spirit",
    "ingredients",
    "taste",
    "color",
    "glass",
    "instructions",
)


@cocktail_bp.route("/")
def list():
    cocktails = Cocktail.select().order_by(Cocktail.name, Cocktail.id)
    return render_template("cocktail_list.html", cocktails=cocktails)


@cocktail_bp.route("/<int:cocktail_id>")
def detail(cocktail_id):
    cocktail = Cocktail.get_or_none(Cocktail.id == cocktail_id)
    if cocktail is None:
        abort(404)

    return render_template("cocktail_detail.html", cocktail=cocktail)


@cocktail_bp.route("/edit/<int:cocktail_id>", methods=["GET", "POST"])
def edit(cocktail_id):
    cocktail = Cocktail.get_or_none(Cocktail.id == cocktail_id)
    if cocktail is None:
        abort(404)

    values = {field: getattr(cocktail, field) for field in TEXT_FIELDS}
    values["alcohol_percentage"] = cocktail.alcohol_percentage

    if request.method == "POST":
        values = {
            field: request.form.get(field, "").strip()
            for field in (*TEXT_FIELDS, "alcohol_percentage")
        }
        values["taste"] = values["taste"] or "不明"
        values["color"] = values["color"] or "不明"

        error = None
        required_fields = (
            "name",
            "base_spirit",
            "ingredients",
            "glass",
            "instructions",
        )

        if any(not values[field] for field in required_fields):
            error = "カクテル名、ベースのお酒、材料、グラス、作り方を入力してください。"
        else:
            try:
                percentage = Decimal(values["alcohol_percentage"])
            except InvalidOperation:
                error = "度数を数値で入力してください。"
            else:
                if not percentage.is_finite() or not 0 <= percentage <= 100:
                    error = "度数は0〜100の範囲で入力してください。"
                elif percentage != percentage.quantize(Decimal("0.1")):
                    error = "度数は小数第1位までで入力してください。"

        if error:
            return render_template(
                "cocktail_edit.html",
                cocktail=cocktail,
                values=values,
                error=error,
            ), 400

        for field in TEXT_FIELDS:
            setattr(cocktail, field, values[field])
        cocktail.alcohol_percentage = percentage
        cocktail.save()

        return redirect(url_for("cocktail.detail", cocktail_id=cocktail.id))

    return render_template(
        "cocktail_edit.html",
        cocktail=cocktail,
        values=values,
    )


@cocktail_bp.route("/delete/<int:cocktail_id>", methods=["POST"])
def delete(cocktail_id):
    deleted = Cocktail.delete().where(Cocktail.id == cocktail_id).execute()
    if deleted == 0:
        abort(404)

    return redirect(url_for("cocktail.list"), code=303)