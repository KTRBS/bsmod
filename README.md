# bsmod — ktr.brawlmods.com

GitHub Pagesで公開しているBrawl Stars MOD配布サイト
[ktr.brawlmods.com](https://ktr.brawlmods.com/) のソースです。
コードのプロジェクトではなく、サイトそのものがこのリポジトリです。

> **重要: このリポジトリの全ファイルは公開URLです。**
> ファイルを移動・リネームするとURLが変わり、外部リンク・Discord埋め込み・
> 検索エンジンのインデックスが切れます。整理するときはURL不変を原則にしてください。

## MODページの更新方法

1. `mods/<mod名>/version.json`（と必要なら同フォルダの
   `icon.png` / `header.png` / `ss*.png` / `info_*.html`）を編集する
2. `main` にpushすると GitHub Actions（`.github/workflows/generate.yml`）が
   `generate.js` を実行し、`mods/<mod名>/index.html` と `sitemap.xml` を
   自動生成して自動コミットする

つまり通常の更新で触るのは `mods/<mod名>/` だけです。
（2026-12-24に旧 resources フォルダを `mods/` へ一本化済み）

### 手で編集しないもの（自動生成）

- `mods/*/index.html` — `template.html` + `mods/*/version.json` から生成
- `sitemap.xml` — `generate.js` が生成

生成結果を直したいときは、入力側（`mods/*/version.json` 等、`template.html`、`generate.js`）を直してください。

## ディレクトリの役割

| 場所 | 役割 |
|---|---|
| `index.html` | トップページ（手書き、CSS/JS全部入り1ファイル） |
| `mods/<mod名>/` | MODごとの素材・`version.json`（生成の入力＝本体）と自動生成された `index.html`（手編集禁止）が同居 |
| `template.html` / `generate.js` | MODページ生成のテンプレートと生成スクリプト |
| `tut/` | チュートリアルページと画像 |
| `dev/<作者名>/` | 作者ごとのページと `data.json` |
| `legacy/` | 旧ページ群。**URL維持のため意図的に残している** |
| `scre/` | ネタページ。**意図的に残している** |
| `kazare/` | Kazare関連データ（旧 `kazare.html` は `legacy/` へ移動済み） |
| `selfhost.html` / `selfhost/` | Selfhostダウンロードページ |
| `json-builder.html` | config.json組み立てツール |
| `p.html` | 個別ページ（旧 `tale.html` / `april.html` は `legacy/` へ移動済み） |

## JSONの役割（data/ に集約、config.jsonのみルート）

| ファイル | 参照元 | 用途 |
|---|---|---|
| `data/apps.json` | `index.html`、生成MODページ、legacy | MOD一覧データ（本体） |
| `data/oapps.json` / `data/iapps.json` | `index.html`、`p.html`、legacy | 一覧データ（別カテゴリ） |
| `data/prod.json` | `index.html`、生成MODページ、legacy | iOS対応MOD等の一覧 |
| `data/ads.json` | `index.html` | 広告ローテーション |
| `data/apks.json` / `data/ipas.json` / `data/servers.json` | `selfhost.html` | Selfhostダウンロード一覧 |
| `config.json` | `legacy/index.html2`、`json-builder.html`（出力名） | 更新日時等の設定 |

## その他の重要ファイル

- `CNAME` — カスタムドメイン `ktr.brawlmods.com`。消すとドメインが外れる
- `_config.yml` — GitHub Pages設定（`.well-known` を含める）
- `ads.txt` — 広告審査用
- `icon.png` — サイトアイコン（正本。重複だった `icon-512x512.png` と未参照の
  `manifest.json` / `site.webmanifest` は2026-12-24に削除済み）

## 整理メモ

- `legacy/` と `scre/` は削除対象ではなく、URL維持のため残す方針（2026-12-24決定）。
- `.github/workflows/generate.yml` のトリガー paths は手動更新が必要（App権限不足のため未変更）: 旧トリガー（resources配下）を `mods/*/version.json` と `mods/*/info_en.html` に差し替えること。それまでは version.json 編集だけでは自動生成が走らない（template.html / generate.js 変更と手動実行は有効）。
- フォルダ名の大文字小文字（例: `dev/Dark/`）や綴り（例: `mods/rythm/`）も
  URLの一部なので、直す場合はリンク切れを許容するかリダイレクト手段を用意すること。
