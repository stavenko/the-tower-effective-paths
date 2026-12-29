# Каталог игровых таблиц из IDS-таблиц (data/sources)

Источник: шаблоны Google Sheets сообщества The Tower (семейство «IDS»), выгружены в xlsx
19.12.2026 и разобраны скриптом `tools/extract_ids_sources.py`
(`python tools/extract_ids_sources.py <папка_с_xlsx> [out_dir]`). Сами xlsx в репозиторий не кладутся.

| папка | книга (версия из листа EXPORT) | Google ID |
|---|---|---|
| `ids_master` | IDS Master v4.4.2 | 1osjoqKmMwtOWs7Up3e21-3ofN1RHOjsgKV6y3dc6rgE |
| `laboratory` | Laboratory Lv3.7.2 | 165-JujisYPpKi3RWew9O5gptDJ6rgr-71BbyoQafoaU |
| `workshop` | Workshop Wv3.4.0 | 1GRVlWERQmvfHgsWytiY6gJn8-7oDDnGbg1Bsb5x4TS8 |
| `uws` | UWs Uv3.4.1 | 1T9_3YekZ2jbcebtu0MbuKU5IhI8zUFAR4UvlLklEajw |
| `themes_songs_relics` | Themes Songs & Relics TSRv4.0.18 | 13psLga5xkYIcUiupK9tHmlSsZapFD-IS96aCuUvfjP4 |
| `bots` | Bots Bv3.4.0 | 1i35r-Tlfx5o1QIdtAYqgVkK2Hep9lH0PQ9Y7BtlyOBQ |
| `vault` | Vault Vv4.2.0 | 1fkPvE2s9rYjIqB5_uU4DS5Pc6N3eUx5-2imBmpdJvcY |
| `cards` | Cards Cv3.2.3 | 1wVLlvWfmcjHRkAnQJzAQu_YZo_eW1FXMVTfYYQnF7Xc |
| `modules` | Modules Mv6.11 | 1KCxnSAvhstAbFdBSYSO_3bKUPtCFX42Eb7Z13agPU9s |
| `guardians` | Guardians Gv3.1.3 | 1Q8dhx05NIzgk1JNbZkdL-Y6cX07U09AiFkct4p1tZg4 |
| `player_stuff` | Player & Stuff Pv4.7.3 | 1kExWaxZpSizb0KPoFtZdGZI0iBOszTG0LwK-248Saak |

## Общие правила формата

* Каждый JSON: `{"name", "source": {"workbook", "sheet", "range"}, "units"?, "note"?, ...данные}`.
* Числа — JSON-числа (целые без `.0`), ошибки таблиц (`#VALUE!`, `#REF!`) → `null`.
* Длительности — **секунды** (из серийных дней Google Sheets, `to_excel()*86400`, округление до мс).
* Цены уровней: элемент `cost[i]` — цена **покупки** уровня `i` (для лаб — уровня `i+1`, см. ниже).
* В каждой папке `named_functions.md` — все defined names книги: LAMBDA-функции
  (`DVT_*` — чтение игровых таблиц, `IDS_*` — чтение состояния игрока из `_IDS`, `STAT_*`/`TTG_*` — формулы
  расчёта) и именованные диапазоны (например `AUW_SM_CF_CST => 'All UWs'!$W$5:$W$1000`).

## Таблицы

| файл | что | книга / лист / диапазон | форма |
|---|---|---|---|
| `laboratory/lab_levels.json` | время и цена каждого уровня каждого исследования (199 лаб) | Laboratory / DVT_Laboratory / A1:OI102 | `labs: {lab: {duration_s: [...], cost: [...]}}`, индекс `i` = уровень `i+1`; базовые значения без Labs Speed, релик и Labs Coin Discount (см. `LABDURATION_SINGLE_ADJUSTED`, `LAB_SPEED_TOTAL = (1+0.02*LabsSpeed)*(1+relic Lab Speed)`, `LAB_COIN_DISCOUNT = 0.003*lvl`) |
| `laboratory/labs.json` | справочник лаб: категория (MAIN RESEARCHES/ATTACK/…/BATTLE CONDITION), max_level, unlock_tier/unlock_wave, тир-лист (S+…QOL) и заметки | DVT_Laboratory_Unlock A:C + Master Sheet + Tier List | `labs: {lab: {...}}` (233 записи) |
| `laboratory/lab_boost_costs.json` | цена ускорения лабы ячейками: множитель → cells/час, cells/день | Cell Costs / K3:M12 | `rows` |
| `workshop/ws_values.json` | значение стата мастерской по уровню — только Damage, Health, Health Regen (до 10000), Defense Absolute (5000), Damage/Meter (200), Lifesteal (80) | Workshop / DVT_Workshop / B:G | `values: {stat: [v0, v1, ...]}`, индекс = уровень |
| `workshop/ws_plus_costs.json` | цена уровней Workshop Enhancements (18 статов, до 600 ур.) | DVT_Workshop / I:Z | `costs: {stat: [c0, c1, ...]}`, монеты |
| `workshop/ws_max_levels.json` | список улучшений мастерской и WS+ с макс. уровнями | Master Sheet / C3:W | `workshop`, `enhancements` |
| `workshop/ws_game_table.json` | игровая таблица мастерской: макс. уровень и значение на каждом уровне для всех улучшений (Damage, Health, Regen — 6000). Её использует профиль | TheTowerSDK `src/data/workshop/table.json` (MIT), `tools/extract_workshop_table.py` | `stats: {name: {max_level, first_level, value: [...]}}` |
| `uws/uw_upgrades.json` | 10 UW (CL, SM, DW, CF, ILM, GT, PS, BH, SL, Dome): 3 стата + UW+ стат; значение и цена каждого уровня | UWs / DVT_UWs | `groups: {"Chain Lightning": {stat: {first_level, max_level, value[], cost[], range}}, "Chain Lightning +": {...}}`; цена — камни (stones) |
| `uws/uw_unlock_costs.json` | цена открытия N-го UW и N-го UW+ | UWs / All UWs / B4:E | `uw`, `uw_plus` |
| `bots/bot_upgrades.json` | 5 ботов × 5 статов (включая «+»-стат Wildfire/Titan Shock/…) | Bots / DVT_Bot | как у UW, цена — медали |
| `bots/bot_unlock_costs.json` | цена N-го бота | DVT_Bot / B3:C9 | `rows` |
| `guardians/guardian_upgrades.json` | 6 чипов (Attack, Ally, Bounty, Fetch, Summon, Scout) × 3 стата | Guardians / DVT_Guardians | как у UW, цена — bits |
| `guardians/guardian_slot_costs.json` | цена N-го слота чипа | DVT_Guardians / B3:C | `rows` (`"N/A"` = недоступно) |
| `vault/vault_upgrades.json` | 132 строки Vault: max_level, per_level, цены уровней в ключах, дерево (HARMONY/POWER/ENEMY) и секция; строки `* Section` — открытие секции | Vault / DVT_VAULT + Master Sheet | `upgrades: [{upgrade, max_level, per_level, is_unlock, is_section_unlock, costs[], tree, section}]`; стат = base + level·per_level (base=1 только Ad Gem Stack) |
| `cards/cards.json` | 32 карты: значение на уровнях 1–7 (из IFS-формул колонки I), мастерство (эффект/уровень, цена 750 камней), копий на уровень (3,5,8,12,20,32 = 80), шансы выпадения | Cards / Card and Mastery Tracker / H4:Y36 | `cards: [{card, values_by_level, value_formula, mastery, mastery_per_level, mastery_stone_cost}]` |
| `modules/module_base_stats.json` | основной стат модуля по редкости (Common…Ancestral 5*) для Cannon/Armor/Generator/Core | Modules / DVT_Modules / B2:F17 | `rows` |
| `modules/module_assist_levels.json` | уровни Assist/Shard-эффектов: ME/SE цена, процент (0–99) | DVT_Modules / H:K | `rows` |
| `modules/module_rarity_cost.json` | цена редкости | DVT_Modules / O:P | `rows` |
| `modules/module_names.json` | уникальные модули и списки сабстатов по типам | DVT_Modules / S:AC | `uniques`, `substats` |
| `modules/module_substats.json` | значения сабстатов по редкости (Common…Ancestral) | DVT_Modules / AE:AR | `rows` |
| `modules/module_level_costs.json` | цена уровня модуля 1–300: shards и coins | Module Costs / B2:H302 | `rows` (то же, что LAMBDA `DVT_MODULE_COINS_COST`/`DVT_MODULE_SHARDS_COST`) |
| `modules/unique_effects.json` | 28 уникальных эффектов: текст и [x] по Epic/Legendary/Mythic/Ancestral | Overview | `rows` |
| `themes_songs_relics/themes_songs.json` | ивенты (скин башни + фон), спец., гильд-сезоны (скины гардиана, баннер), скины тиров, песни; бонус за предмет: башня 0.4%, фон 0.8%, скин тира 0.4%, песня/скин гардиана/баннер 0.6% | Themes & Songs / B2:X66 | списки + `bonus_per_item` (цель бонуса в таблице не подписана) |
| `themes_songs_relics/relics.json` | 338 реликвий: редкость, bonus_type (Damage, Coins, Lab Speed, …), value (доля), как получить | Relics / B2:L341 | `rows` |
| `player_stuff/rewards.json` | тиры, награды ежедневных миссий по тиру, ящики миссий, вклад в гильдию | DVT_PlayerAndStuff | несколько `rows`-списков |
| `player_stuff/battle_conditions.json` | сила BC по лиге и волне (19 порогов волн), свойства лиг | DVT_BattleConditions | `wave_thresholds`, `rows`, `leagues` |
| `player_stuff/perks.json` | максимум выборов каждого перка; базовые требования волн для N-го перка | Perk PWR | `perks`, `perk_wave_requirement` |
| `player_stuff/milestone_rewards.json` | награды милстоунов 24 тиров по волнам, free/premium | Milestone Rewards | `tiers: [{tier, standard[], premium[]}]` |
| `player_stuff/elite_spawn.json`, `enemy_immunities.json` | справочные сетки как есть | Elite Spawn, Enemies Immunities | `grid` |
| `ids_master/named_ranges_registry.json` | реестр именованных диапазонов всех IDS-книг + ID книг | IDS Master / DVT_IDS | `ranges`, `spreadsheet_ids` |
| `ids_master/ids_state_layout.json` | структура `_IDS` — куда сводится состояние игрока | IDS Master / _IDS | `sections` (секция → колонка), `key_columns` |

## Пересечения с data/game (из листов DVT_* Effective Paths) и с копиями в IDS Master

* **DVT_Laboratory**: та же сетка. Отличия: (1) в `data/game` 7 ячеек длительности > 1 дня на +86400 с —
  баг конвертации `datetime − 1899-12-30` для дат до 1900-03-01 (Google/Excel 1900-leap); здесь сделано через
  `to_excel()`, значения совпадают с сырыми XML (например GL3 = 8.3333 дня = 720000 с, в data/game 806400);
  (2) в копии EP большие цены Dissonant Echo округлены до 6 знаков; (3) `Presets` ур.5: 35 T здесь vs 350 B в EP;
  (4) здесь заполнены First Perk Choice / Ban Perks / Presets уровни, которых нет в EP. У 14 лаб (Ray/Vampire/Scatter/
  Overcharge/Commander/Saboteur/Ranged Range, Enhancement * - Coin Discount) цен нет ни там, ни там.
* **DVT_Laboratory_Unlock**: идентичны.
* **DVT_Workshop**: идентичны data/game (10000 уровней); копия в IDS Master короче (6000 строк).
* **DVT_UWs**: значения идентичны IDS Master и EP; в книге UWs добавлена таблица цен открытия UW/UW+ (B3:E).
* **DVT_Bot, DVT_Guardians, DVT_VAULT, DVT_Modules**: в EP — более старая раскладка (сдвиг колонок, меньше строк:
  Bot 35 vs 77 строк, Guardians 56 vs 70 колонок, Vault 131 vs 191 строк, Modules 37 vs 44 колонки). Bot совпадает с IDS
  Master; в Guardians книги есть доп. стат Scout → Duration (кол. BP:BQ, нет в IDS Master); Vault книги новее IDS Master
  (добавлен «Elite Balance Toggle», строки сдвинуты).

## Пробелы (чего нет в этих таблицах)

* **Эффект исследований по уровням** (на сколько % растёт Damage и т. п. за уровень) — ни в Laboratory, ни в
  IDS Master не табулирован; есть только время/цена/макс./открытие. Нужен другой источник (вики) или формулы
  из EP (`docs/analysis`).
* **Мастерская**: значения табулированы только для 6 статов; цены монет обычных WS-улучшений и значения WS+
  по уровням отсутствуют (есть только цены WS+).
* Цены 14 новых лаб (см. выше), cost `#VALUE!` у Enhancement * - Coin Discount.
* Бонусы тем/песен: известен процент, но не тип бонуса.
* Перки: только лимиты выборов и требования волн; значения бонусов перков — в листе Perk Preset (зависят от лаб), не
  извлекались.

## Формат сохранения / импорта данных игрока

Файла сохранения игры в книгах нет. «Import Data» в IDS Master — это перенос данных **между версиями таблиц**
(браузерное расширение «The Tower Import Data → Update Sheet» или web-app для мобильных), не разбор сейва игры.
Поток данных игрока такой:

1. В каждой тематической книге игрок заполняет **Master Sheet**; скрытый лист **EXPORT** зеркалирует его с
   меткой версии в A1 (`Lv3.7.2`, `Wv3.4.0`, `Cv3.2.3`, `Pv4.7.3`, …). Поля: Labs — `Labs | Level | Target | Max`;
   WS — `Workshop Upgrade | ¢ Level | $ Level` по 5 пресетам (Farming, Tourney, Preset 3–5) + `Max`, WS+ — уровни по
   пресетам; Cards — `Card Name | Level ("Locked"/1–7) | Mastery (bool)` + `Card Slot (Gems)`; UW — уровни статов;
   Player & Stuff — `Tier | Wave | Attack | Defense | Utility | Ultimate Weapon` (рекорды по тирам) и пары
   `Stat | Value`: Player ID, Farming Tier, Tourney League, Lifetime Coins, Stones, Gems, Keys, Coin / Hour,
   Premium Packs, Disable Ads, Starter Pack, Epic Pack, Coin Multiplier.
2. IDS Master собирает все EXPORT в скрытый лист **`_IDS`** (секции: Labs A, WS E, WS+ R, UWs Z, Cards AF,
   Cards Presets AI, Themes/Songs/Relics AN, Vault AQ, Bots AT, Modules BF (+пресеты BI–BM), Guardians BY,
   Player & Stuff CM, Perks Preset CW, Preset Preset DB, Preset Usage DM) — раскладка в
   `ids_master/ids_state_layout.json`. Остальные книги читают его через LAMBDA `IDS_*`
   (`IDS_LAB_LEVEL(name)`, `IDS_WS_COIN_LEVEL`, `IDS_CARD_LEVEL`, `IDS_UW_LEVEL(uw, stat)`, `IDS_VAULT_LEVEL`,
   `IDS_PS_PLAYERDATA(key)` → `_IDS!CU:CV` и т. д., см. `*/named_functions.md`). UW/боты/чипы хранятся строками
   вида `"05 | x13 | Cost 11 ⧌ | Next 17 ⧌"` (уровень | значение | цена | следующая цена).
3. `DVT_IDS` — реестр именованных диапазонов и ID всех книг (для IMPORTRANGE).

Для приложения это значит: состояние игрока удобно описывать той же схемой, что и `_IDS`
(лаба → уровень, WS → уровень, UW/бот/чип → стат → уровень, карта → уровень+мастерство, vault → уровень, реликвии/темы
→ владение, модули → редкость/уровень/сабстаты, рекорды по тирам).

## `game_export/export_catalog.json` — позиции JSON-экспорта игры

Официальный экспорт игры `tool_export.json` (в игре: 5 раз тапнуть по Player ID →
Settings → Toggles → External Tools Export → Manual Export) хранит прокачку массивами
по номерам. Этот файл сопоставляет номера с именами приложения:
`labs[i]` ↔ `ResearchLevel[i]`, `workshop.<attack|defense|utility>[i]` ↔ `UpgradeWorkshop*Level[i]`,
`workshop_plus` ↔ `Enhancement*Level`, `uws[slot]` ↔ `UltimateWeaponLevel[3*slot+k]`,
`cards[i]` ↔ `CardLevel[i]`, `bots` ↔ `<Bot>Presets[].Levels` (порядок в сохранении
`[secondary, range, cooldown, primary]`), `guardians[slot]` ↔ `GuardianChipLevel[3*slot+k]`,
`relics[i]` ↔ `RelicsUnlocked[i]` (тип бонуса и значение), `module_info` ↔ `InfoIndex`,
`module_effects` ↔ `Effects[]` модуля, `vault` ↔ `Vault.UpgradesLevel` (VaultID).

Источник номеров — [TheTowerSDK](https://github.com/TmRxJD/TheTowerSDK) (MIT, © 2026 TmRxJD,
см. `LICENSE-TheTowerSDK.txt`): дамп игровых таблиц и каталоги импорта. Скрипт
`tools/extract_export_catalog.py <checkout TheTowerSDK>` только читает данные SDK (код SDK не
запускается) и сводит имена к именам приложения. Парсер — `backend/app/parsers/tool_export.py`.
Зашифрованное сохранение `playerInfo.dat` (заголовок `TDS1`) не читается.
