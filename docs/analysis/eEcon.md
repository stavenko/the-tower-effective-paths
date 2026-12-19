# eEcon — разбор алгоритма (Effective Paths v5.13.03, The Tower)

Таблица: `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`. Лист **eEcon** и связанные с ним **eEcon Stones**, **eEcon Keys**, **eEcon Discount**, а также `_IDS`, `EP_HELPER`, `DVT_*`.

> Обозначения: «формула» — это текст, скопированный из ячейки (userEnteredValue). «Вывод» — моё заключение о поведении функций, тела которых API не отдаёт. Это функции `EPC_*`, `EPG_*`, `EPU_*`, `EPP_*`, `IDS_*`, `LABCOST_*`, `LABDURATION_*`, `WSP*`, `DVT_*`, `MODSTAT_*`, `TTG_*`. Скорее всего, это Named Functions и/или Apps Script. Sheets API v4 не возвращает ни те, ни другие.

---

## 0. Устройство листа

| Область | Что лежит |
|---|---|
| `G3:O` | Видимый «Time & Coin path»: Upgrade, Level, Cost, Duration, Recommended Coin/H, Time to farm, ROI/Day, Upgraded CPK, кумулятивное время |
| `T3:Z` | Stone/Key path, импорт: `=IF(Y3="Stones", {'eEcon Stones'!C3:G}, {'eEcon Keys'!D3:H})` |
| `AC3:AI` | Discount path, импорт: `={'eEcon Discount'!D3:I}` |
| `C6:E` | Скрытые числовые значения: длительность в днях (C), стоимость в монетах (D), время фарма в днях (E) |
| `AK4` | Число шагов пути: `=IF(IDS!E6="✅", 25, 1)`. Если IDS Master подключён, шагов 25, иначе 1 |
| `AK5:AR40` | Итоговые бонусы (All Coins Bonuses) и планировщик субстатов модулей (что даст следующая редкость субстата) |
| `AV3:BA51` | USER INPUTS: пресеты, переключатели, карты, перки |
| `BE5:BQ35` | Stats/Formulas: уровень лабы (BF), цель (BG), максимум (BH), значение (BI); Workshop (BJ/BK); Workshop+ (BL..BN); реликвии (BO); Vault (BP/BQ) |
| `BJ15:BQ24` | UW: владение (BK), уровни апгрейдов UW (BL..BO), Vault-бонус GT; Golden Bot; уровни улучшений модулей (BN21..BO24) |
| `BS4:CQ99` | **Матрица уровней**: строка = состояние после k шагов, столбец = апгрейд (24 шт.) |
| `CR5:DV99` | **eEcon Calculation**: разложение целевой функции на множители для каждой строки-состояния |
| `DW/DX` | Скрытие строк: `DW = ROW()-6>=$AK$4` (строки CS:DV считаются для AK4+1 состояний), `DX = ROW()-5>=$AK$4` (ROI считается для AK4 решений) |
| `DY4:EW99` | **Матрица ROI** (Time Usage vs eEcon Gain) |
| `EX4:FV99` | **Матрица выбора** (Time Path Update Matrix): `=EPP_MATRIX(DY5:EW5)`, one-hot |
| `EX2:FV3` | Флаги «Hide Col» (апгрейд исключён целиком), формулы лежат в `DY2:EW2` |

---

## 1. Что оптимизируется

**eEcon (Effective Economy)** — это безразмерный множитель среднего дохода монет за единицу времени игры (в UI он называется «Avg. CPK», coins per kill). Считается в `DV`:

```
DV5 = IF(DW5, , CZ5*DP5*DT5*DU5)
CZ5 = IF(DW5, , $CS$6*CT5*CU5*CV5*CW5*CX5*CY5)
```

Целиком: `eEcon = Base · Disso · CPK · CardCoins · EOMastery · BHDigestor · GeneratorModule · UW_Sync · Spotlight · WaveBoost`.

Все множители перемножаются. Поэтому относительный прирост eEcon от апгрейда равен относительному приросту того множителя (или произведения множителей), который этот апгрейд меняет. Именно так устроены формулы ROI: `(New/Old - 1)`, где Old/New — только затронутые множители.

Видимые колонки:
- M «ROI / Day» — относительный прирост eEcon (в долях, показан в %) на 1 день затрат;
- N «Upgraded CPK» — eEcon после шага (`EPP_ITEM_EVALUE(G6:G, DV6:DV, AK4)`).

---

## 2. Множители целевой функции (строка 5 = текущее состояние)

| Ячейка | Множитель | Формула (дословно, без `IF(DW5, , …)`) |
|---|---|---|
| `CS5` | Длительность волны, с | `=26+9*IF($BA$41, 1-$AX$41, 1)` (карта Wave Accelerator) |
| `CS6` | **Base Econ** | `=ASE * Tier * Themes * Relic` = `RIGHT($AL$7,…)` · `$AL$10` · `$AL$11` · `$AL$12` |
| `CS8` | TMult (дискретизация времени для Sync) | `=IF($AP$7+$AT$7>0, 10, IF($BK$19, 2, 1))` |
| `CT5` | Disso (Dissonant Echo – Utility) | `TTG_DISSONANT_UTILITY_BOOST($CS$10, $CS$11:$CS$34, BU5)`; CS10 = PB на тире фарма, CS11:CS34 = PB по тирам T1..T24 |
| `CU5` | **CPK** (Coins/Kill) | `EPC_CPK($BK$5, BS5, $BO$22, CI5, $AP$8, $AR$8, CM5, AND($BA$44,$BA$46), CF5, AND($BA$44,$BA$48), CG5, $BP$5)` |
| `CV5` | Карта Coins (+ мастерство) | `EPC_CARD_COINS($BA$32, $AX$32, $BA$33, CA5)` |
| `CW5` | Extra Orb Mastery | `EPC_CARD_EOM($BA$35, CB5, $BA$27)` (BA27 = доля помеченных врагов, 90%) |
| `CX5` | BH Digestor (монеты за free upgrades) | `1+FreeUP*WS`, где `FreeUP=(ATK+DEF+UTI)*IF($AP$6<>0,$AP$6,$AT$6)`, `ATK=EPC_FUP($BK$6,$BA$34,$AX$34,AND($BA$44,$BA$47),CF5,$BO$22,CI5,$AP$9,$AR$9,CN5,$BO$6,$BP$6)`, аналогично DEF/UTI (строки 7, 8), `WS=EPC_WS_FUP(13,$BA$36,$AW$36,$BA$37,CC5)`. Если `$AP$6+$AT$6=0`, множитель равен 1 |
| `CY5` | Generator module (Coin bonus модуля) | `EPG_MODULE_BONUS(MODSTAT_GENERATOR(PrimR, CO5), CL5, $AQ$5, MODSTAT_GENERATOR(AssR, CP5), $BO$21, CK5)` |
| `CZ5` | Произведение | `$CS$6*CT5*CU5*CV5*CW5*CX5*CY5` |
| `DA5` | GComp, средний буст кулдаунов | `EPC_GCOMP($BK$9, BT5, $BA$40, $AX$40, $BO$22, CI5, $AP$12, $AR$12, $BF$10, $BA$26, $AP$7+$AT$7, $CS$5)` |
| `DB5` | MVN cooldown | `EPC_MVN($AP$15,$AT$15, GTcd,BHcd,DWcd, UWCount)`, где `GTcd=EPC_GTCD($BK$15,$BN$15,$BO$24,CJ5,$AP$18,$AR$18)`, `BHcd=EPC_BHCD(...)`, `DWcd=EPU_DWCD(...)` |
| `DC5` | GT bonus (множитель) | `EPC_GTB($BL$15, BV5, AND($BA$44,$BA$49), $BO$24, CJ5, $AP$16, $AR$16, $BP$15)` |
| `DD5` | GT duration | `EPC_GTD($BM$15, BW5, $BO$24, CJ5, $AP$17, $AR$17)` |
| `DE5` | GT cooldown | `ROUND(IF($AP$15+$AT$15<>0, DB5, FLOOR(GTcd))*DA5, 1)` |
| `DF5` | GT Golden Combo | `EPC_GTGC($BO$15>=0, $BO$15, $BA$20, DD5)` |
| `DG5` | BH coin bonus | `EPC_BHCB(BY5, $BA$19)` (BA19 = % врагов, умирающих в BH) |
| `DH5` | BH duration | `EPC_BHD($BM$16, AND($BA$44,$BA$50), $BO$24, CJ5, $AP$19, $AR$19)` |
| `DI5` | BH cooldown | как DE5, через `EPC_BHCD` |
| `DJ5` | DW coin bonus | `EPC_DWCB(BX5)` |
| `DK5` | DW «длительность» | `EPU_DWQ($BM$17, AND($BA$44,$BA$51), $BO$24, CJ5, $AP$22, $AR$22)*4` (количество волн смерти × 4 с) |
| `DL5` | DW cooldown | как DE5, через `EPU_DWCD` |
| `DM5` | Golden Bot bonus | `=($BL$19-1)*$BA$23+1` (BA23 = % врагов, умирающих в GB) |
| `DN5` | GB duration | `$BM$19+CH5/2` |
| `DO5` | GB cooldown | `IFS($AP$7+$AT$7<>0, $BN$19+$BI$29, MAX(cds)<>AVG(cds), $BN$19+$BI$29, TRUE, MIN(MAX(50, AVG(GT,BH,DW cd)*$AY$24/$BA$24), 120+$BI$29))`, при ошибке 120. Смысл: если кулдауны UW совпадают, GB подгоняется под них в отношении AY24/BA24 |
| `DP5` | **UW Sync** | `EPC_SYNC(HasGT,GTm,GTd,GTcd,GTgc, HasBH,BHm,BHd,BHcd, HasDW,DWm,DWd,DWcd, HasGB,GBm,GBd,GBcd)`. Подготовка: `GTcd = IF(DD5>=DE5, 1, DE5*TMult)`, `GTd = MIN(DD5*TMult, GTcd)`, аналогично для остальных |
| `DQ5` | SL coin bonus | `EPC_SLCB(BZ5)` |
| `DR5` | SL angle | `EPC_SLA($BM$18, $BO$24, CJ5, $AP$21, $AR$21)` |
| `DS5` | SL quantity | `EPC_SLQ($BN$18)` |
| `DT5` | **Spotlight** | `IF(NOT($BK$18), 1, 1 + (DQ5-1)*MIN(1, DR5*DS5/360))` |
| `DU5` | **Wave Boost** | см. ниже |
| `DV5` | **eEcon** | `CZ5*DP5*DT5*DU5` |

Wave Boost (`DU5`):
```
WAm = 6500/IF($BA$42, 1+10%*(1+CE5), 1)                       // Wave Accelerator Mastery
IS  = IF($BA$38, $AX$38-(1+$AX$38/10) + IF($BA$39, (100*1.8*(1+CD5)-$AX$38)-((100*1.8*(1+CD5)-$AX$38)/10), 0), 0)   // Intro Sprint (+mastery)
ISd = IF($BA$38, $AX$38 + IF($BA$39, (100*1.8*(1+CD5)-$AX$38), 0), 0)
WS  = EPC_WSM(13, $BA$36, $AW$36, $BA$37, CC5, WAm, ISd)      // Wave Skip (+mastery)
DU5 = 6500/(WAm-IS-WS)
```
Вывод: 6500 — эталонное число волн. Wave Boost показывает, во сколько раз меньше волн приходится реально «играть» за счёт пропусков, а значит, во сколько раз больше дохода получается в единицу времени.

**Sync, вывод.** TMult (×10 при Galaxy Compressor, ×2 при Golden Bot) переводит длительности и кулдауны в целые тики. Если duration ≥ cooldown, кулдаун становится 1 тик, и бонус активен постоянно. Отсюда вывод: `EPC_SYNC` усредняет по времени произведение `Π(1+(m_i−1)·active_i(t))` по циклу (вероятно, по НОК кулдаунов) с учётом перекрытий GT/BH/DW/GB и Golden Combo. Тело функции недоступно.

### 2.1 Значения статов по уровню (колонка `BI`, eEcon!BI5:BI35)

| Строка | Лаба | Max (`BH`) | Значение |
|---|---|---|---|
| 5 | Coins / Kill Bonus | 99 | `=1+(0.02*BF5)` |
| 9 | Recovery Package Chance | 20 | `=BF9*0.2%` |
| 10 | Package After Boss | 1 | — |
| 11 | Workshop Utility Discount | 99 | `=0.5%*BF11` |
| 12 | Labs Coin Discount | 99 | `=0.3%*BF12` |
| 13–15 | Enhancement Atk/Def/Util – Coin Discount | 100 | `=0.3%*BF` |
| 16 | Dissonant Echo – Utility | 20 | `=(1+BF16)*0.5%` |
| 17 | Golden Tower Bonus | 25 | `=0.15*BF17` |
| 18 | Golden Tower Duration | 20 | `=BF18` (секунды) |
| 19 | Death Wave Coin Bonus | 20 | `=1.5+0.05*BF19` |
| 20 | Black Hole Coin Bonus | 20 | `=1+BF20*0.5` |
| 21 | Spotlight Coin Bonus | 20 | `=1+BF21*0.1` |
| 22 | Coins Mastery | 9 | `=1+0.03*(1+BF22)` |
| 23 | Extra Orb Mastery | 9 | `=1+0.04*(1+BF23)` |
| 24 | Wave Skip Mastery | 9 | `=0.1+0.05*BF24` |
| 25 | Intro Sprint Mastery | 9 | `=100*1.8*(1+BF25)` |
| 26 | Wave Accelerator Mastery | 9 | `=1+10%*(1+BF26)` |
| 27 | Standard Perks Bonus | 25 | `=1%*BF27` |
| 28 | Improve Trade-off Perks | 10 | `=1%*BF28` |
| 29 | Gold Bot – Cooldown | 25 | `=-BF29` |
| 30 | Gold Bot – Duration | 20 | `=BF30/2` |
| 31–33, 35 | Assist Substats Gen / Assist Substats Core / Assist Bonus Gen / Primary Bonus Gen | 30 | `=BF*1%` |
| 34 | Module Coin Cost (скидка) | 30 | `=1%*BF34` |

Workshop: `BK5 = 1+BJ5/100` (Coin/Kill), `BK6..8 = 0.5%*BJ` (Free Atk/Def/Util), `BK9 = 6%+0.4%*BJ9` (Recovery Package).
Workshop+: `BN5 = 1+BL5*0.01` (Coin Bonus+, max 300), `BN6 = 1+0.01*BL6` (Free Upgrades+, max 150).
Vault: `BQ5 = BP5*5%` (Coins/Kill), `BQ6..8 = BP*5%`, `BQ15 = BP15*1%` (GT Bonus).
Relics: `BO = IDS_RELIC_STAT(...)`; `AL12 = 1+BO5`.

Карты (`AX`): Coins `=1.1 + lvl*0.05`; Free Upgrades `=3% + lvl*1%`; Wave Skip `SWITCH(lvl, 9%,10%,11%,13%,15%,17%,19%)`; Intro Sprint `SWITCH(lvl, 20,30,40,50,60,80,100)`; Recovery Package `=12% + lvl*3%`; Wave Accelerator `=26% + lvl*4%`.
Мастерства: см. таблицу выше. ISM: `AX39 = 100*1.8*(1+lvl) - AX38`.

Перки (`AX46:AX51`): Coins `=(1+0.15*AX46)*(1+$BI$27)` (AX46 = 5 стаков, итого x1.75); Free Upgrades `=5%*AX47*(1+$BI$27)`; x1.8 Coins/-Health `=1.8*(1+$BI$28)`; GT Bonus x1.5; BH Duration +12s; DW Quantity +1.

Субстаты модулей (`AP`=primary, `AR`=assist, по редкостям в `AL..AN`): CPK `{0.1..0.6}`, Free Upgrade `{2%..12%}`, Package Chance `{5,8,11,15%}`, GT Bonus `{1..4}`, GT Duration `{2,4,7}`, GT CD `{-5,-8,-12}`, BH Duration `{2,3,4}`, BH CD `{-2,-3,-4}`, SL Angle `{3,6,11,15}`, DW Quantity `{1,2,3}`, DW CD `{-6,-10,-13}`.
Уникальные эффекты модулей:
- BH Digestor `{3,5,7,10%}`;
- Galaxy Compressor `{-10,-13,-17,-20}` с;
- Multiverse Nexus `{20,10,1,-10}`.

Ячейки: `AP6/AP7/AP15`, assist — `AT`.

Тир фарма (`AL10`): Tier 1..24 → `1, 1.8, 2.6, 3.4, 4.2, 5, 5.8, 6.6, 7.5, 8.7, 10.3, 12.2, 14.7, 17.6, 21.3, 25.2, 29.1, 33, 40, 48, 60, 72, 86, 103`.

---

## 3. Список апгрейдов (24 столбца) — Time & Coin path

Уровни лежат в `BS..CP`, начальные значения берутся из BF/BL/модулей: `BS5=BF5, BT5=BF9, …, CM5=BL5, CN5=BL6, CO5=IDS_MOD_GENERATOR_LEVEL(...), CP5=IDS_MOD_GENERATOR_ASSIST_LEVEL()`. ROI лежит в `DY..EW`, выбор — в `EX..FU`.

| # | Апгрейд | Ур. | ROI | Затронутые множители (Old) | Стоимость / длительность |
|---|---|---|---|---|---|
| 1 | Coins / Kill Bonus (лаба) | BS | DY | CU | LAB |
| 2 | Recovery Package Chance | BT | DZ | DP (через GComp→кулдауны→Sync); только при Galaxy Compressor | LAB |
| 3 | Dissonant Echo – Utility | BU | EA | CT | LAB |
| 4 | Golden Tower Bonus | BV | EB | DP | LAB; при отсутствии GT исключается |
| 5 | Golden Tower Duration | BW | EC | DP; исключается, если GT уже перманентен и нет GT+ | LAB |
| 6 | Death Wave Coin Bonus | BX | ED | DP | LAB |
| 7 | Black Hole Coin Bonus | BY | EE | DP | LAB |
| 8 | Spotlight Coin Bonus | BZ | EF | DT | LAB |
| 9 | Coins Mastery | CA | EG | CV | LAB "Card Mastery" |
| 10 | Extra Orb Mastery | CB | EH | CW | LAB "Card Mastery" |
| 11 | Wave Skip Mastery | CC | EI | CX·DU | LAB "Card Mastery" |
| 12 | Intro Sprint Mastery | CD | EJ | DU | LAB "Card Mastery" |
| 13 | Wave Accelerator Mastery | CE | EK | DU | LAB "Card Mastery" |
| 14 | Standard Perks Bonus | CF | EL | CU·CX | LAB |
| 15 | Improve Trade-off Perks | CG | EM | CU | LAB |
| 16 | Gold Bot – Duration | CH | EN | DP | LAB |
| 17 | Assist Module Substats – Generator | CI | EO | CU·CX·DP | LAB |
| 18 | Assist Module Substats – Core | CJ | EP | DT·DP | LAB |
| 19 | Assist Module Bonus – Generator | CK | EQ | CY | LAB |
| 20 | Primary Module Bonus – Generator | CL | ER | CY | LAB |
| 21 | Coin Bonus (Enhancement, WS+) | CM | ES | CU | `WSPCOST_SINGLE_ADJUSTED("Coin Bonus", CM+1)`, только FT (без длительности) |
| 22 | Free Upgrades (Enhancement, WS+) | CN | ET | CX | `WSPCOST_SINGLE_ADJUSTED("Free Upgrades", CN+1)` |
| 23 | Primary Module – Generator (уровень модуля) | CO | EU | CY | `INDEX(DVT_Modules!$N$4:$N, CO)*(1-$BI$34)` |
| 24 | Assist Module – Generator (уровень) | CP | EV | CY | то же, для CP |

Где LAB — это `LABCOST_SINGLE_ADJUSTED(<имя лабы из строки 4>, lvl)` и `LABDURATION_SINGLE_ADJUSTED(<имя>, lvl+1)` (источник — `DVT_Laboratory`).

Пример полного ROI (DY5, Coins/Kill):
```
=IFS(
  OR(DY$2, $DX5), ,                                              // столбец скрыт / строка за пределами AK4
  OR(EPG_LEVEL_CHECK(BS5+1, $BG$5, $BH$5), BS$5+$CS$37<=BS5), ,  // превышен target/max или лимит +N уровней
  TRUE, LET(
    Old, CU5,
    New, EPC_CPK($BK$5, BS5+1, $BO$22, CI5, $AP$8, $AR$8, CM5, AND($BA$44,$BA$46), CF5, AND($BA$44,$BA$48), CG5, $BP$5),
    Dur,   LABDURATION_SINGLE_ADJUSTED($DY$4, BS5+1)/$E$4,      // дни / Speed Up
    CostD, LABCOST_SINGLE_ADJUSTED($DY$4, BS5)/($CS$36*23),     // дни фарма при Coin/Hour, 23 ч/день
    _Cost, SWITCH($O$3, "FTO", CostD, "DO", Dur, "Max(D,FT)", MAX(Dur,CostD), Dur+CostD),
  (New/Old-1)/(_Cost)))
```
В строке 99 тот же расчёт записан через `IF($O$3<>"FTO", …, 0)`; результат эквивалентен.

Особые условия:
- **GT Duration (EC):** `AND(DD5>=DE5, NOT(ISNUMBER($BO$15)))` → пусто.
- **WS+ (ES/ET):** `OR(CM5+1>$BM$5, CM$5+$CS$38<=CM5)`. ROI = `(New/Old-1)/CostD`, длительность не учитывается.
- **Модули (EU/EV):** `CO5+1>300` или превышен лимит `$CS$39` (`$CS$40`).
- **Карты-мастерства (EG..EK):** длительность и стоимость берутся по лабе `"Card Mastery"`.

Флаги исключения столбца (`DY2:EW2`, дословно для DY2):
```
=OR(REGEXMATCH(BA12,"^None"), EPG_LEVEL_CHECK(BF5+1,BG5,BH5), AND(BA11, BF5=0, NOT(IDS_LAB_HAS_UNLOCKED(DY4))))
```
Дополнительные условия по столбцам:
- RPC требует `AP7+AT7<>0` (Galaxy Compressor);
- GT* требуют `BK15`, DW — `BK17`, BH — `BK16`, SL — `BK18`, GB — `BK19`;
- мастерства — активную карту (`BA33/35/37/39/42`);
- Std Perks — `BA44` и (`BA46` или `BA47`); ITO — `BA44` и `BA48`;
- Assist-лабы требуют наличия assist-модуля (`AQ5`/`AQ14`);
- WS+ требуют `O3<>"DO"`, лабу "Workshop Enhancements" > 0 и вложений в WS+ Utility > 5e10 (Coin) или > 5e12 (Free Upgrades);
- уровни модулей требуют `O3<>"DO"` и 160 ≤ уровень < 300.

---

## 4. Алгоритм выбора пути (жадный)

1. **Состояние 0** (строка 5) — текущие уровни игрока, взятые из IDS.
2. **Для каждого апгрейда** i считается `ROI_i = (eEcon(lvl_i+1)/eEcon(lvl) − 1) / Cost_i`. Числитель — относительный прирост eEcon (в долях). Знаменатель зависит от режима `O3`:
   - `D+FT` (по умолчанию) — длительность лабы (дни, делённые на Speed Up `E4`) **плюс** время фарма стоимости `cost/(CoinPerHour·23)` в днях;
   - `FTO` — только время фарма;
   - `DO` — только длительность (WS+ и модули тогда исключаются);
   - `Max(D,FT)` — максимум из двух.

   Единица ROI — «доля прироста eEcon в день» (колонка M «ROI / Day»).
3. **Выбор:** `EX5:FU5 = EPP_MATRIX(DY5:EW5)` даёт one-hot вектор с 1 у максимального ROI. Пустые ячейки (исключённые варианты) не участвуют. Тай-брейк не виден; вероятно, побеждает первый столбец (порядок выше).
4. **Обновление уровней:** `BS6 = BS5+EX5` и так далее для всех 24 колонок. Только выбранный апгрейд получает +1.
5. Все множители CS..DV и ROI пересчитываются для новой строки. Повтор AK4 раз (25 шагов).
6. **Ограничения:**
   - `EPG_LEVEL_CHECK(next, target, max)`, вывод: next > max или (target задан и next > target); `BA15` «Ignore Lab Target Levels» обнуляет target (`BG = IF($BA$15, , IDS_LAB_TARGET(...))`);
   - лимит прироста за путь `BS$5+$CS$37<=BS5`, где `CS37 = EPG_MODULE_LEVEL_LIMIT($BA$12)` («10 level» → 10). Отдельные лимиты: `CS38` (WS+, BA13), `CS39`/`CS40` (модули, AO4/AS4);
   - «None» в BA12/BA13/AO4/AS4 отключает категорию целиком.
7. Видимая таблица:

   | Колонка | Формула / смысл |
   |---|---|
   | G | `EPP_ITEM_NAME(EX4:FV99, AK4)` — заголовок выбранного столбца |
   | H | `EPP_ITEM_LEVEL(EX4:FV99, BS4:CQ99, AK4)` — новый уровень |
   | D (стоимость) | `IFS(лабы → LABCOST_SINGLE_ADJUSTED(G6, H6-1); мастерства → LABCOST_SINGLE_ADJUSTED("Card Mastery", H6-1); WS+ → WSPCOST_SINGLE_ADJUSTED(LEFT(G6,LEN(G6)-14), H6); модули → INDEX(DVT_Modules!$N$4:$N, H6-1)*(1-$BI$34))` |
   | E (время фарма) | `D/($CS$36*23)` |
   | C (длительность) | `EPP_LAB_DUR_NON_FORMAT(G6:G, H6:H, AK4, E4)` |
   | K | `EPP_LAB_CPX(G6:H, AK4, E4, 24, "/h")` ≈ стоимость / длительность в часах = Coin/H, нужный, чтобы оплачивать лабы без простоя |
   | M | `EPP_ITEM_ROI(EX4:FV99, DY4:EW99, AK4, 1)` |
   | N | `EPP_ITEM_EVALUE(G6:G, DV6:DV, AK4)` |
   | O | кумулятивная сумма `C+E` (`SCAN`), форматируется через `FORMAT_TIME_YEAR` |
   | R4 | `FORMAT_TIME_YEAR(SUM(C6:C, E6:E))` |

### 4.1 Stone path (`eEcon Stones`, ROI на 1 камень)
Та же модель eEcon (CK..DO), уровни в BS..CJ, ROI в DR..EN, выбор в EO..FK, `ROI = (New/Old−1)/Cost_stones`. Апгрейды:
- UW stone-апгрейды: GT Bonus/Duration/Cooldown/Golden Combo, BH Duration/Cooldown, DW Quantity/Cooldown, SL Angle/Quantity. Стоимость `DVT_UW_COST(uw, prop, lvl+1)`. Цели задаются через `EPG_UW_TARGET_LEVEL(..., $BA$18)`, конец таблицы определяется по `ISBLANK(DVT_UW_COST(...))`;
- «UW CD» (EB) — одновременный апгрейд кулдаунов GT+BH+DW для синхронизации, стоимость равна сумме (только при `CC5>=110`);
- Assist Module Bonus / Substats Gen / Substats Core (улучшения модулей). Стоимость `12+(lvl+1)*3`, max 99/69/69;
- Апгрейд редкости уникального эффекта: BH Digestor / Galaxy Compressor / Multiverse Nexus. Функция `EPP_BEST_ROI_OVER_NEXT_LEVELS(tier, 4, {0,1000,2200,3600}, LAMBDA(target, ...))` — lookahead: лучший ROI среди перескоков на 1..3 редкости, кумулятивная стоимость 1000/2200/3600. Шаговая стоимость в C:G — `{1000,1200,1400}`;
- Разблокировка мастерств (уровень берётся из `BA27/BA28` «Unowned Mastery – Reachable Lab level»): Coins 1250, EOM 750, WSM 1000, ISM 1250, WAM 1000 камней. Пример: Coins Mastery `0.03*(1+RIGHT($BA$27,1))/1250`.

### 4.2 Key path (`eEcon Keys`)
Покупки в Vault за ключи: Coins/Kill, Free Attack/Defense/Utility Upgrade, GT Bonus.
```
DD5 = IFS($DC5, , BS5>=DVT_VAULT_MAX_LEVEL($DD$4), , TRUE, LET(Old, CB5,
      New, EPC_CPK(..., BS5+1), Cost, DVT_VAULT_COST($DD$4, BS5+1), (New/Old-1)/Cost))
```
Переключатель Stones/Keys — `Y3` на eEcon.

### 4.3 Discount path (`eEcon Discount`)
Цель — экономия монет. Множители:
- `BZ = 1/(1-BS*0.5%)` (WS Utility Discount);
- `CA = EPC_LAB_DISCOUNT(BT)`;
- `CB..CD = L5..L7*(1-lvl*0.3%)`, где L5..L7 = монеты, вложенные в WS+ Atk/Def/Util, по `WSP*_TOTAL_COINS_INVESTED`;
- `CE = EPC_MOD_DISCOUNT($BA$7, BX)`.

`CN` «Discount Priority» выбирает категорию (Attack/Defense/Utility/Module/Laboratory) с максимальной абсолютной экономией за день длительности лабы. Дальше конкурируют только ROI этой категории и WS Utility Discount:
- `ROI = (Old/New − 1)/Dur` (для WS Util — `(New/Old−1)/Dur`);
- деление идёт на `LABDURATION_SINGLE_ADJUSTED` без учёта монет.

---

## 5. Таблицы данных для экспорта

| Что | Где |
|---|---|
| Длительность/стоимость лаб по уровню | `DVT_Laboratory!A1:OI104`. Строка 1 — имена лаб (named range `LABS_LabName_Array` = B1:LW1), строка 2 — Duration/Cost, A3:A102 — уровни (`LABS_LabLevel_Array`). Пары столбцов на лабу, в т.ч. "Coins / Kill Bonus", "Card Mastery", "Golden Tower Bonus" и т.д. |
| Условия разблокировки лаб | `DVT_Laboratory_Unlock!A1:C231` |
| Стоимость Workshop / WS+ | `DVT_Workshop!A1:AB10002` (B..G — Workshop, I..Z — Workshop+, в т.ч. "Coin Bonus", "Free Upgrades") |
| Модули: базовые статы по редкости, стоимость уровня, субстаты | `DVT_Modules!A1:AK304`: A2:E17 `MOD_BASE_STAT_ARRAY`, A21:E30 `MOD_*_INCREASE_ARRAY`, **N4:N — Next Coin Cost по уровню**, G:L — assist/enhancement levels («Cost ⧌»), X2:AK76 `DVT_MOD_SubStat_Value_Array` |
| UW: статы и стоимость (камни) по уровню | `DVT_UWs!A1:EO65`. Блоки Golden Tower (Multiplier/Duration/Cooldown/Golden Combo), Black Hole (Size/Duration/Cooldown/Consume), Death Wave, Spotlight; named ranges `DVT_UW_UG_GT_*`, `DVT_UW_UG_BH_*`, `DVT_UW_UG_DW_*`, `DVT_UW_UG_SL_*` |
| Боты (Golden Bot) | `DVT_Bot!A1:CH1000` (`DVT_BOT_STAT(name, prop, lvl)`) |
| Vault (ключи): max level и стоимость по уровням | `DVT_VAULT!A1:AF189` (A — Upgrade, B — Max Level, C.. — Costs) |
| Распределение числа пропусков волн (Wave Skip) | `EP_HELPER!A1:S15`: строки = число пропущенных волн 0..13, столбцы = уровень карты (Locked, Lvl1..7) и уровень мастерства (Lvl0..9); значения — вероятности |
| Множитель тира | `eEcon!AL10` (SWITCH, см. §2.1) |
| Данные игрока | `_IDS!A1:DX300` (пресеты WS+ `_IDS!R4:X21`, модули `_IDS!BQ3:BW5`, P&S `_IDS!CN1:CO…`), `IDS` (ссылка на мастер) |

---

## 6. Что не удалось определить

1. **Тела функций** `EPC_CPK`, `EPC_FUP`, `EPC_WS_FUP`, `EPC_WSM`, `EPC_CARD_WS`, `EPC_CARD_COINS`, `EPC_CARD_EOM`, `EPC_GCOMP`, `EPC_MVN`, `EPC_GTB/GTD/GTCD/GTGC`, `EPC_BHCB/BHD/BHCD`, `EPC_DWCB`, `EPU_DWQ/DWCD`, `EPC_SLCB/SLA/SLQ`, **`EPC_SYNC`**, `EPG_MODULE_BONUS`, `MODSTAT_GENERATOR`, `EPG_LEVEL_CHECK`, `EPG_MODULE_LEVEL_LIMIT`, `TTG_DISSONANT_UTILITY_BOOST`, `EPC_LAB_DISCOUNT`, `EPC_MOD_DISCOUNT`, `EPP_*`, `LABCOST_SINGLE_ADJUSTED`, `LABDURATION_SINGLE_ADJUSTED`, `WSPCOST_SINGLE_ADJUSTED`, `DVT_UW_COST/STAT`, `DVT_VAULT_COST`. Sheets API их не отдаёт. Возможный путь: экспорт файла в .xlsx (Named Functions экспортируются как LAMBDA-имена) или просмотр через Data → Named functions / Extensions → Apps Script в UI. Что делают аргументы, видно по вызовам (§2). Точная математика, например формула CPK = произведение WS·(1+2%·lab)·WS+·перк·ITO·vault·субстат или сумма части слагаемых, требует проверки.
2. **Индексация стоимости:** для лабы берётся `LABCOST(name, lvl)` (текущий уровень), а `LABDURATION(name, lvl+1)` (целевой). Значит, функции используют разные соглашения об индексе, но какие именно — не видно. Скидки (Labs Coin Discount, Labs Speed, реликвии) предположительно учтены в `*_ADJUSTED`.
3. **Тай-брейк** в `EPP_MATRIX` неизвестен. Вероятно, берётся первый максимум.
4. **Возможные ошибки в оригинале** (повторять ли их — решать вам):
   - В EI (WSM) для `EPC_FUP` передаются `$BA$36,$AX$36` (карта Wave Skip) вместо `$BA$34,$AX$34` (карта Free Upgrades), как в CX5.
   - В DZ/EO и в Stones/ED,EE кулдауны BH/DW сравниваются с `GTcd1*GComp` вместо `BHcd1`/`DWcd1`.
5. В этом экземпляре IDS не подключён (`AK4=1`), поэтому видна только одна строка пути. Как формулы ведут себя дальше, восстановлено по строкам 6..99.
