# eDamage — разбор алгоритма листа (Effective Paths v5.13.03, The Tower)

Источник: spreadsheet `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`, листы `eDamage` (путь за время и монеты), `eDamage Stone` (путь за камни), `eDamage Keys` (путь за ключи).
Все ссылки на ячейки ниже даны для листа `eDamage`, если не сказано иное. Строка 5 — это стартовое состояние (шаг 0), строка 5+k — состояние после k шагов пути.

---

## 0. Общая схема листа (карта колонок)

| Колонки | Назначение |
|---|---|
| `C:F` | вспомогательные колонки видимой таблицы: `D` — длительность лаборатории в днях с учётом ускорения, `E` — стоимость в монетах, `F` — время на фарм стоимости (дни) |
| `H:Q` | видимая таблица пути «Time & Coin»: Lab, Level, Cost, Duration, Recom. Coin/H, Time to farm, ROI/Day, eDMG, накопленное время, накопленная стоимость |
| `S:X` | копия пути Stone (`={'eDamage Stone'!C3:G}`), `X5` — множитель масштаба ROI (только для показа) |
| `Z:AE` | копия пути Keys (`={'eDamage Keys'!D3:I238}`) |
| `AI:AQ` | модули (Cannon/Core/Generator/Armor): основной (`AK`) и вспомогательный (`AP`) модуль, субстаты, уникальные эффекты |
| `AR:AX` | статы UW (строки 5–10), **USER INPUTS** (`AX12:AX45`), карты (`AR49:AX67`), перки (`AR70:AX79`), боты (`AR82:AX86`) |
| `AI56:AM78` | итоговые «текущие» статы (Value/Base/Math value) |
| `BA:BE` (стр. 5–53) | таблица лабораторий: имя, Current (`IDS_LAB_LEVEL`), Target (`IDS_LAB_TARGET`), Max, Value |
| `BF:BM` (стр. 9–25) | Workshop: уровень (`BF`), значение (`BG`), WS+ уровень (`BH`), WS+ max (`BI`), WS+ множитель (`BJ`), реликвии (`BK`), уровень хранилища (`BL`), бонус хранилища (`BM`) |
| `BF:BM` (стр. 31–40) | UW: владение (`BG`), Damage (`BH`), Qty/Angle (`BI`), Cooldown/Qty (`BJ`), доп. стат/UW+ (`BK`), хранилище (`BL`) |
| `BA60:BB72` | эхо от Amplify Bot / Bot Bot («Dissonant Echo»-подобные множители) |
| `BO:DI` | **матрица уровней** (47 улучшаемых сущностей), стр. 5..150 |
| `DK:DL` | константы (UW damage, wave dur, spawn/sec, PB тиров для Disco, Coin/Hour и т. д.) |
| `DM:FJ` | **расчёт eDamage** по состоянию строки, `FJ` — итог eDamage |
| `FL` | `Hide Line` = `(ROW()-5)>=$AG$21` (строки после лимита шагов не считаются) |
| `FM:GN` | eDamage «если поднять это улучшение на +1» (только для тех, у кого прирост нельзя получить простой формулой) |
| `GP` | накопленные траты WS+ (для порогов открытия WS+) |
| `GQ:IL` | **матрица ROI** (по одной колонке на улучшение) |
| `IM:KH` | **матрица выбора** (one-hot) = `EPP_MATRIX(GQ5:IL5)` |

Строка 2 над колонками `FM:IL` содержит булевы флаги «Hide Col»: TRUE — улучшение исключено (не открыто, достигнут max/target, режим Attack Disso и т. п.). Пример `FN2`:
```
=OR($AW$19="Attack Disso", EPG_LEVEL_CHECK(BB12+1, BC12, BD12), AND($AX$22, BB12=0, NOT(IDS_LAB_HAS_UNLOCKED(FN4))))
```

---

## 1. Целевая функция: eDamage

eDamage — это **эффективный урон в секунду** башни с учётом пуль и всех UW (оценка, не точная симуляция):

```
FJ5 = DW5 * (EB5 * EO5 * $ER5 + FF5 * EC5) * FI$5
```
где
- `DW` = **Base** — урон одного выстрела (Damage со всеми множителями),
- `EB` = **Crit** — средний множитель крита для пуль (`EPD_CRITICAL(CC, CF, SCC, SCM, bonus)`),
- `EO` = **BulletDmgMulti** — «сколько выстрелов/целей в секунду» с учётом всех множителей пуль,
- `ER` = **SL** — бонус Spotlight к урону пуль,
- `FF` = **UWs** — суммарный урон UW (в единицах базового урона),
- `EC` = **UW Crit** — средний множитель крита для UW (`EPD_UWCRITICAL`),
- `FI` = **Slow** — бонус от Chrono Field (медленные враги → больше урона за время их жизни).

Задача пути — на каждом шаге выбрать улучшение с максимальным **относительным приростом eDamage на единицу ресурса** (время/монеты, камни или ключи).

---

## 2. Формула eDamage подробно (строка 5, колонки DM:FJ)

### 2.1 Базовый урон
```
DM5 (Disco Attack) = TTG_DISSONANT_ATTACK_BOOST($DL$13, $DL$14:$DL$37, DH5)      // DH = уровень лабы Dissonant Echo - Attack, DL13 = тир фарма, DL14:37 = PB по тирам

DN5 (Damage) = LET(
  Base,   $AL$57/$DU$5,                                  // AL57 = WS Damage * Berserker * relic * vault * перк 50/50 * PF (PF делится обратно, т.к. учитывается отдельно)
  Lab,    1+(2%*BO5),                                    // лаба Damage: +2% за уровень
  WSPlus, ($BJ$9*(1+1%*BP5)/(1+1%*$BH$9)),               // WS+ Damage: +1% за уровень (пересчёт от текущего уровня)
  CardDMG, IF(AND($AX$48,$AX$50), $AU$50*IF($AX$51, 1+(0.4*(1+BQ5)), 1), 1),  // карта Damage (x1.5..x4) * Damage Mastery (1+0.4*(1+lvl))
  Disco,  DM5,
  Base*Lab*WSPlus*CardDMG*Disco)

DO5 (Standard Perks Bonus) = EPD_SPB(AND($AX$69,$AX$71), BR5, $AU$71)   // перк Damage x(1+0.15*qty)*(1+SPB)
DP5 (Improve Trade-off)    = IF(AND($AX$69,$AX$73), 1.5*(1+1%*BS5), 1)  // перк "x1.5 Damage / Boss Health x8"
DQ5 (Shock Multiplier)     = IF(AND($BG$32,$AJ$77), 1+(0.1+0.04*BT5)*IF(HasDC, 2*(AK25+AP25), 1), 1)   // предполагается максимальный стак Shock на всех ударах; HasDC = модуль Dimension Core
DR5 (Demon Mode Mastery)   = IF($AX$66, 1+(0.5*(1+BU5)), 1)
DS5 (Cannon module bonus)  = EPG_MODULE_BONUS(MODSTAT_CANNON($DL$71, DD5), DB5, $AM$5, IFERROR(MODSTAT_CANNON($DL$72, DE5),1), $BK$42, CV5)
DT5 (ACP, Anti-Cube Portal)= EPD_SHOCKWAVE_DAMAGE($AK$51+$AP$51, $BF$24, $BB$24, $BF$25, $BM$25, $AK$53+SubstatAssistCap*$AM$53)
DU5 (Project Funding)      = 1 + PF*log10(PFCash),  PFCash = $DL$75 (стартовый кэш из AX43, напр. "4B"), пересчитанный по уровням Cash Bonus WS+ (BW) и лабы (BX: +2%/ур.)
DV5 (Amplifying Strike)    = 1+4*MIN(1, AX44*(AK8+AP8)/DL7)     // AX44 = элит за волну, DL7 = длительность волны
DW5 (Base) = IF($AW$19="Attack Disso", Acp*AmpStrike, DMG*PerkDMG*TODMG*Shock*CardDMMastery*CannonAssist*Acp*PF*AmpStrike)
```

### 2.2 Криты
```
DX5 CC  = EPD_CRIT_CHANCE($BF$11, card CC active, card lvl, relic $BK$11, vault $BM$11, substat, CC Mastery active $AX$56, BY5)
DY5 CF  = (AL60 * (1+3%*BZ5) + Substat) * (BJ12*(1+1%*CA5)/(1+1%*BH12)) * (1+BK12) * (1+BM12)
          // лаба Critical Factor +3%/ур., WS+ +1%/ур., реликвии, хранилище
DZ5 SCC = AL69 + Substat + 0.1%*CB5 + IF(AX56, 1%*(1+BY5), 0) + (AK7+AP7)   // лаба SCC +0.1%/ур., CC Mastery, модуль Being Annihilator
EA5 SCM = (AL70*(1+2%*CC5) + Substat) * (BJ22*(1+1%*CD5)/(1+1%*BH22)) * (1+BK22)*(1+BM22) * IF(AX56, 1+1%*(1+BY5), 1)
EB5 Crit    = EPD_CRITICAL(DX5, DY5, DZ5, EA5, IF($AK$7+$AP$7, 5, 0))   // 5 — доп. для Being Annihilator
EC5 UW Crit = EPD_UWCRITICAL(DX5, DY5, DZ5, EA5)
```
Тела `EPD_CRITICAL` и `EPD_UWCRITICAL` недоступны (Named Functions). Вероятная форма: `1 + CC*(CF-1) + CC*SCC*CF*(SCM-1)` (у Being Annihilator — гарантированные супер-криты на 5 выстрелов, вероятно, учтены отдельно).

### 2.3 Выстрелы / множители пуль
```
ED5 Multishot = IF(OR(Attack Disso, EPD_TARGET_MODE="Single"), 1, EPD_MULTISHOT(EPD_MSC($BF$15, substat, $BM$15), EPD_MST($BF$16, substat)))
EE5 BS (AD)   = ... EPD_BOUNCESHOT(BSC, BST, $AK$6+$AP$6)     // AD = Astral Deliverance (бонус за отскок)
EF5 BS no AD  = ... EPD_BOUNCESHOT(BSC, BST, 0)              // для CL
              BST = EPD_BST($BF$20, IF(перк Bounce Shot активен, $AW$72, 0), substat)
EG5 Rapid Fire = EPD_RAPIDFIRE(EPD_RFC(BF17,..), EPD_RFD(BF18,..), ASPD, $AX$40 /*FPS*/, $AX$39 /*game speed*/, $DL$11 /*Light Speed Shots*/)
EH5 BPS = LET(ASPD, EPD_ASPD($BF$10, CF5 /*WS+ AS*/, CE5 /*лаба AS*/, card AS active, card lvl, substat, relic $BK$10, vault $BM$10, AS Mastery $AX$54, CG5),
              s, BULLET_PER_SECOND(ASPD),
              IF($DL$11, s, MIN(s, $AX$40/TTG_GAME_SPEED($AX$39))))
          // аппроксимация «скорость атаки -> пуль/сек», без лабы Light Speed Shots ограничено FPS/скоростью игры
EI5 Range = EPD_RANGE($BF$13, card Range active, lvl, CH5 /*лаба Range*/, substat)
EJ5 DPM   = EPD_DPM($BF$14, CJ5 /*WS+ DPM*/, CI5 /*лаба*/, substat, relic, vault, Range Mastery $AX$58, CK5)
EK5 RDPM  = EPD_RANGEDPM(EI5, EJ5, $AX$41)          // AX41 = "DPM - урон на % дальности" (по умолч. 80%)
EL5 Super Tower bonus (пули) = EPD_SUPERTOWER_EFFECTIVE_BONUS(card ST active, mastery, STB, STcd, SL owned, SL qty, SL angle)
EM5 ST UW = EPD_SUPERTOWER_EFFECTIVE_UWBONUS(card active, mastery, STB, STcd)
EN5 Max Rend = EPD_MAXREND($AJ$71 /*флаг*/, CN5 /*лаба*/, substat, CO5 /*WS+*/)
          // в FY5 раскрыто: Rend = (Substat + 8 + 25%*лаба) * (BJ23*(1+1%*WS+)/(1+1%*BH23)) — т. е. считается максимальный стак Rend на всех ударах

EO5 BulletDmgMulti = ED5 * EE5 * EH5 * EG5 * EK5 * EL5 * EN5 * $BB$67     // BB67 = Tower multiplier от эха ботов
```

### 2.4 Ultimate Weapons
Все UW считаются как DPS в единицах «базового урона», затем суммируются в `FF5`.
```
EP5 Disco UW = TTG_DISSONANT_UW_BOOST($DL$40, $DL$41:$DL$64, DI5)
EQ5 Avg Time Boost (Recovery packages / Galaxy Compressor сокращают кулдаун): 1-PackageTimeGain/(DL7+PackageTimeGain)
ER5 SL = IF($BG$34, EP_SL_FINAL_BONUS(EP_UW_SL_COVERAGE(SLQ, SLA), SLB), 1)
       SLB = STAT_UW_SL_FINAL_DMG($BH$34, STAT_UW_SL_FINAL_LR($BK$34, EK5), substat, relicUW $BK$40, vaultUW $BL$40, vault SL $BL$34, перк SL) * EP5
ES5 DW = EP_DW_DPS($BG$34?->$BG$31, DWB, DWQ, DWC, DWKW /*kill wall*/, CR5 /*лаба DW Damage Amplifier*/) * $BB$68
ET5 CL = IF($BG$32, EP_CL_DPS_AMP(CLB, CLQ /*1 в Single*/, CLC, BPS, RF, MS, BSnoAD, gameSpeed, FPS, LSS, echo...), 0)
       // урон CL — пользовательская оценка (Home Page); CL срабатывает от выстрелов
EU5 SM = IF($BG$33, (EP_SM_DPS(SMB, SMQ, SMC, SMCF, EW5 /*heatup*/, $DL$79 /*врагов в зоне*/, TBcd, ...) + Tactical Barrage вклад) * EY5, 0)
EV5 SLM (Spotlight Missiles) = EP_SLM_DPS(SMB, SLB, 20-CP5, EW5, $DL$79, TBcd, ...) * EZ5
EW5 SM Heatup = EPD_SM_HEATUP(CS5 /*лаба Missile Amplifier*/, $AK$26+$AP$26, $AX$30 /*SM hits on same target*/)
EX5..EZ5 — поправки heat-up/эха для SM и SLM
FA5 PS = EP_PS_DPS($BG$36, PSDmg, PSDur, PSCD, $FB$5 * $DL$80 /*врагов отравлено*/, PSRend = 1+(EN5-1)*CQ5*3%, ...) * $BB$69
FB5 PS Death Creep = EP_UW_HEATUP(1+IF($BK$36="Locked",0.5,$BK$36), MAX(1,$AX$33))
FC5 ILM = EP_ILM_DPS($BG$38, ILMDmg, ILMPerSecond, ChronoJump(=5*CT5)*FD5, charged mines, $DL$81, ...) * $BB$68
FD5 ILM+ heat = EP_UW_HEATUP(1, $AX$36)
FE5 Core = EPG_MODULE_BONUS(MODSTAT_CORE($DL$73, DF5), DC5, $AM$24, IFERROR(MODSTAT_CORE($DL$74, DG5),1), $BK$48, CZ5)   // бонус модуля Core к урону UW
FF5 UWs = EP_UW_TOTAL_DAMAGE(DW, CL, SM, SLM, SL, PS, ILM,
            UWAdditionalDMG = $DL$6 * FE5 * EP5,       // DL6 = (1+relic UW)*(1+vault UW*5%)
            EM5,                                        // Super Tower для UW
            CardUC = IF(card Ultimate Crit, 1+(AU62 + IF(AX63, 0.33%*(1+CU5),0))*(DY5-1), 1))
FG5 CF  = IF(AND(AX34 /*CF slow enabled*/, BG37), 1/(1-MIN(90%, $BI$37+Substat)), 1)
FH5 CF+ = IF(AND(AX34, BG37, BK37<>"Locked"), 1/(1-$BK$37), 1)
FI5 Slow = FG5*FH5
FJ5 eDamage = DW5*(EB5*EO5*$ER5 + FF5*EC5)*FI$5
```

### 2.5 Эхо ботов (`BA62:BB72`)
```
BB62 Echo count E   = IF($AX$84, (3+$AT$84)*IF(AND($AX$86,$BB$61), 1.25+0.05*$AT$86, 1), 1)
BB63 Tower hits     = IF($DL$11, BB62, CEILING(BB62,1))
BB64 UW hits        = IF(BB62>1, MAX(1, INT(BB62/3)), 1)
BB65 Damage bonus A = IF($AX$83, $AU$83*IF(AND($BB$61,$AX$85), $AU$85, 1), 1)
BB66 Coverage       = MIN(1, amp_duration/amp_cooldown) * MIN(1, (bot_radius/roam_radius)^2),
                      bot_radius = TTG_BOT_RANGE(tower_range, amp_bot_range)*0.5, roam_radius = 1.3*SQRT(tower_range/10)*10
BB67 Tower mult     = 1 + BB66*(BB65*BB63 - 1)
BB68 DW/ILM mult    = 1 + BB66*(BB65*BB64 - 1)
BB69 PS mult        = 1 + BB66*(BB65 - 1)
BB71 SM mult        = 1 + BB66*(BB65*BB64*BB70 - 1);  BB72 SLM mult = 1 + BB66*(BB65*BB70 - 1)
```

---

## 3. Улучшения, которые рассматривает путь (Time & Coin)

Колонки уровней `BO:DI` (строка 4 — имя), ROI — в `GQ:IK` в том же порядке (сдвиг +130 колонок). Источники стартового уровня — строка 5 (`BO5:DI5`).

Обозначения стоимости:
- **Lab** — `EPG_LAB_COST(name, lvl, speedUp=$D$5, coinsPerDay=$DL$66*$DL$78, mode=$P$3)`. По аналогии с явной формулой в `HR5`: `Dur = LABDURATION_SINGLE_ADJUSTED(name, lvl+1)/speedUp` (дни), `CostD = LABCOST_SINGLE_ADJUSTED(name, lvl)/coinsPerDay` (дни фарма); результат = `Dur` (DO), `CostD` (FTO), `MAX(Dur,CostD)` (Max(D,FT), по умолчанию) или `Dur+CostD` (D+FT). Данные: `DVT_Laboratory` (пары колонок Duration/Cost на каждую лабу, строки = уровни).
- **WS+** — `FarmTime = WSPCOST_SINGLE_ADJUSTED(name, lvl+1)/coinsPerDay`; в режиме `DO` ROI пустой (WS+ не требует лабораторного времени). Данные: `DVT_Workshop` (блок «Workshop +», колонки I:Z).
- **Module** — `INDEX(DVT_Modules!$N$4:$N, lvl)*(1-$DL$76*1%)` монет (DL76 = лаба Module Coin Cost) / coinsPerDay.
- `coinsPerDay = Coin/Hour (IDS_PS_PLAYERDATA) * 23` (`DL78` = 23 часа фарма в сутки).

| # | Улучшение (колонка уровня) | Тип | Эффект на eDamage (Now→Next) | Ограничения |
|---|---|---|---|---|
| 1 | Damage (BO) | Lab | `(1+2%*(L+1))/(1+2%*L)-1` (прямой множитель) | target/max `BC9/BD9` (max 100) |
| 2 | Damage + (BP) | WS+ | `(1+1%*(L+1))/(1+1%*L)-1` | `L+1 ≤ BI9` (600) |
| 3 | Damage Mastery (BQ) | Lab «Card Mastery» | `(1+0.4*(L+2))/(1+0.4*(L+1))-1` | max 9 |
| 4 | Standard Perks Bonus (BR) | Lab | `EPG_SPB(L+1)/EPG_SPB(L)-1` | max 25 |
| 5 | Improve Trade-off Perks (BS) | Lab | `1.5*(1+1%*(L+1)) / 1.5*(1+1%*L) - 1` | max 10 |
| 6 | Shock Multiplier (BT) | Lab | `Next/DQ5-1`, `Next=1+(0.1+0.04*(L+1))*IF(DC, 2*DC,1)` | max 14, нужен CL |
| 7 | Demon Mode Mastery (BU) | Card Mastery | `(1+0.5*(L+2))/DR5-1` | |
| 8 | Starting Cash (BV) | Lab | через Project Funding: `FQ5/DU5-1` | только если есть PF |
| 9 | Cash Bonus + (BW) | WS+ | через PF: `PFCash` растёт `(1+(L+1)/100)/(1+L/100)` | `BW<600` |
| 10 | Cash Bonus (BX) | Lab | через PF, `(1+2%*(L+1))` | |
| 11 | Critical Chance Mastery (BY) | Card Mastery | полный пересчёт `FM5/FJ5-1` (CC+1%, SCC+1%, SCM*мастерство) | |
| 12 | Critical Factor (BZ) | Lab | пересчёт `FN5/FJ5-1` (+3%/ур.) | max 99 |
| 13 | Critical Factor + (CA) | WS+ | пересчёт; **открыт при суммарных тратах WS+ `GP5 ≥ 5e11`** | `≤BI12` |
| 14 | Super Crit Chance (CB) | Lab | пересчёт `FO5` (+0.1%/ур.) | max 50 |
| 15 | Super Crit Multi (CC) | Lab | пересчёт `FP5` (+2%/ур.) | max 40 |
| 16 | Super Crit Mult + (CD) | WS+ | пересчёт; открыт при `GP5 ≥ 5e13` | |
| 17 | Attack Speed (CE) | Lab | пересчёт `FR5` (BPS, RF, CL) | max 99 |
| 18 | Attack Speed + (CF) | WS+ | пересчёт; открыт при `GP5 ≥ 5e14` | |
| 19 | Attack Speed Mastery (CG) | Card Mastery | пересчёт `FS5` | |
| 20 | Range (CH) | Lab | пересчёт `FT5` (RDPM, SL light range, SLM) | target 80 |
| 21 | Damage / Meter (CI) | Lab | пересчёт `FU5` | |
| 22 | Damage/Meter + (CJ) | WS+ | пересчёт; открыт при `GP5 ≥ 5e12` | |
| 23 | Range Mastery (CK) | Card Mastery | пересчёт `FV5` | |
| 24 | Super Tower Bonus (CL) | Lab | пересчёт `FW5` | |
| 25 | Super Tower Mastery (CM) | Card Mastery | пересчёт `FX5` (кулдаун ST) | |
| 26 | Max Rend Armor Multiplier (CN) | Lab | пересчёт `FY5` (+25%/ур. к Rend; также PS rend) | max 30 |
| 27 | Rend Armor + (CO) | WS+ | пересчёт; открыт при `GP5 ≥ 5e10` | |
| 28 | Spotlight Missiles (CP) | Lab (особый) | `FZ5/FJ5-1`, стоимость = **сумма** всех уровней до 18 (лаба даёт эффект только при полном открытии): `Dur=SUM(LABDURATION(HR4, CP+1..18))/speedUp` | |
| 29 | Swamp Rend (CQ) | Lab | `GA5`: `PSRend = 1+(Rend-1)*(L+1)*3%` | |
| 30 | Death Wave Damage Amplifier (CR) | Lab | `GB5` (DW DPS) | |
| 31 | Missile Amplifier (CS) | Lab | `GC5` (SM heat-up) | |
| 32 | Inner Land Mine - Chrono Jump (CT) | Lab | `GD5`: `ChronoJump = 5*(L+1)` | |
| 33 | Ultimate Crit Mastery (CU) | Card Mastery | `GE5`: `CardUC = 1+(AU62+0.33%*(L+2))*(CF-1)` | |
| 34 | Assist Module Bonus - Cannon (CV) | Lab | `EPG_MODULE_BONUS(...,CV+1)/DS5-1` | |
| 35 | Assist Module Substats - Cannon (CW) | Lab | полный пересчёт `GF5` (кап субстатов assist-модуля) | |
| 36 | Assist Module Substats - Armor (CX) | Lab | `GG5` (ACP, land mine chance) | |
| 37 | Assist Module Bonus - Core (CZ) | Lab | `GI5` | |
| 38 | Assist Module Substats - Core (DA) | Lab | полный пересчёт `GJ5` (все UW) | |
| 39 | Primary Module Bonus - Cannon (DB) | Lab | `(1+(L+1)/100)/(1+L/100)-1` | |
| 40 | Primary Module Bonus - Core (DC) | Lab | `GK5` | |
| 41 | Primary Module - Cannon (DD) | Module (монеты) | `EPG_MODULE_BONUS(MODSTAT_CANNON(rarity, L+1), ...)/DS5-1`; уровни 161..299 | `DD<300`, `DD>160` |
| 42 | Assist Module - Cannon (DE) | Module | то же для assist | |
| 43 | Primary Module - Core (DF) | Module | `GL5/FJ5-1` | |
| 44 | Assist Module - Core (DG) | Module | `GM5/FJ5-1` | |
| 45 | Dissonant Echo - Attack (DH) | Lab | `TTG_DISSONANT_ATTACK_BOOST(..L+1)/..(L)-1` | |
| 46 | Dissonant Echo - Ultimate Weapons (DI) | Lab | `GN5/FJ5-1` | |

Стартовые уровни (строка 5): лабы — `=BB<row>` (= `IDS_LAB_LEVEL`); WS+ — `IDS_WSE_PRESET_LEVEL(preset, "<name> +")`; модули — `IDS_MOD_CANNON_LEVEL(...)`, `IDS_MOD_CORE_ASSIST_LEVEL()` и т. п.

Игровые входы (IDS / USER INPUTS), которые используются:
- уровни лаб, цели лаб (`IDS_LAB_TARGET`), WS и WS+ по пресету (`AW14`), реликвии (`IDS_RELIC_STAT`), хранилище (`IDS_VAULT_LEVEL`), UW и UW+ (`IDS_UW_VALUE`, `IDS_UW_OWN`), карты и мастерства (`IDS_CARD_LEVEL`, `IDS_CARDS_IN_PRESET(AW15)`), модули (пресет `AW16`), боты (`AW17`), перки (`AW18`), Coin/Hour (`IDS_PS_PLAYERDATA`), PB по тирам для Disco.
- USER INPUTS (`AX12:AX45`): Run Type `AW19` (Farming/Tourney/Attack Disso/UW Disso/Util Disso), Simulated Tier `AW20`, Hide non-unlocked labs `AX22`, Show labs on path `AX23`, Show enhancements `AX24`, Ignore lab targets `AX25`, Ignore UW targets `AX27`, SM hits on same target `AX30`, SM enemies in area `AX31`, PS enemies `AX32`, PS death creep ticks `AX33`, CF slow `AX34`, ILM enemies `AX35`, ILM+ hits `AX36`, UW+ lookahead `AX37`, Game speed `AX39` (5 в турнире, иначе 6.25), FPS `AX40` (120), DPM at % range `AX41` (80%), boss every N waves `AX42`, PF cash `AX43`, elites per wave `AX44`, уровень невладеемых мастерств `AX45`; режим цели `EPD_TARGET_MODE` (Single/All, `AW45`); режим стоимости `P3`; ускорение лаб `P5` (x1..x8); кол-во шагов `AG21` (150/100/50/25/1).

---

## 4. Алгоритм выбора пути

### 4.1 ROI
Для каждого улучшения i в строке r:
```
gain_i = eDamage(state + e_i) / eDamage(state) - 1         // или Next/Now-1 для прямых множителей
ROI_i  = gain_i / cost_i
```
- Time&Coin: `cost_i` — в **днях** (лаба: время лабы с ускорением и/или время фарма монет по `P3`; WS+/модули: время фарма монет). ROI = «прирост eDamage в день».
- Stone: `cost_i` — в **камнях** (`DVT_UW_COST(UW, stat, level+1)`; разблокировка мастерства — 1000 (ST/DM) или 750 камней; уникальные модули — по тиру Legendary/Mythic/Ancestral 1000/1200/1400; assist-уровни — `12 + level*3`). ROI = прирост на 1 камень, затем умножается на `H5` (= `10^k`, чтобы медиана ROI была ≥0.001; только для показа).
- Keys: `cost_i = DVT_VAULT_COST(name, L+1)`; эффект хранилища +5%/ур. (`Now=1+5%*L`, `Next=1+5%*(L+1)`, `EPG_ROI(Now, Next, Cost)`), Cash Bonus хранилища — через Project Funding.

Если улучшение недопустимо — ROI пустой (`, ,` в IFS):
- `$FL5` — строка за пределами `AG21`;
- флаг колонки в строке 2 (не открыто, режим Disso и т. п.);
- `EPG_LEVEL_CHECK(L+1, Target, Max)` — достигнут target (если не включено «Ignore Lab Target Levels») или max;
- `BO$5 + $DL$67 <= BO5` — лимит «сколько уровней одной лабы показывать от стартового» (`DL67 = EPG_MODULE_LEVEL_LIMIT($AX$23)`, по умолчанию «All»); для WS+ — `DL68` (`AX24`), для модулей — `DL69` (`AJ4`), для core-модулей — `DL70` (`AJ23`, «1 level» по умолчанию);
- WS+ требует порога суммарных трат WS+ (`GP5`, см. таблицу) и `UPPER($P$3)<>"DO"`.

### 4.2 Выбор шага (жадный)
```
IM5:KH5 = EPP_MATRIX(GQ5:IL5)        // one-hot: 1 в колонке с максимальным ROI, иначе 0/пусто
BO6 = BO5 + IM5                      // уровень увеличивается на 1 у выбранного улучшения
```
Каждая следующая строка пересчитывает eDamage и все ROI с новыми уровнями, т. е. это **жадный алгоритм: на каждом шаге брать улучшение с максимальным ROI, +1 уровень, пересчитать**. Количество шагов — `AG21` (до 145–150).
Проверено на данных: в строке 5 максимальный ROI у Damage (74057%), и `IM5 = 1`.

Tie-break: тело `EPP_MATRIX` недоступно; по всей видимости, берётся первая колонка с максимумом (слева направо = порядок в таблице).

### 4.3 Вывод таблицы
- `H6 = EPP_ITEM_NAME(IM4:KH149, MIN(145, AG21))` — имя колонки с 1 в каждой строке.
- `I6 = EPP_ITEM_LEVEL(IM4:KH149, BO4:DJ149, AG21)` — уровень после шага («lvl N»).
- `E6` (Cost): WS+ → `WSPCOST_SINGLE_ADJUSTED`, модуль → `DVT_Modules!N`, лаба → `LABCOST_SINGLE_ADJUSTED(name, lvl-1)`; мастерства переименовываются в «Card Mastery».
- `D6` = `LABDURATION_SINGLE_ADJUSTED(name, lvl)/$D$5` (для WS+/модулей 0), `K6 = EPP_LAB_DUR(D6:D, AG21)`.
- `F6 = E6/CoinsPerDay`, `M6 = EPP_LAB_DUR(F6:F, AG21)`.
- `N6 = EPP_ITEM_ROI(IM4:KH149, GQ4:IL149, AG21, 1)` — ROI выбранного элемента.
- `O6 = EPP_ITEM_EVALUE(H6:H, FJ6:FJ, AG21)` — eDamage после шага.
- `P6` — накопленное время по режиму: `SCAN` по `DO→d`, `FTO→f`, `MAX(D,FT)→max(d,f)`, иначе `d+f`.
- `L6 = EPP_LAB_CPX(...)` — рекомендованный Coin/H, `Q6 = EPP_COIN_CUMUL_COST(E6:E, AF21)`.

### 4.4 Варианты Stone и Keys
- **Stone** (`'eDamage Stone'`): уровни UW+ (DW Damage/Qty/Cooldown/Kill Wall, CL Damage/Qty/Chance, SM Damage/Qty/Cooldown/Cover Fire, SL Multiplier/Angle/Qty/Light Range, PS Damage/Duration/Cooldown/Death Creep, ILM Damage/Qty/Cooldown/Charged Mines, CF Slow/Chrono Loop), разблокировки мастерств (7), тиры уникальных модулей (9: Amplifying Strike, Dimension Core, Project Funding, Infinity Threshold, Astral Deliverance, Being Annihilator, Tactical Barrage, Anti-Cube Portal, Space Displacer), assist (5). Уровни `BO:DH`, расчёт → `FF` (eDamage = `$DL5*($DQ5*$EC5*EH5+ER5*$DR5)*EU5`), симуляции, ROI `GH:IA`, выбор `IC:JV` (`EPP_MATRIX(GH5:IA5)`). Для уникальных модулей используется `EPP_BEST_ROI_OVER_NEXT_LEVELS(currentTier, 4, costFromEpic={0,1000,2200,3600}, gain(tier))` — лучший ROI по всем будущим тирам (lookahead), аналогично для UW+ задан lookahead `AX37` (5 уровней). Первый открывающий уровень UW+ (−1→0) стоит `FH5 = EP_NEXT_UWP_COST_OFFSET(кол-во уже открытых UW+)`.
- **Keys** (`'eDamage Keys'`): 19 улучшений хранилища (Damage, Cash Bonus, Critical Chance, Crit Factor, SCC, SCM, Attack Speed, Multishot, DPM, Rapid Fire, Bounce Shot, Shockwave Frequency, Ultimate Damage, CL Damage, SM Damage, DW Damage, ILM Damage, Swamp Damage, Spotlight Bonus). Уровни `BO:CG` (старт `IDS_VAULT_LEVEL`), ROI `EL:FD`, выбор `FF:FX`, ограничение `DVT_VAULT_MAX_LEVEL`.

---

## 5. Таблицы данных для приложения

| Данные | Лист / диапазон |
|---|---|
| Лабы: длительность и стоимость по уровням | `DVT_Laboratory` (стр. 1 — имя лабы, стр. 2 — Duration/Cost, с стр. 3 — уровни 1..N; пара колонок на лабу, напр. `AU:AV` Damage) ; доступность — `DVT_Laboratory_Unlock` |
| Скидки на лабы (Labs Coin Discount, Labs Speed) | учитываются в `LABCOST_SINGLE_ADJUSTED` / `LABDURATION_SINGLE_ADJUSTED` (Apps Script; уровни этих лаб — в `DVT_Laboratory`/IDS) |
| Workshop (значения по уровням) | `DVT_Workshop!A:G` (Damage, Health, ...), `WSValues` (DefAbs, DPM, Lifesteal) |
| Workshop+ стоимость | `DVT_Workshop!H:Z` (блок «Workshop +»: Damage, Rend Armor, Critical Factor, Damage/Meter, Super Crit Mult, Attack Speed, Cash Bonus, ...) |
| Модули: базовые статы по редкости, стоимость уровней в монетах, субстаты | `DVT_Modules` (`B:E` базовые статы Cannon/Armor/Generator/Core по редкости, `N4:N` — стоимость следующего уровня в монетах, `S:AK` — субстаты по редкости), функции `MODSTAT_CANNON/CORE` |
| UW статы и цены UW+ (камни) | `DVT_UWs` (по UW: Damage/Cost, Quantity/Cost, Chance/Cost, ...), функции `DVT_UW_STAT`, `DVT_UW_COST` |
| Хранилище (ключи) | `DVT_VAULT` (Upgrade, Max Level, Costs по уровням) |
| Боты | `DVT_Bot` (`DVT_BOT_STAT`) |
| Гарантии/скипы | `DVT_Guardians` |
| Вероятности пропуска волн (Enemy Level Skip) | `EP_HELPER!A1:S15` |
| Входные данные игрока | `_IDS` (128x300) / `IDS` |

Параметры лаб, захардкоженные в формулах: Damage +2%/ур.; Crit Factor +3%; SCC +0.1%; SCM +2%; Attack Speed +2%; Cash Bonus +2%; Max Rend +25%; Shock Mult 0.1+0.04*L (x2 с DC); Shock Chance 2.5%+0.5%*L; DW Damage Amp 5+1.5*L; Chrono Jump 5*L; Swamp Rend 3%*L; Masteries Damage 0.4*(1+L), Demon Mode 0.5*(1+L), CC 1%*(1+L), UC 0.33%*(1+L); WS+ +1%/ур.; Vault +5%/ур.; Damage card `{1.5,2,2.4,2.8,3.2,3.6,4}` по уровням 1..7; Wave duration `26+9*(1-WaveAccel)`; farm 23 ч/сут.

---

## 6. Неизвестные (тела Named Functions / Apps Script недоступны через API)

1. `EPP_MATRIX`, `EPP_ITEM_*`, `EPP_LAB_DUR`, `EPP_LAB_CPX`, `EPP_COIN_CUMUL_COST`, `EPP_BEST_ROI_OVER_NEXT_LEVELS` — поведение выведено (argmax → one-hot; tie-break не подтверждён; как обрабатываются пустые/отрицательные ROI — вероятно, игнорируются).
2. `EPG_LAB_COST`, `EPG_LEVEL_CHECK`, `EPG_SPB`, `EPG_ROI`, `EPG_MODULE_BONUS`, `EPG_ASSIST_SUB_CAP`, `EPG_MODULE_LEVEL_LIMIT`, `EPG_AVERAGE_MASTERY_LEVEL` — смысл понятен из контекста, точные формулы надо восстановить (для `EPG_LAB_COST` есть явный аналог в `HR5`).
3. Весь блок `EPD_*` (CRITICAL, UWCRITICAL, CRIT_CHANCE, ASPD, RAPIDFIRE, RFC/RFD, MULTISHOT, MSC/MST, BOUNCESHOT, BSC/BST, RANGE, DPM, RANGEDPM, MAXREND, SUPERTOWER_*, SHOCKWAVE_DAMAGE, SM_HEATUP, ILM_MINES_PER_SECOND, SPB) и `BULLET_PER_SECOND` (аппроксимация «скорость атаки → пуль/сек»).
4. `EP_*_DPS` для UW (DW, CL_DPS_AMP, SM, SLM, PS, ILM), `EP_SL_FINAL_BONUS`, `EP_UW_SL_COVERAGE`, `EP_UW_TOTAL_DAMAGE`, `EP_UW_HEATUP`, `EP_NEXT_UWP_COST_OFFSET`; `STAT_UW_*_FINAL_*`; `TTG_*` (DISSONANT boosts, GAME_SPEED, SPAWN_PER_SEC, BOT_RANGE).
5. `LABCOST_SINGLE_ADJUSTED`, `LABDURATION_SINGLE_ADJUSTED`, `WSPCOST_SINGLE_ADJUSTED(_CUMULATIVE)` — как применяются скидки (Labs Coin Discount, Labs Speed, Enhancement discounts).
6. Все `IDS_*` — чтение из `_IDS` (входные данные игрока); раскладку `_IDS` нужно разобрать отдельно.

Как восстановить: открыть Extensions → Apps Script (для `IDS_*`, `LABCOST_*`, `EPP_*`, если это скрипт) и Data → Named functions (для `EPD_*`/`EP_*`/`EPG_*`/`STAT_*`/`TTG_*`) в копии таблицы; либо подобрать формулы по вычисленным значениям (`get_values` по колонкам `DM:FJ` при разных входах).
