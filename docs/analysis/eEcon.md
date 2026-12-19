# eEcon — разбор алгоритма (Effective Paths v5.13.03, The Tower)

Таблица: `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`. Лист **eEcon** и связанные с ним **eEcon Stones**, **eEcon Keys**, **eEcon Discount**, а также `_IDS`, `EP_HELPER`, `DVT_*`.

> Обозначения: «формула» — текст, скопированный из ячейки. «Тело» — текст LAMBDA именованной функции из экспорта xlsx (полный список — `named_functions.md`). Все функции `EPC_*`, `EPG_*`, `EPU_*`, `EPP_*`, `IDS_*`, `LABCOST_*`, `LABDURATION_*`, `WSP*`, `DVT_*`, `MODSTAT_*`, `TTG_*` — это Named Functions (LAMBDA). Apps Script в книге не используется. Ниже поведение каждой функции описано по её телу; там, где раньше была догадка, сказано, подтвердилась она или нет.

---

## 0. Устройство листа

| Область | Что лежит |
|---|---|
| `G3:O` | Видимый «Time & Coin path»: Upgrade, Level, Cost, Duration, Recommended Coin/H, Time to farm, ROI/Day, Upgraded CPK, кумулятивное время |
| `T3:Z` | Stone/Key path, импорт: `=IF(Y3="Stones", {'eEcon Stones'!C3:G}, {'eEcon Keys'!D3:H})` |
| `AC3:AI` | Discount path, импорт: `={'eEcon Discount'!D3:I}` |
| `C6:E` | Скрытые числовые значения: длительность в днях (C), стоимость в монетах (D), время фарма в днях (E) |
| `AK4` | Число шагов пути: `=IF(IDS!E6="✅", 25, 1)`. Если IDS Master подключён, шагов 25, иначе 1 |
| `AK5:AR40` | Итоговые бонусы (All Coins Bonuses) и планировщик субстатов модулей |
| `AV3:BA51` | USER INPUTS: пресеты, переключатели, карты, перки |
| `BE5:BQ35` | Stats/Formulas: уровень лабы (BF), цель (BG), максимум (BH), значение (BI); Workshop (BJ/BK); Workshop+ (BL..BN); реликвии (BO); Vault (BP/BQ) |
| `BJ15:BO19` | UW: владение (`BK15:BK18 = IDS_UW_OWN(...)`), **стоун-уровни** UW (`BL..BO = LEFT(IDS_UW_LEVEL(uw, stat),2)+0`; `BO15` = −1, если Golden Combo закрыт); Golden Bot (`BK19 = IDS_BOT_OWN`, `BL19:BN19 = DVT_BOT_STAT("Golden Bot", Bonus/Duration/Cooldown, lvl)`) |
| `BN21:BO24` | Стоун-уровни улучшений ассист-модулей: `BO21` — Assist Bonus Generator (`_IDS!BR4`), `BO22` — Assist Substats Generator (`_IDS!BR5`), `BO24` — Assist Substats Core (`_IDS!BW5`); число берётся через `XLOOKUP` по `DVT_Modules!K/L → G` |
| `BS4:CQ99` | **Матрица уровней**: строка = состояние после k шагов, столбец = апгрейд (24 шт.) |
| `CR5:DV99` | **eEcon Calculation**: разложение целевой функции на множители для каждой строки-состояния |
| `DW/DX` | Скрытие строк: `DW = ROW()-6>=$AK$4`, `DX = ROW()-5>=$AK$4` |
| `DY4:EW99` | **Матрица ROI** |
| `EX4:FV99` | **Матрица выбора**: `=EPP_MATRIX(DY5:EW5)`, one-hot |
| `EX2:FV3` | Флаги «Hide Col» (формулы в `DY2:EW2`) |

---

## 1. Что оптимизируется

**eEcon (Effective Economy)** — безразмерный множитель среднего дохода монет за единицу времени игры (в UI — «Avg. CPK»). Считается в `DV`:

```
DV5 = IF(DW5, , CZ5*DP5*DT5*DU5)
CZ5 = IF(DW5, , $CS$6*CT5*CU5*CV5*CW5*CX5*CY5)
```

Целиком: `eEcon = Base · Disso · CPK · CardCoins · EOMastery · BHDigestor · GeneratorModule · UW_Sync · Spotlight · WaveBoost`.

Все множители перемножаются, поэтому относительный прирост eEcon от апгрейда равен относительному приросту затронутого множителя. Так и устроены формулы ROI: `(New/Old - 1)`, где Old/New — только затронутые множители.

### 1.1 Полная формула eEcon (до входов игрока и таблиц)

Обозначения: `L_x` — уровень лабы x (столбцы BS..CL текущей строки, старт — `IDS_LAB_LEVEL`), `s_x` — стоун-уровень UW/ассиста, `P_x`/`A_x` — субстат основного/ассист-модуля (`AP`/`AR`), `V_x` — уровень Vault (`BP`), `R_x` — реликвия (`BO`, `IDS_RELIC_STAT`).
Общий коэффициент переноса субстатов ассиста (одинаков во всех `EPC_*`): `SAC = (1 + stone_sac + lab_sac)·0.01`, где для Generator `stone_sac = BO22`, `lab_sac = L(Assist Module Substats – Generator)` (CI), для Core `stone_sac = BO24`, `lab_sac = CJ`. Вклад субстата: `SUB = P + A·SAC`.

```
Base      = ASE · Tier · Themes · Relic                          (CS6)
            ASE   = число из IDS_PS_COIN_MULTIPLIER() ("x3.5" → 3.5), если '_IDS'!CO1="✅", иначе 1
            Tier  = SWITCH(тир фарма) {1, 1.8, 2.6, … 86, 103}      (AL10)
            Themes= IDS_RELIC_STAT("TS Coin Bonus")                (AL11; не IDS_THEMES_BOOST — тот сломан, см. §6)
            Relic = 1 + R_coins                                    (AL12 = 1+BO5)

Disso     = TTG_DISSONANT_UTILITY_BOOST(PB_cur, PB_T1..T24, L_DEU)
          = 1 + 2·( Σ_{t≠cur} w(PB_t)·(L_DEU+1)·0.5% + w(PB_cur) ),   w(x) = (MIN(5000,x)/5000)^1.75
            PB_cur = MIN(5000, IDS_DISSONANT_PB("Utility", тир)), PB_t = IDS_DISSONANT_PBS("Utility") (_IDS!CO3:CR26)

CPK       = EPC_CPK = (WS_cpk·(1+0.02·L_cpk) + SUB_cpk) · (1+0.01·L_WS+coin)^2 · PERK · CTO · (1+0.05·V_cpk)
            WS_cpk = BK5 = 1+BJ5/100;  PERK = 1.75·(1+0.01·L_SPB) при перке Coins (5 стаков зашиты), иначе 1
            CTO = 1.8·(1+0.01·L_ITO) при trade-off перке x1.8 Coins, иначе 1

CardCoins = EPC_CARD_COINS = IF(card, AX32·IF(mastery, 1+0.03·(1+L_CM), 1), 1),   AX32 = 1.1+0.05·lvl карты
EOM       = EPC_CARD_EOM   = IF(mastery, 1+0.04·(1+L_EOM)·MIN(1, BA27), 1)        (BA27 = доля помеченных врагов)

BHDigestor= IF(Dig=0, 1, 1 + (FU_atk+FU_def+FU_uti)·Dig·WSf)                    (CX5; Dig = AP6 или AT6, 3/5/7/10%)
            FU_k = EPC_FUP = (BK_k + IF(card FU, AX34, 0) + IF(perk FU, 0.25·(1+0.01·L_SPB), 0) + SUB_k)
                             · (1+0.01·L_WS+FU) · (1+R_k) · (1+0.05·V_k)
            WSf  = EPC_WS_FUP(13, …) = Σ_{k=0..12} (k+1)·P(skip=k)                 (P — из EP_HELPER)

GenModule = EPG_MODULE_BONUS(PrimB, L_PMBG, hasAssist, AssB, BO21, L_AMBG)
          = ((PrimB−1)·(1+L_PMBG/100)+1) · IF(hasAssist, (AssB−1)·(1+BO21+L_AMBG)·0.01+1, 1)
            PrimB/AssB = MODSTAT_GENERATOR(rarity, level)  (см. §2.2)

UW_Sync   = EPC_SYNC(GT, BH, DW, GB)                                              (DP5, §2.3)
Spotlight = IF(SL, 1 + (SLm−1)·MIN(1, SLa·SLq/360), 1)                             (DT5)
            SLm = EPC_SLCB = 1+0.1·L_SLCB;  SLa = EPC_SLA = 30+s_SLA+SUB_core+4;  SLq = EPC_SLQ = 1+s_SLQ
WaveBoost = 6500 / (WAm − IS − WSm)                                               (DU5, §2.4)
```

Видимые колонки:
- M «ROI / Day» — относительный прирост eEcon (в долях, показан в %) на 1 день затрат;
- N «Upgraded CPK» — eEcon после шага (`EPP_ITEM_EVALUE(G6:G, DV6:DV, AK4)`; функция только форматирует `DV` через `FORMAT_NUMBER`).

---

## 2. Множители целевой функции (строка 5 = текущее состояние)

| Ячейка | Множитель | Формула ячейки → тело функции |
|---|---|---|
| `CS5` | Длительность волны, с | `=26+9*IF($BA$41, 1-$AX$41, 1)` (карта Wave Accelerator) |
| `CS6` | **Base Econ** | `ASE * Tier * Themes * Relic` (см. §1.1) |
| `CS8` | TMult | `=IF($AP$7+$AT$7>0, 10, IF($BK$19, 2, 1))`. **Замечание:** Galaxy Compressor в `AP7/AT7` задан отрицательными числами (−10…−20), поэтому условие `>0` никогда не выполняется и ×10 фактически не включается (в других местах стоит `<>0`). Похоже на ошибку в оригинале |
| `CT5` | Disso | `TTG_DISSONANT_UTILITY_BOOST($CS$10, $CS$11:$CS$34, BU5)`. Тело: `1 + 2*(others*((echo_level+1)*0.5%) + current)`, `waveToBonus(x) = (MIN(5000,x)/5000)^1.75`. Варианты `_ATTACK/_DEFENSE/_UW/_BOOST` идентичны, но с коэффициентом 4 |
| `CU5` | **CPK** | `EPC_CPK($BK$5, BS5, $BO$22, CI5, $AP$8, $AR$8, CM5, AND($BA$44,$BA$46), CF5, AND($BA$44,$BA$48), CG5, $BP$5)`. Тело: `(WS*LAB+SUBSTAT)*WSE*PERK*CTO*VAULT`, `LAB=1+0.02*lab_lvl`, `WSE=(1+0.01*wse_lvl)^2`, `PERK=(1+0.15*5)*(1+0.01*spb_lvl)`, `CTO=1.8*(1+0.01*ito_lvl)`, `VAULT=1+vault_lvl*5%` |
| `CV5` | Карта Coins | `EPC_CARD_COINS($BA$32, $AX$32, $BA$33, CA5)` → `card_val*IF(has_mastery, 1+0.03*(1+mastery_lvl), 1)` |
| `CW5` | Extra Orb Mastery | `EPC_CARD_EOM($BA$35, CB5, $BA$27)` → `1+0.04*(1+mastery_lvl)*MIN(1, hit_pct)` |
| `CX5` | BH Digestor | `1+FreeUP*WS`, `FreeUP=(ATK+DEF+UTI)*IF($AP$6<>0,$AP$6,$AT$6)`; `ATK/DEF/UTI = EPC_FUP(...)` с `$BK$6..8`, `$AP$9..11`, `$AR$9..11`, `$BO$6..8`, `$BP$6..8`; `WS=EPC_WS_FUP(13,$BA$36,$AW$36,$BA$37,CC5)`. Тело `EPC_FUP`: `(WS+CARD+PERK+SUBSTAT)*WSE*RELIC*VAULT`, `PERK=5%*5*(1+1%*spb_lvl)` |
| `CY5` | Generator module | `EPG_MODULE_BONUS(MODSTAT_GENERATOR(PrimR, CO5), CL5, $AQ$5, MODSTAT_GENERATOR(AssR, CP5), $BO$21, CK5)` |
| `CZ5` | Произведение | `$CS$6*CT5*CU5*CV5*CW5*CX5*CY5` |
| `DA5` | GComp (множитель кулдаунов) | `EPC_GCOMP($BK$9, BT5, $BA$40, $AX$40, $BO$22, CI5, $AP$12, $AR$12, $BF$10, $BA$26, $AP$7+$AT$7, $CS$5)`. Тело: `RPC = WS + 0.2%*lab + CARD + SUBSTAT`; `RPCB = IF(pab_lvl=1, (RPC*(boss_wave-1)+1)/boss_wave, RPC)`; `PTG = -gcomp*RPCB`; результат `1-PTG/(wave_dur+PTG)` = `W/(W+|gcomp|·RPCB)` |
| `DB5` | MVN cooldown | `EPC_MVN($AP$15,$AT$15, GTcd,BHcd,DWcd, UWCount)`. Тело: `CD = SUM(gtcd,bhcd,dwcd)/uwcount + IF(mvn<>0, mvn, assmvn)`; округление «к чётному» на .5 (`IF(MOD(CD,1)=0.5, IF(MOD(FLOOR(CD),2)=0, FLOOR(CD), CEILING(CD)), ROUND(CD))`); 0, если MVN нет |
| `DC5` | GT bonus | `EPC_GTB($BL$15, BV5, AND($BA$44,$BA$49), $BO$24, CJ5, $AP$16, $AR$16, $BP$15)`. Тело: `(STONE+LAB)*PERK + SUBSTAT*VAULT`, `STONE=5+0.8*stone_lvl`, `LAB=0.15*lab_lvl`, `PERK=1.5`, `VAULT=1+vault_lvl*1%` (Vault умножает только субстат — так написано в теле) |
| `DD5` | GT duration | `EPC_GTD(...)` → `15+stone_lvl + lab_lvl + SUBSTAT` |
| `DE5` | GT cooldown | `ROUND(IF($AP$15+$AT$15<>0, DB5, FLOOR(GTcd,1))*DA5, 1)`, `GTcd = EPC_GTCD = IF(has_gt, 300-10*stone_lvl + SUBSTAT, 0)` |
| `DF5` | GT Golden Combo | `EPC_GTGC($BO$15>=0, $BO$15, $BA$20, DD5)` → `POW(1+0.03%*(1+stone_lvl), kps*gtd)` (BA20 = убийств/с) |
| `DG5` | BH coin bonus | `EPC_BHCB(BY5, $BA$19)` → `((1+0.5*lab_lvl)-1)*kill_pct+1` |
| `DH5` | BH duration | `EPC_BHD(...)` → `15+stone_lvl + IF(perk,12,0) + SUBSTAT` |
| `DI5` | BH cooldown | как DE5, `EPC_BHCD = IF(has_bh, 200-10*stone_lvl + SUBSTAT, 0)` |
| `DJ5` | DW coin bonus | `EPC_DWCB(BX5)` → `1.5+0.05*lab_lvl` |
| `DK5` | DW «длительность» | `EPU_DWQ(...)*4`, `EPU_DWQ = 1+stone_lvl + IF(perk,1,0) + prim_sub + FLOOR(ass_sub*SAC)` |
| `DL5` | DW cooldown | как DE5, `EPU_DWCD = IF(has_dw, 300-10*stone_lvl + SUBSTAT, 0)` |
| `DM5` | Golden Bot bonus | `=($BL$19-1)*$BA$23+1` |
| `DN5` | GB duration | `$BM$19+CH5/2` |
| `DO5` | GB cooldown | `IFS($AP$7+$AT$7<>0, $BN$19+$BI$29, MAX(cds)<>AVG(cds), $BN$19+$BI$29, TRUE, MIN(MAX(50, AVG(cds)*$AY$24/$BA$24), 120+$BI$29))`, при ошибке 120 |
| `DP5` | **UW Sync** | `EPC_SYNC(...)`, см. §2.3 |
| `DQ5..DS5` | SL bonus/angle/qty | `EPC_SLCB = 1+0.1*lab_lvl`; `EPC_SLA = 30+stone_lvl + SUBSTAT + 4` (EnemyMinSize); `EPC_SLQ = 1+stone_lvl` |
| `DT5` | **Spotlight** | `IF(NOT($BK$18), 1, 1 + (DQ5-1)*MIN(1, DR5*DS5/360))` |
| `DU5` | **Wave Boost** | §2.4 |
| `DV5` | **eEcon** | `CZ5*DP5*DT5*DU5` |

**Важно:** статы UW (GT Bonus/Duration/Cooldown, BH Duration/Cooldown, DW Quantity/Cooldown, SL Angle/Quantity) на этом листе считаются **линейными формулами внутри `EPC_*`** от стоун-уровня, а не через таблицу `DVT_UWs` (таблица используется только для стоимости в `eEcon Stones`).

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
| 31–33, 35 | Assist Substats Gen / Core / Assist Bonus Gen / Primary Bonus Gen | 30 | `=BF*1%` |
| 34 | Module Coin Cost (скидка) | 30 | `=1%*BF34` |

Колонка BI — только справочная. Сами множители в CS..DV считаются функциями `EPC_*` напрямую от уровней BS..CP, и коэффициенты в телах совпадают с BI (2%/ур. CPK, 0.2% RPC, 0.15 GT Bonus, 0.5 BH, 0.05 DW, 0.1 SL, 0.03/0.04 мастерства).

Workshop: `BK5 = 1+BJ5/100` (Coin/Kill), `BK6..8 = 0.5%*BJ` (Free Atk/Def/Util), `BK9 = 6%+0.4%*BJ9` (Recovery Package). Совпадает с `DVT_WS_VALUE` (`"Free Attack Upgrade", 0.5%*ws_level`, `"Package Chance", 6%+0.4%*ws_level`).
Workshop+: `BN5 = 1+BL5*0.01` (Coin Bonus+), `BN6 = 1+0.01*BL6` (Free Upgrades+). **Замечание:** в `EPC_CPK` Coin Bonus+ входит **в квадрате**: `WSE = (1+0.01*wse_lvl)^2`; в `EPC_FUP` — в первой степени.
Vault: в функции передаётся **уровень** (`BP`), процент считается внутри: CPK и Free Upgrades `1+lvl*5%`, GT Bonus `1+lvl*1%`.

Карты (`AX`): Coins `=1.1 + lvl*0.05`; Free Upgrades `=3% + lvl*1%`; Wave Skip `SWITCH(lvl, 9%,…,19%)`; Intro Sprint `SWITCH(lvl, 20,…,100)`; Recovery Package `=12% + lvl*3%`; Wave Accelerator `=26% + lvl*4%`.

Перки: в функциях число стаков **зашито** — Coins `(1+0.15*5)`, Free Upgrades `5%*5`; значение `AX46/AX47` на листе в расчёт не попадает. x1.8 Coins/−Health: `1.8*(1+1%*ito_lvl)`; GT Bonus ×1.5; BH Duration +12 с; DW Quantity +1.

Субстаты модулей (`AP`=primary, `AR`=assist): значения по редкостям — `IDS_MOD_*_SUBSTAT(name, stat)` (столбец 4 блока субстатов в `_IDS!BK27:BN…`; число видимых субстатов зависит от уровня модуля: `IFS(level>=241,8, >=201,7, >=161,6, >=141,5, >=101,4, >=41,3, TRUE,2)` — тело `IDS_MOD_SUBSTATS_HELPER`).
Уникальные эффекты модулей (хардкод в `AP6/AP7/AP15`, assist — `AT`): BH Digestor `{3,5,7,10%}`; Galaxy Compressor `{-10,-13,-17,-20}` с; Multiverse Nexus `{20,10,1,-10}`.

Тир фарма (`AL10`): Tier 1..24 → `1, 1.8, 2.6, 3.4, 4.2, 5, 5.8, 6.6, 7.5, 8.7, 10.3, 12.2, 14.7, 17.6, 21.3, 25.2, 29.1, 33, 40, 48, 60, 72, 86, 103`.

### 2.2 MODSTAT_GENERATOR (и остальные MODSTAT_*)

```
MODSTAT_GENERATOR(rarity, level) = IF(rarity<>"" AND level>0,
   ROUND( ( VLOOKUP(rarity_word, MOD_BASE_STAT_ARRAY, 4)
            + SUMPRODUCT( clamp(level − MOD_STEPS_INCREASE, 0, MOD_STEPS_INCREASE_NEXT − MOD_STEPS_INCREASE),
                          MOD_GENERATOR_INCREASE_ARRAY ) )
          * IF(RIGHT(rarity,1)="*", 1 + MID(rarity,11,1)*0.04, 1) + 1, 3),
   1)
```
`MOD_BASE_STAT_ARRAY = DVT_Modules!A3:E17` (столбец 2 Cannon, 3 Armor, 4 Generator, 5 Core), `MOD_STEPS_INCREASE = DVT_Modules!A21:A30`, `..._NEXT = A22:A31`, `MOD_GENERATOR_INCREASE_ARRAY = D21:D30`. Звёзды (`"Ancestral 3*"`) дают +4% за звезду. Результат — множитель «1+бонус».

### 2.3 EPC_SYNC (подтверждено по телу)

Подготовка в `DP5`:
```
GTcd = IF(DD5>=DE5, 1, DE5*TMult);  GTd = MIN(DD5*TMult, GTcd)   // аналогично BH, DW, GB
GTm = DC5, BHm = DG5, DWm = DJ5, GBm = DM5, GTgc = DF5
```
Тело `EPC_SYNC`:
1. Для каждой UW строится вектор длины `n = cd` (в тиках): первые `n−d` элементов = 1, последние `d` = множитель (`GTM*GTGC` для GT, `BHM`, `DWM`, `GBM`). То есть все UW **стартуют одновременно в t=0**, активная фаза — в конце цикла.
2. Ширина блока `w` для UW = максимум `GCD(n_i, n_j)` по остальным имеющимся UW. Вектор сворачивается в блоки по `w` (`WRAPCOLS` + `AVERAGE` по строке) — то есть разрешение по времени огрубляется до `w` тиков.
3. Берётся `LCM` длин свёрнутых векторов, по этому периоду считается поэлементное произведение множителей (с циклическим повтором), результат — `AVERAGE(PROD)`.

Значит, прежний вывод «усреднение произведения по НОК кулдаунов» подтверждён, но с уточнениями: фазы фиксированы (общий старт), а внутри цикла есть усреднение блоками ширины `w` (это приближение, а не точная симуляция). Golden Combo входит как множитель к активной фазе GT. Если duration ≥ cooldown, `cd = 1` тик и UW даёт свой множитель постоянно. `EPC_SYNC_OLD` — то же самое с неиспользуемой локальной функцией `REPEAT`, на листах не вызывается.

### 2.4 Wave Boost (`DU5`)

```
WAm = 6500/IF($BA$42, 1+10%*(1+CE5), 1)                                   // Wave Accelerator Mastery
IS  = IF($BA$38, $AX$38-(1+$AX$38/10) + IF($BA$39, (180*(1+CD5)-$AX$38)-((180*(1+CD5)-$AX$38)/10), 0), 0)
ISd = IF($BA$38, $AX$38 + IF($BA$39, 180*(1+CD5)-$AX$38, 0), 0)
WSm = EPC_WSM(13, $BA$36, $AW$36, $BA$37, CC5, WAm, ISd)
DU5 = 6500/(WAm-IS-WSm)
```
(`180*(1+CD5)` в ячейке записано как `100*1.8*(1+CD5)`.)
Тела:
- `EPC_WSM(skips, has_card, card_lvl, has_mastery, mastery_lvl, wam, isd) = IF(has_card, SUMPRODUCT(SEQUENCE(skips), MAP(SEQUENCE(skips), EPC_CARD_WS(...)))*(wam-isd), 0)` = `E[skip]·(WAm−ISd)`, где `E[skip] = Σ_{s=1..13} s·P(s)`.
- `EPC_CARD_WS(skip, …) = XLOOKUP(skip, EP_HELPER!A2:A15, INDEX(EP_HELPER!B2:S15, , offset))`, `offset = IF(has_ws, IF(has_mastery, 9+mastery_lvl, 1+card_lvl), 1)`: столбец B — Locked, C..I — карта Lvl1..7, J..S — мастерство Lvl0..9.
- `EPC_WS_FUP(skips, …) = SUMPRODUCT(SEQUENCE(skips), MAP(SEQUENCE(skips,1,0), EPC_CARD_WS(...)))` = `Σ_{k=0..12} (k+1)·P(k)` = ожидаемое число «пройденных» волн на одну сыгранную (1 + пропуски); P(13) не учитывается.

Итог: `WaveBoost = 6500 / (WAm − IS − E[skip]·(WAm − ISd))`. Вывод о смысле (6500 — эталонное число волн; буст = во сколько раз меньше волн реально играется) подтверждён структурой формулы.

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
| 21 | Coin Bonus (Enhancement, WS+) | CM | ES | CU | `WSPCOST_SINGLE_ADJUSTED("Coin Bonus", CM+1)`, только FT |
| 22 | Free Upgrades (Enhancement, WS+) | CN | ET | CX | `WSPCOST_SINGLE_ADJUSTED("Free Upgrades", CN+1)` |
| 23 | Primary Module – Generator (уровень) | CO | EU | CY | `INDEX(DVT_Modules!$N$4:$N, CO)*(1-$BI$34)` |
| 24 | Assist Module – Generator (уровень) | CP | EV | CY | то же, для CP |

LAB — `LABCOST_SINGLE_ADJUSTED(<имя из строки 4>, lvl)` и `LABDURATION_SINGLE_ADJUSTED(<имя>, lvl+1)`.

### 3.1 Стоимость и длительность (подтверждено по телам)

```
LABCOST_SINGLE_ADJUSTED(name, lvl)     = DVT_LAB_COST(name, lvl) * (1 - LAB_COIN_DISCOUNT())
LABDURATION_SINGLE_ADJUSTED(name, lvl) = DVT_LAB_DURATION(name, lvl) / LAB_SPEED_TOTAL()
LAB_COIN_DISCOUNT() = IDS_LAB_LEVEL("Labs Coin Discount")*0.003
LAB_SPEED_TOTAL()   = (1+IDS_LAB_LEVEL("Labs Speed")*0.02) * (1+IDS_RELIC_STAT("Lab Speed"))

DVT_LAB_COST(name, lvl)     = XLOOKUP(MAX(1, lvl+1), SEQUENCE(101,1,0,1), INDEX(DVT_Laboratory!$C$2:$ADL$102, 0, MATCH(name, $B$1:$1, 0)))
DVT_LAB_DURATION(name, lvl) = XLOOKUP(lvl, SEQUENCE(100,1,1,1),    INDEX(DVT_Laboratory!$B$3:$ADL$102, 0, MATCH(name, $B$1:$1, 0)))
```
В `DVT_Laboratory` имя лабы стоит над столбцом Duration, Cost — следующий столбец; строка 3 = уровень 1. Поэтому `DVT_LAB_COST(name, lvl)` берёт Cost из строки уровня `lvl+1`, а `DVT_LAB_DURATION(name, lvl+1)` — Duration из той же строки уровня `lvl+1`. **Прежняя неясность с индексацией снята:** обе функции указывают на один и тот же следующий уровень. Длительности в таблице хранятся в днях. Скидки: только Labs Coin Discount (0.3%/ур.) для монет и Labs Speed (2%/ур.) × реликвия Lab Speed для времени; ускорение Speed Up (`E4`) делится отдельно в формуле ROI.

```
WSPCOST_SINGLE_ADJUSTED(name, level) = INDEX(DVT_Workshop!$I$3:$Z$602, level, MATCH(name, $I$1:$Z$1, 0))
   * (1 - IDS_VAULT_LEVEL("Enhancements Discount")*2.5%)
   * (1 - 0.3% * <уровень лабы Enhancement Attack/Defense/Utility – Coin Discount по группе столбцов I:N / O:T / U:Z>)
```
В `DVT_Workshop` строка 2 — уровень 0 (стоимость 0), строка 3 — уровень 1 (5e9). Значит, `WSPCOST(name, CM+1)` — стоимость покупки следующего уровня. `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(name, L)` = сумма строк 2..L+1 (уровни 0..L−1) × только Vault-скидка; **лабораторная скидка Enhancement в кумулятивной функции не применяется** (расхождение с одиночной).

Модули: `DVT_Modules!N4:N` — стоимость перехода с уровня k на k+1 (`MOD_TOTAL_COINS_INVESTED` суммирует `N4..N(lvl−1)` для уровня lvl, что согласуется). Скидка `(1-$BI$34)` = Module Coin Cost 1%/ур.

### 3.2 Пример полного ROI (DY5, Coins/Kill)
```
=IFS(
  OR(DY$2, $DX5), ,
  OR(EPG_LEVEL_CHECK(BS5+1, $BG$5, $BH$5), BS$5+$CS$37<=BS5), ,
  TRUE, LET(
    Old, CU5,
    New, EPC_CPK($BK$5, BS5+1, …),
    Dur,   LABDURATION_SINGLE_ADJUSTED($DY$4, BS5+1)/$E$4,      // дни / Speed Up
    CostD, LABCOST_SINGLE_ADJUSTED($DY$4, BS5)/($CS$36*23),     // дни фарма при Coin/Hour, 23 ч/день
    _Cost, SWITCH($O$3, "FTO", CostD, "DO", Dur, "Max(D,FT)", MAX(Dur,CostD), Dur+CostD),
  (New/Old-1)/(_Cost)))
```
`CS36 = UNFORMAT_NUMBER(IDS_PS_PLAYERDATA("Coin / Hour"))` (разбор суффиксов K/M/B/T/q/Q/s/S/O/N/D/aa..az). На eEcon ROI считается инлайн; в отличие от `EPG_LAB_COST` (используется на eDamage), здесь нет защиты «если стоимость в днях ≤ 0, взять только длительность».

`EPG_LEVEL_CHECK(cur, target, max) = cur > IF(LEN(target), target, max)`. **Уточнение догадки:** если цель задана, максимум не проверяется вовсе; если цели нет — сравнение с max.
`EPG_MODULE_LEVEL_LIMIT(text)`: первое слово строки — `"none"`→0, `"all"`→300, число→число, иначе 0.

Особые условия:
- **GT Duration (EC):** `AND(DD5>=DE5, NOT(ISNUMBER($BO$15)))` → пусто.
- **WS+ (ES/ET):** `OR(CM5+1>$BM$5, CM$5+$CS$38<=CM5)`. ROI = `(New/Old-1)/CostD`, длительность не учитывается.
- **Модули (EU/EV):** `CO5+1>300` или превышен лимит `$CS$39` (`$CS$40`).
- **Карты-мастерства (EG..EK):** длительность и стоимость берутся по лабе `"Card Mastery"`.

Флаги исключения столбца (`DY2:EW2`, для DY2):
```
=OR(REGEXMATCH(BA12,"^None"), EPG_LEVEL_CHECK(BF5+1,BG5,BH5), AND(BA11, BF5=0, NOT(IDS_LAB_HAS_UNLOCKED(DY4))))
```
`IDS_LAB_HAS_UNLOCKED(name)`: берёт тир разблокировки из `DVT_Laboratory_Unlock!B`, PB игрока на этом тире (`IDS_PS_TIER_PB`) и сравнивает с волной из `DVT_Laboratory_Unlock!C` (`DVT_HAS_LAB_UNLOCKED`: тир меньше — открыта; тот же тир — волна PB ≥ волны разблокировки; `"T0 "` — всегда).
Дополнительные условия по столбцам:
- RPC требует `AP7+AT7<>0` (Galaxy Compressor);
- GT* требуют `BK15`, DW — `BK17`, BH — `BK16`, SL — `BK18`, GB — `BK19`;
- мастерства — активную карту (`BA33/35/37/39/42`);
- Std Perks — `BA44` и (`BA46` или `BA47`); ITO — `BA44` и `BA48`;
- Assist-лабы требуют наличия assist-модуля (`AQ5`/`AQ14`);
- WS+ требуют `O3<>"DO"`, лабу "Workshop Enhancements" > 0 и вложений в WS+ Utility > 5e10 (Coin) или > 5e12 (Free Upgrades);
- уровни модулей требуют `O3<>"DO"` и 160 ≤ уровень < 300.

---

## 4. Алгоритм выбора пути (жадный, подтверждён по телам EPP_*)

1. **Состояние 0** (строка 5) — текущие уровни игрока, взятые из IDS.
2. **Для каждого апгрейда** i считается `ROI_i = (eEcon(lvl_i+1)/eEcon(lvl) − 1) / Cost_i`. Знаменатель зависит от режима `O3`:
   - `D+FT` (по умолчанию, ветка «иначе» в SWITCH) — длительность лабы (дни / Speed Up `E4`) **плюс** время фарма `cost/(CoinPerHour·23)`;
   - `FTO` — только время фарма;
   - `DO` — только длительность (WS+ и модули тогда исключаются);
   - `Max(D,FT)` — максимум из двух.
3. **Выбор** — тело `EPP_MATRIX`:
   ```
   LAMBDA(line_roi, LET(
     maxROI, MAX(FILTER(line_roi, line_roi<>"")),
     firstMaxCol, MIN(FILTER(COLUMN(line_roi), line_roi=maxROI)),
     ARRAYFORMULA(IF(line_roi="","", IF((line_roi=maxROI)*(COLUMN(line_roi)=firstMaxCol),1,"")))))
   ```
   Пустые ячейки исключаются; выбирается максимальный ROI; **при равенстве — самый левый столбец** (подтверждено). Отрицательные ROI не отбрасываются: если все непустые ROI отрицательны, выберется наибольший из них.
4. **Обновление уровней:** `BS6 = BS5+EX5` и так далее. Пустая строка `""` в матрице выбора при сложении даёт 0, так что +1 получает только выбранный апгрейд.
5. Все множители и ROI пересчитываются для новой строки. Повтор AK4 раз (25 шагов).
6. **Ограничения:**
   - `EPG_LEVEL_CHECK(next, target, max)` (см. §3.2); `BA15` «Ignore Lab Target Levels» обнуляет target (`BG = IF($BA$15, , IDS_LAB_TARGET(...))`). `IDS_LAB_TARGET` при ошибке возвращает пусто, `IDS_LAB_LEVEL` — 0;
   - лимит прироста за путь `BS$5+$CS$37<=BS5`, где `CS37 = EPG_MODULE_LEVEL_LIMIT($BA$12)` («10 level» → 10, «All» → 300, «None» → 0). Отдельные лимиты: `CS38` (WS+, BA13), `CS39`/`CS40` (модули, AO4/AS4).
7. Видимая таблица (тела функций):

   | Колонка | Формула / тело |
   |---|---|
   | G | `EPP_ITEM_NAME(EX4:FV99, AK4)`: для каждой строки данных `INDEX(header, MATCH(1, row, 0))` — заголовок первого столбца с 1 |
   | H | `EPP_ITEM_LEVEL(EX4:FV99, BS4:CQ99, AK4)`: уровень **до** шага из той же строки + 1 |
   | D (стоимость) | `IFS(лабы → LABCOST_SINGLE_ADJUSTED(G6, H6-1); мастерства → "Card Mastery"; WS+ → WSPCOST_SINGLE_ADJUSTED(LEFT(G6,LEN(G6)-14), H6); модули → INDEX(DVT_Modules!$N$4:$N, H6-1)*(1-$BI$34))` |
   | E | `D/($CS$36*23)` |
   | C | `EPP_LAB_DUR_NON_FORMAT(G6:G, H6:H, AK4, E4)` = `LABDURATION_SINGLE_ADJUSTED(name|"Card Mastery", level)/labspeed` |
   | K | `EPP_LAB_CPX(G6:H, AK4, E4, 24, "/h")`: `cost = LABCOST_SINGLE_ADJUSTED(name, H-1)`, `dur = LABDURATION_SINGLE_ADJUSTED(name, H-1)`, результат `ROUND(cost/(dur/boost)/24, 2)&"/h"`. **Уточнение:** при `gen = H−1` стоимость берётся для уровня H, а длительность — для уровня H−1 (сдвиг на один уровень; намеренно ли это — по формуле не определить). Для H=1 длительность не находится (`"N/F"`), и через `IFERROR` выводится просто стоимость |
   | M | `EPP_ITEM_ROI(EX4:FV99, DY4:EW99, AK4, 1)`: ROI выбранного столбца × `mult` (для `timemult≠1` — число после первого символа, напр. `"x10"`) |
   | N | `EPP_ITEM_EVALUE(G6:G, DV6:DV, AK4)`: `FORMAT_NUMBER(DV)` там, где имя не пустое |
   | O | кумулятивная сумма `C+E` (`SCAN`), формат `FORMAT_TIME_YEAR` |
   | R4 | `FORMAT_TIME_YEAR(SUM(C6:C, E6:E))` |

### 4.1 Stone path (`eEcon Stones`, ROI на 1 камень)
Та же модель eEcon (CK..DO), уровни в BS..CJ, ROI в DR..EN, выбор в EO..FK (`EPP_MATRIX`), `ROI = (New/Old−1)/Cost_stones`. Апгрейды:
- UW stone-апгрейды: GT Bonus/Duration/Cooldown/Golden Combo, BH Duration/Cooldown, DW Quantity/Cooldown, SL Angle/Quantity. Стоимость `DVT_UW_COST(uw, prop, lvl+1)`; тело: `INDEX(DVT_UWs!$M$4:$100, uw_level+1, colStart+colOffset-1)` — столбец Cost рядом со столбцом стата, строка 4 = уровень 0 (стоимость 0), т.е. возвращается цена покупки уровня `lvl+1`; `"Lo"` → `"Locked"`. Конец таблицы — `ISBLANK(DVT_UW_COST(...))`. Цели: `EPG_UW_TARGET_LEVEL(cur, uw, stat, no_target)` = `VALUE(cur) > targetLevel` из `_IDS!AB:AE` (`"Lo…"` → −1), FALSE при `no_target` или пустой цели;
- «UW CD» (EB) — одновременный апгрейд кулдаунов GT+BH+DW, стоимость равна сумме (только при `CC5>=110`);
- Assist Module Bonus / Substats Gen / Substats Core: стоимость `12+(lvl+1)*3`, max 99/69/69;
- Редкость уникального эффекта (BH Digestor / Galaxy Compressor / Multiverse Nexus): `EPP_BEST_ROI_OVER_NEXT_LEVELS(tier, 4, {0,1000,2200,3600}, LAMBDA(target, …))`. Тело:
  ```
  lastLevel = MIN(highestLevel, COUNT(costToReach))
  IF(cur >= lastLevel, "", MAX over t in cur+1..lastLevel of gainAtLevel(t)/(INDEX(costToReach,t) − INDEX(costToReach,cur)))
  результат "" если лучший ≤ 0
  ```
  Догадка подтверждена: lookahead — максимум «прирост/кумулятивная стоимость» по всем будущим тирам; при этом за шаг уровень растёт на 1. Индексы 1-базные (`costToReach[1]=0` — стартовый тир);
- Разблокировка мастерств (уровень из `BA27/BA28`): Coins 1250, EOM 750, WSM 1000, ISM 1250, WAM 1000 камней.

### 4.2 Key path (`eEcon Keys`)
Покупки в Vault за ключи: Coins/Kill, Free Attack/Defense/Utility Upgrade, GT Bonus.
```
DD5 = IFS($DC5, , BS5>=DVT_VAULT_MAX_LEVEL($DD$4), , TRUE, LET(Old, CB5,
      New, EPC_CPK(..., BS5+1), Cost, DVT_VAULT_COST($DD$4, BS5+1), (New/Old-1)/Cost))
```
`DVT_VAULT_COST(upgrade, level) = INDEX(DVT_VAULT!$C$2:$ZZ$100, Row, MIN(level, MaxLevel))` — столбец C = уровень 1; выше максимума возвращается последняя цена (поэтому отдельная проверка `DVT_VAULT_MAX_LEVEL`). `DVT_VAULT_MAX_LEVEL` = `DVT_VAULT!B` (= `COUNT(C:AF)`).

### 4.3 Discount path (`eEcon Discount`)
Множители:
- `BZ = 1/(1-BS*0.5%)` (WS Utility Discount);
- `CA = EPC_LAB_DISCOUNT(BT)`. Тело: сумма **оставшейся** стоимости лаб выбранной категории (`'eEcon Discount'!$J$3`: All Labs / Main Researches / Attack / … — диапазоны строк `DVT_Laboratory_Unlock!A`), × `(1-lab_level*0.3%)`. Оставшаяся стоимость лабы — `EP_LAB_TOTAL_COST(name) = SUM(cost ур.1..101) − SUM(cost ур.1..текущий)` (без скидок; «Mastery» → "Card Mastery");
- `CB..CD = L5..L7*(1-lvl*0.3%)`, где L5..L7 — монеты, уже вложенные в WS+ Atk/Def/Util (`WSPATTACK/DEFENSE/UTILITY_TOTAL_COINS_INVESTED` = сумма `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(stat, lvl+1)` по 6 статам группы);
- `CE = EPC_MOD_DISCOUNT($BA$7, BX)`. Тело: по 8 модулям (основной+ассист Cannon/Generator/Armor/Core) `SUM(DVT_Modules!N4 : N[level])` × `(1-lab_level*1%)`. Замечание: суммируется до `N[level]` включительно (на одну строку больше, чем в `MOD_TOTAL_COINS_INVESTED`).

`CN` «Discount Priority» выбирает категорию (Attack/Defense/Utility/Module/Laboratory) с максимальной абсолютной экономией за день длительности лабы. Дальше конкурируют только ROI этой категории и WS Utility Discount: `ROI = (Old/New − 1)/Dur` (для WS Util — `(New/Old−1)/Dur`), деление на `LABDURATION_SINGLE_ADJUSTED` без учёта монет.

---

## 5. Таблицы данных для экспорта

| Что | Где |
|---|---|
| Длительность/стоимость лаб по уровню | `DVT_Laboratory!A1:ADL104`: строка 1 — имя лабы над столбцом Duration, следующий столбец — Cost; строка 2 — «Duration/Cost»; A3:A102 — уровни 1..100. Длительность в днях |
| Условия разблокировки лаб | `DVT_Laboratory_Unlock!A:C` (имя, тир, волна); строки сгруппированы по категориям (используется в `EPC_LAB_DISCOUNT`) |
| Workshop / WS+ | `DVT_Workshop`: B..G — значения Workshop (строка 2 = ур.0), I..Z — стоимость WS+ (строка 2 = ур.0 = 0, строка 3 = ур.1); группы I:N Attack, O:T Defense, U:Z Utility |
| Значения Workshop без таблицы | `DVT_WS_VALUE`: для статов вне B..G — формулы (напр. `"Free Attack Upgrade", 0.5%*lvl`, `"Package Chance", 6%+0.4%*lvl`, `"Coin / Kill Bonus", 1+0.01%*lvl`) |
| Модули | `DVT_Modules`: `MOD_BASE_STAT_ARRAY` A3:E17, `MOD_STEPS_INCREASE` A21:A30, `MOD_*_INCREASE_ARRAY` B..E21:30, **N4:N — стоимость перехода k→k+1**, G/K/L — стоун-уровни ассиста |
| UW: статы и стоимость (камни) | `DVT_UWs`: строка 1 — UW, строка 2 — стат/Cost парами, строка 4 = уровень 0 |
| Боты (Golden Bot) | `DVT_Bot` (`DVT_BOT_STAT(name, prop, lvl) = INDEX(DVT_Bot!$I$4:$40, 1+lvl, BotShift+PropShift-1)`) |
| Vault | `DVT_VAULT!A:AF` (A — Upgrade, B — Max Level, C.. — стоимость ур.1, 2, …) |
| Распределение пропусков волн | `EP_HELPER!A1:S15`: строки — число пропусков 13..0, B — Locked, C..I — карта Lvl1..7, J..S — мастерство Lvl0..9 |
| Множитель тира | `eEcon!AL10` |
| Данные игрока | `_IDS` (лабы A:C, WS+ R:X, UW Z:AE, карты AF:AM, реликвии AN:AO, Vault AQ:AR, боты AT:BE, модули BF:BW, PB по тирам CM:CR, player data CU:CV, перки CW:DA); готовность — `_IDS_READY() = IDS!D7` |

---

## 6. Что не удалось определить

Все функции, на которые опирается eEcon, теперь известны по телам. Остаётся:

1. **Сломанные/отсутствующие функции** (на eEcon не вызываются):
   - `IDS_THEMES_BOOST` — тело `IF(_IDS_READY(), #REF!, "Loading...")`; «Themes» в `CS6` берётся из `IDS_RELIC_STAT("TS Coin Bonus")`, так что на расчёт не влияет;
   - `SHORTSCALE` / `SHORTSCALES` — ссылки `#REF!`, на листах не используются;
   - `DVT_BOT_CUMMULATED_COST` — тела нет вообще; вызывается только из `IDS_BOT_CUMMULATED_COST`, которая сама нигде не используется.
2. **Содержимое таблиц** (`DVT_*`, `EP_HELPER`, `_IDS`) — это данные, а не логика; их надо выгружать целиком.
3. **Поведение `EPP_MATRIX` на строке, где все ROI пустые:** `FILTER` без совпадений даёт `#N/A`; дойдёт ли ошибка до ячеек (и до суммы `BS6=BS5+EX5`) — зависит от вычисления `IF` в массиве Google Sheets, по формуле не проверить.
4. **Насколько `EPC_SYNC` соответствует игре:** алгоритм известен (общий старт всех UW, огрубление блоками ширины max-GCD), но это модель автора, а не игровая механика.
5. **Вероятные ошибки в оригинале** (повторять ли — решать вам):
   - `CS8`: условие `$AP$7+$AT$7>0` при отрицательных значениях Galaxy Compressor никогда не истинно, TMult=10 не включается;
   - `EI` (WSM): в `EPC_FUP` для New передаются `$BA$36,$AX$36` (карта Wave Skip) вместо `$BA$34,$AX$34` (Free Upgrades). По телу `EPC_FUP` это значит, что в New к шансу free upgrade прибавляется значение карты Wave Skip, а в Old (`CX5`) — карты Free Upgrades, т.е. ROI WSM искажён;
   - `DZ`/`EO` и Stones/`ED`,`EE`: при пересчёте Sync условия перманентности BH и DW сравнивают `DH5`/`DK5` с `GTcd1*GComp` вместо `BHcd1`/`DWcd1`;
   - `EPC_GTB`: Vault GT Bonus умножает только субстат (`SUBSTAT*VAULT`), а не весь бонус;
   - `EPC_CPK`: Coin Bonus+ в квадрате `(1+0.01·lvl)^2` — намеренно или нет, по формуле не понять;
   - `EPP_LAB_CPX`: стоимость уровня H делится на длительность уровня H−1.
6. В этом экземпляре IDS не подключён (`AK4=1`), поэтому видна только одна строка пути. Как формулы ведут себя дальше, восстановлено по строкам 6..99.
