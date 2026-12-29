# V9 Charm TUI profile generator

Собирает `README.md` и SVG-карточки в `assets/` для профиля **tsunderekun**.

## Файлы

- `build.py` — сборка: рендерит карточки, пишет `assets/<имя>-<sha256[:12]>.svg` и `README.md`; хеш в имени сбрасывает кэш картинок GitHub (camo).
- `cards.py` — вёрстка карточек: hero (печатающийся терминал), whoami, stack, проекты, hub, по-русски, футер, бейджи.
- `content.py` — тексты и факты.
- `engine.py` — мини-SVG-движок: контуры JetBrains Mono (`fonts/`, SIL OFL 1.1) переводятся в `path`, поэтому карточки одинаково выглядят везде и не тянут внешние шрифты.
- `.glyphs/` — кэш контуров по весам (400/500/600/700).
- `fonts/` — `JetBrainsMono-Variable.ttf` и лицензия `OFL.txt`.

## Пересборка

```sh
python .profile/build.py            # README.md + assets/
python .profile/build.py --preview  # + preview/index.html для локального просмотра
```

Нужен Python 3.10+; `fonttools` и `brotli` требуются только когда в текстах появляются новые символы, которых ещё нет в `.glyphs/`.

## Автоматизация

При пуше изменений в `.profile/**` GitHub Action (`.github/workflows/profile.yml`) пересобирает карточки и коммитит обновлённые `README.md` и `assets/`. Если ничего не изменилось, коммит не создаётся.

## Темы и анимация

- Тёмная — канон V9 (`#141218`), светлая — V9 Paper (`#F4F1F8`); для каждой карточки есть dark/light и мобильные варианты (`-mobile-`), README выбирает их через `<picture>`.
- Анимация только в hero (печать строк в терминале, цикл 20 с) и футере (мигающий курсор); при `prefers-reduced-motion: reduce` отключается, терминал показывает все строки сразу.
