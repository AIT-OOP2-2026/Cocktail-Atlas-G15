import re
from collections import Counter, defaultdict
from decimal import Decimal, InvalidOperation
from models import Cocktail

# 実際の材料行モデル名に合わせて変更してください
try:
    from models import CocktailIngredient
except ImportError:
    CocktailIngredient = None


def build_alcohol_bins():
    """0〜60度まで重複なしで区間を返す（60.0も50-60に含める）"""
    bins = []

    # 0.0〜10.0: 0.5刻み（10.0は 10-15 側に入れるか、ここで完結させる）
    cur = Decimal("0.0")
    step = Decimal("0.5")
    while cur < Decimal("10.0"):
        nxt = cur + step
        low, high = cur, nxt
        bins.append((
            f"{low}-{high}",
            lambda v, l=low, h=high: l <= v < h,
        ))
        cur = nxt

    # 10〜30: 5刻み（10.0〜15.0, 15.0〜20.0, 20〜25, 25〜30）
    for low, high in [(10, 15), (15, 20), (20, 25), (25, 30)]:
        l_dec, h_dec = Decimal(str(low)), Decimal(str(high))
        bins.append((
            f"{low}-{high}",
            lambda v, l=l_dec, h=h_dec: l <= v < h,
        ))

    # 30〜60: 10刻み（末尾の 50-60 は 60.0 も含む）
    for low in range(30, 60, 10):
        high = low + 10
        l_dec, h_dec = Decimal(str(low)), Decimal(str(high))
        is_last = high == 60
        bins.append((
            f"{low}-{high}",
            lambda v, l=l_dec, h=h_dec, last=is_last: (l <= v <= h) if last else (l <= v < h),
        ))

    return bins


def _extract_ingredient_name(row) -> str:
    """材料行モデルから材料名だけを取り出す（分量・単位は使わない）"""
    for attr in ("ingredient_name", "name", "ingredient", "title"):
        val = getattr(row, attr, None)
        if isinstance(val, str) and val.strip():
            return val.strip()
        if val is not None and not isinstance(val, (int, float, Decimal)):
            for sub in ("name", "ingredient_name", "label"):
                sub_val = getattr(val, sub, None)
                if isinstance(sub_val, str) and sub_val.strip():
                    return sub_val.strip()
    return ""


def _count_ingredients(cocktails) -> Counter:
    """材料ごとの出現回数を集計する（カクテル単位で材料行があればそちらを優先）"""
    counter = Counter()
    cocktails_list = list(cocktails)
    cocktail_ids = [c.id for c in cocktails_list if getattr(c, "id", None) is not None]

    rows_by_cocktail = defaultdict(list)
    if (
        CocktailIngredient is not None
        and cocktail_ids
        and hasattr(CocktailIngredient, "cocktail")
    ):
        query = CocktailIngredient.select().where(
            CocktailIngredient.cocktail.in_(cocktail_ids)
        )
        for row in query:
            cid = getattr(row, "cocktail_id", None) or getattr(
                getattr(row, "cocktail", None), "id", None
            )
            if cid is not None:
                rows_by_cocktail[cid].append(row)

    for c in cocktails_list:
        cid = getattr(c, "id", None)
        rows = rows_by_cocktail.get(cid, [])
        if rows:
            for row in rows:
                name = _extract_ingredient_name(row)
                if name:
                    counter[name] += 1
        else:
            raw_ing = getattr(c, "ingredients", "") or ""
            for part in re.split(r"[、,，／/\n]+", raw_ing):
                ing = part.strip()
                if ing:
                    counter[ing] += 1

    return counter


def get_cocktail_stats(cocktails=None):
    """カクテル一覧から各グラフ用の集計データを返す"""
    cocktails_list = list(Cocktail.select()) if cocktails is None else list(cocktails)

    base_counter = Counter()
    taste_counter = Counter()
    color_counter = Counter()

    alcohol_bins = build_alcohol_bins()
    alcohol_counter = Counter({label: 0 for label, _ in alcohol_bins})

    for c in cocktails_list:
        base = (getattr(c, "base_spirit", "") or "").strip()
        if base:
            base_counter[base] += 1

        taste = (getattr(c, "taste", "") or "不明").strip() or "不明"
        taste_counter[taste] += 1

        color = (getattr(c, "color", "") or "不明").strip() or "不明"
        color_counter[color] += 1

        raw_abv = getattr(c, "alcohol_percentage", None)
        if raw_abv is not None:
            try:
                abv = raw_abv if isinstance(raw_abv, Decimal) else Decimal(str(raw_abv))
                for label, pred in alcohol_bins:
                    if pred(abv):
                        alcohol_counter[label] += 1
                        break
            except (InvalidOperation, ValueError):
                pass

    ingredient_counter = _count_ingredients(cocktails_list)
    sorted_ingredients = ingredient_counter.most_common()

    return {
        "base": {
            "labels": list(base_counter.keys()),
            "values": list(base_counter.values()),
        },
        "ingredients": {
            "labels": [name for name, _ in sorted_ingredients],
            "values": [count for _, count in sorted_ingredients],
        },
        "taste": {
            "labels": list(taste_counter.keys()),
            "values": list(taste_counter.values()),
        },
        "color": {
            "labels": list(color_counter.keys()),
            "values": list(color_counter.values()),
        },
        "alcohol": {
            "labels": list(alcohol_counter.keys()),
            "values": list(alcohol_counter.values()),
        },
    }