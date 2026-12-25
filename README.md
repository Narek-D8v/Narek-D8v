# Narek-D8v


Делаю инструменты на стыке железа, веба и Telegram: от браузерной IDE для Arduino и ESP32 до ботов и утилит для Windows.

<picture>
  <source media="(prefers-color-scheme: light)" srcset="./assets/overview-light.svg">
  <img src="./assets/overview-dark.svg" width="820" alt="Репозитории, звёзды, форки и языки">
</picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="./assets/stack-matrix-light.svg">
  <img src="./assets/stack-matrix-dark.svg" width="820" alt="Стек по слоям: embedded, desktop, боты, веб, инфраструктура">
</picture>

<picture>
  <source media="(prefers-color-scheme: light)" srcset="./assets/repo-highlights-light.svg">
  <img src="./assets/repo-highlights-dark.svg" width="820" alt="Связи между главными проектами">
</picture>

## Проекты

<!-- projects:start -->
### Системное и embedded

| Проект | Суть | Стек | Статус | Push |
|---|---|---|---|---|
| [Kestrel](https://github.com/Narek-D8v/arduino-web-compiler) | Браузерная IDE для Arduino и ESP32 | Arduino CLI, GitHub Actions, Web Serial, Vercel | рабочий | 2026-12 |
| [RustRam](https://github.com/Narek-D8v/RustRam) | Анализ RAM и процессов, очистка SSD | Rust, Tauri 2, SQLite | ранний | 2026-12 |

### Приложения и боты

| Проект | Суть | Стек | Статус | Push |
|---|---|---|---|---|
| [Немуся](https://github.com/Narek-D8v/open-nemesis) | Голосовой ИИ-ассистент для Windows | Python, PySide6, SQLite | активный | 2026-12 |
| [Nemesis bot](https://github.com/Narek-D8v/Nemesis-bot) | Модерация Telegram-групп | Python, aiogram 3 | рабочий | 2026-12 |
| [Ellis](https://github.com/Narek-D8v/Uptimebot) | Мониторинг доступности в Telegram | Python, aiogram, Mini App | рабочий | 2026-07 |

### Веб и инструменты

| Проект | Суть | Стек | Статус | Push |
|---|---|---|---|---|
| [gif-to-oled](https://github.com/Narek-D8v/gif-to-oled) | GIF в C-массивы для SSD1306 | JavaScript | рабочий | 2026-08 |
| [Qvea](https://github.com/Narek-D8v/qvea) | Комнаты голосований с QR-кодом | Next.js, TypeScript, Supabase | ранний | 2026-11 |

### Эксперименты

| Проект | Суть | Стек | Статус | Push |
|---|---|---|---|---|
| [Telegram userbot](https://github.com/Narek-D8v/testing) | Юзербот: медиа, RP-команды, ИИ | Python, Telethon | эксперимент | 2026-12 |
| [SafeDrive](https://github.com/Narek-D8v/Save_drive) | Расчёт тормозного пути | Python, Flask | учебный | 2026-12 |
| [Video Downloader](https://github.com/Narek-D8v/Video-Downloader) | Скачивание видео и аудио | Python, yt-dlp | учебный | 2025-07 |
<!-- projects:end -->

## Как обновляются данные

Цифры, языки и даты берутся из GitHub REST API скриптом [`scripts/generate.py`](scripts/generate.py), который запускается в GitHub Actions раз в сутки. Описания, статусы и карта стека заполняются вручную в [`scripts/config.json`](scripts/config.json). Языки считаются по байтам кода и не отражают уровень владения ими.
