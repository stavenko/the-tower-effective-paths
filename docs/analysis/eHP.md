# Лист eHP (Effective Health): разбор алгоритма

Источник: таблица «Effective Paths v5.13.03» (The Tower), spreadsheetId `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`.
Разобраны листы `eHP` (путь за время и монеты), `eHP Stone` (за камни), `eHP Keys` (за ключи), `eRegen` (реген стены), а также `EP_HELPER`, `DVT_*`.

Обозначения: «ряд 5» — текущее состояние игрока, «ряд 5+k» — состояние после k-го шага пути. Все расчётные колонки — построчные копии одной формулы (ряды 5..150).

> Главное ограничение: функции `EPH_*`, `EPG_*`, `EPP_*`, `IDS_*`, `DVT_*`, `LAB*`, `WSP*`, `MODSTAT_*`, `STAT_UW_*`, `TTG_*` — это Named Functions или Apps Script. Через Sheets API их тела не видны. Ниже их поведение выведено из аргументов и из вычисленных значений. Где это гипотеза, так и написано.

---

## 1. Что такое eHP и что оптимизируется

eHP — это «эффективное здоровье»: сколько входящего урона башня выдерживает с учётом всех защитных множителей. Итог считается в `eHP!DJ{r}`:

```
DJ5 = LET(Health, CY5, Mod, CZ5, Dabs, DA5,
          Wall, IF($AR$27, DC5, 0), Pkg, IF($AR$30, DD5, 0),
          TO, DE5, DmgRed, DI5,
          EPH_EHP(Health, Mod, Dabs, Wall, Pkg, TO, DmgRed))
```

Компоненты (ряд 5, колонки CX..DI):

| Колонка | Смысл | Формула |
|---|---|---|
| CX | Disco (Dissonant Echo – Defense), множитель | `TTG_DISSONANT_ATTACK_BOOST($CW$6, $CW$7:$CW$27, CN5)`: тир фарма, PB по тирам, уровень лабы |
| CY | Health (HP башни) | `EPH_HEALTH($BN$6, BV5, AND($BE$23,$BE$25), $BB$25, $BE$26, CG5, CO5, AND($BE$34,$BE$36), CB5, AND($BE$34,$BE$42), AND($BE$34,$BE$43), $BR$6, $BT$6, $AR$32, CE5, CX5)` |
| CZ | Armor module, множитель HP | `EPG_MODULE_BONUS(MODSTAT_ARMOR($CW$32, CS5), CM5, $AT$5, IFERROR(MODSTAT_ARMOR($CW$31, CT5),1), $BQ$22, CL5)` |
| DA | Defense Absolute × число одновременно атакующих врагов | `EPH_DABS($BN$8, BW5, AND($BE$23,$BE$31), $BB$31, $BQ$23, CI5, $AS$9, $AU$9, CP5, AND($BE$34,$BE$39), CB5, $BR$8, $BT$8)*$BE$20` |
| DB | Defense % как множитель | `1/(1-EPH_DEF_PCT($BN$9, BX5, AND($BE$23,$BE$29), $BB$29, $BE$30, CH5, $BQ$23, CI5, $AS$8, $AU$8, AND($BE$34,$BE$38), CB5, $BR$9, $BT$9))` (в симуляциях стоит `MIN(98%, …)`) |
| DC | Wall Health (+ Wall Fortification), доля от HP | `IF($AR$27, EPH_WALL_HEALTH($BN$10, BY5, $BQ$23, CI5, $AS$10, $AU$10, CQ5, $AS$6, $AX$6, BZ5), "")` |
| DD | Recovery Package Max, доля от HP | `IF($AR$30, EPH_MAX_RCVR($BN$13, CA5, $BQ$25, CJ5, $AS$14, $AU$14, CR5, $BT$13), "")` |
| DE | Improve Trade-off Perks (перк «-50% урона врагов») | `1/(1-IF(AND($BE$34,$BE$40), 0.5*(1+1%*CC5), 0))` |
| DF | Chrono Field damage reduction | `1/(1-IF($AR$33, (10%+0.5%*CD5), 0))` |
| DG | Chain Thunder | `1/(1-IF($AR$31, MIN($BE$18/6*10, 3%*CF5), 0))` |
| DH | The Dome (UW) | `IF(IDS_UW_OWN("The Dome"), 1/(1-EPH_UW_DOME_BLOCK(STAT_UW_TD_FINAL_BLOCK(..Block.., $AS$17+$AU$17*f), STAT_UW_TD_FINAL_AMP(..Amp.., $AS$18+$AU$18*f), STAT_UW_TD_FINAL_CD(..Cooldown.., $AS$19+$AU$19*f, AND($BE$34,$BE$44)), Preservation, $BE$17)), 1)`, где `f = EPG_ASSIST_SUB_CAP($AT$15, $BQ$27, CK5)` |
| DI | Итоговое снижение урона | `EPH_DMGRED(DB5, DF5, DG5)*$DH5` |
| DK | Потрачено монет на WS+ (накопительно) | сумма `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE` по Health+, DefAbs+, Wall+, плюс константы HP Regen+/LM Dmg+/Orb+ (CW35..CW37) |
| DL | «Hide line»: конец пути | `(ROW()-5)>=$AO$22` |

### Формула EPH_EHP (восстановлена)
Тела функции нет. В старых инлайн-формулах (`eHP!AR8`, `AR9`, `AR10`, `AR14`, `BD29`) та же величина написана явно:

```
EHP = (CY*CZ*IF(OR($AR$27,$AR$30), DC+DD, 1)*DF*DG + DA) * DEFP * DE * DomeMult
```

Проверка на числах. В `eHP Keys` Health с HP 5 после +5% (Vault) стал 5.25. Def% +0.5% дал 5.025 = 5/(1−0.005). Отсюда модель, рекомендуемая для приложения:

```
HP_total = Health * ArmorMod * (1 + Wall + Pkg)   // гипотеза: в старой формуле (DC+DD) без 1; когда стена выключена, множитель = 1
eHP      = (HP_total + DefAbs*EnemiesTogether) * DmgRed * TO
DmgRed   = 1/(1-Def%) * 1/(1-ChronoRed) * 1/(1-ChainThunderRed) * 1/(1-DomeBlock)
```

Как именно `EPH_EHP` и `EPH_DMGRED` сочетают Wall/Pkg (с «1+» или без) и DF/DG (внутри DmgRed или на HP), не известно, см. раздел 6. В актуальной версии DF и DG передаются в `EPH_DMGRED(DefP, CF, CT)`. Значит, по всей видимости, `DmgRed = DefP*CF*CT` (произведение множителей вида 1/(1−x)).

**Цель оптимизации:** максимизировать относительный прирост eHP на единицу «стоимости»: дня (время/монеты), камня или ключа.

---

## 2. Список апгрейдов

Колонки уровней — `eHP!BV:CT` (25 штук, ряд 4 — заголовки). Ряд 5 берётся из входов игрока: `BV5 = BI6`, …, `CS5 = IDS_MOD_ARMOR_LEVEL(...)`, `CT5 = IDS_MOD_ARMOR_ASSIST_LEVEL()`.
Таблица «Lab» на листе: `BH5:BU27`. Колонки: BH — имя, BI — текущий уровень (`IDS_LAB_LEVEL`), BJ — целевой (`IDS_LAB_TARGET`, пусто, если включено `BE14` «Ignore Lab Target Levels»), BK — максимум, BL — значение, BM/BN — уровень/значение Workshop, BO/BP/BQ — WS+ (уровень, максимум 600, `1+0.01*lvl`), BR — реликвии (`IDS_RELIC_STAT`), BS/BT — уровень Vault и бонус.

| # | Апгрейд (колонка уровня) | Тип | Эффект (`BL` / в формуле) | Max (BK) | Стоимость / длительность |
|---|---|---|---|---|---|
| 1 | Health (BV) | лаба | ×(1+0.03·lvl) к HP | 100 | `LABCOST_SINGLE_ADJUSTED("Health", lvl)`, `LABDURATION_SINGLE_ADJUSTED("Health", lvl+1)` |
| 2 | Defense Absolute (BW) | лаба | ×(1+0.03·lvl) к DefAbs | 100 | то же |
| 3 | Defense % (BX) | лаба | +0.2%·lvl | 50 | то же |
| 4 | Wall Health (BY) | лаба | +2%·lvl (доля HP) | 50 | то же |
| 5 | Wall Fortification (BZ) | лаба | ×(1+0.2·lvl) к стене | 60 | то же |
| 6 | Recovery Package Max (CA) | лаба | +1%·lvl | 20 | то же |
| 7 | Standard Perks Bonus (CB) | лаба | +1%·lvl к стандартным перкам (Max Health ×(1+0.2·q), Def% 4%·q, DefAbs ×(1+0.15·q), Regen ×(1+0.75·q)) | 25 | то же |
| 8 | Improve Trade-off Perks (CC) | лаба | TO = 1/(1−0.5·(1+1%·lvl)) | 10 | то же |
| 9 | Chrono Field Reduction % (CD) | лаба | 10%+0.5%·lvl (если лаба «Chrono Field Damage Reduction» = 1) | 30 | то же |
| 10 | Death Wave Health (CE) | лаба | множитель 5+0.25·lvl (`BL17 = 500%+25%*BI17`) | 30 | то же |
| 11 | Chain Thunder (CF) | лаба | MIN(BE18/6·10, 3%·lvl) | 30 | то же |
| 12 | Health Mastery (CG) | карточная мастерия | 1+0.2·(1+lvl) | 9 | лаба «Card Mastery» |
| 13 | Extra Defense Mastery (CH) | мастерия | 0.7%·(1+lvl) | 9 | лаба «Card Mastery» |
| 14 | Assist Module Substats – Armor (CI) | лаба | +1%·lvl к переносу сабстатов ассиста | 30 | лаба |
| 15 | Assist Module Substats – Generator (CJ) | лаба | то же | 30 | лаба |
| 16 | Assist Module Substats – Core (CK) | лаба | то же (Dome-сабстаты) | 30 | лаба |
| 17 | Assist Module Bonus – Armor (CL) | лаба | +1%·lvl к основному бонусу ассиста | 30 | лаба |
| 18 | Primary Module Bonus – Armor (CM) | лаба | +1%·lvl к бонусу основного модуля | 30 | лаба |
| 19 | Dissonant Echo – Defense (CN) | лаба | (1+lvl)·0.5%, через `TTG_DISSONANT_ATTACK_BOOST` и PB по тирам | 20 | лаба |
| 20 | Health + (CO) | WS+ | ×(1+0.01·lvl) | 600 | `WSPCOST_SINGLE_ADJUSTED("Health", lvl+1)`, только монеты, без длительности |
| 21 | Defense Absolute + (CP) | WS+ | ×(1+0.01·lvl) | 600 | то же; открывается после **5e11** монет, потраченных на WS+ (`DK5>=500000000000`) |
| 22 | Wall Health + (CQ) | WS+ | ×(1+0.01·lvl) | 600 | открывается после **5e13** монет на WS+ |
| 23 | Recovery Package + (CR) | WS+ | ×(1+0.01·lvl) | 600 | открывается после 5e13 |
| 24 | Primary Module – Armor (CS) | уровень модуля | `MODSTAT_ARMOR(rarity, lvl)` | рассматривается только при lvl 160..299 | `INDEX(DVT_Modules!$N$4:$N, lvl)*(1-$CW$33*1%)` монет (CW33 — лаба «Module Coin Cost») |
| 25 | Assist Module – Armor (CT) | уровень ассиста | `EPH_ARMOR(1,1,MODSTAT_ARMOR(...),$BQ$22,CL)` | 160..299 | то же |

Множители, которые считаются константой (не апгрейдятся на этом листе): Workshop-значения (`BN = DVT_WS_VALUE(name, BM)`), карты (`AZ25:BE32`: Health ×1.5..4, Extra Defense 4%+1%·lvl, Fortress 1.15+0.15·lvl, Second Wind), перки (`AZ36:BE44`), реликвии, Vault, сабстаты модулей (`AQ3:AX19`), Dome (через IDS UW).

### Входы игрока (IDS)
Все берутся через функции `IDS_*` (данные на листах `IDS` / `_IDS`):
- `IDS_LAB_LEVEL(name)`, `IDS_LAB_TARGET(name)`;
- `IDS_WS_PRESET_LEVEL(preset, name)`, `IDS_WSE_PRESET_LEVEL(preset, name&" +")` (пресет `$BD$5`);
- `IDS_CARD_LEVEL`, `IDS_CARD_MASTERY`, `IDS_CARDS_IN_PRESET($BD$6, …)`;
- `IDS_PERK_IN_PRESET($BD$8, …)`;
- `IDS_MOD_ARMOR_NAME/RARITY/LEVEL/SUBSTAT(S)`, `IDS_MOD_ARMOR_ASSIST_*`, `IDS_MOD_GENERATOR_*`, `IDS_MOD_CORE_*` (пресет модулей `$BD$7`), `'_IDS'!BL2:BW5` (включён ли ассист, кап редкости, уровни стоун-бонусов модулей);
- `IDS_RELIC_STAT`, `IDS_VAULT_LEVEL`;
- `IDS_UW_OWN/VALUE/LEVEL("The Dome", …)`, `IDS_UW_OWN("Death Wave")`;
- `IDS_PS_PLAYERDATA("Coin / Hour")` → `CW38`; `CW39 = CW38*23` (Coins/Day, считается 23 часа фарма);
- `IDS_PS_FARMING_TIER()` → `BE9`; `IDS_DISSONANT_PB(S)` → `CW6:CW27`;
- `IDS!E6` — галочка «считать путь»: `AO22 = IF(IDS!E6="✅", 100, 1)` (число шагов).

Пользовательские настройки на листе: `P3` — режим стоимости (`D+FT`, `Max(D,FT)`, `DO`, `FTO`); `P5` — ускорение лаб x1..x8 (`F4 = RIGHT(P5, …)`); `BE12/BE13` — сколько уровней каждой лабы/WS+ показывать («All» или N; `CW41 = EPG_MODULE_LEVEL_LIMIT($BE$12)`, `CW40 = …($BE$13)`); `BE16` — UW+ lookahead (5); `BE17` — интервал ударов для Dome (1 с); `BE18` — параметр Chain Thunder (1%); `BE20` — число врагов, атакующих одновременно (множитель DefAbs); `BE21` — уровень, на котором сравниваются мастерии (`EPG_AVERAGE_MASTERY_LEVEL()`); `AR27/AR30/AR31/AR33` — учитывать стену, Recovery, Chain Thunder, Chrono; `ARxx`/`BE23`/`BE34` — включены карты и перки; ряд 2 над колонками симуляций — флажки «Hide Col» (исключить апгрейд).

---

## 3. Эффект каждого апгрейда на eHP (колонки симуляций DM:EC)

Для каждого кандидата лист пересчитывает eHP при «уровень+1», меняя только затронутые компоненты (`EPH_EHP(...)` с подставленным новым значением). Примеры:

```
DM5 (DefAbs):  IFS(OR(DL5, DM$2), , EPG_LEVEL_CHECK(BW5+1, $BJ$8, $BK$8), ,
                 TRUE, EPH_EHP(CY5, CZ5, EPH_DABS(..., BW5+1, ...)*$BE$20, Wall, Pkg, DE5, DI5))
DN5 (Def%):    … DefP = 1/(1-MIN(98%, EPH_DEF_PCT(..., BX5+1, ...))); DmgRed = EPH_DMGRED(DefP, DF5, DG5)*$DH5
DR5 (Std Perks): пересчитывает одновременно Health, DefP и Dabs с CB5+1
DS5 (Trade-off): TO = 1/(1-0.5*(1+1%*(CC5+1)))
DT5 (Chrono):    CF = 1/(1-(10%+0.5%*(CD5+1)))
DU5 (Chain T.):  CT = 1/(1-MIN($BE$18/6*10, 3%*(CF5+1)))   // пропуск, если уже упёрлись в кап
DV5 (ExtraDef Mastery): EPH_DEF_PCT(..., 1, $BB$29, 1, CH5+1, ...)  // пропуск, если Def% уже 98%
DW5 (AMS Armor): пересчитывает Dabs, DefP и Wall с CI5+1
DX5 (AMS Gen):   EPH_MAX_RCVR(..., CJ5+1, ...)
DY5 (AMS Core):  DomeMultiplier с EPG_ASSIST_SUB_CAP($AT$15,$BQ$27,CK5+1)
DZ5..EC5 (WS+):  Health/DefAbs/Wall/Pkg с уровнем WS+ +1 (+ пороги открытия по DK5)
```

Health, Death Wave Health и Health Mastery не симулируются через eHP. Их прирост берётся как отношение множителей (eHP считается пропорциональным HP):
- Health: `FACTOR = (1+0.03*(lvl+1))/(1+0.03*lvl) - 1` (`EE5`);
- Death Wave Health: `(5+0.25*(lvl+1))/(5+0.25*lvl) - 1` (`EN5`). Флаг владения DW здесь не проверяется;
- Health Mastery: `(1+0.2*(2+lvl))/(1+0.2*(1+lvl)) - 1` (`EP5`).

Для модулей (`EU5`, `EV5`, `FB5`, `FC5`) ROI считается по отношению `EPG_MODULE_BONUS` / `EPH_ARMOR` до и после, а не по eHP. Для Dissonant (`EW5`) — по `TTG_DISSONANT_ATTACK_BOOST`.

---

## 4. Алгоритм выбора пути

### 4.1 ROI (колонки EE:FC, ряд r)
Для лаб:
```
Dur      = LABDURATION_SINGLE_ADJUSTED(name, lvl+1) / $F$4          // дни, с учётом скорости лаб
FarmTime = IFERROR(LABCOST_SINGLE_ADJUSTED(name, lvl) / $CW$39, 0)  // дни фарма монет на стоимость
Cost     = IF(FarmTime<=0, Dur,
             SWITCH(UPPER($P$3), "FTO", FarmTime, "DO", Dur,
                    "MAX(D,FT)", MAX(Dur, FarmTime), Dur+FarmTime))
ROI      = EPG_ROI(eHP_now, eHP_sim, Cost)
```
`EPG_ROI(now, next, cost) = (next/now - 1)/cost`. Это подтверждено числами: Health 0→1 даёт 0.03 / 0.000162 дня = 18514%/день (`EE5`). Keys: (5.25/5−1)/10 = 0.5%.

Индексация таблицы лаб: `LABCOST(name, текущий_lvl)` и `LABDURATION(name, lvl+1)` указывают на одну и ту же строку DVT_Laboratory (уровень lvl+1). Пример: Health lvl1 — 30 монет, 14 с.

WS+ (`EX5:FA5`): `ROI = EPG_ROI(DJ, sim, WSPCOST_SINGLE_ADJUSTED(name, lvl+1)/$CW$39)`. Не рассматриваются в режиме `DO` («duration only»), потому что длительности у WS+ нет.
Модули (`FB5`, `FC5`): `FarmTime = DVT_Modules!N[lvl]*(1-ModuleCoinCost%)/CW39`, только при 160 ≤ lvl < 300 и не в режиме DO.

ROI пустой (кандидат исключён), если:
- `DL` = TRUE (шаги кончились);
- флажок Hide Col в ряду 2;
- `lvl+1 > Target` (если цель задана) или `> Max` (`EPG_LEVEL_CHECK(lvl+1, BJ, BK)`, либо явное `IF(ISBLANK(BJ), lvl+1>BK, lvl+1>BJ)`);
- `startLvl + limit <= lvl`, где limit = `CW41` для лаб, `CW40` для WS+, `CW34` для модулей: показывается не больше N повышений одного апгрейда;
- специальные капы: Def% ≥ 98%, Chain Thunder на капе, WS+ ниже порога открытия, модуль вне 160..299, WS+ превысил `BP` (600).

### 4.2 Выбор шага
`FE{r}:GC{r} = EPP_MATRIX(EE{r}:FD{r})` — one-hot вектор. Его семантика видна в инлайн-аналоге на `eRegen!CU5`:
```
=ARRAYFORMULA(IF(COLUMN(CL5:CS5) = MIN(IF(CL5:CS5=MAX(CL5:CS5), COLUMN(CL5:CS5))), 1, ""))
```
То есть выбирается **апгрейд с максимальным ROI, при равенстве — самый левый** (порядок колонок см. таблицу в разделе 2).

### 4.3 Обновление уровня
`BV{r+1} = BV{r} + FE{r}` (и так для всех 25 колонок). Затем ряд r+1 пересчитывает все компоненты, eHP, симуляции и ROI. Это **жадный алгоритм по одному уровню за шаг**, с полным пересчётом после каждого шага. Шагов `AO22` (100, если на IDS отмечен расчёт; иначе 1), показывается не больше 145.

### 4.4 Вывод (колонки H..Q)
- `H6 = EPP_ITEM_NAME(FE4:GD150, n)` — заголовок выбранной колонки на каждом шаге;
- `I6 = EPP_ITEM_LEVEL(FE4:GD150, BV4:CU150, n)` — новый уровень («lvl k»);
- `D` (дни фарма), `E` (монеты), `F` (длительность) пересчитываются по имени и уровню: WS+ (`" +"` в конце имени), модуль (`^(Primary|Assist) Module - `), иначе лаба. Health/Extra Defense Mastery идут под именем «Card Mastery»;
- `N6 = EPP_ITEM_ROI(FE4:GD150, EE4:FD150, n, 1)`, `O6 = EPP_ITEM_EVALUE(H6:H, DJ6:DJ, n)` (eHP после шага);
- `P6` — накопленное время, по режиму `P3` (SCAN-сумма), `Q6` — накопленные монеты (`EPP_COIN_CUMUL_COST`).

### 4.5 Вариант «Stone» (`eHP Stone`)
Кандидаты (уровни `BV:CF`, ROI `CZ:DJ`, матрица `DL:DV`):
| Апгрейд | Стоимость (камни, `J`) | ROI |
|---|---|---|
| Assist Module Substats Armor/Gen/Core (стоун-уровень ассиста, `'_IDS'!BM5/BR5/BW5`) | `12+(lvl+1)*3`, кап lvl<69 | `(sim/CS−1)/cost` |
| Assist Module Bonus – Armor (`'_IDS'!BM4`) | `12+(lvl+1)*3`, кап <99 | по `EPG_MODULE_BONUS` |
| Health Mastery (разблокировка) | 750 | eHP с мастерией на уровне `BE21` |
| Extra Defense Mastery (разблокировка) | 1000 | то же |
| Infinity Threshold (тир Epic→Ancestral, +1000..4000 к капу WS Health 6000) | `INDEX({1000,1200,1400}, tier)`; накопительно {0,1000,2200,3600} | `EPP_BEST_ROI_OVER_NEXT_LEVELS` |
| Dome Block / Amplification / Cooldown | `DVT_UW_COST("The Dome", stat, lvl+1)`; капы 35/19/25 | `(DomeMult_new/DomeMult_now−1)/cost` |
| Dome Preservation (UW+) | `EP_NEXT_UWP_COST_OFFSET(0)` для разблокировки, дальше `DVT_UW_COST` | лукахед на `BE16` уровней |

`EPP_BEST_ROI_OVER_NEXT_LEVELS(cur, maxTier, cumCost, gainFn)`, вероятно, считает max по t∈(cur, max] от `gainFn(t)/(cumCost[t]−cumCost[cur])`. Так оценивается «перепрыгивание» уровней с плохим одиночным ROI. Уровень при этом растёт на 1 за шаг. Выбор — тот же `EPP_MATRIX` (argmax, левый при равенстве). Шаги — `eHP!AO22`.

### 4.6 Вариант «Keys» (`eHP Keys`)
Кандидаты — апгрейды Vault за ключи: Health (+5%/ур.), Defense Absolute (+5%/ур.), Defense % (+0.5%/ур., стоп при DefP≥50, т. е. 98%), Max Recovery (+20%/ур., только если `AR24`).
Стоимость `DVT_VAULT_COST(name, lvl+1)`, кап `DVT_VAULT_MAX_LEVEL(name)`. Данные: `DVT_VAULT!A:H` (Health 10/20/40/70/110, Def% 20/40/70, DefAbs 10/20/40/70/110).
`ROI = EPG_ROI(CV, sim, cost)`. Матрица `DL = EPP_MATRIX(DG:DK)`, уровни `BV:BY`.

### 4.7 Отличия eRegen
Цель другая: **Wall eRegen = HealthRegen × WallRegen** (`CI5 = CG5*CH5`):
- `CG5 = EPH_REGEN($BN$7, BV5, …карты…, BZ5, $BQ$23, CB5, $AS$7, $AU$7, CC5, …перки…, BX5, …, BY5, $BR$7, $BT$7, $BE$32, CA5)`;
- `CH5 = EPH_WALL_REGEN(BW5, $AS$6, $AX$6)` (лаба Wall Regen 10%/ур. и Sharp Fortitude).

Кандидаты: Health Regen (лаба), Wall Regen, Standard Perks Bonus, Improve Trade-off Perks (регеновый перк ×8), Health Regen Mastery, Second Wind Mastery, Assist Module Substats – Armor, Health Regen + (WS+).

ROI сравнивает «реген сейчас и после», а не итоговый `CI`: для Health Regen берётся `CG`, для Wall Regen — `CH`. Так как CI = CG·CH, относительный прирост один и тот же. Стоимость та же, режим из `eRegen!N3` (по умолчанию D+FT). Выбор — инлайн argmax (`CU5`), уровни `BV:CC`, ROI `CL:CS`.

---

## 5. Таблицы данных для приложения

| Данные | Где |
|---|---|
| Лабы: длительность и стоимость по уровням | `DVT_Laboratory`: ряд 1 — имена лаб (по 2 колонки: Duration, Cost; именованный диапазон `LABS_LabName_Array` = B1:..1), колонка A — уровень (`LABS_LabLevel_Array` A3:A102). Корректировки скидок (лаба Lab Discount, реликвии, ускорение) делают `LABCOST_SINGLE_ADJUSTED` / `LABDURATION_SINGLE_ADJUSTED` (не видны). Разблокировка лаб — `DVT_Laboratory_Unlock` |
| Workshop: значения по уровням | `DVT_Workshop!B:G` (Damage, Health, Health Regen, Defense Absolute, …), `WSValues` (DefAbs по уровню), функция `DVT_WS_VALUE` |
| WS+ (Enhancements): стоимость | `DVT_Workshop!I:Z` (Health, Health Regen, Defense Absolute, Wall Health, Orb Size, Recovery Package, …), функции `WSPCOST_SINGLE_ADJUSTED(_CUMULATIVE)` |
| Модули: база по редкости | `DVT_Modules!A:E` (`MOD_BASE_STAT_ARRAY`), шаги роста `MOD_*_INCREASE_ARRAY` (A21:E30), монетная стоимость уровня `DVT_Modules!N4:N` |
| Стоун-уровни ассиста | `DVT_Modules!G:L` (уровень, % = lvl+1, стоимость 15, 18, 21… = 12+3·lvl) |
| Сабстаты модулей по редкости | `DVT_Modules!X:AJ` (`DVT_MOD_SubStat_Value_Array`); значения капов: Health Regen {0.2, 0.4, 0.6, 1, 2, 4}, Def% {1, 2, 3, 5, 6, 8}%, DefAbs {15, 25, 40, 100, 500, 1000}%, Wall Health {0, 0, 20, 40, 90, 120}%, Max Recovery {0, 0, 0.4, 0.7, 1, 1.5} (хардкод в `eHP!AR7:AR14`) |
| Unique-эффекты | Sharp Fortitude (Epic 1.25 / Leg 1.5 / Myth 2 / Anc 2.5), Infinity Threshold (1000..4000) — `eHP!AS6`, `AS13` |
| UW The Dome: значения и стоимости | `DVT_UWs`, блок The Dome (около `EC:EP`: Block, Amplification, Cooldown, Preservation + Cost), функции `DVT_UW_STAT`, `DVT_UW_COST` |
| Vault | `DVT_VAULT!A:H` (имя, макс. уровень, стоимости по уровням) |
| Карты (хардкод) | Health {1.5, 2, 2.4, 2.8, 3.2, 3.6, 4}; Health Regen 1.2+0.2·lvl; Extra Defense 4%+1%·lvl; Fortress 1.15+0.15·lvl; мастерии HM 1+0.2(1+l), HRM 1+0.4(1+l), EDM 0.7%(1+l), SWM 1+0.9(1+l) (`eHP!AZ25:BB32`) |
| Перки (хардкод) | Max Health ×(1+0.2q), Regen ×(1+0.75q), Def% 4%·q, DefAbs ×(1+0.15q), каждый ×(1+1%·StdPerks); trade-off: −50% урона врагов, −50% HP врагов, ×1.8 монет / −70% HP, ×8 регена / −60% HP, Dome CD −20%, каждый ×(1+1%·ImproveTO) (`eHP!AZ36:BB44`) |
| Dissonant Echo PB по тирам | `IDS_DISSONANT_PBS("Defense")` → `eHP!CW7:CW30` |
| EP_HELPER | матрица A1:S15 (Skips × Lvl), похоже, распределение вероятностей скипов волн. В eHP не используется |

---

## 6. Неизвестные

1. Тела функций `EPH_HEALTH`, `EPH_DABS`, `EPH_DEF_PCT`, `EPH_WALL_HEALTH`, `EPH_MAX_RCVR`, `EPH_REGEN`, `EPH_WALL_REGEN`, `EPH_EHP`, `EPH_DMGRED`, `EPH_ARMOR`, `EPH_UW_DOME_BLOCK`, `EPG_MODULE_BONUS`, `EPG_ASSIST_SUB_CAP`, `EPG_ROI`, `EPG_LEVEL_CHECK`, `EPP_*`, `LABCOST/LABDURATION_SINGLE_ADJUSTED`, `WSPCOST_*`, `MODSTAT_ARMOR`, `STAT_UW_TD_*`, `TTG_DISSONANT_ATTACK_BOOST`. Вероятно, это Named Functions, через Sheets API они не видны. Варианты: открыть «Данные → Именованные функции» в копии таблицы или выгрузить файл в xlsx (именованные функции экспортируются как LAMBDA в defined names).
2. Как именно `EPH_HEALTH` перемножает слагаемые (WS × лаба × карта × мастерия × WS+ × перк × trade-off перки −70%/−60% × реликвии × Vault × Death Wave × Disco) и учитывается ли DW health при `AR32`=FALSE.
3. Точная форма `EPH_EHP`: «1+Wall+Pkg» или «Wall+Pkg»; добавляется ли DefAbs к HP до или после множителя DmgRed.
4. `EPH_DEF_PCT`: сложение base + лаба + карта + мастерия + сабстаты + перк + реликвия + Vault, кап 98% (в части формул `MIN(98%)` есть, в DB5 — нет).
5. `EPH_UW_DOME_BLOCK(block, amp, cd, pres, hitInterval)` — модель доли заблокированного урона.
6. Точный смысл `EPG_MODULE_LEVEL_LIMIT("All"|N)` (вероятно, «All» → большое число) и `EPG_AVERAGE_MASTERY_LEVEL()`.
7. `EPP_BEST_ROI_OVER_NEXT_LEVELS` — предположение о формуле max(gain/Δcost) по лукахеду.
8. В текущем снапшоте у игрока все уровни нулевые и расчёт выключен (`AO22`=1), поэтому полный путь на реальных данных не проверен.
9. Неочевидные места в исходных формулах: `EC5` (`OR(DL5, EC$2, , …)` с пустым аргументом), `EN5` не проверяет владение Death Wave, условие `50=DB5` для капа Def%.
