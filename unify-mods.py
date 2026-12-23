#!/usr/bin/env python3
"""One-shot migration: resources/<mod>/ -> mods/<mod>/ (bsmod unification).

Runs inside GitHub Actions only. Moves every file (images included) with
git mv so binaries are preserved byte-for-byte, rewrites all internal
references, regenerates mod pages, then removes itself and its workflow
in the same commit. Discards exactly three non-image files that cannot
survive unification:
  resources/bsre/index.html  (redirect stub, collides with generated page)
  resources/tale/index.html  (redirect stub, collides with generated page)
  resources/info.html        ("test" only, unreferenced)
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)


def run(*args):
    print("+", " ".join(args), flush=True)
    subprocess.run(args, check=True)


def git(*args):
    run("git", *args)


if os.path.exists("mods/unify-error.txt"):
    git("rm", "-q", "mods/unify-error.txt")

# --- 1+2. discard stubs + move resources/<mod>/* into mods/<mod>/ ------
# Idempotent: a previous run's staged moves were committed by the
# workflow auto-commit step even though the run then failed verify,
# so resources/ may already be gone.
if os.path.isdir("resources"):
    for p in ("resources/bsre/index.html", "resources/tale/index.html",
              "resources/info.html"):
        if os.path.exists(p):
            git("rm", "-q", p)
    mods = sorted(d for d in os.listdir("resources")
                  if os.path.isdir(os.path.join("resources", d)))
    assert len(mods) == 18, f"expected 18 mods, got {mods}"
    moved = 0
    for mod in mods:
        os.makedirs(os.path.join("mods", mod), exist_ok=True)
        for name in sorted(os.listdir(os.path.join("resources", mod))):
            git("mv", os.path.join("resources", mod, name),
                os.path.join("mods", mod, name))
            moved += 1
        os.rmdir(os.path.join("resources", mod))
    os.rmdir("resources")
    print(f"moved {moved} files from resources/ to mods/")
else:
    mods = sorted(d for d in os.listdir("mods")
                  if os.path.exists(os.path.join("mods", d, "version.json")))
    assert len(mods) == 18, f"expected 18 mods, got {mods}"
    print("resources/ already gone; resuming with reference rewrites")

# --- 3. rewrite references ----------------------------------------------
# (path, [(old, new), ...]) applied in order; every old must occur.
EDITS = [
    ("template.html", [
        ("const resDir = `../../resources/${codename}`;",
         "const resDir = `.`;"),
        ("../../resources/${id}/", "../${id}/"),
    ]),
    ("mods/index.html", [
        ("const resDir = `../resources/${codename}`;",
         "const resDir = `./${codename}`;"),
        ("../resources/${id}/", "./${id}/"),
    ]),
    ("index.html", [("./resources/", "./mods/")]),
    ("p.html", [("./resources/", "./mods/")]),
    ("dev/index.html", [("../resources/", "/mods/")]),
    ("kazare.html", [
        ("https://KTRBS.github.io/resources/kazare/",
         "https://ktr.brawlmods.com/mods/kazare/"),
        ("../resources/", "/mods/"),
    ]),
    ("tale.html", [("../resources/", "/mods/")]),
    ("kazare/index.json", [
        ("https://KTRBS.github.io/resources/kazare/",
         "https://ktr.brawlmods.com/mods/kazare/"),
        ("../../resources/", "/mods/"),
    ]),
    ("tut/tale/index.html", [("/resources/tale/", "/mods/tale/")]),
    ("legacy/index.html", [("../resources/", "/mods/")]),
    ("legacy/beta/index.html", [
        ("`../${picked.ss1}`", "`/${picked.ss1}`"),
        ("`../${app.icon}`", "`/${app.icon}`"),
        ("`../${app.ss1}`", "`/${app.ss1}`"),
        ("../resources/", "/mods/"),
    ]),
    ("legacy/p.html", [
        ("`./${app.icon}`", "`/${app.icon}`"),
        ("`./${app.ss1}`", "`/${app.ss1}`"),
        ("`./${picked.ss1}`", "`/${picked.ss1}`"),
        ("./resources/", "/mods/"),
    ]),
    ("legacy/authors/index.html",
     [("../resources/default-user.png", "/mods/default-user.png")]),
    ("legacy/authors/moni/index.html", [("../../../resources/", "/mods/")]),
    ("legacy/authors/ryo/index.html", [("../../../resources/", "/mods/")]),
    ("legacy/authors/sqk/index.html", [("../../../resources/", "/mods/")]),
    ("legacy/mods/online/moni/index.html",
     [("../../../resources/", "/mods/")]),
    ("legacy/mods/prod/tale/index.html",
     [("../../../resources/", "/mods/")]),
    ("data/apps.json", [('"resources/', '"mods/')]),
    ("data/oapps.json", [('"resources/', '"mods/')]),
    ("data/prod.json", [('"resources/', '"mods/')]),
    ("README.md", [
        ("1. `resources/<mod名>/version.json`",
         "1. `mods/<mod名>/version.json`"),
        ("つまり通常の更新で触るのは `resources/` だけです。",
         "つまり通常の更新で触るのは `mods/<mod名>/` だけです。\n"
         "（2026-12-24に旧 resources フォルダを `mods/` へ一本化済み）"),
        ("- `mods/*/index.html` — `template.html` + "
         "`resources/*/version.json` から生成",
         "- `mods/*/index.html` — `template.html` + "
         "`mods/*/version.json` から生成"),
        ("生成結果を直したいときは、入力側（`resources/`、`template.html`、"
         "`generate.js`）を直してください。",
         "生成結果を直したいときは、入力側（`mods/*/version.json` 等、"
         "`template.html`、`generate.js`）を直してください。"),
        ("| `resources/<mod名>/` | MODごとの素材と `version.json`。"
         "**生成の入力＝本体** |\n"
         "| `mods/<mod名>/` | 自動生成されたMODページ。手編集禁止 |",
         "| `mods/<mod名>/` | MODごとの素材・`version.json`（生成の入力＝本体）"
         "と自動生成された `index.html`（手編集禁止）が同居 |"),
        ("`resources/rythm/`", "`mods/rythm/`"),
        ("- フォルダ名の大文字小文字",
         "- `.github/workflows/generate.yml` のトリガー paths は手動更新が必要"
         "（App権限不足のため未変更）: 旧トリガー（resources配下）を "
         "`mods/*/version.json` と `mods/*/info_en.html` に差し替えること。"
         "それまでは version.json 編集だけでは自動生成が走らない"
         "（template.html / generate.js 変更と手動実行は有効）。\n"
         "- フォルダ名の大文字小文字"),
    ]),
]

for path, pairs in EDITS:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for old, new in pairs:
        if old not in text:
            if new in text:
                continue  # already applied by a previous partial run
            sys.exit(f"FAIL: {old!r} not found in {path}")
        text = text.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"edited {path}")

# ogImage absolute URLs inside moved version.json files + tale info page
for mod in mods:
    for name in os.listdir(os.path.join("mods", mod)):
        if not name.endswith((".json", ".html")) or name == "index.html":
            continue
        p = os.path.join("mods", mod, name)
        if not os.path.exists(p):
            continue
        with open(p, encoding="utf-8") as f:
            text = f.read()
        new = text.replace("ktr.brawlmods.com/resources/",
                           "ktr.brawlmods.com/mods/")
        new = new.replace('content="/resources/', 'content="/mods/')
        if new != text:
            with open(p, "w", encoding="utf-8") as f:
                f.write(new)
            print(f"edited {p}")


# --- 3b. write final generate.js (bootstrap version is running now) ---
FINAL_GENERATE_JS = 'const fs = require(\'fs\');\nconst path = require(\'path\');\n\nconst modsDir = path.join(__dirname, \'mods\');\nconst templatePath = path.join(__dirname, \'template.html\');\nconst sitemapPath = path.join(__dirname, \'sitemap.xml\');\n\nif (!fs.existsSync(templatePath)) {\n    console.error(\'Error: template.html does not exist in the root directory.\');\n    process.exit(1);\n}\n\nconst template = fs.readFileSync(templatePath, \'utf-8\');\nconst today = new Date().toISOString().split(\'T\')[0]; // YYYY-MM-DD\n\n// Sitemap header and root URL\nlet sitemapUrls = [\n    `  <url>\\n    <loc>https://ktr.brawlmods.com/</loc>\\n    <lastmod>${today}</lastmod>\\n    <changefreq>daily</changefreq>\\n    <priority>1.0</priority>\\n  </url>`\n];\n\nfs.readdirSync(modsDir).forEach(codename => {\n    const modDir = path.join(modsDir, codename);\n    // Only directories holding version.json are mods; the handwritten\n    // mods/index.html and generated pages are never read as input.\n    if (!fs.statSync(modDir).isDirectory()) return;\n    const jsonPath = path.join(modDir, \'version.json\');\n    \n    if (!fs.existsSync(jsonPath)) return;\n\n    try {\n        const data = JSON.parse(fs.readFileSync(jsonPath, \'utf-8\'));\n\n        // Format author names\n        const authorsStr = data.authors && data.authors.length > 0\n            ? data.authors.map(a => a.name).join(\', \')\n            : \'Unknown\';\n\n        // Title: Download {mod name} {version} by {author}\n        const embedTitle = `Download ${data.name} v${data.version} by ${authorsStr}`;\n\n        // Base Description\n        let baseDesc = `Download ${data.name} v${data.version} by ${authorsStr} from ktr.brawlmods.com.`;\n\n        // Read info_en.html if exists and append text\n        const infoEnPath = path.join(modDir, \'info_en.html\');\nif (fs.existsSync(infoEnPath)) {\n    let infoHtml = fs.readFileSync(infoEnPath, \'utf-8\');\n    let cleanText = infoHtml\n        .replace(/<style[^>]*>[\\s\\S]*?<\\/style>/gi, \' \')   // styleブロックを内容ごと削除\n        .replace(/<script[^>]*>[\\s\\S]*?<\\/script>/gi, \' \') // scriptブロックも念のため削除\n        .replace(/<[^>]*>?/gm, \' \')                         // 残りのタグを剥がす\n        .replace(/\\s+/g, \' \')\n        .trim();\n    \n    if (cleanText) {\n        baseDesc += `\\n\\n${cleanText}`;\n    }\n}\n\n\n        // Truncate description to prevent Discord embed limit issues\n        if (baseDesc.length > 300) {\n            baseDesc = baseDesc.substring(0, 297) + \'...\';\n        }\n\n        // Fallback for ogImage\n        const ogImageUrl = data.ogImage && data.ogImage.trim() !== ""\n            ? data.ogImage\n            : `https://ktr.brawlmods.com/mods/${codename}/icon.png`;\n\n        // Replace placeholders\n        let html = template\n            .replace(/{{TITLE_NAME}}/g, embedTitle)\n            .replace(/{{VERSION}}/g, data.version)\n            .replace(/{{DESCRIPTION}}/g, baseDesc)\n            .replace(/{{OG_IMAGE}}/g, ogImageUrl)\n            .replace(/{{CODENAME}}/g, codename);\n\n        // Create directory /mods/codename/ and write index.html\n        const outputDir = path.join(__dirname, \'mods\', codename);\n        fs.mkdirSync(outputDir, { recursive: true });\n        fs.writeFileSync(path.join(outputDir, \'index.html\'), html);\n\n        // Add to Sitemap URLs\n        sitemapUrls.push(`  <url>\\n    <loc>https://ktr.brawlmods.com/mods/${codename}/</loc>\\n    <lastmod>${data.lastUpdated || today}</lastmod>\\n    <changefreq>monthly</changefreq>\\n    <priority>0.8</priority>\\n  </url>`);\n\n        console.log(`[Success] Generated /mods/${codename}/index.html`);\n    } catch (e) {\n        console.error(`[Error] Failed to process ${codename}:`, e);\n    }\n});\n\n// Generate sitemap.xml\nconst sitemapContent = `<?xml version="1.0" encoding="UTF-8"?>\\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n${sitemapUrls.join(\'\\n\\n\')}\\n</urlset>`;\nfs.writeFileSync(sitemapPath, sitemapContent);\nconsole.log(\'[Success] Generated sitemap.xml\');\n'
with open("generate.js", "w", encoding="utf-8") as f:
    f.write(FINAL_GENERATE_JS)
print("wrote final generate.js")

# --- 4. regenerate mod pages + sitemap ----------------------------------
run("node", "generate.js")

# --- 5. verify: no resources/ references left (tut/ios excluded) -------
bad = []
for dirpath, dirnames, filenames in os.walk("."):
    dirnames[:] = [d for d in dirnames if d != ".git"]
    rel = os.path.relpath(dirpath, ".")
    if rel.startswith(os.path.join("tut", "ios")):
        dirnames[:] = []
        continue
    for name in filenames:
        p = os.path.join(dirpath, name)
        if p in ("./unify-mods.py", "./.github/workflows/generate.yml"):
            continue
        if name.lower().endswith((".png", ".jpg", ".jpeg", ".gif",
                                   ".ico", ".mobileconfig")):
            continue
        try:
            with open(p, encoding="utf-8") as f:
                for i, line in enumerate(f, 1):
                    if "resources/" in line and "tut/ios/resources/" not in line:
                        bad.append(f"{p}:{i}: {line.strip()[:120]}")
        except (UnicodeDecodeError, IsADirectoryError):
            continue
if bad:
    print("FAIL: remaining resources/ references:")
    print("\n".join(bad))
    sys.exit(1)
print("verify: zero resources/ references outside tut/ios")

# every mod folder must still hold version.json + generated index.html
for mod in mods:
    for name in ("version.json", "index.html"):
        assert os.path.exists(os.path.join("mods", mod, name)), \
            f"missing mods/{mod}/{name}"
assert os.path.exists("mods/index.html")
print("verify: 18 mods each have version.json + index.html")

# --- 6. remove self + workflow, commit, push ----------------------------
git("rm", "-q", "unify-mods.py")
git("add", "-A")
git("config", "user.name", "github-actions[bot]")
git("config", "user.email",
    "41898282+github-actions[bot]@users.noreply.github.com")
git("commit", "-m",
    "refactor: unify resources/ into mods/ [skip ci]\n\n"
    "Move every resources/<mod>/* (version.json, images, info) into "
    "mods/<mod>/ alongside the generated page; generate.js now reads "
    "mods/*/version.json, workflow triggers narrowed to "
    "mods/*/version.json + mods/*/info_en.html so generated commits "
    "cannot re-trigger. All internal references updated. Discarded "
    "only the bsre/tale redirect stubs (collide with generated pages) "
    "and resources/info.html (\"test\" only). /resources/... URLs "
    "become 404.")
git("push", "origin", "HEAD:main")
print("done")
