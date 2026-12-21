# The Tower — Effective Paths

Приложение считает, что выгоднее качать дальше в The Tower. Это перенос
алгоритмов таблицы «Effective Paths» (листы eEcon, eHP, eDamage и их варианты)
в код.

Игрок загружает свой файл, сервер сразу считает все пути и профиль, а
страница только переключает готовые результаты, поэтому переключение
мгновенное.

## Запуск

```bash
pip install -r backend/requirements.txt
```

```bash
cd backend && python3 -m uvicorn app.local:app --port 8000
```

Открыть http://localhost:8000 и загрузить файл игрока. Для пробы подойдут
`examples/player.example.json` (минимальный) или `examples/player.full.json`
(заполнены все поля).

Тесты:

```bash
cd backend && python3 -m pytest -q
```

## Что считается

| Вкладка | Пути |
|---|---|
| Профиль | уровни, значения и цены следующего уровня по всем прокачкам: лабы, Workshop, WS+, UW/UW+, карты, модули, Vault, боты, стражи; скидки и бонусы реликвий |
| Экономика | Время и монеты · Камни · Ключи · Скидки |
| Здоровье | Время и монеты · Камни · Ключи · Реген |
| Урон | Время и монеты · Камни · Ключи |

Каждый путь работает жадно, как в таблице: на каждом шаге берётся апгрейд с
максимальным `ROI = (цель после / цель сейчас − 1) / стоимость`, при равенстве
выигрывает тот, что стоит левее. Стоимость измеряется в днях (время лабы с
ускорением плюс фарм монет, режимы D+FT / Max / DO / FTO), в камнях или в
ключах, в зависимости от пути.

## Устройство

```
backend/app/
  player.py        состояние игрока (PlayerState): единая схема для всех путей
  parsers/         файл игрока -> PlayerState (tool_export.json игры или JSON приложения)
  engine.py        общий жадный движок путей
  paths/           пути: econ*.py, hp*.py, damage*.py
  profile.py       профиль игрока
  compute.py       считает всё при загрузке
  main.py          API: POST /api/players, GET /api/players/{id}, POST /api/players/{id}/settings
frontend/          страница без сборки (index.html, app.js, style.css)
data/game/         таблицы из листов DVT_* таблицы Effective Paths
data/sources/      таблицы из подтаблиц IDS (лабы, WS, UW, карты, модули, Vault, боты, стражи, реликвии)
docs/analysis/     разбор формул таблицы и тела всех именованных функций
tools/             скрипты выгрузки таблиц из xlsx
```

## Файл игрока

Сайт принимает официальный экспорт игры `tool_export.json`. Как его получить:
в игре 5 раз тапнуть по своему Player ID, затем Settings → Toggles →
External Tools Export → Manual Export. На Android файл лежит в
`Android/data/com.TechTreeGames.TheTower/files/`.

Парсер (`backend/app/parsers/tool_export.py`) читает из экспорта лабы,
мастерскую и WS+, UW и UW+, карты, модули, ботов, гардиан-чипы, реликвии,
темы, vault, рекорды волн по тирам и dissonant-рекорды. Номера в экспорте
сопоставлены с именами по `data/sources/game_export/export_catalog.json`
(см. `data/sources/CATALOG.md`). Зашифрованное сохранение `playerInfo.dat`
не читается.

Также принимается JSON состояния игрока (схема описана в
`backend/app/player.py`), например `examples/player.full.json`.

## Данные

Таблицы выгружены из xlsx-экспорта Google-таблиц сообщества
(Effective Paths v5.13.03 и подтаблицы IDS Master v4.4). Чтобы обновить их,
надо выгрузить новые версии в xlsx и прогнать:

```bash
python3 tools/extract_game_data.py export.xlsx
```

```bash
python3 tools/extract_ids_sources.py <папка с xlsx>
```

## Деплой (Cloudflare)

Приложение работает как Python Worker на https://tower.apps.hjkl.pro:
- `/api/*` обрабатывает FastAPI из `backend/app` (точка входа `worker/src/entry.py`);
- страница отдаётся из `frontend/` как Workers Static Assets;
- игроки и посчитанные результаты лежат в D1 `tower-effective-paths`
  (таблицы `players` и `results`, схема в `backend/app/store.py`).

Python Workers собирают только `.py`-файлы, поэтому перед деплоем
`tools/build_worker.py` копирует `backend/app` в `worker/src/app` и
превращает `data/**/*.json` в модули `worker/src/gamedata`. Обе папки
генерируются при сборке и в git не лежат.

Деплой автоматический: `.github/workflows/deploy.yml` на каждый пуш в `main`
гоняет тесты и, если они прошли, собирает и деплоит Worker. На пул-реквестах
запускаются только тесты. Секреты репозитория: `CLOUDFLARE_API_TOKEN`
(права на Workers и D1) и `CLOUDFLARE_ACCOUNT_ID`.

Вручную (нужны те же переменные окружения и `uv`):

```bash
python3 tools/build_worker.py
```

```bash
cd worker && uv run pywrangler deploy
```

Локально в эмуляторе Workers (с локальной D1):

```bash
cd worker && uv run pywrangler dev
```
