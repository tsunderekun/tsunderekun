# -*- coding: utf-8 -*-
"""Facts and texts for the V9 profile prototype (only facts from DESIGN-PROFILE-README.md §6)."""

LOGIN = "tsunderekun"
SITE = "https://kunetska.com/"
TELEGRAM = "https://t.me/absolutelynotkunetska"
REPO_URL = "https://github.com/tsunderekun/{name}"

WHOAMI_LINES = [
    "kunetsky@github ~ % whoami",
    "Kunetsky · developer from Saint Petersburg, Russia",
    "I build things for fun: BeamNG.drive / BeamMP tooling, a Linux shell for old LG phones,",
    "Everlasting Summer mods, self-hosted utilities, Windows tools and bots.",
    "stack: Python · C++ · Lua · Ren'Py · Shell",
]

WHAT_I_DO = [
    "BeamNG.drive / BeamMP tooling",
    "graphite OS — minimal X11 shell for LG Optimus L7",
    "Everlasting Summer mods · Ren'Py",
    "self-hosted utilities, Windows tools, Telegram bots",
]

# (group label, [chips])
STACK = [
    ("languages", ["Python", "C++", "Lua", "Ren'Py", "Shell"]),
    ("tooling", ["Flask", "OpenVPN", "aiogram", "Ollama", "Prometheus"]),
    ("targets", ["BeamNG.drive / BeamMP", "postmarketOS / Alpine", "Windows 10/11", "Linux"]),
]

# (category heading, [projects])
PROJECTS = [
    ("BeamNG.drive / BeamMP", [
        dict(
            name="kunetska-beammp-dash",
            desc="Self-hosted Flask dashboard and the KunetskaEvents Lua mod suite for BeamMP: races, checkpoints, duels, car picker, HUD, RBAC, backups, Prometheus.",
            tags=["Python", "Lua", "MIT"],
        ),
        dict(
            name="beam-auto-android",
            desc="Experimental real-time Android screen mirroring in BeamNG.drive: 3D screen projection, mouse input, spatial audio.",
            tags=["C++", "Lua", "PoC"],
        ),
    ]),
    ("Linux / mobile", [
        dict(
            name="graphite-os-p700-p705",
            desc="graphite OS: minimal fullscreen X11 shell for LG Optimus L7 (postmarketOS/Alpine, 480×800): launcher, files, reader, MPD, terminal, PIN lock.",
            tags=["C++", "MIT"],
        ),
    ]),
    ("Everlasting Summer · Ren'Py", [
        dict(
            name="esgml_steam",
            desc="ESGML: mod manager and decentralized mod loader for Everlasting Summer (Internet Archive, GitHub, GitLab), 70+ mods catalog, Python SDK.",
            tags=["Ren'Py", "GPL-3.0"],
        ),
        dict(
            name="es_gitmods",
            desc="Mod repository for ESGML: restored Everlasting Summer mods. Russian only.",
            tags=["Ren'Py"],
        ),
        dict(
            name="es_fight",
            desc="Simple fighting game mod for Everlasting Summer: difficulty, opponent, location.",
            tags=["Ren'Py", "GPL-3.0"],
        ),
    ]),
    ("Self-hosted / networking", [
        dict(
            name="ovpn-admin-ui",
            desc="OpenVPN Admin UI: web panel for OpenVPN users on Ubuntu/Debian — temporary and permanent .ovpn profiles, PAM admin auth, one-script install.",
            tags=["Shell", "Node.js", "GPL-3.0"],
        ),
    ]),
    ("Windows tools", [
        dict(
            name="QuickSymlink",
            desc="Explorer context-menu utility for Windows 10/11: creates directory symbolic links via native folder picker, single ~1.2 MB binary.",
            tags=["C++17"],
        ),
    ]),
    ("Bots", [
        dict(
            name="sanya-bot",
            desc="Telegram bot for group chats with a local LLM via Ollama: per-chat settings, lore and memory, search, mini-games including chess, hardware Q&A. Russian-language.",
            tags=["Python", "aiogram"],
        ),
    ]),
]

HUB_INTRO = "Сервисы на kunetska.com:"

# Public README lists only the hub itself; builds live on the hub site.
HUB = [
    dict(title="kunetska.com // HUB", url="https://kunetska.com/",
         desc="домашняя страница домена: почта, файлы, чат, звонки, радио и другие сервисы."),
]

RU_TITLE = "по-русски"

RU_SUMMARY = (
    "Разработчик из Санкт-Петербурга. Делаю проекты для себя и выкладываю сюда: инструменты для "
    "BeamNG.drive / BeamMP, graphite OS для LG Optimus L7, моды для «Бесконечного лета», "
    "self-hosted утилиты, инструменты для Windows и Telegram-ботов. Основной стек — Python, C++, "
    "Lua и Ren'Py. Документация в большинстве репозиториев на русском."
)

NOTE = "Most project docs are in Russian; some repositories include English docs."

HERO = dict(
    meta="● github.com/tsunderekun · Saint Petersburg · ru-RU / en",
    word_a="kunetsky",
    word_b="// dev",
    tagline="Making things for fun.",
    chips=["BeamNG/BeamMP", "graphite OS", "Linux / postmarketOS", "Ren'Py", "Python", "C++", "Lua"],
    top_left=[("┌─", "textMuted"), ("tsunderekun", "text", 600), ("─", "textMuted"),
              ("profile", "textSecondary"), ("─", "textMuted"), ("v1", "accent", 600)],
    top_right="github.com/tsunderekun",
)

# Clickable TUI menu rows under the hero (fluid, width="100%" like every card).
LINKS = [
    dict(slug="hub", label="kunetska.com", hint="https://kunetska.com",
         url="https://kunetska.com/", alt="kunetska.com"),
    dict(slug="projects", label="projects", hint="#projects",
         url="#projects", alt="projects"),
    dict(slug="telegram", label="telegram", hint="t.me/absolutelynotkunetska",
         url="https://t.me/absolutelynotkunetska", alt="telegram"),
]
