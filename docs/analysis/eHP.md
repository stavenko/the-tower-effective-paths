# Лист eHP (Effective Health): разбор алгоритма

Источник: таблица «Effective Paths v5.13.03» (The Tower), spreadsheetId `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`.
Разобраны листы `eHP` (путь за время и монеты), `eHP Stone` (за камни), `eHP Keys` (за ключи), `eRegen` (реген стены), а также `EP_HELPER`, `DVT_*`.

Обозначения: «ряд 5» — текущее состояние игрока, «ряд 5+k» — состояние после k-го шага пути. Все расчётные колонки — построчные копии одной формулы (ряды 5..150).

> Функции `EPH_*`, `EPG_*`, `EPP_*`, `IDS_*`, `DVT_*`, `LAB*`, `WSP*`, `MODSTAT_*`, `STAT_UW_*`, `TTG_*` — Named Functions (LAMBDA); их тела взяты из экспорта xlsx (`named_functions.md`). Apps Script в книге нет. Ниже поведение описано по телам; прежние догадки помечены как подтверждённые или опровергнутые.

---

## 1. Что такое eHP и что оптимизируется

eHP — «эффективное здоровье»: сколько входящего урона башня выдерживает с учётом всех защитных множителей. Итог считается в `eHP!DJ{r}`:

```
DJ5 = LET(Health, CY5, Mod, CZ5, Dabs, DA5,
          Wall, IF($AR$27, DC5, 0), Pkg, IF($AR$30, DD5, 0),
          TO, DE5, DmgRed, DI5,
          EPH_EHP(Health, Mod, Dabs, Wall, Pkg, TO, DmgRed))
```

Компоненты (ряд 5, колонки CX..DI):

| Колонка | Смысл | Формула ячейки |
|---|---|---|
| CX | Disco (Dissonant Echo – Defense) | `TTG_DISSONANT_ATTACK_BOOST($CW$6, $CW$7:$CW$27, CN5)` — вызывается `_ATTACK`-вариант, но тела `_ATTACK` и `_DEFENSE` идентичны |
| CY | Health (HP башни) | `EPH_HEALTH($BN$6, BV5, AND($BE$23,$BE$25), $BB$25, $BE$26, CG5, CO5, AND($BE$34,$BE$36), CB5, AND($BE$34,$BE$42), AND($BE$34,$BE$43), $BR$6, $BT$6, $AR$32, CE5, CX5)` |
| CZ | Armor module | `EPG_MODULE_BONUS(MODSTAT_ARMOR($CW$32, CS5), CM5, $AT$5, IFERROR(MODSTAT_ARMOR($CW$31, CT5),1), $BQ$22, CL5)` |
| DA | Defense Absolute × число атакующих | `EPH_DABS($BN$8, BW5, AND($BE$23,$BE$31), $BB$31, $BQ$23, CI5, $AS$9, $AU$9, CP5, AND($BE$34,$BE$39), CB5, $BR$8, $BT$8)*$BE$20` |
| DB | Defense % как множитель | `1/(1-EPH_DEF_PCT($BN$9, BX5, AND($BE$23,$BE$29), $BB$29, $BE$30, CH5, $BQ$23, CI5, $AS$8, $AU$8, AND($BE$34,$BE$38), CB5, $BR$9, $BT$9))` |
| DC | Wall Health (+ Wall Fortification), доля от HP | `IF($AR$27, EPH_WALL_HEALTH($BN$10, BY5, $BQ$23, CI5, $AS$10, $AU$10, CQ5, $AS$6, $AX$6, BZ5), "")` |
| DD | Recovery Package Max, доля от HP | `IF($AR$30, EPH_MAX_RCVR($BN$13, CA5, $BQ$25, CJ5, $AS$14, $AU$14, CR5, $BT$13), "")` |
| DE | Improve Trade-off Perks (−50% урона врагов) | `1/(1-IF(AND($BE$34,$BE$40), 0.5*(1+1%*CC5), 0))` |
| DF | Chrono Field damage reduction | `1/(1-IF($AR$33, (10%+0.5%*CD5), 0))` |
| DG | Chain Thunder | `1/(1-IF($AR$31, MIN($BE$18/6*10, 3%*CF5), 0))` |
| DH | The Dome (UW) | `IF(IDS_UW_OWN("The Dome"), 1/(1-EPH_UW_DOME_BLOCK(STAT_UW_TD_FINAL_BLOCK(IDS_UW_VALUE("The Dome","Block"), $AS$17+$AU$17*f), STAT_UW_TD_FINAL_AMP(…"Amplification"…, $AS$18+$AU$18*f), STAT_UW_TD_FINAL_CD(…"Cooldown"…, $AS$19+$AU$19*f, AND($BE$34,$BE$44)), Preservation, $BE$17)), 1)`, `f = EPG_ASSIST_SUB_CAP($AT$15, $BQ$27, CK5)`; Preservation = `IDS_UW_VALUE("The Dome","Preservation")`, если не число — `DVT_UW_STAT("The Dome","Preservation",0)` |
| DI | Итоговое снижение урона | `EPH_DMGRED(DB5, DF5, DG5)*$DH5` |
| DK | Потрачено монет на WS+ | сумма `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(stat, lvl+1)` по Health+, DefAbs+, Wall+, плюс константы HP Regen+/LM Dmg+/Orb+ (CW35..CW37) |
| DL | «Hide line» | `(ROW()-5)>=$AO$22` |

### Формулы EPH_EHP и EPH_DMGRED (подтверждено по телам)

```
EPH_EHP = LAMBDA(health, module, dabs, wall, package, trade_off, damage_reduction, LET(
  SideHp, IF(wall+package>1, wall+package, 1),
  (health * module * SideHp + dabs) * damage_reduction * trade_off))

EPH_DMGRED = LAMBDA(def_percent, chrono_field, chain_thunder, def_percent * chrono_field * chain_thunder)
```

Что это меняет относительно прежней гипотезы:
- **Гипотеза «HP × (1 + Wall + Pkg)» опровергнута.** Множитель равен `Wall + Pkg`, но не меньше 1: `SideHp = IF(Wall+Pkg > 1, Wall+Pkg, 1)`. Старая инлайн-формула (`DC+DD` без «1+») была ближе. Следствие: пока `Wall+Pkg ≤ 1`, апгрейды стены и Recovery Package не меняют eHP вовсе (ROI = 0).
- **DefAbs** прибавляется к HP **после** умножения на Armor и SideHp, но **до** DmgRed и Trade-off (подтверждено).
- `DmgRed = DefP·Chrono·ChainThunder`, затем на листе ×`DomeMult` (DI5). Все четыре — множители вида `1/(1−x)`. Догадка подтверждена.
- Trade-off (DE) умножает весь результат, вместе с DefAbs.

### Полная формула eHP (до входов игрока и таблиц)

Обозначения: `L_x` — уровень лабы (BV..CN текущего ряда, старт `IDS_LAB_LEVEL`), `W_x` — уровень WS+ (CO..CR), `SAC = (1 + stone_sac + lab_sac)·0.01` (для Armor: `stone_sac = BQ23`, `lab_sac = CI` = Assist Module Substats – Armor; для Generator: `BQ25`, `CJ`), `SUB = P + A·SAC` (P/A — субстаты основного/ассист-модуля, `AS`/`AU`), `R` — реликвия (`BR`), `V` — бонус Vault в долях (`BT`).

```
eHP      = (HP · ArmorMod · SideHp + DefAbs·BE20) · DmgRed · TO
SideHp   = IF(Wall+Pkg > 1, Wall+Pkg, 1),  Wall = IF(AR27, WallHP, 0),  Pkg = IF(AR30, MaxRcvr, 0)

HP       = EPH_HEALTH = WS_hp · (1+0.03·L_Health) · CARD · (1+0.01·W_Health+) · PERK · CTO · RTO · (1+R_hp) · (1+V_hp) · DWHP · Disco
           WS_hp = DVT_WS_VALUE("Health", lvl) = DVT_Workshop!C[lvl+2]
           CARD  = IF(card Health, val·IF(mastery, 1+0.2·(1+L_HM), 1), 1),  val ∈ {1.5, 2, 2.4, 2.8, 3.2, 3.6, 4}
           PERK  = IF(перк Max Health, (1+0.2·5)·(1+0.01·L_SPB), 1)     — 5 стаков зашиты в теле
           CTO   = IF(перк x1.8 Coins / −Health, 0.3, 1);  RTO = IF(перк x8 Regen / −Health, 0.4, 1)
           DWHP  = IF(AR32, 5 + 0.25·L_DWH, 1)
           Disco = 1 + 4·( Σ_{t≠cur} w(PB_t)·(L_DED+1)·0.5% + w(PB_cur) ),  w(x) = (MIN(5000,x)/5000)^1.75

ArmorMod = EPG_MODULE_BONUS(PrimB, L_PMBA, hasAssist(AT5), AssB, BQ22, L_AMBA)
         = ((PrimB−1)·(1+L_PMBA/100)+1) · IF(hasAssist, (AssB−1)·(1+BQ22+L_AMBA)·0.01+1, 1)
           PrimB/AssB = MODSTAT_ARMOR(rarity, level) = ROUND((base[rarity] + Σ шагов·MOD_ARMOR_INCREASE_ARRAY)·(1+0.04·звёзды) + 1, 3)

DefAbs   = EPH_DABS = WS_da · (1+0.03·L_DA) · IF(card, val, 1) · (1+SUB_da) · (1+0.01·W_DA+) · IF(перк, 1.75·(1+0.01·L_SPB), 1) · (1+R_da) · (1+V_da)
           WS_da = DVT_WS_VALUE("Defense Absolute", lvl) = DVT_Workshop!E[lvl+2]; card = Fortress, BB31 = 1.15+0.15·lvl
           (Def%: card = Extra Defense, BB29 = 4%+1%·lvl)

Def%     = EPH_DEF_PCT = MIN(98%, WS_def + 0.2%·L_Def + IF(card, BB29 + IF(mastery, 0.7%·(1+L_EDM), 0), 0)
                                  + SUB_def + IF(перк, 20%·(1+0.01·L_SPB), 0) + R_def + V_def)
           WS_def = DVT_WS_VALUE("Defense %", lvl) = 0.5%·lvl

WallHP   = EPH_WALL_HEALTH = (WS_wall + 2%·L_WH + SUB_wall) · (1+0.01·W_Wall+) · SF · (1+0.2·L_WF)
           WS_wall = 20% + 0.1%·lvl;  SF = IF(prim+ass Sharp Fortitude ≠ 0, prim+ass, 1)   (AS6, AX6)
MaxRcvr  = EPH_MAX_RCVR = (WS_mr + 1%·L_RPM + SUB_mr) · (1+0.01·W_RP+) · (1+V_mr)
           WS_mr = 1.5 + 0.03·lvl

DmgRed   = 1/(1−Def%) · 1/(1−IF(AR33, 10%+0.5%·L_CF, 0)) · 1/(1−IF(AR31, MIN(BE18/6·10, 3%·L_CT), 0)) · DomeMult
DomeMult = IF(Dome, 1/(1 − EPH_UW_DOME_BLOCK(Block, Amp, CD, Pres, BE17)), 1)
           EPH_UW_DOME_BLOCK = MIN(0.9999, 1 − (1−Block)·(1−Amp)^(Pres + IF(BE17>0, BE17/CD, 0)))
           Block = MIN(0.85, base+sub);  Amp = base+sub;  CD = MAX(1, (base+sub)·IF(перк Dome CD, 0.8, 1))
           base = IDS_UW_VALUE("The Dome", stat) = DVT_UW_STAT по уровню из _IDS;  sub = AS + AU·(1+BQ27+L_AMSC)/100
TO       = 1/(1 − IF(перк −50% урона врагов, 0.5·(1+0.01·L_ITO), 0))
```

Числа: в `eHP Keys` Health с HP 5 после +5% Vault стал 5.25; на eHP Def% лаба +1 даёт `DN5 = 5.01002004 = 5/(1−0.002)` — совпадает с моделью.

**Цель оптимизации:** максимизировать относительный прирост eHP на единицу «стоимости»: дня (время/монеты), камня или ключа.

---

## 2. Список апгрейдов

Колонки уровней — `eHP!BV:CT` (25 штук, ряд 4 — заголовки). Ряд 5 берётся из входов игрока: `BV5 = BI6`, …, `CS5 = IDS_MOD_ARMOR_LEVEL(...)`, `CT5 = IDS_MOD_ARMOR_ASSIST_LEVEL()` (= `_IDS!BM2`).
Таблица «Lab» на листе: `BH5:BU27`. BH — имя, BI — текущий уровень (`IDS_LAB_LEVEL`, при ошибке 0), BJ — целевой (`IDS_LAB_TARGET`, пусто при `BE14`), BK — максимум, BL — справочное значение, BM/BN — уровень/значение Workshop (`BN = DVT_WS_VALUE(name, BM)`), BO/BP/BQ — WS+, BR — реликвии (`IDS_RELIC_STAT`), BS/BT — уровень Vault и бонус.

| # | Апгрейд (колонка уровня) | Тип | Эффект (по телу функции) | Max (BK) | Стоимость / длительность |
|---|---|---|---|---|---|
| 1 | Health (BV) | лаба | `LAB = 1+0.03*lab_lvl` в `EPH_HEALTH` | 100 | `LABCOST_SINGLE_ADJUSTED("Health", lvl)`, `LABDURATION_SINGLE_ADJUSTED("Health", lvl+1)` |
| 2 | Defense Absolute (BW) | лаба | `LAB = 1+0.03*lab_lvl` в `EPH_DABS` | 100 | то же |
| 3 | Defense % (BX) | лаба | `LAB = 0.2%*lab_lvl` (слагаемое в `EPH_DEF_PCT`) | 50 | то же |
| 4 | Wall Health (BY) | лаба | `LAB = 2%*lab_lvl` (слагаемое в `EPH_WALL_HEALTH`) | 50 | то же |
| 5 | Wall Fortification (BZ) | лаба | `FORT = 1+0.2*fort_lvl` | 60 | то же |
| 6 | Recovery Package Max (CA) | лаба | `LAB = 1%*lab_lvl` (слагаемое в `EPH_MAX_RCVR`) | 20 | то же |
| 7 | Standard Perks Bonus (CB) | лаба | `(1+1%*spb_lvl)` у перков HP `(1+0.2*5)`, DefAbs `(1+0.15*5)`, Def% `4%*5` | 25 | то же |
| 8 | Improve Trade-off Perks (CC) | лаба | TO = `1/(1−0.5·(1+1%·lvl))` | 10 | то же |
| 9 | Chrono Field Reduction % (CD) | лаба | `10%+0.5%·lvl` | 30 | то же |
| 10 | Death Wave Health (CE) | лаба | `DWHP = 500%+25%*dwhp_lvl` (только при `AR32`) | 30 | то же |
| 11 | Chain Thunder (CF) | лаба | `MIN(BE18/6·10, 3%·lvl)` | 30 | то же |
| 12 | Health Mastery (CG) | мастерия | `1+0.2*(1+mastery_lvl)` к карте Health | 9 | лаба «Card Mastery» |
| 13 | Extra Defense Mastery (CH) | мастерия | `+0.7%*(1+mastery_lvl)` к Def% (только при активной карте) | 9 | «Card Mastery» |
| 14 | Assist Module Substats – Armor (CI) | лаба | `lab_sac` в `SAC` для Def%/DefAbs/Wall | 30 | лаба |
| 15 | Assist Module Substats – Generator (CJ) | лаба | `lab_sac` в `EPH_MAX_RCVR` | 30 | лаба |
| 16 | Assist Module Substats – Core (CK) | лаба | `EPG_ASSIST_SUB_CAP(has, stone, lab) = (1+stone+lab)/100` для субстатов Dome | 30 | лаба |
| 17 | Assist Module Bonus – Armor (CL) | лаба | `lab_bac` в `EPG_MODULE_BONUS` | 30 | лаба |
| 18 | Primary Module Bonus – Armor (CM) | лаба | `(1+prim_lab/100)` к `(PrimB−1)` | 30 | лаба |
| 19 | Dissonant Echo – Defense (CN) | лаба | `(echo_level+1)*0.5%` в Disco | 20 | лаба |
| 20 | Health + (CO) | WS+ | `WSE = 1+0.01*wse_lvl` | 600 | `WSPCOST_SINGLE_ADJUSTED("Health", lvl+1)`, только монеты |
| 21 | Defense Absolute + (CP) | WS+ | `WSE = 1+0.01*wse_lvl` | 600 | то же; открывается после **5e11** монет на WS+ (`DK5>=500000000000`) |
| 22 | Wall Health + (CQ) | WS+ | `WSE = 1+0.01*wse_lvl` | 600 | открывается после **5e13** |
| 23 | Recovery Package + (CR) | WS+ | `WSE = 1+0.01*wse_lvl` | 600 | открывается после 5e13 |
| 24 | Primary Module – Armor (CS) | уровень модуля | `MODSTAT_ARMOR(rarity, lvl)` | 160..299 | `INDEX(DVT_Modules!$N$4:$N, lvl)*(1-$CW$33*1%)` |
| 25 | Assist Module – Armor (CT) | уровень ассиста | `EPH_ARMOR(1,1,MODSTAT_ARMOR(...),$BQ$22,CL) = 1·((ass_bonus−1)·(1+stone_bac+lab_bac)·0.01+1)` | 160..299 | то же |

Константы на этом листе: Workshop-значения, карты (`AZ25:BE32`), перки (`AZ36:BE44`), реликвии, Vault, субстаты модулей (`AQ3:AX19`), уровни Dome.

### Входы игрока (IDS)
Все берутся через функции `IDS_*` (листы `IDS` / `_IDS`), каждая возвращает `"Loading..."`, пока `_IDS_READY() = IDS!D7` ложно:
- `IDS_LAB_LEVEL(name)` = `XLOOKUP(name, _IDS!A:A, _IDS!B:B)` (ошибка → 0), `IDS_LAB_TARGET` — столбец C (ошибка → пусто);
- `IDS_WS_PRESET_LEVEL(preset, name)` = `MAX(coin-уровень, cash-уровень)` из `_IDS!F:P`; `IDS_WSE_PRESET_LEVEL(preset, name&" +")` — `_IDS!R4:X21`;
- `IDS_CARD_LEVEL` (`"Locked"` → 1), `IDS_CARD_MASTERY`, `IDS_CARDS_IN_PRESET` (`COUNTIF(пресет, карта)>0`);
- `IDS_PERK_IN_PRESET` — `_IDS!CW:DA`;
- `IDS_MOD_ARMOR_NAME/RARITY/LEVEL/SUBSTAT(S)`, `IDS_MOD_ARMOR_ASSIST_*` (`_IDS!BK:BN`), `IDS_MOD_SUBSTATS_HELPER` — число субстатов по уровню модуля `IFS(>=241,8, >=201,7, >=161,6, >=141,5, >=101,4, >=41,3, TRUE,2)`;
- `IDS_RELIC_STAT` (`_IDS!AN:AO`, ошибка → 0), `IDS_VAULT_LEVEL` (`_IDS!AQ:AR`);
- `IDS_UW_OWN/LEVEL/VALUE("The Dome", …)`: `IDS_UW_VALUE = DVT_UW_STAT(uw, stat, LEFT(IDS_UW_LEVEL(uw, stat), 2))`;
- `IDS_PS_PLAYERDATA("Coin / Hour")` → `CW38 = UNFORMAT_NUMBER(...)`; `CW39 = CW38*23`;
- `IDS_PS_FARMING_TIER()` = `_IDS!CV4`; `IDS_DISSONANT_PB(S)("Defense")` → `CW6:CW30`;
- `IDS!E6` — «считать путь»: `AO22 = IF(IDS!E6="✅", 100, 1)`.

Настройки листа: `P3` — режим стоимости; `P5` — ускорение лаб (`F4`); `BE12/BE13` — лимит уровней (`CW41 = EPG_MODULE_LEVEL_LIMIT($BE$12)`, `CW40 = …($BE$13)`; «All» → 300, «None» → 0, «N level» → N); `BE16` — UW+ lookahead; `BE17` — интервал ударов для Dome (с); `BE18` — параметр Chain Thunder; `BE20` — число одновременно атакующих врагов; `BE21` — уровень сравнения мастерий (`EPG_AVERAGE_MASTERY_LEVEL()` = `ROUND(SUMIF(_IDS!A:A,"*Mastery",_IDS!B:B) / COUNTIF(_IDS!AH:AH, TRUE))`, ошибка → 0); `AR27/AR30/AR31/AR32/AR33` — учитывать стену, Recovery, Chain Thunder, DW Health, Chrono; `BE23`/`BE34` — карты и перки включены; ряд 2 — флажки «Hide Col».

---

## 3. Эффект каждого апгрейда на eHP (колонки симуляций DM:EC)

Для каждого кандидата eHP пересчитывается при «уровень+1» с подставленным новым компонентом:

```
DM5 (DefAbs):  IFS(OR(DL5, DM$2), , EPG_LEVEL_CHECK(BW5+1, $BJ$8, $BK$8), ,
                 TRUE, EPH_EHP(CY5, CZ5, EPH_DABS(..., BW5+1, ...)*$BE$20, Wall, Pkg, DE5, DI5))
DN5 (Def%):    IFS(…, 50=DB5, , …) DefP = 1/(1-MIN(98%, EPH_DEF_PCT(..., BX5+1, ...))); DmgRed = EPH_DMGRED(DefP, DF5, DG5)*$DH5
DR5 (Std Perks): пересчитывает одновременно Health, DefP и Dabs с CB5+1
DS5 (Trade-off): TO = 1/(1-0.5*(1+1%*(CC5+1)))
DT5 (Chrono):    CF = 1/(1-(10%+0.5%*(CD5+1)))
DU5 (Chain T.):  CT = 1/(1-MIN($BE$18/6*10, 3%*(CF5+1)))   // пропуск, если кап достигнут
DV5 (ExtraDef Mastery): EPH_DEF_PCT(..., CH5+1, ...)      // пропуск, если Def% = 98%
DW5 (AMS Armor): пересчитывает Dabs, DefP и Wall с CI5+1
DX5 (AMS Gen):   EPH_MAX_RCVR(..., CJ5+1, ...)
DY5 (AMS Core):  DomeMult с EPG_ASSIST_SUB_CAP($AT$15,$BQ$27,CK5+1)
DZ5..EC5 (WS+):  Health/DefAbs/Wall/Pkg с уровнем WS+ +1 (+ пороги открытия по DK5)
```
`50=DB5` — это проверка капа: `EPH_DEF_PCT` уже содержит `MIN(98%, …)`, и при 98% `DB5 = 1/(1−0.98) = 50`. Прежнее замечание «в DB5 нет MIN(98%)» снято: кап всегда применяется внутри функции, а `MIN(98%)` в симуляциях лишний.

Health, Death Wave Health и Health Mastery не симулируются через eHP, их прирост — отношение множителей:
- Health: `(1+0.03*(lvl+1))/(1+0.03*lvl) - 1` (`EE5`);
- Death Wave Health: `(5+0.25*(lvl+1))/(5+0.25*lvl) - 1` (`EN5`); флаг владения DW и `AR32` здесь не проверяются;
- Health Mastery: `(1+0.2*(2+lvl))/(1+0.2*(1+lvl)) - 1` (`EP5`).

**Следствие подтверждённой формулы `EPH_EHP`:** это отношение равно приросту eHP только при `DefAbs = 0`. Поскольку DefAbs прибавляется к `HP·Armor·SideHp`, при DefAbs > 0 реальный прирост eHP от HP-апгрейдов меньше, и эти три ROI завышены относительно симулируемых. Модули (`EU5`, `EV5`, `FB5`, `FC5`) аналогично считаются по отношению `EPG_MODULE_BONUS` / `EPH_ARMOR`, а Dissonant (`EW5`) — по `TTG_DISSONANT_ATTACK_BOOST`.

---

## 4. Алгоритм выбора пути

### 4.1 ROI (колонки EE:FC, ряд r)
Для лаб (пример `EE5`):
```
Dur      = LABDURATION_SINGLE_ADJUSTED(name, lvl+1) / $F$4
FarmTime = IFERROR(LABCOST_SINGLE_ADJUSTED(name, lvl) / $CW$39, 0)
Cost     = IF(FarmTime<=0, Dur, SWITCH(UPPER($P$3), "FTO", FarmTime, "DO", Dur, "MAX(D,FT)", MAX(Dur, FarmTime), Dur+FarmTime))
ROI      = EPG_ROI(eHP_now, eHP_sim, Cost)
```
`EPG_ROI(old, new, cost) = (new/old-1)/cost` — подтверждено телом. Числа: Health 0→1 даёт 0.03 / 0.000162 дня (`EE5`), Keys: (5.25/5−1)/10 = 0.5%.

Стоимость и длительность (тела):
```
LABCOST_SINGLE_ADJUSTED(name, lvl)     = DVT_LAB_COST(name, lvl) * (1 - 0.003*IDS_LAB_LEVEL("Labs Coin Discount"))
LABDURATION_SINGLE_ADJUSTED(name, lvl) = DVT_LAB_DURATION(name, lvl) / ((1+0.02*IDS_LAB_LEVEL("Labs Speed"))*(1+IDS_RELIC_STAT("Lab Speed")))
DVT_LAB_COST(name, lvl)     = XLOOKUP(MAX(1,lvl+1), {0..100}, DVT_Laboratory!C2:… столбец Cost)   → строка уровня lvl+1
DVT_LAB_DURATION(name, lvl) = XLOOKUP(lvl, {1..100}, DVT_Laboratory!B3:… столбец Duration)        → строка уровня lvl
```
Индексация подтверждена: `LABCOST(name, lvl)` и `LABDURATION(name, lvl+1)` берут одну строку (уровень lvl+1). Пример: Health ур.1 — 30 монет, 0.000162 дня (14 с).

WS+ (`EX5:FA5`): `ROI = EPG_ROI(DJ, sim, WSPCOST_SINGLE_ADJUSTED(name, lvl+1)/$CW$39)`. Тело `WSPCOST_SINGLE_ADJUSTED`: `INDEX(DVT_Workshop!$I$3:$Z$602, level, col) * (1-2.5%*Vault "Enhancements Discount") * (1-0.3%*лаба Enhancement <группа> – Coin Discount)`; строка 3 = уровень 1, т.е. это цена следующего уровня. В режиме `DO` WS+ не рассматриваются.
Порог открытия WS+ — `DK5` = сумма `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE(stat, lvl+1)` (= сумма цен уровней 1..lvl × только Vault-скидка; лабораторная скидка в кумулятивной функции не применяется).
Модули (`FB5`, `FC5`): `FarmTime = DVT_Modules!N[lvl]*(1-ModuleCoinCost%)/CW39` (N[k] — цена перехода k→k+1), только при 160 ≤ lvl < 300 и не в режиме DO.

ROI пустой (кандидат исключён), если:
- `DL` = TRUE;
- флажок Hide Col;
- `EPG_LEVEL_CHECK(lvl+1, BJ, BK)` = `lvl+1 > IF(LEN(target), target, max)` — **уточнение:** при заданной цели максимум не проверяется; в части колонок записан эквивалент `IF(ISBLANK(BJ), lvl+1>BK, lvl+1>BJ)`;
- `startLvl + limit <= lvl` (limit = `CW41` лабы, `CW40` WS+, `CW34` модули);
- спецкапы: Def% = 98% (`50=DB5`), Chain Thunder на капе, WS+ ниже порога, модуль вне 160..299, WS+ превысил `BP` (600).

### 4.2 Выбор шага
`FE{r}:GC{r} = EPP_MATRIX(EE{r}:FD{r})`. Тело:
```
LAMBDA(line_roi, LET(
  maxROI, MAX(FILTER(line_roi, line_roi<>"")),
  firstMaxCol, MIN(FILTER(COLUMN(line_roi), line_roi=maxROI)),
  ARRAYFORMULA(IF(line_roi="","", IF((line_roi=maxROI)*(COLUMN(line_roi)=firstMaxCol),1,"")))))
```
Подтверждено: **максимальный ROI, при равенстве — самый левый**; пустые ячейки игнорируются, отрицательные — нет. Инлайн-аналог на `eRegen!CU5` (`COLUMN = MIN(IF(x=MAX(x), COLUMN))`) работает так же.

### 4.3 Обновление уровня
`BV{r+1} = BV{r} + FE{r}` для всех 25 колонок. Это жадный алгоритм по одному уровню за шаг с полным пересчётом. Шагов `AO22` (100 или 1), показывается не больше 145.

### 4.4 Вывод (колонки H..Q)
- `H6 = EPP_ITEM_NAME(FE4:GD150, n)` — заголовок первого столбца с 1 в строке;
- `I6 = EPP_ITEM_LEVEL(FE4:GD150, BV4:CU150, n)` — уровень до шага + 1;
- `D`/`E`/`F` — по имени и уровню: WS+ (`" +"`), модуль (`^(Primary|Assist) Module - `), иначе лаба (мастерии → «Card Mastery»);
- `N6 = EPP_ITEM_ROI(FE4:GD150, EE4:FD150, n, 1)`, `O6 = EPP_ITEM_EVALUE(H6:H, DJ6:DJ, n)` (`FORMAT_NUMBER` eHP после шага);
- `P6` — накопленное время по режиму `P3`, `Q6 = EPP_COIN_CUMUL_COST` (`SCAN`-сумма + `FORMAT_NUMBER`).

### 4.5 Вариант «Stone» (`eHP Stone`)
Кандидаты (уровни `BV:CF`, ROI `CZ:DJ`, матрица `DL:DV = EPP_MATRIX`):
| Апгрейд | Стоимость (камни, `J`) | ROI |
|---|---|---|
| Assist Module Substats Armor/Gen/Core (`'_IDS'!BM5/BR5/BW5`) | `12+(lvl+1)*3`, кап lvl<69 | `(sim/CS−1)/cost` |
| Assist Module Bonus – Armor (`'_IDS'!BM4`) | `12+(lvl+1)*3`, кап <99 | по `EPG_MODULE_BONUS` |
| Health Mastery (разблокировка) | 750 | eHP с мастерией на уровне `BE21` |
| Extra Defense Mastery (разблокировка) | 1000 | то же |
| Infinity Threshold (тир Epic→Ancestral) | `INDEX({1000,1200,1400}, tier)`; кумулятивно {0,1000,2200,3600} | `EPP_BEST_ROI_OVER_NEXT_LEVELS` |
| Dome Block / Amplification / Cooldown | `DVT_UW_COST("The Dome", stat, lvl+1)` (цена покупки уровня lvl+1: строка 4 `DVT_UWs` = ур.0); капы 35/19/25 | `(DomeMult_new/DomeMult_now−1)/cost` |
| Dome Preservation (UW+) | `EP_NEXT_UWP_COST_OFFSET(0)` для разблокировки, дальше `DVT_UW_COST` | лукахед на `BE16` уровней |

`EPP_BEST_ROI_OVER_NEXT_LEVELS(cur, highest, costToReach, gainAtLevel)` — тело подтверждает догадку: `lastLevel = MIN(highest, COUNT(costToReach))`; для t = cur+1..lastLevel считается `gainAtLevel(t)/(costToReach[t] − costToReach[cur])`, берётся максимум; `""`, если он ≤ 0 или `cur ≥ lastLevel`. Уровень при этом растёт на 1 за шаг.
`EP_NEXT_UWP_COST_OFFSET(offset) = INDEX(DVT_UWs!$E$6:$E$15, COUNTIF({_IDS!AD5, AD9, …, AD37}, "<>Lo | Locked") + 1 + offset)` — цена следующего UW+ зависит от числа уже открытых UW+.

### 4.6 Вариант «Keys» (`eHP Keys`)
Кандидаты — Vault: Health (+5%/ур.), Defense Absolute (+5%/ур.), Defense % (+0.5%/ур., стоп при DefP=50), Max Recovery (+20%/ур., только если `AR24`).
`DVT_VAULT_COST(name, lvl) = INDEX(DVT_VAULT!$C$2:$ZZ$100, Row, MIN(lvl, MaxLevel))` (столбец C = ур.1; выше максимума — последняя цена), кап `DVT_VAULT_MAX_LEVEL(name) = DVT_VAULT!B`.
`ROI = EPG_ROI(CV, sim, cost)`. Матрица `DL = EPP_MATRIX(DG:DK)`, уровни `BV:BY`.

### 4.7 Отличия eRegen
Цель: **Wall eRegen = HealthRegen × WallRegen** (`CI5 = CG5*CH5`):
```
EPH_REGEN = WS · (1+0.03·lab) · IF(card, val·IF(mastery, 1+0.4·(1+m), 1), 1) · (1+prim_sub+ass_sub·SAC) · (1+0.01·wse)
          · IF(perk, (1+0.75·5)·(1+1%·spb), 1) · IF(RGNTO, 0.1, 1) · IF(перк x8 Regen, 8·(1+1%·ito), 1)
          · (1+relic) · (1+vault) · IF(Second Wind Mastery, 1+0.9·(1+swm), 1)
EPH_WALL_REGEN = 10%·lab_lvl · SF        (SF = Sharp Fortitude prim+ass или 1)
```
В `eRegen!CG5` в `has_rgnto` передаётся перк `BE41` «E. HP −50% / Rgn & Lifesteal −90%», в `has_rto` — `BE43` «Regen x8 / Health −60%». Замечание: при `Wall Regen` = 0 произведение CI = 0.

Включение пути: галочка `eRegen!AR21` в строке «Wall Health» блока статов (отдельная от `eHP!AR27`). Пока она выключена, все кандидаты скрыты (`CL2:CS2 = OR(BN7=0, NOT(AR21), …)`, BN7 — уровень WS Health Regen). В приложении это `settings.extra.regen_include_wall`; парсер экспорта игры включает её, если куплена WS Wall Health.

Кандидаты: Health Regen (лаба), Wall Regen, Standard Perks Bonus, Improve Trade-off Perks, Health Regen Mastery, Second Wind Mastery, Assist Module Substats – Armor, Health Regen + (WS+). ROI сравнивает `CG` (для Health Regen) или `CH` (для Wall Regen) до и после; так как CI = CG·CH, относительный прирост тот же. Режим стоимости — `eRegen!N3`. Выбор — инлайн argmax (`CU5`), уровни `BV:CC`, ROI `CL:CS`.

---

## 5. Таблицы данных для приложения

| Данные | Где |
|---|---|
| Лабы: длительность и стоимость | `DVT_Laboratory`: ряд 1 — имя лабы над столбцом Duration, Cost — следующий столбец; ряд 3 = уровень 1 (A3:A102 = 1..100); длительность в днях. Скидки — `LAB_COIN_DISCOUNT` (0.3%/ур. Labs Coin Discount) и `LAB_SPEED_TOTAL` (Labs Speed 2%/ур. × реликвия Lab Speed). Разблокировка — `DVT_Laboratory_Unlock` (имя, тир, волна) |
| Workshop: значения по уровням | `DVT_Workshop!B:G` (Damage, Health, Health Regen, Defense Absolute, Damage/Meter, Lifesteal; ряд 2 = ур.0); остальное — формулы в `DVT_WS_VALUE` (`"Defense %", 0.5%*lvl`, `"Wall Health", 20%+0.1%*lvl`, `"Max Recovery", 1.5+0.03*lvl`, …). Есть также аппроксимации `WS_HP_CALC`, `WS_DABS_CALC`, `WS_REGEN_CALC` |
| WS+: стоимость | `DVT_Workshop!I:Z` (ряд 2 = ур.0 = 0; O:T — Defense: Health, Health Regen, Defense Absolute, Land Mine Damage, Wall Health, Orb Size; U:Z — Utility, включая Recovery Package) |
| Модули: база по редкости | `MOD_BASE_STAT_ARRAY = DVT_Modules!A3:E17` (столбец 3 — Armor), шаги `MOD_STEPS_INCREASE` A21:A30 / `_NEXT` A22:A31, `MOD_ARMOR_INCREASE_ARRAY` C21:C30, монетная стоимость `N4:N` (k→k+1) |
| Стоун-уровни ассиста | `DVT_Modules!G:L` (уровень, % = lvl+1, стоимость 12+3·lvl) |
| Сабстаты модулей | `DVT_MOD_SubStat_Value_Array` (`DVT_Modules!X:AK`); у игрока — через `IDS_MOD_*_SUBSTAT` |
| Unique-эффекты | Sharp Fortitude (Epic 1.25 / Leg 1.5 / Myth 2 / Anc 2.5), Infinity Threshold (1000..4000) — `eHP!AS6`, `AS13` |
| UW The Dome | `DVT_UWs`, блок The Dome (Block, Amplification, Cooldown, Preservation + Cost); `DVT_UW_STAT/COST(uw, stat, lvl)` — строка 4 = уровень 0; стоимость следующего UW+ — `DVT_UWs!E6:E15` |
| Vault | `DVT_VAULT!A:AF` (имя, макс. уровень, стоимости ур.1..) |
| Карты (хардкод) | Health {1.5, 2, 2.4, 2.8, 3.2, 3.6, 4}; Health Regen 1.2+0.2·lvl; Extra Defense 4%+1%·lvl; Fortress 1.15+0.15·lvl; мастерии — коэффициенты в телах `EPH_*`: HM 0.2, HRM 0.4, EDM 0.7%, SWM 0.9 |
| Перки | В телах `EPH_*` число стаков зашито = 5: Max Health ×(1+0.2·5), Regen ×(1+0.75·5), Def% 4%·5, DefAbs ×(1+0.15·5), все ×(1+1%·StdPerks); trade-off: −50% урона врагов ×(1+1%·ITO), ×1.8 монет / HP ×0.3, ×8 регена ×(1+1%·ITO) / HP ×0.4, Dome CD −20% |
| Dissonant Echo PB по тирам | `IDS_DISSONANT_PBS("Defense")` = `_IDS!CO3:CR26` → `eHP!CW7:CW30` |
| EP_HELPER | распределение пропусков волн; в eHP не используется |

---

## 6. Неизвестные

Все функции, на которых держится eHP, известны по телам. Остаётся:

1. **Сломанные/отсутствующие функции** (на eHP не вызываются): `DVT_BOT_CUMMULATED_COST` — тела нет (вызывается только неиспользуемой `IDS_BOT_CUMMULATED_COST`); `IDS_THEMES_BOOST` и `SHORTSCALE(S)` содержат `#REF!`.
2. **Содержимое таблиц** `DVT_*` и `_IDS` — данные; их нужно выгружать.
3. В текущем снапшоте у игрока все уровни нулевые и расчёт выключен (`AO22`=1), поэтому полный путь на реальных данных не проверен.
4. **Поведение `EPP_MATRIX`, когда все ROI в строке пустые** (`FILTER` → `#N/A`) — по формуле не определить, как Sheets распространит ошибку.
5. **Вероятные ошибки / странности в оригинале:**
   - `EC5`: `OR(DL5, EC$2, , …)` с пустым аргументом;
   - `EN5` (Death Wave Health) не проверяет ни владение DW, ни `AR32`, хотя в `EPH_HEALTH` множитель DWHP включается только при `AR32`;
   - ROI Health/DW Health/Health Mastery считаются как отношение множителей HP и при DefAbs > 0 завышены (см. §3);
   - `SideHp` — ступенька: при `Wall+Pkg ≤ 1` стена и пакеты не дают ничего, при переходе через 1 eHP прыгает;
   - `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE` не учитывает лабораторную скидку Enhancement, поэтому пороги открытия WS+ (по `DK5`) считаются от слегка завышенной суммы.
