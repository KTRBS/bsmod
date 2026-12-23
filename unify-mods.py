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


# --- 1. discard the three colliding/stub files -------------------------
for p in ("resources/bsre/index.html", "resources/tale/index.html",
          "resources/info.html"):
    git("rm", "-q", p)

# --- 2. move every remaining resources/<mod>/* into mods/<mod>/ --------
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
os.rmdir("resources")  # fails loudly if anything was left behind
print(f"moved {moved} files from resources/ to mods/")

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
    ("generate.js", [
        ("const resourcesDir = path.join(__dirname, 'resources');",
         "const modsDir = path.join(__dirname, 'mods');"),
        ("fs.readdirSync(resourcesDir).forEach(codename => {\n"
         "    const modDir = path.join(resourcesDir, codename);",
         "fs.readdirSync(modsDir).forEach(codename => {\n"
         "    const modDir = path.join(modsDir, codename);\n"
         "    // Only directories holding version.json are mods; the\n"
         "    // handwritten mods/index.html and generated pages are\n"
         "    // never read as input.\n"
         "    if (!fs.statSync(modDir).isDirectory()) return;"),
        ("`https://ktr.brawlmods.com/resources/${codename}/icon.png`",
         "`https://ktr.brawlmods.com/mods/${codename}/icon.png`"),
    ]),
    (".github/workflows/generate.yml", [
        ("      - 'resources/**'\n",
         "      - 'mods/*/version.json'\n"
         "      - 'mods/*/info_en.html'\n"),
    ]),
    ("README.md", [
        ("1. `resources/<mod名>/version.json`",
         "1. `mods/<mod名>/version.json`"),
        ("つまり通常の更新で触るのは `resources/` だけです。",
         "つまり通常の更新で触るのは `mods/<mod名>/` だけです。\n"
         "（2026-12-24に `resources/` を `mods/` へ一本化済み）"),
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
    ]),
]

for path, pairs in EDITS:
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for old, new in pairs:
        if old not in text:
            sys.exit(f"FAIL: {old!r} not found in {path}")
        text = text.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"edited {path}")

# ogImage absolute URLs inside moved version.json files + tale info page
for mod in mods:
    for name in ("version.json", "info_en.html"):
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
        if p in ("./unify-mods.py", "./.github/workflows/unify.yml"):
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
git("rm", "-q", "unify-mods.py", ".github/workflows/unify.yml")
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
