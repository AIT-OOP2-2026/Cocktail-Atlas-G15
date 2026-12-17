import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from models import Cocktail


def build_alcohol_bins():
    """度数の区間ラベルと判定関数のリストを返す"""
    bins = []

    # 0 から 10 まで 0.5 刻み（0.0-0.5, 0.5-1.0, ..., 9.5-10.0）
    cur = Decimal("0.0")
    step_half = Decimal("0.5")
    while cur < Decimal("10.0"):
        nxt = cur + step_half
        label = f"{cur}-{nxt}"
        low, high = cur, nxt
        is_last_half = (nxt == Decimal("10.0"))
        bins.append((
            label,
            lambda v, l=low, h=high, last=is_last_half: (l <= v <= h) if last else (l <= v < h),
        ))
        cur = nxt

    # 10 より大きく 20 未満
    bins.append(("10-20", lambda v: Decimal("10.0") < v < Decimal("20.0")))

    # 20 から 30 まで 5 刻み（20-25, 25-30）
    for low, high in [
        (Decimal("10.0"), Decimal("15.0")),
        (Decimal("15.0"), Decimal("20.0")),
        (Decimal("20"), Decimal("25")), 
        (Decimal("25"), Decimal("30"))
        ]:
        bins.append((f"{low}-{high}", lambda v, l=low, h=high: l <= v < h))

    # 30 以上は 10 刻み（30-40, 40-50, ... 90-100, 100+）
    for low in range(30, 100, 10):
        high = low + 10
        l_dec, h_dec = Decimal(str(low)), Decimal(str(high))
        bins.append((f"{low}-{high}", lambda v, l=l_dec, h=h_dec: l <= v < h))
    bins.append(("100+", lambda v: v >= Decimal("100")))

    return bins


def get_cocktail_stats(cocktails=None):
    """カクテル一覧から各グラフ用の集計データを返す"""
    if cocktails is None:
        cocktails = Cocktail.select()

    base_counter = Counter()
    ingredient_counter = Counter()
    taste_counter = Counter()
    color_counter = Counter()

    alcohol_bins = build_alcohol_bins()
    alcohol_counter = Counter({label: 0 for label, _ in alcohol_bins})

    for c in cocktails:
        # ベースのお酒（テキスト → 棒グラフ）
        base = (getattr(c, "base_spirit", "") or "").strip()
        if base:
            base_counter[base] += 1

        # 材料（テキスト → 棒グラフ：読点・カンマ・スラッシュ・改行で分割）
        raw_ing = getattr(c, "ingredients", "") or ""
        for part in re.split(r"[、,／/\n]+", raw_ing):
            ing = part.strip()
            if ing:
                ingredient_counter[ing] += 1

        # 味わい（ラジオボタン → 円グラフ）
        taste = (getattr(c, "taste", "") or "不明").strip() or "不明"
        taste_counter[taste] += 1

        # 色系統（ラジオボタン → 円グラフ）
        color = (getattr(c, "color", "") or "不明").strip() or "不明"
        color_counter[color] += 1

        # 度数（カスタム刻み → 棒グラフ）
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

    return {
        "base": {
            "labels": list(base_counter.keys()),
            "values": list(base_counter.values()),
        },
        "ingredients": {
            "labels": list(ingredient_counter.keys()),
            "values": list(ingredient_counter.values()),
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