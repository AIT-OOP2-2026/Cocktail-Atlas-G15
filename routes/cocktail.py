from flask import Blueprint

cocktail_bp = Blueprint(
    'cocktail',
    __name__,
    url_prefix='/cocktails'
)