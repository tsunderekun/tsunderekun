# -*- coding: utf-8 -*-
"""Build the V9 Charm TUI profile: hashed SVG cards in assets/ + README.md.

Usage:
    python .profile/build.py            # README.md + assets/
    python .profile/build.py --preview  # also preview/index.html (local GitHub-like page)
"""
from __future__ import annotations

import hashlib
import html
import re
import shutil
import sys
from pathlib import Path

import cards
from content import (PROJECTS, STACK, HUB, HUB_INTRO, WHOAMI_LINES, RU_SUMMARY, NOTE, BADGES)
from engine import GlyphStore

GEN = Path(__file__).resolve().parent
ROOT = GEN.parent
ASSETS = ROOT / "assets"
GLYPHS = GEN / ".glyphs"
PREVIEW = ROOT / "preview"

MOBILE = "(max-width: 600px)"


def slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def build_assets(store: GlyphStore) -> tuple[dict, dict]:
    """Render every card in memory. Returns (meta for README, canonical name -> svg text)."""
    rendered: dict[str, str] = {}

    def emit(name: str, card) -> None:
        rendered[name] = card.render()

    meta = {"badges": [], "projects": [], "hub": []}
    for b in BADGES:
        emit(b["file"], cards.badge(store, b["label"]))
        meta["badges"].append(b)

    # hero / whoami / stack / russian / footer: dark, light, mobile-dark, mobile-light
    for base, fn in (("hero", cards.hero), ("whoami", cards.whoami_card), ("stack", cards.stack_card),
                     ("russian", cards.russian_card), ("footer", cards.footer)):
        for theme in ("dark", "light"):
            emit(f"{base}-{theme}.svg", fn(store, theme, mobile=False))
            emit(f"{base}-mobile-{theme}.svg", fn(store, theme, mobile=True))

    # project cards
    for _cat, items in PROJECTS:
        for p in items:
            slug = slugify(p["name"])
            files = {}
            for theme in ("dark", "light"):
                cd = cards.project_card(store, theme, p, mobile=False)
                cm = cards.project_card(store, theme, p, mobile=True)
                emit(f"project-{slug}-{theme}.svg", cd)
                emit(f"project-{slug}-mobile-{theme}.svg", cm)
                files[theme] = (f"assets/project-{slug}-{theme}.svg", cd.w, cd.h)
                files["mobile-" + theme] = (f"assets/project-{slug}-mobile-{theme}.svg", cm.w, cm.h)
            meta["projects"].append(dict(p, slug=slug, files=files,
                                         url=f"https://github.com/tsunderekun/{p['name']}",
                                         alt=f"{p['name']} — {p['desc']}"))

    # hub rows
    for h in HUB:
        slug = slugify(h["title"])
        files = {}
        for theme in ("dark", "light"):
            cd = cards.hub_card(store, theme, h, mobile=False)
            cm = cards.hub_card(store, theme, h, mobile=True)
            emit(f"hub-{slug}-{theme}.svg", cd)
            emit(f"hub-{slug}-mobile-{theme}.svg", cm)
            files[theme] = (f"assets/hub-{slug}-{theme}.svg", cd.w, cd.h)
            files["mobile-" + theme] = (f"assets/hub-{slug}-mobile-{theme}.svg", cm.w, cm.h)
        meta["hub"].append(dict(h, slug=slug, files=files, alt=f"{h['title']} — {h['desc']}"))
    return meta, rendered


def write_hashed(rendered: dict[str, str]) -> dict[str, str]:
    """Write assets/<stem>-<sha256[:12]>.svg; returns canonical name -> hashed name (cache-busting)."""
    mapping: dict[str, str] = {}
    if ASSETS.exists():
        shutil.rmtree(ASSETS)
    ASSETS.mkdir(parents=True)
    for canonical, content in rendered.items():
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()[:12]
        out = f"{canonical[:-4]}-{digest}.svg"
        mapping[canonical] = out
        (ASSETS / out).write_text(content, encoding="utf-8", newline="\n")
    return mapping


def apply_hashes(text: str, mapping: dict[str, str]) -> str:
    def repl(m):
        name = m.group(1)
        if name not in mapping:
            raise KeyError(f"unknown asset in markup: {name}")
        return "assets/" + mapping[name]
    return re.sub(r"assets/([A-Za-z0-9_.-]+\.svg)", repl, text)


def responsive(meta, base, alt, width_attr="100%") -> str:
    files = {
        "dark": f"assets/{base}-dark.svg",
        "light": f"assets/{base}-light.svg",
        "mobile-dark": f"assets/{base}-mobile-dark.svg",
        "mobile-light": f"assets/{base}-mobile-light.svg",
    }
    out = ["<picture>"]
    for key, media in (("mobile-dark", f"{MOBILE} and (prefers-color-scheme: dark)"),
                       ("mobile-light", f"{MOBILE} and (prefers-color-scheme: light)"),
                       ("dark", "(prefers-color-scheme: dark)"),
                       ("light", "(prefers-color-scheme: light)")):
        out.append(f'  <source media="{media}" srcset="{files[key]}">')
    a = html.escape(alt, quote=True)
    out.append(f'  <img src="{files["dark"]}" alt="{a}" width="{width_attr}">')
    out.append("</picture>")
    return "\n".join(out)


def card_picture_html(entry) -> str:
    f = entry["files"]
    parts = ["<picture>"]
    for key, media in (("mobile-dark", f"{MOBILE} and (prefers-color-scheme: dark)"),
                       ("mobile-light", f"{MOBILE} and (prefers-color-scheme: light)"),
                       ("dark", "(prefers-color-scheme: dark)"),
                       ("light", "(prefers-color-scheme: light)")):
        parts.append(f'<source media="{media}" srcset="{f[key][0]}">')
    w, h = f["dark"][1], f["dark"][2]
    parts.append(f'<img src="{f["dark"][0]}" alt="{html.escape(entry["alt"], quote=True)}" width="{w:g}" height="{h:g}">')
    parts.append("</picture>")
    return f'<a href="{entry["url"]}">{"".join(parts)}</a>'


def group_into_rows(items):
    rows, cur = [], []
    for it in items:
        cur.append(it)
        if len(cur) == 2:
            rows.append(cur)
            cur = []
    if cur:
        rows.append(cur)
    return rows


def stack_alt() -> str:
    return "Stack: " + "; ".join(f"{label}: " + ", ".join(chips) for label, chips in STACK)


def whoami_alt() -> str:
    return " ".join(WHOAMI_LINES) + " " + NOTE


# --------------------------------------------------------------------------
# README markdown
# --------------------------------------------------------------------------
def build_readme(meta) -> str:
    md: list[str] = []
    md.append(responsive(meta, "hero", "Kunetsky (tsunderekun) — V9 Charm TUI profile"))
    md.append("")
    md.append("<p>")
    lines = []
    for b in meta["badges"]:
        lines.append(f'  <a href="{b["url"]}"><img src="assets/{b["file"]}" alt="{b["alt"]}" height="30"></a>')
    md.append("&nbsp;\n".join(lines))
    md.append("</p>")
    md.append("")
    md.append("## whoami")
    md.append("")
    md.append(responsive(meta, "whoami", whoami_alt()))
    md.append("")
    md.append("## stack")
    md.append("")
    md.append(responsive(meta, "stack", stack_alt()))
    md.append("")
    md.append("## projects")
    md.append("")
    idx = 0
    for cat, items in PROJECTS:
        md.append(f"### {cat}")
        md.append("")
        group = meta["projects"][idx:idx + len(items)]
        idx += len(items)
        for row in group_into_rows(group):
            md.append("<p>")
            md.append("&nbsp;\n".join(card_picture_html(e) for e in row))
            md.append("</p>")
            md.append("")
    md.append("## hub")
    md.append("")
    md.append(HUB_INTRO)
    md.append("")
    for h in meta["hub"]:
        md.append("<p>")
        md.append(card_picture_html(h))
        md.append("</p>")
        md.append("")
    md.append("## по-русски")
    md.append("")
    md.append(responsive(meta, "russian", RU_SUMMARY))
    md.append("")
    md.append(responsive(meta, "footer", "V9 Charm TUI · тема: Лаванда · kunetska.com · telegram"))
    md.append("")
    return "\n".join(md)


# --------------------------------------------------------------------------
# Local preview (GitHub-like rendering)
# --------------------------------------------------------------------------
PREVIEW_CSS = r"""
:root{
  --bg:#ffffff; --fg:#1f2328; --muted:#59636e; --border:#d1d9e0; --link:#0969da;
  --code-bg:rgba(175,184,193,.2); --pre-bg:#f6f8fa; --h-border:#d1d9e0;
}
@media (prefers-color-scheme: dark){
  :root{ --bg:#0d1117; --fg:#e6edf3; --muted:#9198a1; --border:#3d444d; --link:#4493f8;
    --code-bg:rgba(101,108,118,.3); --pre-bg:#151b23; --h-border:#3d444d; }
}
*{box-sizing:border-box}
html,body{margin:0;padding:0;background:var(--bg);color:var(--fg);
  font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;
  font-size:16px;line-height:1.5;-webkit-text-size-adjust:100%}
article{max-width:838px;margin:0 auto;padding:24px 0 40px}
@media (max-width:920px){ article{padding:16px 33px 32px} }
h2{font-size:1.5em;font-weight:600;line-height:1.25;margin:24px 0 16px;padding-bottom:.3em;border-bottom:1px solid var(--h-border)}
h3{font-size:1.25em;font-weight:600;line-height:1.25;margin:24px 0 16px}
p{margin:0 0 16px}
a{color:var(--link);text-decoration:none}
a:hover{text-decoration:underline}
img{max-width:100%;height:auto;vertical-align:middle;border-style:none}
code{font-family:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace;
  font-size:85%;background:var(--code-bg);border-radius:6px;padding:.2em .4em}
pre{background:var(--pre-bg);border-radius:6px;padding:16px;overflow:auto;margin:0 0 16px;line-height:1.45}
pre code{background:transparent;padding:0;border-radius:0;font-size:85%;white-space:pre}
"""


def build_preview(meta) -> str:
    out: list[str] = []
    out.append(f'<p>{responsive(meta, "hero", "Kunetsky (tsunderekun) — V9 Charm TUI profile").replace(chr(10), "")}</p>')
    badges = [f'<a href="{b["url"]}"><img src="assets/{b["file"]}" alt="{b["alt"]}" height="30"></a>' for b in meta["badges"]]
    out.append("<p>" + "&nbsp;\n".join(badges) + "</p>")
    out.append("<h2>whoami</h2>")
    out.append(f'<p>{responsive(meta, "whoami", whoami_alt()).replace(chr(10), "")}</p>')
    out.append("<h2>stack</h2>")
    out.append(f'<p>{responsive(meta, "stack", stack_alt()).replace(chr(10), "")}</p>')
    out.append("<h2>projects</h2>")
    idx = 0
    for cat, items in PROJECTS:
        out.append(f"<h3>{html.escape(cat)}</h3>")
        group = meta["projects"][idx:idx + len(items)]
        idx += len(items)
        for row in group_into_rows(group):
            out.append("<p>" + "&nbsp;\n".join(card_picture_html(e) for e in row) + "</p>")
    out.append("<h2>hub</h2>")
    out.append(f"<p>{html.escape(HUB_INTRO)}</p>")
    for h in meta["hub"]:
        out.append("<p>" + card_picture_html(h) + "</p>")
    out.append("<h2>по-русски</h2>")
    out.append(f'<p>{responsive(meta, "russian", RU_SUMMARY).replace(chr(10), "")}</p>')
    out.append(f'<p>{responsive(meta, "footer", "V9 Charm TUI · тема: Лаванда · kunetska.com · telegram").replace(chr(10), "")}</p>')
    body = "\n".join(out)
    return body


def write_preview(body: str) -> None:
    PREVIEW.mkdir(exist_ok=True)
    page = (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>V9 profile — local preview</title>\n<style>{PREVIEW_CSS}</style>\n</head>\n<body>\n<article>\n"
        + body + "\n</article>\n</body>\n</html>\n"
    )
    (PREVIEW / "index.html").write_text(page, encoding="utf-8", newline="\n")


def main() -> None:
    preview_flag = "--preview" in sys.argv[1:]
    store = GlyphStore(GLYPHS)
    meta, rendered = build_assets(store)
    mapping = write_hashed(rendered)

    readme = apply_hashes(build_readme(meta), mapping)
    (ROOT / "README.md").write_text(readme, encoding="utf-8", newline="\n")

    # sanity: every asset referenced by README exists, and nothing unhashed slipped through
    refs = re.findall(r'(?:src|srcset)="(assets/[^"]+)"', readme)
    missing = [r for r in refs if not (ROOT / r).exists()]
    unused = sorted(set(f"assets/{n}" for n in mapping.values()) - set(refs))
    if missing:
        raise SystemExit(f"README references missing assets: {missing}")
    if unused:
        raise SystemExit(f"unreferenced assets: {unused}")

    if preview_flag:
        body = apply_hashes(build_preview(meta), mapping)
        body = body.replace('srcset="assets/', 'srcset="../assets/').replace('src="assets/', 'src="../assets/')
        write_preview(body)

    files = sorted(ASSETS.glob("*.svg"))
    total = sum(f.stat().st_size for f in files)
    print(f"rendered {len(files)} SVG cards, {total / 1024:.1f} KB total; README.md {len(readme.encode('utf-8'))} bytes; {len(refs)} asset refs")


if __name__ == "__main__":
    main()
