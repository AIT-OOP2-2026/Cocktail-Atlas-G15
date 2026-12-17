from .user import user_bp
from .product import product_bp
from .cocktail_add import cocktail_add_bp
from .cocktail import cocktail_bp

# Blueprintをリストとしてまとめる
blueprints = [
  user_bp,
  product_bp,
  cocktail_add_bp,
  cocktail_bp,
]
