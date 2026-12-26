# Kunetsky

Hi, I'm Kunetsky ([tsunderekun](https://github.com/tsunderekun)) — a developer from Saint Petersburg, Russia. I build projects for myself and publish them here: BeamNG.drive / BeamMP tooling, a Linux shell for old LG phones, Everlasting Summer mods, self-hosted utilities and bots. Mostly Python, C++, Lua and Ren'Py.

- GitHub: [github.com/tsunderekun](https://github.com/tsunderekun)
- Telegram: [@absolutelynotkunetska](https://t.me/absolutelynotkunetska)

Most of the documentation inside the projects is in Russian; some repositories include English docs.

## Projects

### BeamNG.drive / BeamMP

- **[kunetska-beammp-dash](https://github.com/tsunderekun/kunetska-beammp-dash)** — self-hosted Flask web dashboard and the `KunetskaEvents` server/client Lua mod suite for BeamMP servers in BeamNG.drive. The panel covers server status and power, logs and chat, maps and time of day, race configs and calendar, track library, RBAC, moderation, backups, notifications and Prometheus metrics. The mod adds races (`sprint`, `rally`, `ring`, `drag`, `derby`, `heat_final`), checkpoints, repair and DNF rules, spheres and class abilities, duels, car picker/vote, and a HUD leaderboard. Python, Lua, MIT.
- **[beam-auto-android](https://github.com/tsunderekun/beam-auto-android)** — experimental real-time Android smartphone mirroring in BeamNG.drive: vehicle-relative 3D screen projection, one-pointer mouse input, rotation handling and an experimental spatial audio path. The runtime is native C++ (scrcpy + FFmpeg) with a BeamNG Lua mod; the target is Windows x64 and BeamNG 0.40.1.0. Proof of concept.

### Linux / mobile

- **[graphite-os-p700-p705](https://github.com/tsunderekun/graphite-os-p700-p705)** — graphite shell: a minimal fullscreen Xlib Linux shell for the LG Optimus L7 P700/P705 (postmarketOS/Alpine, 480×800, 512 MB RAM). Home screen, apps, files, notes, TXT/FB2/EPUB reader, image viewer, MPD player, terminal, Wi-Fi, PIN lock, install and rollback via recovery ZIP. C++, MIT.

### Everlasting Summer (Ren'Py)

- **[esgml_steam](https://github.com/tsunderekun/esgml_steam)** — ESGML (Everlasting Summer Git Mods Loader): a mod manager and decentralized content loader for the visual novel Everlasting Summer. Downloads, batch-installs, updates and removes mods from Internet Archive, GitHub, GitLab and custom repositories; ships a catalog of 70+ mods, a main-menu overlay, custom `repos/` support and a Python SDK for packing/adapting RPA/RPYC files and uploading to archive.org. Ren'Py, GPL-3.0.
- **[es_gitmods](https://github.com/tsunderekun/es_gitmods)** — mod repository for the Everlasting Summer Git Downloader / ESGML (restored mods). Russian only.
- **[es_fight](https://github.com/tsunderekun/es_fight)** — simple fighting game for Everlasting Summer. Ren'Py, GPL-3.0.

### Self-hosted / networking

- **[ovpn-admin-ui](https://github.com/tsunderekun/ovpn-admin-ui)** — OpenVPN Admin UI: a web panel for managing OpenVPN users on Ubuntu/Debian. Generates `.ovpn` profiles for temporary users (random credentials, certificate lifetime, automatic revocation via cron) and permanent users, authenticates admins through PAM (`sudo` group), and installs/updates/uninstalls with a single script. Shell/Node.js, GPL-3.0.

### Windows tools

- **[QuickSymlink](https://github.com/tsunderekun/QuickSymlink)** — lightweight Windows 10/11 Explorer context-menu utility that creates a directory symbolic link in the current folder using a native folder picker. Works with Developer Mode or requests UAC elevation, uses Win32 C++17, and builds into a single ~1.2 MB binary with no dependencies.

### Bots

- **[sanya-bot](https://github.com/tsunderekun/sanya-bot)** — «Саня Пониёб», a Telegram bot for friendly group chats (Python 3.11, aiogram 3, SQLite, local LLM via Ollama): configurable tone and per-chat settings, group lore and memory, web and image search, memes, mini-games including chess via Stockfish, and hardware Q&A. Russian-language.

---

По-русски: разработчик из Санкт-Петербурга, пишу проекты для себя — BeamNG.drive/BeamMP, graphite OS для LG Optimus L7, моды для «Бесконечного лета», OpenVPN Admin UI, утилиты для Windows и Telegram-ботов.
