# -*- coding: utf-8 -*-
"""V9 Charm TUI profile cards — SVG engine.

Glyphs are converted from JetBrains Mono (variable TTF) to SVG paths and cached,
so every card renders identically on any machine without loading web fonts.
"""
from __future__ import annotations

import json
from pathlib import Path
from xml.sax.saxutils import escape

FONT_PATH = Path(__file__).resolve().parent / "fonts" / "JetBrainsMono-Variable.ttf"

DARK = dict(
    bg="#141218", surface="#111015", surfaceRaised="#1C1922", bgAlt="#0F0D13",
    border="#352F40", borderSoft="#2A2533", borderStrong="#55496B",
    text="#E4DFEC", textSecondary="#B4ACC1", textMuted="#867E94",
    accent="#D896FF", accentHover="#E9BCFF", success="#7FD4B8",
    warning="#FFC46B", danger="#FF6B8B",
)
LIGHT = dict(
    bg="#F4F1F8", surface="#FCFBFE", surfaceRaised="#E2DDEB", bgAlt="#EBE7F2",
    border="#D5CFE0", borderSoft="#E4E0EC", borderStrong="#A99DBC",
    text="#1C1922", textSecondary="#474156", textMuted="#665E77",
    accent="#6E2FA8", accentHover="#5C2591", success="#15705A",
    warning="#7A5200", danger="#A8233C",
)
THEMES = {"dark": DARK, "light": LIGHT}


def fmt(v) -> str:
    if isinstance(v, int):
        return str(v)
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


class GlyphStore:
    """Lazy glyph-outline cache: weight -> {char: (path_d, advance)}."""

    def __init__(self, cache_dir: Path, font_path: Path = FONT_PATH):
        self.cache_dir = Path(cache_dir)
        self.font_path = Path(font_path)
        self._cache: dict[int, dict[str, tuple[str, int]]] = {}

    def _load(self, weight: int) -> dict[str, tuple[str, int]]:
        if weight in self._cache:
            return self._cache[weight]
        p = self.cache_dir / f"w{weight}.json"
        raw = json.loads(p.read_text("utf-8")) if p.exists() else {}
        self._cache[weight] = {k: (v[0], v[1]) for k, v in raw.items()}
        return self._cache[weight]

    def ensure(self, weight: int, text: str) -> dict[str, tuple[str, int]]:
        cur = self._load(weight)
        missing = sorted({c for c in text if c != " " and c not in cur})
        if not missing:
            return cur
        from fontTools.pens.svgPathPen import SVGPathPen
        from fontTools.ttLib import TTFont
        from fontTools.varLib.instancer import instantiateVariableFont

        font = TTFont(str(self.font_path))
        inst = instantiateVariableFont(font, {"wght": weight})
        glyph_set = inst.getGlyphSet()
        cmap = inst.getBestCmap()
        for ch in missing:
            name = cmap.get(ord(ch))
            if name is None:
                raise KeyError(f"JetBrains Mono has no glyph for {ch!r} (U+{ord(ch):04X})")
            pen = SVGPathPen(glyph_set, ntos=lambda v: str(int(round(v))))
            glyph_set[name].draw(pen)
            cur[ch] = (pen.getCommands(), int(glyph_set[name].width))
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        payload = {k: [v[0], v[1]] for k, v in sorted(cur.items())}
        (self.cache_dir / f"w{weight}.json").write_text(
            json.dumps(payload, ensure_ascii=False, separators=(",", ":")), "utf-8"
        )
        return cur


class Card:
    """One self-contained SVG card."""

    def __init__(self, w: float, h: float, theme: str, store: GlyphStore, title: str = ""):
        self.w, self.h = w, h
        self.t = THEMES[theme]
        self.theme = theme
        self.store = store
        self.title = title
        self.parts: list[str] = []
        self.defs: dict[str, str] = {}
        self.extra_defs: list[str] = []
        self.css: list[str] = []

    # -- primitives ---------------------------------------------------------
    def col(self, name: str) -> str:
        return self.t.get(name, name)

    def add(self, s: str) -> None:
        self.parts.append(s)

    def rect(self, x, y, w, h, fill="none", stroke=None, sw=1, cls=None, opacity=None, extra=""):
        a = f'x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{fmt(h)}" fill="{self.col(fill)}"'
        if stroke:
            a += f' stroke="{self.col(stroke)}" stroke-width="{fmt(sw)}"'
        if cls:
            a += f' class="{cls}"'
        if opacity is not None:
            a += f' opacity="{fmt(opacity)}"'
        if extra:
            a += " " + extra
        self.add(f"<rect {a}/>")

    def line(self, x1, y1, x2, y2, stroke="border", sw=1, cls=None, extra=""):
        a = (f'x1="{fmt(x1)}" y1="{fmt(y1)}" x2="{fmt(x2)}" y2="{fmt(y2)}" '
             f'stroke="{self.col(stroke)}" stroke-width="{fmt(sw)}"')
        if cls:
            a += f' class="{cls}"'
        if extra:
            a += " " + extra
        self.add(f"<line {a}/>")

    # -- text as paths ------------------------------------------------------
    def measure(self, runs, size, ls=0.0, default_weight=400) -> float:
        total = 0.0
        for run in runs:
            s, _c = run[0], run[1]
            weight = run[2] if len(run) > 2 else default_weight
            glyphs = self.store.ensure(weight, s)
            k = size / 1000.0
            for ch in s:
                entry = glyphs.get(ch)
                adv = entry[1] if entry else 600
                total += adv * k + ls
        return total

    def text(self, x, y, runs, size, weight=400, fill="text", ls=0.0, anchor="start",
             cls=None, opacity=None):
        """Draw a run (or list of runs) of monospace text. Runs: (str, color[, weight])."""
        if isinstance(runs, str):
            runs = [(runs, fill)]
        norm = []
        for run in runs:
            s, color = run[0], run[1]
            w = run[2] if len(run) > 2 else weight
            norm.append((s, color, w))
        total = self.measure(norm, size, ls, weight)
        if anchor == "end":
            x -= total
        elif anchor == "middle":
            x -= total / 2
        k = size / 1000.0
        ls_units = ls / k if ls else 0.0
        out = []
        for s, color, w in norm:
            glyphs = self.store.ensure(w, s)
            uses = []
            cx = 0.0
            for ch in s:
                entry = glyphs.get(ch)
                adv = entry[1] if entry else 600
                if entry and entry[0]:
                    gid = f"g{w}-{ord(ch):x}"
                    self.defs[gid] = entry[0]
                    uses.append(f'<use href="#{gid}" x="{fmt(cx)}"/>')
                cx += adv + ls_units
            if uses:
                out.append(
                    f'<g transform="translate({fmt(x)} {fmt(y)}) scale({k:.5f} {-k:.5f})" '
                    f'fill="{self.col(color)}">' + "".join(uses) + "</g>"
                )
            x += cx * k
        style = []
        if cls:
            style.append(f'class="{cls}"')
        if opacity is not None:
            style.append(f'opacity="{fmt(opacity)}"')
        wrapped = "".join(out)
        if style:
            wrapped = f'<g {" ".join(style)}>{wrapped}</g>'
        self.add(wrapped)
        return total

    # -- misc ---------------------------------------------------------------
    def clip(self, cid: str, x, y, w, h, cls=None) -> str:
        c = f' class="{cls}"' if cls else ""
        self.extra_defs.append(
            f'<clipPath id="{cid}"><rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" '
            f'height="{fmt(h)}"{c}/></clipPath>'
        )
        return cid

    def raw_def(self, s: str) -> None:
        self.extra_defs.append(s)

    def render(self) -> str:
        style = "\n".join(self.css)
        defs = "".join(f'<path id="{gid}" d="{d}"/>' for gid, d in sorted(self.defs.items()))
        defs += "".join(self.extra_defs)
        label = escape(self.title, {'"': "&quot;"})
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{fmt(self.w)}" height="{fmt(self.h)}" '
            f'viewBox="0 0 {fmt(self.w)} {fmt(self.h)}" role="img" aria-label="{label}">\n'
            + (f"<style>{style}</style>\n" if style else "")
            + f"<defs>{defs}</defs>\n"
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )


def wrap_text(s: str, size: float, max_width: float, ls: float = 0.0) -> list[str]:
    """Greedy word wrap for monospace text (advance 0.6em)."""
    cw = size * 0.6 + ls
    per_line = max(1, int((max_width + 1e-6) // cw))
    lines: list[str] = []
    cur = ""
    for word in s.split(" "):
        cand = word if not cur else cur + " " + word
        if len(cand) <= per_line:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def wrap_runs(runs, size: float, max_width: float, ls: float = 0.0, default_weight: int = 400):
    """Word-wrap colored runs. Returns list of lines; each line is a list of (text, color, weight)."""
    cw = size * 0.6 + ls
    per_line = max(1, int((max_width + 1e-6) // cw))
    tokens = []
    for r in runs:
        s, color = r[0], r[1]
        w = r[2] if len(r) > 2 else default_weight
        for word in s.split(" "):
            if word:
                tokens.append((word, color, w))
    lines, cur, length = [], [], 0
    for tok in tokens:
        add = len(tok[0]) + (1 if cur else 0)
        if cur and length + add > per_line:
            lines.append(cur)
            cur, length = [], 0
            add = len(tok[0])
        cur.append(tok)
        length += add
    if cur:
        lines.append(cur)
    out = []
    for line in lines:
        merged = []
        last = len(line) - 1
        for idx, (word, color, w) in enumerate(line):
            text = word + (" " if idx < last else "")
            if merged and merged[-1][1] == color and merged[-1][2] == w:
                merged[-1] = (merged[-1][0] + text, color, w)
            else:
                merged.append((text, color, w))
        if merged:
            merged[-1] = (merged[-1][0].rstrip(" "), merged[-1][1], merged[-1][2])
        out.append(merged)
    return out
