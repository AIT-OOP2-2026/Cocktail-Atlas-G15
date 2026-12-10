# アプリ名: Cocktail Atlas (カクテル図鑑)
---

概要:

カクテルの情報を登録・一覧表示・編集できるWebアプリケーションです。カクテル名、ベースのお酒、材料、味わい、度数の目安、グラス、作り方を記録できます。

データはSQLiteデータベースに保存します。FlaskとPeeweeを使って、Webアプリケーションとデータベースの基本的な扱いを学びながら開発します。

## アピールポイント

カクテルをベースのお酒や味わいから探せる、カクテル図鑑です。材料や作り方もまとめて確認できます。

## 動作条件: require

```bash
python 3.14 or higher

# python lib
Flask==3.1.3
peewee==4.5.3
```

## 使い方: usage


```bash
$ python app.py
# Try accessing "http://localhost:8080" in your browser.
```
