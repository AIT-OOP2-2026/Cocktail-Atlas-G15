from flask import Flask, render_template
from models import initialize_database
from routes import blueprints
from routes.cocktail_gurahu import get_cocktail_stats

app = Flask(__name__)

# データベースの初期化
initialize_database()

# 各Blueprintをアプリケーションに登録
for blueprint in blueprints:
    app.register_blueprint(blueprint)

# ホームページのルート
@app.route('/')
def index():
    stats = get_cocktail_stats()
    return render_template('index.html',stats=stats)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080, debug=True)
