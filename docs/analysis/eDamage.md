# eDamage — разбор алгоритма листа (Effective Paths v5.13.03, The Tower)

Источник: spreadsheet `1Ns2fgZeDy7qWETuiDzDoIkrgo57UQ8o9XxYvFVoriRw`, листы `eDamage` (путь за время и монеты), `eDamage Stone` (путь за камни), `eDamage Keys` (путь за ключи).
Все ссылки на ячейки ниже даны для листа `eDamage`, если не сказано иное. Строка 5 — стартовое состояние (шаг 0), строка 5+k — состояние после k шагов пути.

> Все функции `EPD_*`, `EP_*`, `EPG_*`, `EPP_*`, `STAT_*`, `TTG_*`, `IDS_*`, `LAB*`, `WSP*`, `BULLET_PER_SECOND` — Named Functions (LAMBDA); тела взяты из экспорта xlsx (`named_functions.md`). Apps Script в книге нет. Ниже формулы описаны по телам; где раньше была догадка, сказано, подтвердилась она или нет.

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
| `BA60:BB72` | эхо от Amplify Bot / Bot Bot |
| `BO:DI` | **матрица уровней** (47 улучшаемых сущностей), стр. 5..150 |
| `DK:DL` | константы (UW damage, wave dur, spawn/sec, PB тиров для Disco, Coin/Hour и т. д.) |
| `DM:FJ` | **расчёт eDamage** по состоянию строки, `FJ` — итог eDamage |
| `FL` | `Hide Line` = `(ROW()-5)>=$AG$21` |
| `FM:GN` | eDamage «если поднять это улучшение на +1» (для тех, у кого прирост нельзя получить простым отношением) |
| `GP` | накопленные траты WS+ (для порогов открытия WS+) |
| `GQ:IL` | **матрица ROI** |
| `IM:KH` | **матрица выбора** (one-hot) = `EPP_MATRIX(GQ5:IL5)` |

Строка 2 над колонками `FM:IL` — флаги «Hide Col». Пример `FN2`:
```
=OR($AW$19="Attack Disso", EPG_LEVEL_CHECK(BB12+1, BC12, BD12), AND($AX$22, BB12=0, NOT(IDS_LAB_HAS_UNLOCKED(FN4))))
```

---

## 1. Целевая функция: eDamage

eDamage — **эффективный урон в секунду** башни с учётом пуль и всех UW (модель, не точная симуляция):

```
FJ5 = DW5 * (EB5 * EO5 * $ER5 + FF5 * EC5) * FI$5
```
- `DW` = **Base** — урон одного выстрела со всеми множителями,
- `EB` = **Crit** — средний множитель крита для пуль (`EPD_CRITICAL`),
- `EO` = **BulletDmgMulti** — выстрелы/цели в секунду с учётом всех множителей пуль,
- `ER` = **SL** — бонус Spotlight к урону пуль,
- `FF` = **UWs** — суммарный урон UW в единицах базового урона,
- `EC` = **UW Crit** (`EPD_UWCRITICAL`),
- `FI` = **Slow** — бонус от Chrono Field.

Задача пути — на каждом шаге выбрать улучшение с максимальным **относительным приростом eDamage на единицу ресурса**.

### 1.1 Полная формула eDamage (до входов игрока и таблиц)

Обозначения: `L_x` — уровень лабы (BO..DI текущей строки), `W_x` — уровень WS+, `SUB = P + cap·A`, где P/A — субстаты основного/ассист-модуля (`AK`/`AM`), `cap = EPG_ASSIST_SUB_CAP(has_assist, stone, lab) = IF(has_assist, (1+stone+lab)/100, 0)` (Cannon: `AM5, BK43, CW`; Core: `AM24, BK49, DA`; Armor: `AL49, BK45, CX`).

```
eDamage = Base · ( Crit · Bullets · SL + UWs · UWCrit ) · Slow

Base    = IF(Attack Disso, Acp·AmpStrike, DMG·PerkDMG·TODMG·Shock·DMMastery·CannonMod·Acp·PF·AmpStrike)
  DMG       = (AL57/DU5) · (1+2%·L_Dmg)          // AL57 уже содержит PF, поэтому он делится обратно на PF строки 5 (DU5) · (BJ9·(1+1%·W_Dmg+)/(1+1%·BH9)) · CardDMG · DiscoAtk
  CardDMG   = IF(card Damage, AU50·IF(mastery, 1+0.4·(1+L_DMM), 1), 1)
  DiscoAtk  = TTG_DISSONANT_ATTACK_BOOST = 1 + 4·(Σ_{t≠cur} w(PB_t)·(L_DEA+1)·0.5% + w(PB_cur)),  w(x)=(MIN(5000,x)/5000)^1.75
  PerkDMG   = EPD_SPB = IF(перк Damage, (1+0.15·AU71)·(1+L_SPB/100), 1)       (EPG_SPB(l) = 1+l/100)
  TODMG     = IF(перк x1.5 Damage, 1.5·(1+1%·L_ITO), 1)
  Shock     = IF(CL и Shock, 1+(0.1+0.04·L_Shock)·IF(DC, 2·(AK25+AP25), 1), 1)
  DMMastery = IF(Demon Mode Mastery, 1+0.5·(1+L_DMoM), 1)
  CannonMod = EPG_MODULE_BONUS(MODSTAT_CANNON(rP, lvlP), L_PMBC, hasA, MODSTAT_CANNON(rA, lvlA), BK42, L_AMBC)
            = ((PrimB−1)·(1+L_PMBC/100)+1) · IF(hasA, (AssB−1)·(1+BK42+L_AMBC)·0.01+1, 1)
  Acp       = EPD_SHOCKWAVE_DAMAGE(ACP, SWsizeWS, SWsizeLab, SWfreqWS, SWfreqVault, SWfreqSub)
            = IF(ACP=0, 1, 1+(ACP−1)·7/SWFreq),  SWFreq = MAX(7, 20−0.15·ws + vault + sub) + (0.6+0.05·ws_size + lab/20)/2
  PF        = 1 + IF(PF≠0, PF·LOG10(PFCash), 0),  PFCash = DL75/(1+BW5₀/100)·(1+L_CB+/100)/(1+2%·BX5₀)·(1+2%·L_CB)  (Util Disso: 80+5·L_SC)
  AmpStrike = 1 + 4·MIN(1, AX44·(AK8+AP8)/DL7)

Crit    = EPD_CRITICAL(CC, CF, SCC, SCM, BA)                         (§2.2)
  CC  = EPD_CRIT_CHANCE = (1%+1%·ws) + relic + vault + SUB + IF(card, 4%+1%·lvl + IF(mastery, 1%·(1+L_CCM), 0), 0)
  CF  = (AL60·(1+3%·L_CF) + SUB) · (BJ12·(1+1%·W_CF+)/(1+1%·BH12)) · (1+BK12) · (1+BM12)
  SCC = AL69 + SUB + 0.1%·L_SCC + IF(CCM, 1%·(1+L_CCM), 0) + (AK7+AP7)
  SCM = (AL70·(1+2%·L_SCM) + SUB) · (BJ22·(1+1%·W_SCM+)/(1+1%·BH22)) · (1+BK22) · (1+BM22) · IF(CCM, 1+1%·(1+L_CCM), 1)
  BA  = IF(Being Annihilator, 5, 0)
UWCrit  = EPD_UWCRITICAL = (1+CC·CF)·(1+CC·SCC·SCM)

Bullets = MS · BS · BPS · RF · RDPM · CardST · Rend · BB67              (EO5)
  MS   = EPD_MULTISHOT = 1 + MSC·(MST−1),  MSC = 0.5%·ws + SUB + vault,  MST = 2 + ws + FLOOR(SUB)   (1 в Single/Attack Disso)
  BS   = EPD_BOUNCESHOT = 1 + Σ_{k=1..BST} BSC^k·(1+AD)^k,  BSC = MIN(1, 0.8%·ws + SUB + vault),  BST = 1+ws + perk + FLOOR(SUB)
  ASPD = EPD_ASPD = (WS·Lab·Card + SUB) · WSPlus · (1+relic) · (1+vault)
         WS = 1+0.05·ws; Lab = 1+0.02·L_AS; WSPlus = 1+0.01·W_AS+; Card = IF(card, (1.1+0.15·lvl)·IF(mastery, 1+0.03·(1+L_ASM), 1), 1)
  BPS  = IF(LSS, s, MIN(s, FPS/TTG_GAME_SPEED(speed))),  s = BULLET_PER_SECOND(ASPD)
  RF   = EPD_RAPIDFIRE(RFC, RFD, ASPD, FPS, speed, LSS),  RFC = 0.4%·ws + SUB + vault,  RFD = 0.6+0.05·ws + SUB
  RDPM = EPD_RANGEDPM = 1 + Range·DPM·AX41
         Range = EPD_RANGE = FUDDSMATH_RANGE((30+0.5·ws)·IF(card, 1.1+0.05·lvl, 1)·(1+2%·L_Range) + SUB)
         DPM   = EPD_DPM = (WSValues[ws]/1000·(1+2%·L_DPM) + SUB)·(1+0.01·W_DPM+)·(1+relic)·(1+vault)·IF(RangeMastery, 1+0.2·(1+L_RM), 1)
  CardST = EPD_SUPERTOWER_EFFECTIVE_BONUS(card, mastery, STB, STcd, SL, SLQ, SLA)                (§2.3)
  Rend   = EPD_MAXREND = IF(Rend, (8 + SUB + 25%·L_Rend)·(1+1%·W_Rend+), 1)

SL      = IF(SL owned, 1 + (SLB−1)·MIN(1, SLQ·(SLA+4)/360), 1)                                  (§2.4)
UWs     = EP_UW_TOTAL_DAMAGE = UWBoost · ((DW+SM+CL+PS+ILM)·SL·STuw + SLM) · CardUC · STuw       (§2.4)
Slow    = IF(CF slow, 1/(1−MIN(90%, BI37 + SUB_core)), 1) · IF(CF+ unlocked, 1/(1−BK37), 1)
```

---

## 2. Формула eDamage подробно (строка 5, колонки DM:FJ)

### 2.1 Базовый урон
```
DM5 (Disco Attack) = TTG_DISSONANT_ATTACK_BOOST($DL$13, $DL$14:$DL$37, DH5)
DN5 (Damage)       = LET(Base, $AL$57/$DU$5, Lab, 1+(2%*BO5), WSPlus, ($BJ$9*(1+1%*BP5)/(1+1%*$BH$9)),
                         CardDMG, IF(AND($AX$48,$AX$50), $AU$50*IF($AX$51, 1+(0.4*(1+BQ5)), 1), 1), Disco, DM5,
                         Base*Lab*WSPlus*CardDMG*Disco)
DO5 = EPD_SPB(AND($AX$69,$AX$71), BR5, $AU$71)          // тело: IF(has_perk, (1+0.15*damage_quantity)*EPG_SPB(lab_spb), 1)
DP5 = IF(AND($AX$69,$AX$73), 1.5*(1+1%*BS5), 1)
DQ5 = IF(AND($BG$32,$AJ$77), 1+(0.1+0.04*BT5)*IF(HasDC, 2*($AK$25+$AP$25), 1), 1)
DR5 = IF($AX$66, 1+(0.5*(1+BU5)), 1)
DS5 = EPG_MODULE_BONUS(MODSTAT_CANNON($DL$71, DD5), DB5, $AM$5, IFERROR(MODSTAT_CANNON($DL$72, DE5),1), $BK$42, CV5)
DT5 = EPD_SHOCKWAVE_DAMAGE($AK$51+$AP$51, $BF$24, $BB$24, $BF$25, $BM$25, $AK$53+SubstatAssistCap*$AM$53)
DU5 = 1+IF(PF<>0, PF*log10(PFCash), 0)
DV5 = 1+4*MIN(1, AX44*(AK8+AP8)/DL7)
DW5 = IF($AW$19="Attack Disso", Acp*AmpStrike, DMG*PerkDMG*TODMG*Shock*CardDMMastery*CannonAssist*Acp*PF*AmpStrike)
```
Тела:
- `EPG_MODULE_BONUS(prim_bonus, prim_lab, has_ass, ass_bonus, stone_bac, lab_bac) = ((prim_bonus-1)*(1+prim_lab/100)+1)*IF(has_ass, ((ass_bonus-1)*(1+stone_bac+lab_bac)*0.01)+1, 1)` — ассист переносит только `(1+stone+lab)%` своего бонуса;
- `MODSTAT_CANNON/CORE(rarity, level) = ROUND((VLOOKUP(rarity, MOD_BASE_STAT_ARRAY, 2|5) + SUMPRODUCT(clamp(level−MOD_STEPS_INCREASE, 0, NEXT−STEPS), MOD_CANNON|CORE_INCREASE_ARRAY))*IF(RIGHT(rarity,1)="*", 1+MID(rarity,11,1)*0.04, 1)+1, 3)`, при пустой редкости или уровне 0 → 1;
- `EPD_SHOCKWAVE_DAMAGE`: `SWsize = 0.6+0.05*ws_size + lab/20`; `SWFreq = MAX(7, 20-0.15*ws_freq + vault + sub) + SWsize/2`; результат `1+(acp-1)*(7/SWFreq)`. Замечание: базовая частота здесь `20−0.15·lvl`, а в `DVT_WS_VALUE("Shockwave Frequency")` — `17−0.15·lvl`.

### 2.2 Криты
```
DX5 CC  = EPD_CRIT_CHANCE($BF$11, AND($AX$48,$AX$55), RIGHT($AT$55,1), $BK$11, $BM$11, $AK$10+cap*$AM$10, $AX$56, BY5)
DY5 CF  = (Base*Lab + Substat) * WSPlus * Relics * Vault           (Lab = 1+3%*BZ5)
DZ5 SCC = Base + Substat + 0.1%*CB5 + IF($AX$56, 1%*(1+BY5), 0) + ($AK$7+$AP$7)
EA5 SCM = (Base*(1+2%*CC5) + Substat) * WSPlus * Relics * Vault * IF($AX$56, 1+1%*(1+BY5), 1)
EB5 Crit    = EPD_CRITICAL(DX5, DY5, DZ5, EA5, IF($AK$7+$AP$7, 5, 0))
EC5 UW Crit = EPD_UWCRITICAL(DX5, DY5, DZ5, EA5)
```
Тела:
```
EPD_CRIT_CHANCE = WS + relic + vault + Substat + CardCC,  WS = 1%+1%*ws_level,  CardCC = IF(has_card, 4%+1%*card_level + IF(has_mastery, 1%*(1+mastery_level), 0), 0)

EPD_CRITICAL(cc, cf, scc, scm, being_annihilator) = LET(
  CCm, MIN(1, CC),
  normalCrit, (1-CCm) + (CCm*CF*(1-SCC) + CCm*CF*SCC*SCM),
  Streak, being_annihilator, StreakChance, CCm*SCC,
  piZero,   1/(1 + Streak*StreakChance),
  pistreak, (Streak*StreakChance)/(1 + Streak*StreakChance),
  BACritF,  CF*SCM,
  piZero*normalCrit + pistreak*BACritF)

EPD_UWCRITICAL(cc, cf, scc, scm) = (1+CC*CF)*(1+CC*SCC*SCM)
```
**Прежняя догадка частично подтверждена и уточнена.** Для пуль: `(1−CC) + CC·CF·(1−SCC) + CC·CF·SCC·SCM` (а не `1 + CC(CF−1) + …` — разница в том, что здесь крит заменяет обычный удар). Being Annihilator моделируется как марковская цепь: после супер-крита следующие 5 выстрелов — гарантированные супер-криты; доля времени в «серии» `5·CC·SCC/(1+5·CC·SCC)`. Для UW формула другая — произведение двух независимых бонусов, без ограничения CC ≤ 1. Проверка: CC=0.01, CF=1.2 → EB5 = 0.99+0.012 = 1.002, EC5 = 1.012 (совпадает с листом).

### 2.3 Выстрелы / множители пуль
```
ED5 Multishot = IF(OR(Attack Disso, EPD_TARGET_MODE="Single"), 1, EPD_MULTISHOT(EPD_MSC($BF$15, sub, $BM$15), EPD_MST($BF$16, sub)))
EE5 BS (AD)   = EPD_BOUNCESHOT(BSC, BST, $AK$6+$AP$6)      // BSC = EPD_BSC($BF$19, sub, $BM$19), BST = EPD_BST($BF$20, IF(perk, $AW$72, 0), sub)
EF5 BS no AD  = EPD_BOUNCESHOT(BSC, BST, 0)                 // для CL
EG5 Rapid Fire = EPD_RAPIDFIRE(EPD_RFC($BF$17, sub, $BM$17), EPD_RFD($BF$18, sub), ASPD, $AX$40, $AX$39, $DL$11)
EH5 BPS = LET(ASPD, EPD_ASPD($BF$10, CF5, CE5, AND($AX$48,$AX$53), RIGHT($AT$53,1), sub, $BK$10, $BM$10, $AX$54, CG5),
              s, BULLET_PER_SECOND(ASPD), IF($DL$11, s, MIN(s, $AX$40/TTG_GAME_SPEED($AX$39))))
EI5 Range = EPD_RANGE($BF$13, AND($AX$48,$AX$57), RIGHT($AT$57,1), CH5, sub)
EJ5 DPM   = EPD_DPM($BF$14, CJ5, CI5, sub, $BK$14, $BM$14, $AX$58, CK5)
EK5 RDPM  = EPD_RANGEDPM(EI5, EJ5, $AX$41)
EL5 = EPD_SUPERTOWER_EFFECTIVE_BONUS(AND($AX$48,$AX$60), $AX$61, STB, STcd, $BG$34, $AX$8, SLA)
EM5 = EPD_SUPERTOWER_EFFECTIVE_UWBONUS(AND($AX$48,$AX$60), $AX$61, STB, STcd)
EN5 = EPD_MAXREND($AJ$71, CN5, sub, CO5)
EO5 = ED5 * EE5 * EH5 * EG5 * EK5 * EL5 * EN5 * $BB$67
```
Тела ключевых функций:
- `BULLET_PER_SECOND(as)` (**аппроксимация подтверждена**): `s = MAX(as,0)`; при `s ≥ 42` → `0.375·s`; при `16 ≤ s < 42` — линейная интерполяция между `k·(0.505−0.005·(k−16))` и `(k+1)·(0.505−0.005·(k−15))`, `k = INT(s)`; при `s < 16` — линейная интерполяция по таблице `K = {0,1,2,2.5,…,16}`, `B = K·R`, `R = {1,1,0.96,0.93,0.9,…,0.505}`. (`BULLET_PER_SECOND_ORIGINAL` — ступенчатая версия без интерполяции, не используется.)
- `TTG_GAME_SPEED(d) = d·IFS(d≥5,0.8; ≥4.5,0.82; ≥4,0.84; ≥3.5,0.88; ≥3,0.92; ≥2.5,0.95; ≥2,1; иначе 1.07)`.
- `EPD_RAPIDFIRE(chance, duration, as, fps, speed, lss)`: `s = BULLET_PER_SECOND(as)`, `cap = IF(lss, 1E300, fps/TTG_GAME_SPEED(speed))`, `base = MIN(s, cap)`, `m = IF(as<2.3, 3.75, IF(as<4, 3.65, IF(as<8, 3.5, 3.35)))`; `active = 0.9·duration`, `uptime = active/(active + 0.75 + 1/(chance·base))`; результат `((1−uptime)·base + uptime·MIN(m·s, cap))/base` (1, если chance/duration/base ≤ 0).
- `EPD_RANGE = FUDDSMATH_RANGE(WS*CardRNG*Lab + Substat)`; `FUDDSMATH_RANGE(r) = r·(1 − ROUND(ROUND(MAX(MIN(r,220)−80,0)/140, 4)·16%, 4))` — дальность выше 80 дисконтируется до −16% при 220.
- `EPD_DPM`: `WS = VLOOKUP(ws_level, WSValues!C:D, 2)/1000`; `(WS*Lab + Substat)*WSPlus*Relic*Vault*CardRNGMastery`, `CardRNGMastery = 1+0.2*(1+mastery_level)`.
- `EPD_RANGEDPM(range, dpm, kill_at_range) = 1 + range*dpm*kill_at_range`.
- `EPD_SUPERTOWER_BONUS(card_level, lab_level) = (2.1 + card_level*0.4 + IF(card_level="7", 0.1, 0))*(1+3%*lab_level)`; `EPD_SUPERTOWER_COOLDOWN(has_stm, stm) = 45 − 3·IF(has_stm, 1+stm, 0)`.
- `EPD_SUPERTOWER_EFFECTIVE_BONUS = IF(has_card, 1 + 15·(STB·(1 + (ST_SLb−1)·SLC) − 1)/st_cooldown, 1)`, `ST_SLb = IF(has_mastery, 1+35%·(STB−1), 1)`, `SLC = IF(eDamage!$BG$34, EP_UW_SL_COVERAGE(q, angle), 0)` — параметр `has_sl` не используется, вместо него жёстко `eDamage!$BG$34`.
- `EPD_SUPERTOWER_EFFECTIVE_UWBONUS = IF(card AND mastery, 1 + 15·(35%·STB − 1)/STcd, 1)` — при `35%·STB < 1` (STB < ~2.86, т.е. карта ур.1 без лабы) множитель меньше 1.
- `EPD_MAXREND = IF(has_rend, (8 + Substat + 25%·lab)·(1+1%·wsp), 1)` — WS Rend Armor Mult в функцию не входит; Rend считается как максимальный стак на всех ударах (подтверждено).

### 2.4 Ultimate Weapons
Все UW считаются как DPS в единицах базового урона и суммируются в `FF5`.
```
EP5 Disco UW = TTG_DISSONANT_UW_BOOST($DL$40, $DL$41:$DL$64, DI5)
EQ5 Avg Time Boost = 1-PTG/(DL7+PTG),  PTG = -(AK45+AP45)*WdRecoBoss  (инлайн-аналог EPC_GCOMP)
ER5 SL = IF($BG$34, EP_SL_FINAL_BONUS(EP_UW_SL_COVERAGE(SLQ, SLA), SLB), 1)
       SLB = STAT_UW_SL_FINAL_DMG($BH$34, STAT_UW_SL_FINAL_LR($BK$34, EK5), sub, $BK$40, $BL$40, $BL$34, perk) * EP5
ES5 DW  = EP_DW_DPS($BG$31, STAT_UW_DW_FINAL_DMG(…), STAT_UW_DW_FINAL_QTY(…), STAT_UW_DW_FINAL_CD($BJ$31, sub, $EQ$5), $BK$31, CR5) * $BB$68
ET5 CL  = IF($BG$32, EP_CL_DPS_AMP(CLB, CLQ, CLC, $EH5, $EG5, $ED5, $EF5, $AX$39, $AX$40, $DL$11, $BB$66, $BB$65, $BB$63), 0)
EU5 SM  = IF($BG$33, (EP_SM_DPS(SMB, SMQ, SMC, SMCF, EW5, $DL$79, TBcd, card, lvl) + IF(TBcd<=0, 0, EP_SM_DPS(SMB, SMQ, TBcd, …))) * EY5, 0)
EV5 SLM = IF(AND($BG$34,$BG$35), EP_SLM_DPS(SMB, SLB, 20-CP5, EW5, $DL$79, TB, card, lvl) * EZ5, 0)
EW5 = EPD_SM_HEATUP(CS5, $AK$26+$AP$26, $AX$30);  EX5 = EPD_SM_HEATUP(…, 1+BB64*(AX30-1))/EW5;  EY5/EZ5 — поправки эха
FA5 PS  = EP_PS_DPS($BG$36, STAT_UW_PS_FINAL_DMG(…), $BI$36, $BJ$36, $FB$5*$DL$80, 1+(EN5-1)*CQ5*3%, card, lvl) * $BB$69
FB5 = EP_UW_HEATUP(1+IF($BK$36="Locked",0.5,$BK$36), MAX(1,$AX$33))
FC5 ILM = EP_ILM_DPS($BG$38, ILMDmg, EPD_ILM_MINES_PER_SECOND(IlmQty, cd, $DL$77, $DL$10, LandMineChance, $AK$52+$AP$52),
                     5*CT5*FD$5, N($BK$38), $DL$81, card, lvl) * $BB$68
FD5 = EP_UW_HEATUP(1, $AX$36)
FE5 Core = EPG_MODULE_BONUS(MODSTAT_CORE($DL$73, DF5), DC5, $AM$24, IFERROR(MODSTAT_CORE($DL$74, DG5),1), $BK$48, CZ5)
FF5 UWs  = EP_UW_TOTAL_DAMAGE(DW, CL, SM, SLM, SL, PS, ILM, $DL$6*FE5*EP5, EM5,
             CardUC = IF(AND(AX48,AX62), 1+(AU62 + IF(AX63, 0.33%*(1+CU5), 0))*(DY5-1), 1))
FG5 = IF(AND(AX34,BG37), 1/(1-MIN(90%, $BI$37+Substat)), 1);  FH5 = IF(AND(AX34,BG37,BK37<>"Locked"), 1/(1-$BK$37), 1);  FI5 = FG5*FH5
```
Тела:
```
EP_UW_TOTAL_DAMAGE(dw, cl, sm, slm, sl, ps, ilm, boost, st, uc) = boost*((DW+SM+CL+PS+ILM)*SL*st + SLM)*uc*st
EP_SL_FINAL_BONUS(cov, b)  = 1 + (b-1)*cov
EP_UW_SL_COVERAGE(q, a)    = MIN(100%, q*(a + 4)/360)                    // EnemyMinSize = 4
STAT_UW_SL_FINAL_DMG(base, lr, sub, relic, vault_uw, vault, perk) = (base+sub)*(1+relic)*(1+vault_uw*5%)*(1+vault*5%)*IF(perk,1.5,1)*lr
STAT_UW_SL_FINAL_LR(lr, dpm) = 1 + IF(ISNUMBER(lr), lr*(dpm-1), 0)       // dpm = RDPM (EK5)
EP_DW_DPS(has, dmg, qty, cd, kw, amp) = IF(has, dmg/cd*qty*(5+amp*1.5)*IF(ISNUMBER(kw), kw, 1), 0)
STAT_UW_DW_FINAL_DMG = (base+sub)*(1+vault*5%);  _QTY = FLOOR(base+sub+IF(perk,1,0));  _CD = (base+sub)*gcomp
EP_CL_DPS(dmg, q, ch, as, rf, ms, bounce, gs, fps, lss) =
     IF(lss, N = as*rf*speed/fps;  dmg*q*ms*bounce*(1-(1-ch)^N)*N*fps/speed,
             dmg*q*ms*bounce*ch*as*rf)                                    // speed = TTG_GAME_SPEED(gs)
EP_CL_DPS_AMP(…, coverage, amp_bonus, echo_hits) = (1-coverage)*EP_CL_DPS(…) + coverage*amp_bonus*EP_CL_DPS(…, as*echo_hits, …)
STAT_UW_CL_FINAL_DMG = (base+sub)*IF(perk,2,1)*(1+vault*5%);  _QTY = FLOOR(base+sub)+IF(DC,0.6,0);  _CH = base+sub
EP_SM_DPS(dmg, q, cd, cf, heat, aoe, tb, card, lvl)  = heat*aoe*IF(tb,2,1)*(dmg*q/cd + cf)*EPD_AOE_CARD_BOOST(card, lvl)
EP_SLM_DPS(smd, sld, cd, heat, aoe, tb, card, lvl)   = heat*aoe*IF(tb,2,1)*smd*sld/cd*EPD_AOE_CARD_BOOST(card, lvl)
STAT_UW_SM_FINAL_DMG = (base+sub)*(1+vault*5%);  _QTY = FLOOR(base+sub+IF(perk,4,0));  _CD = (base+sub)*gcomp;  _CF = IF(ISNUMBER(t), dmg/t, 0)
EPD_SM_HEATUP(amp, tb, hits) = EP_UW_HEATUP(1+1.5*amp*IF(tb,2,1), MAX(1,hits));   EP_UW_HEATUP(m, h) = m*(h-1)/2 + 1
EP_PS_DPS(has, dmg, dur, cd, creep, rend, card, lvl) = IF(has, dmg*(dur/cd)*creep*rend*EPD_AOE_CARD_BOOST(card, lvl), 0)
EP_ILM_DPS(has, dmg, det_per_s, cj, charged, aoe, card, lvl) = IF(has, dmg*det_per_s*(1+cj*charged)*aoe*EPD_AOE_CARD_BOOST(card, lvl), 0)
EPD_ILM_MINES_PER_SECOND(q, cd, min_cd, spawn, chance, displacer) = q/MAX(min_cd, cd) + spawn*chance*displacer
STAT_UW_ILM_FINAL_DMG = (base+sub)*(1+vault*5%);  _QTY = FLOOR(base+sub+IF(perk,6,0));  STAT_UW_PS_FINAL_DMG = (base+sub)*(1+vault*5%)
EPD_AOE_CARD_BOOST(has, lvl) = IF(has, 1+INDEX({5%;8%;11%;14%;17%;20%;25%}, lvl), 1)
```
Замечания по телам:
- В `EP_UW_TOTAL_DAMAGE` Super Tower UW-бонус `st` применяется **дважды** к DW+SM+CL+PS+ILM (внутри и снаружи скобки) и один раз к SLM. Это не ошибка таблицы: в игре бонус Super Tower для Chain Lightning исправляли, а потом откатили обратно, потому что CL стал очень слабым. Двойное применение соответствует текущему поведению игры (как минимум для CL).
- SL умножает и урон пуль (`ER5` в FJ), и сумму DW+SM+CL+PS+ILM внутри `EP_UW_TOTAL_DAMAGE`; SLM от SL не умножается (у него SL уже внутри через `SLB`).
- `STAT_CARD_ULTCRIT_DMG` существует, но не используется; на листе CardUC посчитан инлайн.

### 2.5 Эхо ботов (`BA62:BB72`)
```
BB62 Echo count E   = IF($AX$84, (3+$AT$84)*IF(AND($AX$86,$BB$61), 1.25+0.05*$AT$86, 1), 1)
BB63 Tower hits     = IF($DL$11, BB62, CEILING(BB62,1))
BB64 UW hits        = IF(BB62>1, MAX(1, INT(BB62/3)), 1)
BB65 Damage bonus A = IF($AX$83, $AU$83*IF(AND($BB$61,$AX$85), $AU$85, 1), 1)
BB66 Coverage       = MIN(1, amp_duration/amp_cooldown) * MIN(1, (bot_radius/roam_radius)^2),
                      bot_radius = TTG_BOT_RANGE(tower_range, amp_bot_range)*0.5, roam_radius = 1.3*SQRT(tower_range/10)*10
                      TTG_BOT_RANGE(tr, br) = ((1.3-0.7)*(MIN(tr,120)-30)/(120-30) + 0.7) * br
BB67 Tower mult     = 1 + BB66*(BB65*BB63 - 1)
BB68 DW/ILM mult    = 1 + BB66*(BB65*BB64 - 1)
BB69 PS mult        = 1 + BB66*(BB65 - 1)
BB71 SM mult        = 1 + BB66*(BB65*BB64*BB70 - 1);  BB72 SLM mult = 1 + BB66*(BB65*BB70 - 1)
```

---

## 3. Улучшения, которые рассматривает путь (Time & Coin)

Колонки уровней `BO:DI` (строка 4 — имя), ROI — в `GQ:IK` в том же порядке. Источники стартового уровня — строка 5.

Стоимость (тела):
- **Lab** — `EPG_LAB_COST(name, lvl, $D$5, $DL$66*$DL$78, $P$3)`:
  ```
  duration  = LABDURATION_SINGLE_ADJUSTED(lab_name, current_level + 1) / lab_speed
  coin_days = IFERROR(LABCOST_SINGLE_ADJUSTED(lab_name, current_level) / coins_per_day, 0)
  IF(coin_days <= 0, duration, SWITCH(UPPER(path_mode), "FTO", coin_days, "DO", duration, "MAX(D,FT)", MAX(duration, coin_days), duration + coin_days))
  ```
  Догадка по аналогии с `HR5` подтверждена, плюс защита: если стоимость в днях ≤ 0 (например, Coin/Hour не задан), берётся только длительность.
  `LABCOST_SINGLE_ADJUSTED(name, lvl) = DVT_LAB_COST(name, lvl)*(1 − 0.003·L(Labs Coin Discount))`, `LABDURATION_SINGLE_ADJUSTED(name, lvl) = DVT_LAB_DURATION(name, lvl) / ((1+0.02·L(Labs Speed))·(1+relic Lab Speed))`. `DVT_LAB_COST(name, lvl)` берёт Cost из строки уровня `lvl+1`, `DVT_LAB_DURATION(name, lvl)` — Duration из строки уровня `lvl`; т.е. `LABCOST(lvl)` и `LABDURATION(lvl+1)` — один и тот же следующий уровень. Длительность в днях.
- **WS+** — `FarmTime = WSPCOST_SINGLE_ADJUSTED(name, lvl+1)/coinsPerDay`; тело: `INDEX(DVT_Workshop!$I$3:$Z$602, level, col)*(1-2.5%*Vault "Enhancements Discount")*(1-0.3%*лаба "Enhancement Attack|Defense|Utility - Coin Discount")` (группа по столбцу I:N / O:T / U:Z; строка 3 = уровень 1). В режиме `DO` ROI пустой.
- **Module** — `INDEX(DVT_Modules!$N$4:$N, lvl)*(1-$DL$76*1%)` монет (N[k] — цена k→k+1) / coinsPerDay.
- `coinsPerDay = Coin/Hour · 23` (`DL78` = 23).

| # | Улучшение (колонка уровня) | Тип | Эффект на eDamage (Now→Next) | Ограничения |
|---|---|---|---|---|
| 1 | Damage (BO) | Lab | `(1+2%*(L+1))/(1+2%*L)-1` | target/max `BC9/BD9` (max 100) |
| 2 | Damage + (BP) | WS+ | `(1+1%*(L+1))/(1+1%*L)-1` | `L+1 ≤ BI9` (600) |
| 3 | Damage Mastery (BQ) | Card Mastery | `(1+0.4*(L+2))/(1+0.4*(L+1))-1` | max 9 |
| 4 | Standard Perks Bonus (BR) | Lab | `EPG_SPB(L+1)/EPG_SPB(L)-1`, `EPG_SPB(l) = 1+l/100` | max 25 |
| 5 | Improve Trade-off Perks (BS) | Lab | `1.5*(1+1%*(L+1)) / 1.5*(1+1%*L) - 1` | max 10 |
| 6 | Shock Multiplier (BT) | Lab | `Next/DQ5-1` | max 14, нужен CL |
| 7 | Demon Mode Mastery (BU) | Card Mastery | `(1+0.5*(L+2))/DR5-1` | |
| 8 | Starting Cash (BV) | Lab | через Project Funding: `FQ5/DU5-1` | только если есть PF |
| 9 | Cash Bonus + (BW) | WS+ | через PF: `PFCash` растёт `(1+(L+1)/100)/(1+L/100)` | `BW<600` |
| 10 | Cash Bonus (BX) | Lab | через PF, `(1+2%*(L+1))` | |
| 11 | Critical Chance Mastery (BY) | Card Mastery | полный пересчёт `FM5/FJ5-1` | |
| 12 | Critical Factor (BZ) | Lab | пересчёт `FN5/FJ5-1` | max 99 |
| 13 | Critical Factor + (CA) | WS+ | пересчёт; открыт при `GP5 ≥ 5e11` | `≤BI12` |
| 14 | Super Crit Chance (CB) | Lab | пересчёт `FO5` | max 50 |
| 15 | Super Crit Multi (CC) | Lab | пересчёт `FP5` | max 40 |
| 16 | Super Crit Mult + (CD) | WS+ | пересчёт; открыт при `GP5 ≥ 5e13` | |
| 17 | Attack Speed (CE) | Lab | пересчёт `FR5` (BPS, RF, CL) | max 99 |
| 18 | Attack Speed + (CF) | WS+ | пересчёт; открыт при `GP5 ≥ 5e14` | |
| 19 | Attack Speed Mastery (CG) | Card Mastery | пересчёт `FS5` | |
| 20 | Range (CH) | Lab | пересчёт `FT5` (RDPM, SL light range, SLM) | target 80 |
| 21 | Damage / Meter (CI) | Lab | пересчёт `FU5` | |
| 22 | Damage/Meter + (CJ) | WS+ | пересчёт; открыт при `GP5 ≥ 5e12` | |
| 23 | Range Mastery (CK) | Card Mastery | пересчёт `FV5` | |
| 24 | Super Tower Bonus (CL) | Lab | пересчёт `FW5` | |
| 25 | Super Tower Mastery (CM) | Card Mastery | пересчёт `FX5` (кулдаун ST `45−3·(1+L)`) | |
| 26 | Max Rend Armor Multiplier (CN) | Lab | пересчёт `FY5` (+25%/ур.; также PS rend) | max 30 |
| 27 | Rend Armor + (CO) | WS+ | пересчёт; открыт при `GP5 ≥ 5e10` | |
| 28 | Spotlight Missiles (CP) | Lab (особый) | `FZ5/FJ5-1`, стоимость = сумма уровней до 18: `Dur=SUM(LABDURATION(HR4, CP+1..18))/speedUp` | |
| 29 | Swamp Rend (CQ) | Lab | `GA5`: `PSRend = 1+(Rend-1)*(L+1)*3%` | |
| 30 | Death Wave Damage Amplifier (CR) | Lab | `GB5` (`(5+amp*1.5)` в `EP_DW_DPS`) | |
| 31 | Missile Amplifier (CS) | Lab | `GC5` (`1+1.5*amp` в `EPD_SM_HEATUP`) | |
| 32 | Inner Land Mine - Chrono Jump (CT) | Lab | `GD5`: `ChronoJump = 5*(L+1)` | |
| 33 | Ultimate Crit Mastery (CU) | Card Mastery | `GE5`: `CardUC = 1+(AU62+0.33%*(L+2))*(CF-1)` | |
| 34 | Assist Module Bonus - Cannon (CV) | Lab | `EPG_MODULE_BONUS(...,CV+1)/DS5-1` | |
| 35 | Assist Module Substats - Cannon (CW) | Lab | полный пересчёт `GF5` (`cap` = `(1+stone+lab)/100`) | |
| 36 | Assist Module Substats - Armor (CX) | Lab | `GG5` (ACP, land mine chance) | |
| 37 | Assist Module Bonus - Core (CZ) | Lab | `GI5` | |
| 38 | Assist Module Substats - Core (DA) | Lab | полный пересчёт `GJ5` (все UW) | |
| 39 | Primary Module Bonus - Cannon (DB) | Lab | через `(1+prim_lab/100)` в `EPG_MODULE_BONUS` | |
| 40 | Primary Module Bonus - Core (DC) | Lab | `GK5` | |
| 41 | Primary Module - Cannon (DD) | Module | `EPG_MODULE_BONUS(MODSTAT_CANNON(rarity, L+1), ...)/DS5-1`; уровни 161..299 | `DD<300`, `DD>160` |
| 42 | Assist Module - Cannon (DE) | Module | то же для assist | |
| 43 | Primary Module - Core (DF) | Module | `GL5/FJ5-1` | |
| 44 | Assist Module - Core (DG) | Module | `GM5/FJ5-1` | |
| 45 | Dissonant Echo - Attack (DH) | Lab | `TTG_DISSONANT_ATTACK_BOOST(..L+1)/..(L)-1` | |
| 46 | Dissonant Echo - Ultimate Weapons (DI) | Lab | `GN5/FJ5-1` | |

Замечание к #39: старая запись `(1+(L+1)/100)/(1+L/100)-1` верна только при отсутствии ассиста и `PrimB−1 = 1`; по телу `EPG_MODULE_BONUS` эффект лабы — множитель `(1+L/100)` к `(PrimB−1)`, а не ко всему бонусу.

Стартовые уровни (строка 5): лабы — `=BB<row>` (= `IDS_LAB_LEVEL`, ошибка → 0); WS+ — `IDS_WSE_PRESET_LEVEL(preset, "<name> +")` (`_IDS!R4:X21`); модули — `IDS_MOD_CANNON_LEVEL(...)`, `IDS_MOD_CORE_ASSIST_LEVEL()` и т. п.

Игровые входы и USER INPUTS — без изменений: уровни лаб и цели (`IDS_LAB_TARGET`), WS/WS+ по пресету (`AW14`; `IDS_WS_PRESET_LEVEL = MAX(coin, cash)`), реликвии (`IDS_RELIC_STAT`), хранилище (`IDS_VAULT_LEVEL`), UW и UW+ (`IDS_UW_VALUE = DVT_UW_STAT(uw, stat, LEFT(IDS_UW_LEVEL(...),2))`, `IDS_UW_OWN`), карты и мастерства (`IDS_CARD_LEVEL` — `"Locked"` → 1, `IDS_CARDS_IN_PRESET(AW15)`), модули (`AW16`), боты (`AW17`), перки (`AW18`), Coin/Hour (`UNFORMAT_NUMBER(IDS_PS_PLAYERDATA("Coin / Hour"))`), PB по тирам. USER INPUTS (`AX12:AX45`): Run Type `AW19`, Simulated Tier `AW20`, Hide non-unlocked labs `AX22`, лимиты `AX23/AX24`, Ignore targets `AX25/AX27`, SM `AX30/AX31`, PS `AX32/AX33`, CF slow `AX34`, ILM `AX35/AX36`, UW+ lookahead `AX37`, Game speed `AX39`, FPS `AX40`, DPM at % range `AX41`, boss every N `AX42`, PF cash `AX43`, elites per wave `AX44`, уровень невладеемых мастерств `AX45`; `EPD_TARGET_MODE` = `eDamage!AX46` (Single/All); режим стоимости `P3`; ускорение `P5`; кол-во шагов `AG21`.

---

## 4. Алгоритм выбора пути

### 4.1 ROI
```
gain_i = eDamage(state + e_i) / eDamage(state) - 1      // или Next/Now-1 для прямых множителей
ROI_i  = gain_i / cost_i                                 // EPG_ROI(old, new, cost) = (new/old-1)/cost
```
- Time&Coin: `cost_i` — в днях (`EPG_LAB_COST` для лаб; время фарма для WS+/модулей).
- Stone: `cost_i` — в камнях (`DVT_UW_COST(UW, stat, level+1)` — цена покупки уровня level+1, строка 4 `DVT_UWs` = уровень 0; разблокировка мастерства 1000 или 750; тиры уникальных модулей 1000/1200/1400; assist-уровни — `12 + level*3`). ROI × `H5` (= `10^k`, только для показа).
- Keys: `cost_i = DVT_VAULT_COST(name, L+1) = INDEX(DVT_VAULT!C:ZZ, row, MIN(L+1, max))`; эффект +5%/ур., `EPG_ROI(Now, Next, Cost)`; Cash Bonus — через PF.

ROI пустой, если:
- `$FL5` — строка за пределами `AG21`;
- флаг колонки в строке 2;
- `EPG_LEVEL_CHECK(L+1, Target, Max)` = `L+1 > IF(LEN(Target), Target, Max)` — **уточнение:** если цель задана, Max не проверяется;
- `BO$5 + $DL$67 <= BO5` — лимит уровней от стартового (`DL67 = EPG_MODULE_LEVEL_LIMIT($AX$23)`; тело: первое слово `"none"`→0, `"all"`→300, число→число, иначе 0); WS+ — `DL68` (`AX24`), модули — `DL69` (`AJ4`), core-модули — `DL70` (`AJ23`);
- WS+ требует порога трат `GP5` и `UPPER($P$3)<>"DO"`. `GP5` считается через `WSPCOST_SINGLE_ADJUSTED_CUMULATIVE` (сумма цен уровней 1..L × только Vault-скидка, без лабораторной скидки Enhancement).

### 4.2 Выбор шага (жадный)
```
IM5:KH5 = EPP_MATRIX(GQ5:IL5)
BO6 = BO5 + IM5
```
Тело `EPP_MATRIX`:
```
LAMBDA(line_roi, LET(
  maxROI, MAX(FILTER(line_roi, line_roi<>"")),
  firstMaxCol, MIN(FILTER(COLUMN(line_roi), line_roi=maxROI)),
  ARRAYFORMULA(IF(line_roi="","", IF((line_roi=maxROI)*(COLUMN(line_roi)=firstMaxCol),1,"")))))
```
**Подтверждено:** выбирается максимальный ROI, **при равенстве — самый левый столбец**; пустые ROI игнорируются; отрицательные не отбрасываются (если все непустые отрицательны, берётся наибольший). Каждая следующая строка пересчитывает eDamage и все ROI с новыми уровнями — жадный алгоритм «+1 уровень за шаг». Шагов `AG21` (до 145–150). На данных: в строке 5 максимальный ROI у Damage (74057%), `IM5 = 1`.

### 4.3 Вывод таблицы
- `H6 = EPP_ITEM_NAME(IM4:KH149, MIN(145, AG21))` — заголовок первого столбца с 1 (`INDEX(header, MATCH(1, row, 0))`).
- `I6 = EPP_ITEM_LEVEL(IM4:KH149, BO4:DJ149, AG21)` — уровень до шага + 1.
- `E6` (Cost): WS+ → `WSPCOST_SINGLE_ADJUSTED`, модуль → `DVT_Modules!N`, лаба → `LABCOST_SINGLE_ADJUSTED(name, lvl-1)` (= цена уровня lvl); мастерства → «Card Mastery».
- `D6 = LABDURATION_SINGLE_ADJUSTED(name, lvl)/$D$5` (WS+/модули 0), `K6 = EPP_LAB_DUR(D6:D, AG21)` (`FORMAT_TIME`).
- `F6 = E6/CoinsPerDay`, `M6 = EPP_LAB_DUR(F6:F, AG21)`.
- `N6 = EPP_ITEM_ROI(IM4:KH149, GQ4:IL149, AG21, 1)` — ROI выбранного элемента × множитель (`"x10"` → 10).
- `O6 = EPP_ITEM_EVALUE(H6:H, FJ6:FJ, AG21)` — `FORMAT_NUMBER(eDamage)` после шага.
- `P6` — накопленное время: `SCAN` по `DO→d`, `FTO→f`, `MAX(D,FT)→max(d,f)`, иначе `d+f`.
- `L6 = EPP_LAB_CPX(...)` — `ROUND(LABCOST(name, H−1)/(LABDURATION(name, H−1)/boost)/time, 2)`: стоимость уровня H делится на длительность уровня H−1 (сдвиг на уровень; для H=1 выводится просто стоимость). `Q6 = EPP_COIN_CUMUL_COST(E6:E, AF21)` (`SCAN`-сумма).

### 4.4 Варианты Stone и Keys
- **Stone** (`'eDamage Stone'`): уровни UW+ (DW Damage/Qty/Cooldown/Kill Wall, CL Damage/Qty/Chance, SM Damage/Qty/Cooldown/Cover Fire, SL Multiplier/Angle/Qty/Light Range, PS Damage/Duration/Cooldown/Death Creep, ILM Damage/Qty/Cooldown/Charged Mines, CF Slow/Chrono Loop), разблокировки мастерств (7), тиры уникальных модулей (9), assist (5). Уровни `BO:DH`, расчёт → `FF` (`$DL5*($DQ5*$EC5*EH5+ER5*$DR5)*EU5`), ROI `GH:IA`, выбор `IC:JV = EPP_MATRIX(GH5:IA5)`.
  - Уникальные модули: `EPP_BEST_ROI_OVER_NEXT_LEVELS(currentTier, 4, {0,1000,2200,3600}, gain(tier))`. Тело: `lastLevel = MIN(highest, COUNT(costToReach))`, максимум `gain(t)/(costToReach[t] − costToReach[cur])` по t = cur+1..lastLevel, `""` при ≤ 0. Догадка подтверждена.
  - Assist Substats (`HX5`, `IA5`): `EPP_ASSIST_SUBSTAT_BEST_ROI(cur, EPP_NEXT_BREAKPOINT_LEVEL(cur, 5, 69, quantityAtLevel), damageAtLevel, currentDamage)`. `EPP_NEXT_BREAKPOINT_LEVEL` ищет первый уровень в (cur+1, MIN(max, cur+lookahead)], где целочисленное количество (`FLOOR(субстат·cap)` для MST/BST или UW-количеств) растёт, иначе cur+1. `EPP_ASSIST_SUBSTAT_BEST_ROI` берёт `MAX(roi(cur+1), roi(breakpoint))`, где `roi(t) = (damageAtLevel(t)/currentDamage − 1) / stoneCost(t)`, `stoneCost(t) = 3·(t(t+1) − c(c+1))/2 + 12·(t−c)` (= Σ (12+3·l) по l = c+1..t); `""`, если ≤ 0.
  - UW+ lookahead задан `AX37` (5 уровней). Первый открывающий уровень UW+ (−1→0) стоит `FH5 = EP_NEXT_UWP_COST_OFFSET(кол-во UW+, открытых на пути)`; тело: `INDEX(DVT_UWs!$E$6:$E$15, COUNTIF({_IDS!AD5, AD9, …, AD37}, "<>Lo | Locked") + 1 + offset)`.
  - Цели UW: `EPG_UW_TARGET_LEVEL(cur, uw, stat, no_target)` = `VALUE(cur) > targetLevel` из `_IDS!AB:AE` (`"Lo…"` → −1), FALSE при `no_target`/пустой цели.
- **Keys** (`'eDamage Keys'`): 19 улучшений хранилища. Уровни `BO:CG` (старт `IDS_VAULT_LEVEL`), ROI `EL:FD`, выбор `FF:FX`, ограничение `DVT_VAULT_MAX_LEVEL`. Вывод стоимости — `EPP_KEYS_COST` (`cost·2^MAX(0, tier−1)`) и `EPP_KEYS_CUMUL_COST`.

---

## 5. Таблицы данных для приложения

| Данные | Лист / диапазон |
|---|---|
| Лабы: длительность и стоимость | `DVT_Laboratory`: стр. 1 — имя лабы над столбцом Duration, Cost — следующий столбец; стр. 3 = уровень 1; длительность в днях. Доступность — `DVT_Laboratory_Unlock` (имя, тир, волна; `IDS_LAB_HAS_UNLOCKED` сравнивает с PB игрока на тире) |
| Скидки на лабы | `LAB_COIN_DISCOUNT = 0.003·L(Labs Coin Discount)`; `LAB_SPEED_TOTAL = (1+0.02·L(Labs Speed))·(1+relic Lab Speed)` |
| Workshop | `DVT_Workshop!B:G` (Damage, Health, Health Regen, Defense Absolute, Damage / Meter, Lifesteal; стр. 2 = ур.0), `WSValues!C:D` (DPM для `EPD_DPM`); остальные статы — формулы `DVT_WS_VALUE` (Attack Speed `1+0.05·l`, Crit Chance `1%+1%·l`, Crit Factor `1.2+0.1·l`, Range `30+0.5·l`, …); аппроксимация `WS_DMG_CALC` |
| Workshop+ стоимость | `DVT_Workshop!I:Z` (I:N — Attack: Damage, Rend Armor, Critical Factor, Damage/Meter, Super Crit Mult, Attack Speed; U:Z — Utility, включая Cash Bonus); стр. 2 = ур.0 = 0 |
| Модули | `MOD_BASE_STAT_ARRAY = DVT_Modules!A3:E17`, `MOD_STEPS_INCREASE` A21:A30, `MOD_CANNON/CORE_INCREASE_ARRAY` B/E21:30, `N4:N` — цена k→k+1, субстаты `X:AK` |
| UW статы и цены UW+ | `DVT_UWs`: стр. 1 — UW, стр. 2 — стат/Cost парами, стр. 4 = уровень 0; именованные диапазоны `DVT_UW_UG_*`; цена следующего UW+ — `E6:E15` |
| Хранилище | `DVT_VAULT` (Upgrade, Max Level = `COUNT(C:AF)`, цены ур.1..) |
| Боты | `DVT_Bot` (`DVT_BOT_STAT`, `DVT_BOT_COST`) |
| Guardians | `DVT_Guardians` (`DVT_GUARDIAN_*`) |
| Вероятности пропуска волн | `EP_HELPER!A1:S15` (в eDamage не используется) |
| Входные данные игрока | `_IDS` / `IDS` (`_IDS_READY() = IDS!D7`) |

Коэффициенты, захардкоженные в формулах и телах: Damage +2%/ур.; Crit Factor +3%; SCC +0.1%; SCM +2%; Attack Speed +2%; Range +2%; DPM +2%; Cash Bonus +2%; Max Rend +25% (база 8); Shock Mult 0.1+0.04·L (×2·DC); DW Damage Amp 5+1.5·L; Chrono Jump 5·L; Swamp Rend 3%·L; Missile Amp 1+1.5·L; Masteries: Damage 0.4·(1+L), Demon Mode 0.5·(1+L), CC 1%·(1+L), AS 0.03·(1+L), Range 0.2·(1+L), UC 0.33%·(1+L), ST cooldown −3·(1+L); карта Damage `{1.5,2,2.4,2.8,3.2,3.6,4}`; карта AS `1.1+0.15·lvl`; карта Range `1.1+0.05·lvl`; карта ST `2.1+0.4·lvl (+0.1 на 7)`; AoE карта `{5,8,11,14,17,20,25}%`; WS+ +1%/ур.; Vault +5%/ур.; Wave duration `26+9*(1-WaveAccel)`; farm 23 ч/сут.

---

## 6. Неизвестные

Все функции, через которые считается eDamage, теперь известны по телам. Остаётся:

1. **Сломанные/отсутствующие функции** (в eDamage не вызываются): `DVT_BOT_CUMMULATED_COST` — тела нет (вызывается только неиспользуемой `IDS_BOT_CUMMULATED_COST`); `IDS_THEMES_BOOST`, `SHORTSCALE`, `SHORTSCALES` содержат `#REF!`.
2. **`EPD_BST`**: в теле есть неиспользуемая переменная `VaultBonus, 1 + vault`, где `vault` не является параметром функции и не определён как имя. Приводит ли это к ошибке `#NAME?` при режиме «All» (в снапшоте режим Single, и ячейка дала 1) — по экспорту не проверить; параметр vault при этом в BST не участвует.
3. **Поведение `EPP_MATRIX`, когда все ROI в строке пустые** (`FILTER` → `#N/A`) — как Sheets распространит ошибку, по формуле не определить.
4. **Содержимое таблиц** `DVT_*`, `WSValues`, `_IDS` — данные, их нужно выгружать.
5. **Странности в телах, которые могут быть ошибками** (повторять ли — решать вам):
   - ~~`EP_UW_TOTAL_DAMAGE`: Super Tower UW-бонус применён дважды к DW+SM+CL+PS+ILM~~ — не ошибка: так работает игра (исправление для CL откатили), см. выше;
   - `EPD_SUPERTOWER_EFFECTIVE_UWBONUS`: `35%·STB − 1` (а не `35%·(STB−1)`, как в пулевой версии) — при малых STB даёт множитель < 1;
   - `EPD_SUPERTOWER_EFFECTIVE_BONUS`: игнорирует параметр `has_sl`, читает `eDamage!$BG$34` напрямую (на других листах это может быть не тот флаг);
   - `EPD_SHOCKWAVE_DAMAGE`: базовая частота `20−0.15·lvl` против `17−0.15·lvl` в `DVT_WS_VALUE`;
   - `EP_CL_DPS` в режиме Light Speed Shots: `(1−(1−ch)^N)·N·fps/speed` — множитель N выглядит лишним (вероятность хотя бы одного срабатывания за кадр уже учитывает N выстрелов), но замысел автора по формуле не установить;
   - `EPP_LAB_CPX`: стоимость уровня H делится на длительность уровня H−1.
