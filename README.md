# 石世の里・3D地形ビューア

小野遺跡〜戸定邸周辺を5mボクセルで3D表示するビューアです。
地形は国土地理院 基盤地図情報 数値標高モデル5mメッシュ（DEM5A）を使っています。

## 構成

- `src/viewer.html` — ビューア本体（プログラム）
- `data/terrain.json` — 標高データ（先頭行が南端、296×245）
- `data/markers.json` — 目印（戸定邸・小野遺跡）の位置
- `scripts/build.mjs` — データを埋め込んで単一HTMLを生成するビルド
- `scripts/serve.mjs` — 生成物をローカルで配信する簡易サーバー

## 使い方

```sh
npm run build   # dist/ishiyo_no_sato_3d_map.html と dist/index.html を生成
npm start       # ビルドして http://localhost:8000/ で配信
```

生成されるHTMLは単一ファイルで、データが埋め込まれているためそのまま開けます。

## 公開（GitHub Pages）

公開先: https://katsu1101.github.io/matsudo-heian-game/

初回だけ、次の2つを行ってください。

1. リポジトリの Settings → Pages → Build and deployment → Source を
   「GitHub Actions」に設定する
2. `.github/workflows/deploy.yml` を作成する（内容はPR本文を参照）

以後は `main` へマージされるたびに、GitHub Actions が
`npm run build` で `dist/` を生成し、GitHub Pages へ公開します。
