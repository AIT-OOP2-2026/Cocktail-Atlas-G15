from flask import Blueprint, render_template, request, redirect, url_for
from models import User, Cocktail, UserFavococktail

# Blueprintの作成
user_bp = Blueprint('user', __name__, url_prefix='/users')

# 登録できる年齢の範囲
MIN_AGE = 20
MAX_AGE = 200


def validate_age(age_text):
    """年齢を検証し、(年齢, エラーメッセージ) を返す"""
    try:
        age = int(age_text)
    except (TypeError, ValueError):
        return None, '年齢を数値で入力してください。'
    if age < MIN_AGE:
        return None, f'{MIN_AGE}歳未満のユーザーは登録できません。'
    if age > MAX_AGE:
        return None, f'年齢は{MAX_AGE}歳以下で入力してください。'
    return age, None


@user_bp.route('/')
def list():
    
    # データ取得
    users = User.select()

    return render_template('user_list.html', title='ユーザー一覧', items=users)


@user_bp.route('/add', methods=['GET', 'POST'])
def add():
    
    if request.method == 'POST':
        name = request.form['name']
        age, error = validate_age(request.form.get('age'))
        if error:
            return render_template(
                'user_add.html',
                error=error,
                name=name,
                age=request.form.get('age', ''),
                min_age=MIN_AGE,
                max_age=MAX_AGE,
            ), 400
        User.create(name=name, age=age)
        return redirect(url_for('user.list'))
    
    return render_template('user_add.html', min_age=MIN_AGE, max_age=MAX_AGE)


@user_bp.route('/edit/<int:user_id>', methods=['GET', 'POST'])
def edit(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for('user.list'))

    if request.method == 'POST':
        age, error = validate_age(request.form.get('age'))
        if error:
            return render_template(
                'user_edit.html',
                user=user,
                error=error,
                name=request.form['name'],
                age=request.form.get('age', ''),
                min_age=MIN_AGE,
                max_age=MAX_AGE,
            ), 400
        user.name = request.form['name']
        user.age = age
        user.save()
        return redirect(url_for('user.list'))

    return render_template(
        'user_edit.html',
        user=user,
        name=user.name,
        age=user.age,
        min_age=MIN_AGE,
        max_age=MAX_AGE,
    )


@user_bp.route('/favorite/<int:user_id>')
def favorite(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for('user.list'))

    # user_favococktail テーブル経由で、このユーザーのお気に入りカクテルを取得
    cocktails = (
        Cocktail.select()
        .join(UserFavococktail)
        .where(UserFavococktail.user == user)
        .order_by(Cocktail.name, Cocktail.id)
    )

    # まだお気に入りに登録していないカクテル（登録フォームの選択肢）
    favorite_ids = UserFavococktail.select(UserFavococktail.cocktail).where(
        UserFavococktail.user == user
    )
    candidates = (
        Cocktail.select()
        .where(Cocktail.id.not_in(favorite_ids))
        .order_by(Cocktail.name, Cocktail.id)
    )

    return render_template(
        'user_favorite.html',
        title=f'{user.name}さんのお気に入りカクテル',
        user=user,
        cocktails=cocktails,
        candidates=candidates,
    )


@user_bp.route('/favorite/<int:user_id>/add', methods=['POST'])
def favorite_add(user_id):
    user = User.get_or_none(User.id == user_id)
    if not user:
        return redirect(url_for('user.list'))

    cocktail_id = request.form.get('cocktail_id', type=int)
    cocktail = Cocktail.get_or_none(Cocktail.id == cocktail_id)
    if cocktail:
        # 既に登録済みなら何もしない
        UserFavococktail.get_or_create(user=user, cocktail=cocktail)

    return redirect(url_for('user.favorite', user_id=user.id))


@user_bp.route('/favorite/<int:user_id>/remove/<int:cocktail_id>', methods=['POST'])
def favorite_remove(user_id, cocktail_id):
    UserFavococktail.delete().where(
        (UserFavococktail.user == user_id)
        & (UserFavococktail.cocktail == cocktail_id)
    ).execute()
    return redirect(url_for('user.favorite', user_id=user_id))


@user_bp.route('/delete', methods=['POST'])
def delete():
    user_ids = request.form.getlist('user_ids', type=int)
    if user_ids:
        # 削除するユーザーのお気に入りも合わせて削除
        UserFavococktail.delete().where(UserFavococktail.user.in_(user_ids)).execute()
        User.delete().where(User.id.in_(user_ids)).execute()
    return redirect(url_for('user.list'))