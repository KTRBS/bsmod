# bsmod — ktr.brawlmods.com

GitHub Pagesで公開しているBrawl Stars MOD配布サイト
[ktr.brawlmods.com](https://ktr.brawlmods.com/) のソースです。
コードのプロジェクトではなく、サイトそのものがこのリポジトリです。

> **重要: このリポジトリの全ファイルは公開URLです。**
> ファイルを移動・リネームするとURLが変わり、外部リンク・Discord埋め込み・
> 検索エンジンのインデックスが切れます。整理するときはURL不変を原則にしてください。

## MODページの更新方法

1. `resources/<mod名>/version.json`（と必要なら同フォルダの
   `icon.png` / `header.png` / `ss*.png` / `info_*.html`）を編集する
2. `main` にpushすると GitHub Actions（`.github/workflows/generate.yml`）が
   `generate.js` を実行し、`mods/<mod名>/index.html` と `sitemap.xml` を
   自動生成して自動コミットする

つまり通常の更新で触るのは `resources/` だけです。

### 手で編集しないもの（自動生成）

- `mods/*/index.html` — `template.html` + `resources/*/version.json` から生成
- `sitemap.xml` — `generate.js` が生成

生成結果を直したいときは、入力側（`resources/`、`template.html`、`generate.js`）を直してください。

## ディレクトリの役割

| 場所 | 役割 |
|---|---|
| `index.html` | トップページ（手書き、CSS/JS全部入り1ファイル） |
| `resources/<mod名>/` | MODごとの素材と `version.json`。**生成の入力＝本体** |
| `mods/<mod名>/` | 自動生成されたMODページ。手編集禁止 |
| `template.html` / `generate.js` | MODページ生成のテンプレートと生成スクリプト |
| `tut/` | チュートリアルページと画像 |
| `dev/<作者名>/` | 作者ごとのページと `data.json` |
| `legacy/` | 旧ページ群。**URL維持のため意図的に残している** |
| `scre/` | ネタページ。**意図的に残している** |
| `kazare.html` / `kazare/` | Kazare関連ページとデータ |
| `selfhost.html` / `selfhost/` | Selfhostダウンロードページ |
| `json-builder.html` | config.json組み立てツール |
| `p.html` / `tale.html` / `april.html` | 個別ページ |

## ルートのJSONの役割

| ファイル | 参照元 | 用途 |
|---|---|---|
| `apps.json` | `index.html`、生成MODページ、legacy | MOD一覧データ（本体） |
| `oapps.json` / `iapps.json` | `index.html`、`p.html`、legacy | 一覧データ（別カテゴリ） |
| `prod.json` | `index.html`、生成MODページ、legacy | iOS対応MOD等の一覧 |
| `ads.json` | `index.html` | 広告ローテーション |
| `apks.json` / `ipas.json` / `servers.json` | `selfhost.html` | Selfhostダウンロード一覧 |
| `config.json` | `legacy/index.html2`、`json-builder.html`（出力名） | 更新日時等の設定 |
| `manifest.json` / `site.webmanifest` | （現行ページからの参照なし） | PWAマニフェスト。`icon-512x512.png` を参照 |

## その他の重要ファイル

- `CNAME` — カスタムドメイン `ktr.brawlmods.com`。消すとドメインが外れる
- `_config.yml` — GitHub Pages設定（`.well-known` を含める）
- `ads.txt` — 広告審査用
- `icon.png` / `icon-512x512.png` — サイトアイコン（現在は同一内容の複製。
  `icon-512x512.png` はマニフェスト類が参照）

## 整理メモ

- `legacy/` と `scre/` は削除対象ではなく、URL維持のため残す方針（2026-12-24決定）。
- フォルダ名の大文字小文字（例: `dev/Dark/`）や綴り（例: `resources/rythm/`）も
  URLの一部なので、直す場合はリンク切れを許容するかリダイレクト手段を用意すること。
