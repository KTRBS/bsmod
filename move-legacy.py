#!/usr/bin/env python3
"""One-shot: move 9-month-untouched root HTML (april/kazare/tale,
last touched 2026-03-31) into legacy/, fixing dependencies."""
import os, subprocess, sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))
def git(*a):
    print("+ git", *a, flush=True); subprocess.run(["git",*a], check=True)
for name in ("april.html", "kazare.html", "tale.html"):
    assert not os.path.exists(os.path.join("legacy", name)), name
    git("mv", name, os.path.join("legacy", name))
EDITS = [
    ("legacy/kazare.html", [
        ("https://KTRBS.github.io/bsmod/kazare.html",
         "https://ktr.brawlmods.com/legacy/kazare.html"),
    ]),
    ("mods/kazare/version.json", [
        ("https://ktr.brawlmods.com/april.html",
         "https://ktr.brawlmods.com/legacy/april.html"),
    ]),
    ("README.md", [
        ("| `kazare.html` / `kazare/` | Kazare関連ページとデータ |",
         "| `kazare/` | Kazare関連データ（旧 `kazare.html` は `legacy/` へ移動済み） |"),
        ("| `p.html` / `tale.html` / `april.html` | 個別ページ |",
         "| `p.html` | 個別ページ（旧 `tale.html` / `april.html` は `legacy/` へ移動済み） |"),
    ]),
]
for path, pairs in EDITS:
    text = open(path, encoding="utf-8").read()
    for old, new in pairs:
        if old not in text: sys.exit(f"FAIL {old!r} not in {path}")
        text = text.replace(old, new)
    open(path, "w", encoding="utf-8").write(text)
    print("edited", path)
# kazare/tale deps were made absolute (/mods/...) during unification;
# their ../index.html back-link becomes correct from legacy/.
for name in ("kazare.html", "tale.html"):
    text = open(os.path.join("legacy", name), encoding="utf-8").read()
    assert "resources/" not in text, name
    assert "/mods/" in text, name
FINAL_GENERATE_JS = 'const fs = require(\'fs\');\nconst path = require(\'path\');\n\nconst modsDir = path.join(__dirname, \'mods\');\nconst templatePath = path.join(__dirname, \'template.html\');\nconst sitemapPath = path.join(__dirname, \'sitemap.xml\');\n\nif (!fs.existsSync(templatePath)) {\n    console.error(\'Error: template.html does not exist in the root directory.\');\n    process.exit(1);\n}\n\nconst template = fs.readFileSync(templatePath, \'utf-8\');\nconst today = new Date().toISOString().split(\'T\')[0]; // YYYY-MM-DD\n\n// Sitemap header and root URL\nlet sitemapUrls = [\n    `  <url>\\n    <loc>https://ktr.brawlmods.com/</loc>\\n    <lastmod>${today}</lastmod>\\n    <changefreq>daily</changefreq>\\n    <priority>1.0</priority>\\n  </url>`\n];\n\nfs.readdirSync(modsDir).forEach(codename => {\n    const modDir = path.join(modsDir, codename);\n    // Only directories holding version.json are mods; the handwritten\n    // mods/index.html and generated pages are never read as input.\n    if (!fs.statSync(modDir).isDirectory()) return;\n    const jsonPath = path.join(modDir, \'version.json\');\n    \n    if (!fs.existsSync(jsonPath)) return;\n\n    try {\n        const data = JSON.parse(fs.readFileSync(jsonPath, \'utf-8\'));\n\n        // Format author names\n        const authorsStr = data.authors && data.authors.length > 0\n            ? data.authors.map(a => a.name).join(\', \')\n            : \'Unknown\';\n\n        // Title: Download {mod name} {version} by {author}\n        const embedTitle = `Download ${data.name} v${data.version} by ${authorsStr}`;\n\n        // Base Description\n        let baseDesc = `Download ${data.name} v${data.version} by ${authorsStr} from ktr.brawlmods.com.`;\n\n        // Read info_en.html if exists and append text\n        const infoEnPath = path.join(modDir, \'info_en.html\');\nif (fs.existsSync(infoEnPath)) {\n    let infoHtml = fs.readFileSync(infoEnPath, \'utf-8\');\n    let cleanText = infoHtml\n        .replace(/<style[^>]*>[\\s\\S]*?<\\/style>/gi, \' \')   // styleブロックを内容ごと削除\n        .replace(/<script[^>]*>[\\s\\S]*?<\\/script>/gi, \' \') // scriptブロックも念のため削除\n        .replace(/<[^>]*>?/gm, \' \')                         // 残りのタグを剥がす\n        .replace(/\\s+/g, \' \')\n        .trim();\n    \n    if (cleanText) {\n        baseDesc += `\\n\\n${cleanText}`;\n    }\n}\n\n\n        // Truncate description to prevent Discord embed limit issues\n        if (baseDesc.length > 300) {\n            baseDesc = baseDesc.substring(0, 297) + \'...\';\n        }\n\n        // Fallback for ogImage\n        const ogImageUrl = data.ogImage && data.ogImage.trim() !== ""\n            ? data.ogImage\n            : `https://ktr.brawlmods.com/mods/${codename}/icon.png`;\n\n        // Replace placeholders\n        let html = template\n            .replace(/{{TITLE_NAME}}/g, embedTitle)\n            .replace(/{{VERSION}}/g, data.version)\n            .replace(/{{DESCRIPTION}}/g, baseDesc)\n            .replace(/{{OG_IMAGE}}/g, ogImageUrl)\n            .replace(/{{CODENAME}}/g, codename);\n\n        // Create directory /mods/codename/ and write index.html\n        const outputDir = path.join(__dirname, \'mods\', codename);\n        fs.mkdirSync(outputDir, { recursive: true });\n        fs.writeFileSync(path.join(outputDir, \'index.html\'), html);\n\n        // Add to Sitemap URLs\n        sitemapUrls.push(`  <url>\\n    <loc>https://ktr.brawlmods.com/mods/${codename}/</loc>\\n    <lastmod>${data.lastUpdated || today}</lastmod>\\n    <changefreq>monthly</changefreq>\\n    <priority>0.8</priority>\\n  </url>`);\n\n        console.log(`[Success] Generated /mods/${codename}/index.html`);\n    } catch (e) {\n        console.error(`[Error] Failed to process ${codename}:`, e);\n    }\n});\n\n// Generate sitemap.xml\nconst sitemapContent = `<?xml version="1.0" encoding="UTF-8"?>\\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\\n${sitemapUrls.join(\'\\n\\n\')}\\n</urlset>`;\nfs.writeFileSync(sitemapPath, sitemapContent);\nconsole.log(\'[Success] Generated sitemap.xml\');\n'
open("generate.js", "w", encoding="utf-8").write(FINAL_GENERATE_JS)
subprocess.run(["node", "generate.js"], check=True)
git("rm", "-q", "move-legacy.py")
git("add", "-A")
git("config", "user.name", "github-actions[bot]")
git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")
git("commit", "-m", "refactor: move april/kazare/tale.html (untouched since 2026-03-31) into legacy/ [skip ci]\n\nDependencies already absolute (/mods/...) from unification; back-link ../index.html is correct from legacy/. kazare og:url and mods/kazare/version.json downloadUrl updated to /legacy/ paths. Root URLs /april.html /kazare.html /tale.html become 404.")
git("push", "origin", "HEAD:main")
print("done")
