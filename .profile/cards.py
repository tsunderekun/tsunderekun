# -*- coding: utf-8 -*-
"""V9 Charm TUI profile cards (SVG builders)."""
from __future__ import annotations

from engine import Card, GlyphStore, wrap_text, wrap_runs
from content import (HERO, STACK, PROJECTS, HUB, WHAT_I_DO, WHOAMI_LINES, NOTE, RU_SUMMARY)


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def _runs_width(c: Card, runs, size, ls=0.0, weight=400):
    norm = [(r[0], r[1], r[2] if len(r) > 2 else weight) for r in runs]
    return c.measure(norm, size, ls, weight)


def _filler(c: Card, left_text_end, right_text_start, y):
    x1, x2 = left_text_end + 10, right_text_start - 10
    if x2 - x1 > 12:
        c.line(x1, y, x2, y, stroke="border", sw=1)


def _title_bar(c: Card, x0, x1, y_top, height, size, left_runs, right_text=None, filler=True):
    """TUI window title strip: raised bg, bottom 1px border, left runs, optional right text."""
    c.rect(x0, y_top, x1 - x0, height, fill="surfaceRaised")
    c.line(x0, y_top + height + 0.5, x1, y_top + height + 0.5, stroke="border")
    baseline = y_top + height / 2 + size * 0.365
    left_end = x0 + 12 + c.text(x0 + 12, baseline, left_runs, size)
    if right_text:
        rw = _runs_width(c, [(right_text, "textSecondary")], size)
        c.text(x1 - 12, baseline, [(right_text, "textSecondary")], size, anchor="end")
        if filler:
            _filler(c, left_end, x1 - 12 - rw, y_top + height / 2 + 0.5)
    return y_top + height + 1  # y of content start (after the border line)


# --------------------------------------------------------------------------
# badges
# --------------------------------------------------------------------------
def badge(store: GlyphStore, label: str) -> Card:
    size = 15.0
    runs = [("[>]", "accent", 600), (" " + label, "text", 600)]
    tmp = Card(10, 36, "dark", store)
    width = int(round(_runs_width(tmp, runs, size) + 28))
    c = Card(width, 36, "dark", store, title=label)
    c.t.update(surfaceRaised="#1C1922", border="#352F40", text="#E4DFEC", accent="#D896FF")
    c.rect(0.5, 0.5, width - 1, 35, fill="surfaceRaised", stroke="border")
    c.text(14, 23.5, runs, size)
    return c


# --------------------------------------------------------------------------
# typing terminal (hero)
# --------------------------------------------------------------------------
CYCLE_MS = 20000


def _typing_terminal(c: Card, x0, y_top, w, h, lines, size, step, first_baseline, pad_x=14, n_chars=None):
    """Flat panel with a looping typewriter sequence (CSS only, static fallback = full text)."""
    c.rect(x0 + 0.5, y_top + 0.5, w - 1, h - 1, fill="bgAlt", stroke="border")
    tx = x0 + pad_x
    T = CYCLE_MS
    # timeline
    pauses = [400, 300, 500, 300, 500, 300, 300]
    t = 0
    spans = []
    for i, ln in enumerate(lines):
        t += pauses[i]
        start = t
        dur = int(len(ln["plain"]) * ln["speed"])
        t += dur
        spans.append((start, t, dur))
    clips, css_terms, cursor_stops = [], [], []
    last_dy = (len(lines) - 1) * step
    last_w = _runs_width(c, lines[-1]["runs"], size)
    cursor_y0 = first_baseline - size * 0.82
    # base position = end of the last line (static / no-animation fallback)
    for i, (ln, (start, end, dur)) in enumerate(zip(lines, spans)):
        baseline = first_baseline + i * step
        full_w = _runs_width(c, ln["runs"], size)
        n = len(ln["plain"])
        cid = f"cl{i}"
        c.clip(cid, tx, round(baseline - size * 0.95, 1), round(full_w + 1, 1), round(size * 1.25, 1), cls=f"t{i}")
        s_pct = start / T * 100
        e_pct = end / T * 100
        c.css.append(
            f"@keyframes t{i}{{0%,{s_pct:.3f}%{{width:0px;animation-timing-function:steps({n},end)}}"
            f"{e_pct:.3f}%,100%{{width:{full_w + 1:.2f}px}}}}"
            f".t{i}{{animation:t{i} {T}ms linear infinite both}}"
        )
        css_terms.append(f".t{i}")
        c.add(f'<g clip-path="url(#{cid})">')
        c.text(tx, baseline, ln["runs"], size)
        c.add("</g>")
        dy = i * step - last_dy
        if i == 0:
            cursor_stops.append(f"0%,{s_pct:.3f}%{{transform:translate({-last_w:.2f}px,{dy:.2f}px);animation-timing-function:steps({n},end)}}")
        else:
            cursor_stops.append(f"{s_pct:.3f}%{{transform:translate({-last_w:.2f}px,{dy:.2f}px);animation-timing-function:steps({n},end)}}")
        cursor_stops.append(f"{e_pct:.3f}%{{transform:translate({full_w - last_w:.2f}px,{dy:.2f}px);animation-timing-function:linear}}")
    cursor_stops.append("100%{transform:translate(0px,0px)}")
    c.css.append("@keyframes cpos{" + "".join(cursor_stops) + "}")
    c.css.append(f".cpos{{animation:cpos {T}ms linear infinite both}}")
    c.css.append("@keyframes cblink{0%,49%{opacity:1}50%,100%{opacity:0}}")
    c.css.append(".cblink{animation:cblink 1.05s steps(1,end) infinite}")
    c.css.append("@media (prefers-reduced-motion:reduce){" + ",".join(css_terms + [".cpos", ".cblink"]) + "{animation:none!important}}")
    c.add(
        f'<g class="cpos"><rect class="cblink" x="{tx + last_w:.2f}" y="{cursor_y0 + last_dy:.2f}" '
        f'width="{size * 0.52:.2f}" height="{size * 1.12:.2f}" fill="{c.col("accent")}"/></g>'
    )


def hero_terminal_lines():
    return [
        dict(plain="$ whoami", speed=90, runs=[("$", "accent", 600), (" whoami", "textSecondary", 500)]),
        dict(plain="kunetsky // dev", speed=55, runs=[("kunetsky ", "text", 600), ("// dev", "accent", 600)]),
        dict(plain="$ stack", speed=90, runs=[("$", "accent", 600), (" stack", "textSecondary", 500)]),
        dict(plain="Python · C++ · Lua · Ren'Py", speed=45, runs=[("Python · C++ · Lua · Ren'Py", "textSecondary", 400)]),
        dict(plain="$ cat motto", speed=90, runs=[("$", "accent", 600), (" cat motto", "textSecondary", 500)]),
        dict(plain="Making things for fun.", speed=55, runs=[("Making things for fun.", "textSecondary", 400)]),
    ]


def _chips(c: Card, labels, x, y_top, size, pad_x, gap, h, max_width=None, cls=None, counter=None):
    """Draw chips; returns bottom y. If max_width is set, wraps into rows."""
    char_w = size * 0.6
    cx, cy = x, y_top
    for label in labels:
        w = len(label) * char_w + 2 * pad_x
        if max_width is not None and cx > x and cx + w > x + max_width + 1e-6:
            cx = x
            cy += h + gap
        inner = f'<g class="{cls}" style="--i:{counter[0]}">' if cls else None
        if counter is not None:
            counter[0] += 1
        if inner:
            c.add(inner)
        c.rect(round(cx, 2), round(cy, 2), round(w, 2), h, fill="bgAlt", stroke="border")
        c.text(round(cx + pad_x, 2), round(cy + h / 2 + size * 0.365, 2), [(label, "textSecondary")], size)
        if inner:
            c.add("</g>")
        cx += w + gap
    return cy + h


# --------------------------------------------------------------------------
# hero
# --------------------------------------------------------------------------
def hero(store: GlyphStore, theme: str, mobile: bool = False) -> Card:
    if not mobile:
        return _hero_desktop(store, theme)
    return _hero_mobile(store, theme)


def _hero_desktop(store, theme):
    c = Card(888, 268, theme, store, title="Kunetsky (tsunderekun) — V9 Charm TUI profile")
    c.rect(0, 0, 888, 268, fill="bg")
    # window
    c.rect(14.5, 14.5, 859, 239, fill="surface", stroke="border")
    # top bar
    _title_bar(c, 15, 873, 15, 24, 10, [
        ("┌─", "textMuted"), (" ", "textMuted"), ("tsunderekun", "text", 600), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("profile", "textSecondary"), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("v1", "accent", 600),
    ], right_text=HERO["top_right"])
    # bottom bar
    c.line(15, 230.5, 873, 230.5, stroke="border")
    c.rect(15, 231, 858, 22, fill="surfaceRaised")
    by = 245.3
    hint_runs = [("└─", "textMuted")]
    for hint in HERO["bottom_hints"]:
        hint_runs += [("   ", "textMuted"), ("[", "textMuted"), (" " + hint + " ", "textSecondary"), ("]", "textMuted")]
    c.text(26, by, hint_runs, 9)
    c.text(862, by, [("тема: ", "textSecondary"), ("Лаванда", "accent")], 9, anchor="end")
    # meta
    c.text(40, 80, [("●", "textMuted", 500), (" " + HERO["meta"][1:], "textMuted", 500)], 9.5, weight=500)
    # wordmark
    c.text(40, 139, [(HERO["word_a"] + " ", "text", 700), (HERO["word_b"], "accent", 700)], 58, ls=-0.04 * 58)
    # tagline
    c.text(40, 165, [(HERO["tagline"], "textSecondary")], 14)
    # chips
    _chips(c, HERO["chips"], 40, 180, 9.5, 6, 5, 17)
    # terminal panel
    _typing_terminal(c, 590, 66, 244, 136, hero_terminal_lines(), 10.5, 18.5, 88.0)
    return c


def _hero_mobile(store, theme):
    W = 324
    c = Card(W, 100, theme, store, title="Kunetsky (tsunderekun) — V9 Charm TUI profile")
    x1 = W - 11
    # window geometry is computed after content; bg/window are prepended at the end
    _title_bar(c, 11, x1, 11, 22, 9, [
        ("┌─", "textMuted"), (" ", "textMuted"), ("tsunderekun", "text", 600), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("profile", "textSecondary"), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("v1", "accent", 600),
    ], right_text=None)
    x = 23
    # meta, two lines
    c.text(x, 51, [("●", "textMuted", 500), (" github.com/tsunderekun · Saint Petersburg", "textMuted", 500)], 8.5, weight=500)
    c.text(x, 64, [("· ru-RU / en", "textMuted", 500)], 8.5, weight=500)
    # wordmark, two lines
    ls = -0.04 * 48
    c.text(x, 108, [(HERO["word_a"], "text", 700)], 48, ls=ls)
    c.text(x, 155, [(HERO["word_b"], "accent", 700)], 48, ls=ls)
    # tagline
    c.text(x, 180, [(HERO["tagline"], "textSecondary")], 13)
    # chips
    chips_bottom = _chips(c, HERO["chips"], x, 191, 9.5, 6, 5, 17, max_width=278)
    # terminal panel
    p_top = int(chips_bottom + 14)
    _typing_terminal(c, x, p_top, 278, 122, hero_terminal_lines(), 10, 17.5, p_top + 20.0)
    panel_bottom = p_top + 122
    # bottom bar: hints on the first line, theme on the second
    bar_line = panel_bottom + 13
    bar_top = bar_line + 1
    bar_h = 40
    H = bar_top + bar_h + 11
    c.line(11, bar_line + 0.5, x1, bar_line + 0.5, stroke="border")
    c.rect(11, bar_top, W - 22, bar_h, fill="surfaceRaised")
    hint_runs = [("└─", "textMuted")]
    for hint in HERO["bottom_hints"]:
        hint_runs += [(" ", "textMuted"), ("[", "textMuted"), (" " + hint + " ", "textSecondary"), ("]", "textMuted")]
    c.text(20, bar_top + 15, hint_runs, 8.5)
    c.text(W - 20, bar_top + 31, [("тема: ", "textSecondary"), ("Лаванда", "accent")], 8.5, anchor="end")
    # now background + window (prepend before existing parts)
    bg = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{c.col("bg")}"/>',
          f'<rect x="10.5" y="10.5" width="{W - 21}" height="{H - 21}" fill="{c.col("surface")}" stroke="{c.col("border")}" stroke-width="1"/>']
    c.parts = bg + c.parts
    c.h = H
    return c


# --------------------------------------------------------------------------
# stack panel
# --------------------------------------------------------------------------
def stack_card(store: GlyphStore, theme: str, mobile: bool = False) -> Card:
    if not mobile:
        W = 888
        c = Card(W, 100, theme, store, title="Stack: " + ", ".join(x for _, chips in STACK for x in chips))
        _title_bar(c, 15, 873, 15, 24, 10, [
            ("┌─", "textMuted"), (" ", "textMuted"), ("tsunderekun", "text", 600), (" ", "textMuted"),
            ("─", "textMuted"), (" ", "textMuted"), ("stack", "textSecondary"), (" ", "textMuted"),
            ("─", "textMuted"), (" ", "textMuted"), ("v1", "accent", 600),
        ], right_text=HERO["top_right"])
        y = 58
        for label, chips in STACK:
            c.text(28, y + 11 + 10.5 * 0.365, [(label, "accent", 600)], 10.5)
            _chips(c, chips, 112, y, 10.5, 8, 6, 22)
            y += 30
        bottom = y - 30 + 22
        inner_bottom = bottom + 18
        H = inner_bottom + 15
        c.parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{c.col("bg")}"/>',
                   f'<rect x="14.5" y="14.5" width="859" height="{H - 29}" fill="{c.col("surface")}" stroke="{c.col("border")}" stroke-width="1"/>'] + c.parts
        c.h = H
        return c

    W = 324
    c = Card(W, 100, theme, store, title="Stack: " + ", ".join(x for _, chips in STACK for x in chips))
    _title_bar(c, 11, W - 11, 11, 22, 9, [
        ("┌─", "textMuted"), (" ", "textMuted"), ("stack", "text", 600), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("languages · tooling · targets", "textSecondary"),
    ], right_text=None)
    x = 23
    y = 52
    for label, chips in STACK:
        c.text(x, y, [(label, "accent", 600)], 10)
        chips_bottom = _chips(c, chips, x, y + 6, 10, 7, 5, 21, max_width=278)
        y = chips_bottom + 18
    inner_bottom = y - 18 + 16
    H = inner_bottom + 11
    c.parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{c.col("bg")}"/>',
               f'<rect x="10.5" y="10.5" width="{W - 21}" height="{H - 21}" fill="{c.col("surface")}" stroke="{c.col("border")}" stroke-width="1"/>'] + c.parts
    c.h = H
    return c


# --------------------------------------------------------------------------
# project cards
# --------------------------------------------------------------------------
def _project_layout(p, mobile):
    if mobile:
        W = 324
        inset, pad_x, pad_top, pad_bottom = 6, 12, 12, 12
        title = 14.0
        desc = 11.5
        line_h = 16.0
        tag_h = 17.0
        gap_after_title, gap_after_desc = 6, 7
        title_box = 17.0
        content_w = W - 2 * inset - 2 - 2 * pad_x
    else:
        W = 412
        inset, pad_x, pad_top, pad_bottom = 6, 14, 14, 13
        title = 13.0
        desc = 11.5
        line_h = 16.0
        tag_h = 17.0
        gap_after_title, gap_after_desc = 6, 7
        title_box = 16.0
        content_w = W - 2 * inset - 2 - 2 * pad_x
    lines = wrap_text(p["desc"], desc, content_w)
    return dict(W=W, inset=inset, pad_x=pad_x, pad_top=pad_top, pad_bottom=pad_bottom,
                title=title, desc=desc, line_h=line_h, tag_h=tag_h,
                gap_after_title=gap_after_title, gap_after_desc=gap_after_desc,
                title_box=title_box, content_w=content_w, lines=lines)


def project_max_lines(mobile: bool) -> int:
    best = 1
    for _, items in PROJECTS:
        for p in items:
            best = max(best, len(_project_layout(p, mobile)["lines"]))
    return best


def project_card(store: GlyphStore, theme: str, p: dict, mobile: bool = False, H: float | None = None) -> Card:
    L = _project_layout(p, mobile)
    W = L["W"]
    max_lines = project_max_lines(mobile)
    y = L["inset"] + 1 + L["pad_top"]
    title_baseline = y + L["title"] * 0.73
    y += L["title_box"] + L["gap_after_title"]
    desc_top = y
    y += max_lines * L["line_h"] + L["gap_after_desc"]
    tags_top = y
    y += L["tag_h"] + L["pad_bottom"]
    inner_bottom = y
    H_calc = inner_bottom + 1 + L["inset"]
    H = H or H_calc
    title = f"{p['name']} — {p['desc']}"
    c = Card(W, H, theme, store, title=title)
    c.rect(0, 0, W, H, fill="bg")
    c.rect(L["inset"] + 0.5, L["inset"] + 0.5, W - 2 * L["inset"] - 1, H - 2 * L["inset"] - 1,
           fill="surface", stroke="border")
    x = L["inset"] + 1 + L["pad_x"]
    # title row: [>] name
    c.text(x, title_baseline, [("[>]", "accent", 600), (" " + p["name"], "text", 600)], L["title"])
    # description
    for i, line in enumerate(L["lines"]):
        c.text(x, desc_top + i * L["line_h"] + L["desc"] * 1.02, [(line, "textSecondary")], L["desc"])
    # tags
    _chips(c, p["tags"], x, tags_top, 10, 6, 5, L["tag_h"])
    return c


# --------------------------------------------------------------------------
# hub rows
# --------------------------------------------------------------------------
def hub_card(store: GlyphStore, theme: str, item: dict, mobile: bool = False) -> Card:
    if mobile:
        W, inset, pad_x, pad_top, pad_bottom = 324, 6, 12, 12, 12
        title, desc, line_h, title_box, gap = 12.5, 11.0, 15.0, 16.0, 5.0
    else:
        W, inset, pad_x, pad_top, pad_bottom = 838, 6, 14, 14, 13
        title, desc, line_h, title_box, gap = 13.0, 11.5, 15.0, 16.0, 5.0
    content_w = W - 2 * inset - 2 - 2 * pad_x
    lines = wrap_text(item["desc"], desc, content_w)
    y = inset + 1 + pad_top
    title_baseline = y + title * 0.73
    y += title_box + gap
    desc_top = y
    y += len(lines) * line_h + pad_bottom
    inner_bottom = y
    H = inner_bottom + 1 + inset
    c = Card(W, H, theme, store, title=f"{item['title']} — {item['desc']}")
    c.rect(0, 0, W, H, fill="bg")
    c.rect(inset + 0.5, inset + 0.5, W - 2 * inset - 1, H - 2 * inset - 1, fill="surface", stroke="border")
    x = inset + 1 + pad_x
    c.text(x, title_baseline, [("[>]", "accent", 600), (" " + item["title"], "text", 600)], title)
    for i, line in enumerate(lines):
        c.text(x, desc_top + i * line_h + desc * 1.02, [(line, "textSecondary")], desc)
    return c


# --------------------------------------------------------------------------
# whoami window
# --------------------------------------------------------------------------
def _whoami_body_runs():
    """First 5 whoami lines as styled runs."""
    line0 = [("kunetsky@github", "accent", 600), (" ~ ", "textMuted"), ("%", "accent", 600), (" whoami", "text", 600)]
    out = [line0]
    for ln in WHOAMI_LINES[1:4]:
        out.append([(ln, "text", 400)])
    stack = WHOAMI_LINES[4]
    label, rest = stack.split(":", 1)
    out.append([(label + ":", "accent", 600), (rest, "textSecondary", 400)])
    return out


def _whoami_note_runs():
    return [("# " + NOTE, "textMuted", 400)]


def whoami_card(store: GlyphStore, theme: str, mobile: bool = False) -> Card:
    W = 324 if mobile else 888
    if mobile:
        inset, pad_x, pad_top, pad_bottom = 10, 12, 16, 14
        body_size, body_lh = 10.0, 17.0
        note_size, note_lh = 9.0, 14.0
        gap_after_body = 8.0
        bar_h, bar_size = 22, 9
    else:
        inset, pad_x, pad_top, pad_bottom = 14, 28, 18, 18
        body_size, body_lh = 12.5, 21.0
        note_size, note_lh = 9.5, 15.0
        gap_after_body = 10.0
        bar_h, bar_size = 24, 10
    title_runs = [
        ("┌─", "textMuted"), (" ", "textMuted"), ("tsunderekun", "text", 600), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("whoami", "textSecondary"), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("v1", "accent", 600),
    ]
    c = Card(W, 100, theme, store, title=" ".join(WHOAMI_LINES) + " " + NOTE)
    top = _title_bar(c, inset + 1, W - inset - 1, inset + 1, bar_h, bar_size, title_runs,
                     right_text=HERO["top_right"] if not mobile else None)
    x = inset + 1 + pad_x
    content_w = W - 2 * (inset + 1) - 2 * pad_x
    y = top + pad_top
    for runs in _whoami_body_runs():
        for line in wrap_runs(runs, body_size, content_w):
            c.text(x, y + body_size * 0.97, line, body_size)
            y += body_lh
    y += gap_after_body
    for line in wrap_runs(_whoami_note_runs(), note_size, content_w):
        c.text(x, y + note_size * 0.97, line, note_size)
        y += note_lh
    inner_bottom = y + pad_bottom
    H = inner_bottom + 1 + inset
    c.parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{c.col("bg")}"/>',
               f'<rect x="{inset + 0.5}" y="{inset + 0.5}" width="{W - 2 * inset - 1}" height="{H - 2 * inset - 1}" '
               f'fill="{c.col("surface")}" stroke="{c.col("border")}" stroke-width="1"/>'] + c.parts
    c.h = H
    return c


# --------------------------------------------------------------------------
# по-русски window
# --------------------------------------------------------------------------
def russian_card(store: GlyphStore, theme: str, mobile: bool = False) -> Card:
    W = 324 if mobile else 888
    if mobile:
        inset, pad_x, pad_top, pad_bottom = 10, 12, 16, 16
        body_size, line_h = 11.5, 18.0
        bar_h, bar_size = 22, 9
    else:
        inset, pad_x, pad_top, pad_bottom = 14, 28, 20, 20
        body_size, line_h = 13.0, 22.0
        bar_h, bar_size = 24, 10
    title_runs = [
        ("┌─", "textMuted"), (" ", "textMuted"), ("tsunderekun", "text", 600), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("по-русски", "textSecondary"), (" ", "textMuted"),
        ("─", "textMuted"), (" ", "textMuted"), ("v1", "accent", 600),
    ]
    c = Card(W, 100, theme, store, title=RU_SUMMARY)
    top = _title_bar(c, inset + 1, W - inset - 1, inset + 1, bar_h, bar_size, title_runs,
                     right_text=HERO["top_right"] if not mobile else None)
    x = inset + 1 + pad_x
    content_w = W - 2 * (inset + 1) - 2 * pad_x
    y = top + pad_top
    for line in wrap_runs([(RU_SUMMARY, "text", 400)], body_size, content_w):
        c.text(x, y + body_size * 0.97, line, body_size)
        y += line_h
    inner_bottom = y + pad_bottom
    H = inner_bottom + 1 + inset
    c.parts = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="{c.col("bg")}"/>',
               f'<rect x="{inset + 0.5}" y="{inset + 0.5}" width="{W - 2 * inset - 1}" height="{H - 2 * inset - 1}" '
               f'fill="{c.col("surface")}" stroke="{c.col("border")}" stroke-width="1"/>'] + c.parts
    c.h = H
    return c


# --------------------------------------------------------------------------
# footer strip
# --------------------------------------------------------------------------
def footer(store: GlyphStore, theme: str, mobile: bool = False) -> Card:
    W = 324 if mobile else 888
    size = 8.5 if mobile else 11.5
    pad = 12 if mobile else 16
    H = 30 if mobile else 34
    runs = [
        ("└─", "textMuted"), (" тема: ", "textSecondary"), ("Лаванда", "accent"),
        (" · ", "textMuted"), ("[>]", "accent", 600), (" kunetska.com", "textSecondary"),
        (" · ", "textMuted"), ("[>]", "accent", 600), (" telegram", "textSecondary"),
        (" ───" if mobile else " ─────", "textMuted"),
    ]
    c = Card(W, H, theme, store, title="V9 Charm TUI · тема: Лаванда · kunetska.com · telegram")
    c.rect(0, 0, W, H, fill="bg")
    baseline = H / 2 + size * 0.365
    w = c.text(pad, baseline, runs, size)
    cx = pad + w + 3
    cy = baseline - size * 0.82
    c.css.append("@keyframes cblink{0%,49%{opacity:1}50%,100%{opacity:0}}")
    c.css.append(".cblink{animation:cblink 1.05s steps(1,end) infinite}")
    c.css.append("@media (prefers-reduced-motion:reduce){.cblink{animation:none!important}}")
    c.add(f'<rect class="cblink" x="{cx:.2f}" y="{cy:.2f}" width="{size * 0.52:.2f}" '
          f'height="{size * 1.12:.2f}" fill="{c.col("accent")}"/>')
    return c
