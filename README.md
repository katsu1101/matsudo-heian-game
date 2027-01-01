# 松戸・3D地形ビューア

小野遺跡〜戸定邸周辺を、歩いて回れる3D地形として表示するビューアです。
地形は国土地理院 基盤地図情報 数値標高モデル5mメッシュ（DEM5A）を使っています。

初期表示は、道路・線路・堤防などの盛土を除去した平安風推定地形（試作）で、
集落の家・道・小川・田畑・木・草を配置しています。
平安風推定は平安時代の地形の復元ではありません。

## できること

- 開いた直後から歩くモード（WASD移動、スペースでジャンプ、Vで視点切替、Escで終了）
- ゲームコントローラー・スマートフォン（左下スティック）対応
- 三角メッシュ表示と5mボクセル表示の切り替え
- 現代地形と平安風推定地形の切り替え
- 高さの強調（1〜8倍）

## 構成

- `src/viewer.html` — ビューア本体（プログラム）
- `data/terrain.json` — 現代地形の標高データ
- `data/terrain_heian.json` — 平安風推定地形の標高データ
- `data/markers.json` — 目印（戸定邸・小野遺跡）の位置
- `data/route.json` — 道のセル
- `data/houses.json` — 集落の家の配置と小道
- `data/stream.json` — 小川のセル
- `data/paddy.json` — 田んぼのセル
- `data/field.json` — 畑のセル
- `assets/` — 木のモデル（Kenney Nature Kit、CC0）とライセンス
- `scripts/build.mjs` — データを埋め込んで `dist/` を生成するビルド
- `scripts/serve.mjs` — 生成物をローカルで配信する簡易サーバー
- `scripts/edit_terrain_heian.py` — 平安風推定地形の生成
- `scripts/find_route.py` — 道の最短ルート計算

## 使い方

```sh
npm run build   # dist/index.html などを生成
npm start       # ビルドして http://localhost:8000/ で配信
```

## 公開（GitHub Pages）

公開先: https://katsu1101.github.io/matsudo-heian-game/

`main` へマージされるたびに、GitHub Actions が
`npm run build` で `dist/` を生成し、GitHub Pages へ公開します。
