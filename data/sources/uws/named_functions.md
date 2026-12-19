# Named functions / ranges — UWs (Uv3.4.1)

Источник: defined names в xl/workbook.xml (104 LAMBDA, 162 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### DVT_GUARDIAN_COST

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$G$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift+5), 0),
    INDEX(DVT_Guardians!$G$4:$110, 1 + guardian_level, GuardianShift + PropShift)
)))
```

### DVT_GUARDIAN_CUMULATED_COST

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$G$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift+5), 0),
    SUM(INDEX(DVT_Guardians!$G$4:$110, 1, GuardianShift + PropShift):
    INDEX(DVT_Guardians!$G$4:$100, 1 + guardian_level, GuardianShift + PropShift))
)))
```

### DVT_GUARDIAN_STAT

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$G$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$G$2:$2, 0, GuardianShift+5), 0),
    INDEX(DVT_Guardians!$G$4:$110, 1 + guardian_level, GuardianShift + PropShift - 1)
)))
```

### DVT_UW_COST

```
LAMBDA(uw_name, uw_stat, uw_level, IF(uw_level="Lo", "Locked",
  LET(
    colStart, MATCH(uw_name, DVT_UWs!$L$1:$1, 0),
    LET(
      colOffset, MATCH(TRIM(uw_stat),
        INDEX(DVT_UWs!$L$2:$2, colStart):INDEX(DVT_UWs!$L$2:$2, colStart+7), 0),
      IF(ISNA(colOffset), "Stat not found",
        INDEX(DVT_UWs!$M$4:$70, uw_level + 1, colStart + colOffset - 1)
      )
    )
  )
))
```

### DVT_UW_STAT

```
LAMBDA(uw_name, uw_stat, uw_level, IF(uw_level="Lo", "Locked",
  LET(
    colStart, MATCH(uw_name, DVT_UWs!$L$1:$1, 0),
    LET(
      colOffset, MATCH(TRIM(uw_stat),
        INDEX(DVT_UWs!$L$2:$2, colStart):INDEX(DVT_UWs!$L$2:$2, colStart+7), 0),
      IF(ISNA(colOffset), "Stat not found",
        INDEX(DVT_UWs!$L$4:$70, uw_level + 1, colStart + colOffset - 1)
      )
    )
  )
))
```

### EPG_ASSIST_SUB_CAP

```
LAMBDA(has_assist, stone_cap, lab_cap, IF(has_assist, (1 + stone_cap + lab_cap) / 100, 0))
```

### EPH_UW_DOME_BLOCK

```
LAMBDA(block, amplification, cooldown, preserved_stacks, hit_interval_seconds, LET(
  StacksAtHit, preserved_stacks + IF(hit_interval_seconds > 0, hit_interval_seconds / cooldown, 0),
  MIN(0.9999, 1 - (1 - block) * (1 - amplification) ^ StacksAtHit)
))
```

### FORMAT_NUMBER

```
LAMBDA(cell, IFS(cell>=1E+33,ROUND(cell/1E+33,2)&" D", cell>=1E+30,ROUND(cell/1E+30,2)&" N", cell>=1E+27,ROUND(cell/1E+27,2)&" O", cell>=1E+24,ROUND(cell/1E+24,2)&" S", cell>=1E+21,ROUND(cell/1E+21,2)&" s", cell>=1000000000000000000,ROUND(cell/1000000000000000000,2)&" Q", cell>1000000000000000,ROUND(cell/1000000000000000,2)&" q", cell>=1000000000000,ROUND(cell/1000000000000,2)&" T",cell>=1000000000,ROUND(cell/1000000000,2)&" B", cell>=1000000,ROUND(cell/1000000,2)&" M", cell>=1000,ROUND(cell/1000,2)&" K",1,cell))
```

### FORMAT_NUMBER2

```
LAMBDA(cell,  LET(
      array_letters,
      {"", " K", " M", " B", " T", " q", " Q", " s", " S", " O", " N", " D", " aa", " ab", " ac", " ad", " ae", " af", "ag", "ah", "ai", "aj"},
      
      array_Index,
      INT(LOG10(cell) / 3) + 1,
      
      IFERROR(
        ROUND( cell * 10^(-3* int(int(log10( cell ))/3)) , 2 ) & index( array_letters, array_Index)
        , cell
      )
))
```

### FORMAT_TIME

```
LAMBDA(duration, IF(duration,int(duration)&"d "&if(hour(mod(duration,1))<10,CHAR(8194),)&hour(mod(duration,1))&"h "&if(minute(mod(duration,1))<10,CHAR(8194),)&minute(mod(duration,1))&"m",))
```

### FORMAT_TIME_YEAR

```
LAMBDA(duration, IF(duration,IF(int(duration)>364, FLOOR(int(duration)/365)&"y ", )
&mod(int(duration),365)&"d "&if(hour(mod(duration,1))<10,CHAR(8194),)&hour(mod(duration,1))&"h "&if(minute(mod(duration,1))<10,CHAR(8194),)&minute(mod(duration,1))&"m",))
```

### IDS_BOT_LEVEL

```
LAMBDA(bot_name, bot_stat, LET(
  nameOffset, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0)),
  statRange, INDEX('_IDS'!$AU$2:$AZ$17, nameOffset, 0):INDEX('_IDS'!$AU$2:$AZ$17, nameOffset + 3, 0),
  VLOOKUP(bot_stat, statRange, 3, 0)
))
```

### IDS_BOT_OWN

```
LAMBDA(bot_name, LET(
  offset, MATCH(bot_name, '_IDS'!$AT$2:$AT$14, 0),
  INDEX('_IDS'!$AT$5:$AT$17, offset, 0)
))
```

### IDS_BOT_VALUE

```
LAMBDA(bot_name, bot_stat, LET(
  nameOffset, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0)),
  statRange, INDEX('_IDS'!$AU$2:$AU$17, nameOffset, 0):INDEX('_IDS'!$AU$2:$AU$17, nameOffset + 3, 0),
  VLOOKUP(bot_stat, statRange, 2, 0)
))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, COUNTIF(IDS_CARD_PRESET(preset), card_name) > 0)
```

### IDS_CARD_LEVEL

```
LAMBDA(card_name, LET(
  level, XLOOKUP(card_name, '_IDS'!$AF$2:$AF$31, '_IDS'!$AG$2:$AG$31),
  IF(level="Locked", 1, level)
))
```

### IDS_CARD_MASTERY

```
LAMBDA(card_name, XLOOKUP(card_name, '_IDS'!$AF$2:$AF$31, '_IDS'!$AH$2:$AH$31))
```

### IDS_CARD_PRESET

```
LAMBDA(preset, XLOOKUP(preset, '_IDS'!$AI$2:$AM$2,'_IDS'!$AI$3:$AM$29))
```

### IDS_CARD_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$AI$2:$AM$2, '_IDS'!$AI$2:$AM$2<>""))
```

### IDS_CHIP_LEVEL

```
LAMBDA(preset, chip_name, chip_stat, LET(
  preset_index, MATCH(preset, '_IDS'!$CC$2:$CL$2, 0),
  chip_offset, MATCH(chip_name, '_IDS'!$BY$3:$BY, FALSE),
  stat_offset, MATCH(chip_stat, INDEX('_IDS'!$CA$3:$CA, chip_offset):INDEX('_IDS'!$CA$3:$CA, chip_offset +3), FALSE),
  line_offset, chip_offset + stat_offset -1,
  INDEX('_IDS'!$CC$3:$CL, line_offset, preset_index+1)
))
```

### IDS_GUARDIAN_LEVEL

```
LAMBDA(guardian_name, guardian_stat, LET(
  nameOffset, (MATCH(guardian_name, '_IDS'!$BY$2:$BY$16, 0)),
  statRange, INDEX('_IDS'!$CA$2:$CC$16, nameOffset, 0):INDEX('_IDS'!$CA$2:$CC$16, nameOffset + 2, 0),
  VLOOKUP(guardian_stat, statRange, 3, 0)
))
```

### IDS_GUARDIAN_OWN

```
LAMBDA(guardian_name, LET(
  offset, MATCH(guardian_name, '_IDS'!$BY$2:$BY$11, 0),
  INDEX('_IDS'!$BY$4:$BY$13, offset, 0)
))
```

### IDS_GUARDIAN_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CC$2:$CL$2, '_IDS'!$CC$2:$CL$2<>""))
```

### IDS_LAB_LEVEL

```
LAMBDA(lab_name, XLOOKUP(lab_name, '_IDS'!$A$2:$A, '_IDS'!$B$2:$B))
```

### IDS_LAB_TARGET

```
LAMBDA(lab_name, XLOOKUP(lab_name, '_IDS'!$A$2:$A, '_IDS'!$C$2:$C))
```

### IDS_MOD_ARMOR_ASSIST_LEVEL

```
LAMBDA('_IDS'!$BM$2)
```

### IDS_MOD_ARMOR_ASSIST_MULT_CAP

```
LAMBDA('_IDS'!$BL$4)
```

### IDS_MOD_ARMOR_ASSIST_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BL$9:$BL$25, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0), 1))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BK$27:$BN,
  level, IDS_MOD_ARMOR_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BL$5)
```

### IDS_MOD_ARMOR_BONUS

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BM$29:$BM$229))
```

### IDS_MOD_ARMOR_LEVEL

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BL$29:$BL$229))
```

### IDS_MOD_ARMOR_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BL$8:$BL$24, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0), 1))
```

### IDS_MOD_ARMOR_RARITY

```
LAMBDA(name, IFERROR(XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BK$29:$BK$229), ""))
```

### IDS_MOD_ARMOR_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BK$27:$BN,
  level, IDS_MOD_ARMOR_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_ASSIST_RARITY_CAP

```
LAMBDA(module_type, SWITCH(Module_type,
  "Cannon", '_IDS'!$BG$3,
  "Armor", '_IDS'!$BL$3,
  "Generator", '_IDS'!$BQ$3,
  "Gen", '_IDS'!$BQ$3,
  "Core", '_IDS'!$BV$3,
  0
))
```

### IDS_MOD_ASSIST_SUB_CAP

```
LAMBDA(module_type, VALUE(LEFT(IDS_MOD_ASSIST_SUB_CAP_FULL(module_type), 2)))
```

### IDS_MOD_ASSIST_SUB_CAP_FULL

```
LAMBDA(module_type, SWITCH(module_type,
  "Cannon", '_IDS'!$BH$5,
  "Armor", '_IDS'!$BM$5,
  "Generator", '_IDS'!$BR$5,
  "Gen", '_IDS'!$BR$5,
  "Core", '_IDS'!$BW$5,
  "0"))
```

### IDS_MOD_CANNON_ASSIST_LEVEL

```
LAMBDA('_IDS'!$BH$2)
```

### IDS_MOD_CANNON_ASSIST_MULT_CAP

```
LAMBDA('_IDS'!$BG$4)
```

### IDS_MOD_CANNON_ASSIST_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BG$9:$BG$25, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0), 1))
```

### IDS_MOD_CANNON_ASSIST_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BF$27:$BI,
  level, IDS_MOD_CANNON_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_CANNON_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BG$5)
```

### IDS_MOD_CANNON_BONUS

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BH$29:$BH$229))
```

### IDS_MOD_CANNON_LEVEL

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BG$29:$BG$229))
```

### IDS_MOD_CANNON_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BG$8:$BL$24, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0), 1))
```

### IDS_MOD_CANNON_RARITY

```
LAMBDA(name, IFERROR(XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BF$29:$BF$229), ""))
```

### IDS_MOD_CANNON_SUBSTAT

```
LAMBDA(modname, statname, LET(
  substats, IDS_MOD_CANNON_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
))
```

### IDS_MOD_CANNON_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BF$27:$BI,
  level, IDS_MOD_CANNON_LEVEL(name), IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_CORE_ASSIST_LEVEL

```
LAMBDA('_IDS'!$BW$2)
```

### IDS_MOD_CORE_ASSIST_MULT_CAP

```
LAMBDA('_IDS'!$BV$4)
```

### IDS_MOD_CORE_ASSIST_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BV$9:$BV$25, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0), 1))
```

### IDS_MOD_CORE_ASSIST_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BU$27:$BX,
  level, IDS_MOD_CORE_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_CORE_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BV$5)
```

### IDS_MOD_CORE_BONUS

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BW$29:$BW$229))
```

### IDS_MOD_CORE_LEVEL

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BV$29:$BV$229))
```

### IDS_MOD_CORE_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BV$8:$BV$24, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0), 1))
```

### IDS_MOD_CORE_RARITY

```
LAMBDA(name, IFERROR(XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BU$29:$BU$229), ""))
```

### IDS_MOD_CORE_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BU$27:$BX,
  level, IDS_MOD_CORE_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_GENERATOR_ASSIST_LEVEL

```
LAMBDA('_IDS'!$BR$2)
```

### IDS_MOD_GENERATOR_ASSIST_MULT_CAP

```
LAMBDA('_IDS'!$BQ$4)
```

### IDS_MOD_GENERATOR_ASSIST_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BQ$9:$BQ$25, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0), 1))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BP$27:$BS,
  level, IDS_MOD_GENERATOR_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BQ$5)
```

### IDS_MOD_GENERATOR_BONUS

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BR$29:$BR$229))
```

### IDS_MOD_GENERATOR_LEVEL

```
LAMBDA(name, XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BQ$29:$BQ$229))
```

### IDS_MOD_GENERATOR_NAME

```
LAMBDA(preset, INDEX('_IDS'!$BQ$8:$BQ$24, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0), 1))
```

### IDS_MOD_GENERATOR_RARITY

```
LAMBDA(name, IFERROR(XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BP$29:$BP$229), ""))
```

### IDS_MOD_GENERATOR_SUBSTATS

```
LAMBDA(name, LET(
  mods, '_IDS'!$BP$27:$BS,
  level, IDS_MOD_GENERATOR_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
))
```

### IDS_MOD_HAS_ASSIST

```
LAMBDA(module_type, SWITCH(module_type,
  "Cannon", '_IDS'!$BG$2,
  "Armor", '_IDS'!$BL$2,
  "Generator", '_IDS'!$BQ$2,
  "Gen", '_IDS'!$BQ$2,
  "Core", '_IDS'!$BV$2,
  False))
```

### IDS_MOD_PRESET_NAMES

```
LAMBDA({'_IDS'!$BF$7,'_IDS'!$BF$11,'_IDS'!$BF$15,'_IDS'!$BF$19,'_IDS'!$BF$23})
```

### IDS_MOD_SUBSTATS_HELPER

```
LAMBDA(name, level, mods, IFERROR(LET(
  relRow, MATCH(name, INDEX(mods, , 1), 0),
  maxSubs, IFS( level>=241, 8, level>=201, 7, level>=161, 6, level>=141, 5, level>=101, 4, level>=41, 3, TRUE, 2 ),
  startRow, relRow + 4,
  endRow, startRow + maxSubs - 1,
  (INDEX(mods, startRow, 1):INDEX(mods, endRow, 4)
)),))
```

### IDS_PERK_IN_PRESET

```
LAMBDA(preset, perk_name, COUNTIF(IDS_PERK_PRESET(preset)
, perk_name) > 0)
```

### IDS_PERK_PRESET

```
LAMBDA(preset, IF(_IDS_READY(), XLOOKUP(preset, '_IDS'!$CW$2:$DA$2, '_IDS'!$CW$4:$DA$38), "Loading..."))
```

### IDS_PERK_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CW$2:$DA$2, '_IDS'!$CW$2:$DA$2 <> ""))
```

### IDS_PRESET_PRESET

```
LAMBDA(global_preset, preset_type, INDEX('_IDS'!$DC$3:$DL$10, MATCH(preset_type, '_IDS'!$DB$3:$DB, 0), MATCH(global_preset, '_IDS'!$DC$2:$DL$2, 0)))
```

### IDS_PRESET_PRESET_NAMES

```
LAMBDA('_IDS'!$DC$2:$DL$2)
```

### IDS_PRESET_PRESET_USAGE

```
LAMBDA(usage, VLOOKUP(usage, '_IDS'!$DM$2:$DN$8, 2, FALSE))
```

### IDS_PRESET_PRESET_USAGES

```
LAMBDA(TOROW(FILTER('_IDS'!$DM$2:$DM$8, '_IDS'!$DM$2:$DM$8 <> "")))
```

### IDS_PS_COIN_MULTIPLIER

```
LAMBDA('_IDS'!$EV$14)
```

### IDS_PS_FARMING_TIER

```
LAMBDA(VLOOKUP("Farming Tier",  '_IDS'!$CU$3:$CV, 2, FALSE))
```

### IDS_PS_TIER_PB

```
LAMBDA(tiername, XLOOKUP(TierName, '_IDS'!$CS$3:$CS, '_IDS'!$ER$3:$ER
))
```

### IDS_PS_TOURNEY_LEAGUE

```
LAMBDA(VLOOKUP("Tourney League", '_IDS'!$CU$3:$CV, 2, FALSE))
```

### IDS_RELIC_STAT

```
LAMBDA(relic_stat, XLOOKUP(relic_stat, '_IDS'!$AN$2:$AN, '_IDS'!$AO$2:$AO
))
```

### IDS_THEMES_BOOST

```
LAMBDA(#REF!)
```

### IDS_UW_LEVEL

```
LAMBDA(uw_name, uw_stat, LET(
  nameOffset, (MATCH(uw_name, '_IDS'!$Z$2:$Z$37, 0)),
  statRange, INDEX('_IDS'!$AB$2:$AD$37, nameOffset, 0):INDEX('_IDS'!$AB$2:$AD$37, nameOffset + 3, 0),
  VLOOKUP(uw_stat, statRange, 3, 0)
))
```

### IDS_UW_OWN

```
LAMBDA(uw_name, LET(
  offset, MATCH(uw_name, '_IDS'!$Z$2:$Z$34, 0),
  INDEX('_IDS'!$Z$4:$Z$36, offset, 0)
))
```

### IDS_UW_VALUE

```
LAMBDA(uw_name, uw_stat, DVT_UW_STAT(uw_name, uw_stat, LEFT(IDS_UW_LEVEL(uw_name, uw_stat), 2)))
```

### IDS_VAULT_STAT

```
LAMBDA(vault_stat,  XLOOKUP(vault_stat, '_IDS'!$AQ$2:$AQ, '_IDS'!$AR$2:$AR))
```

### IDS_WSE_LEVEL

```
LAMBDA(wse_name, IF('_IDS'!$G$1="✅", IFERROR(VLOOKUP(wse_name, '_IDS'!$R$2:$T, 3, FALSE), 0), 0))
```

### IDS_WSE_PRESET_LEVEL

```
LAMBDA(preset, wse_name, LET(
  preset_index, MATCH(preset, '_IDS'!$T$2:$X$2, 0),
  wse_stats, '_IDS'!$R$4:$R$21,
  wse_values, INDEX('_IDS'!$T$4:$X$21, 0, preset_index),
  XLOOKUP(wse_name, wse_stats, wse_values)
))
```

### IDS_WS_CASH_LEVEL

```
LAMBDA(ws_name, IF('_IDS'!$G$1="✅", IFERROR(VLOOKUP(ws_name, '_IDS'!$F$2:$Q, 3, FALSE), 0), 0))
```

### IDS_WS_COIN_LEVEL

```
LAMBDA(ws_name, IF('_IDS'!$G$1="✅", IFERROR(VLOOKUP(ws_name, '_IDS'!$F$2:$Q, 2, FALSE), 0), 0))
```

### IDS_WS_LEVEL

```
LAMBDA(ws_name, MAX(IDS_WS_COIN_LEVEL(ws_name), IDS_WS_CASH_LEVEL(ws_name)))
```

### IDS_WS_PRESET_CASH_LEVEL

```
LAMBDA(preset, ws_name, LET(
  preset_index, MATCH(preset, '_IDS'!$G$2:$P$2, 0),
  ws_stats, '_IDS'!$F$4:$F$51,
  ws_values, INDEX('_IDS'!$G$4:$P$51, 0, preset_index + 1),
  XLOOKUP(ws_name, ws_stats, ws_values)
))
```

### IDS_WS_PRESET_COIN_LEVEL

```
LAMBDA(preset, ws_name, LET(
  preset_index, MATCH(preset, '_IDS'!$G$2:$P$2, 0),
  ws_stats, '_IDS'!$F$4:$F$51,
  ws_values, INDEX('_IDS'!$G$4:$P$51, 0, preset_index),
  XLOOKUP(ws_name, ws_stats, ws_values)
))
```

### IDS_WS_PRESET_LEVEL

```
LAMBDA(preset, ws_name, MAX(IDS_WS_PRESET_COIN_LEVEL(preset, ws_name), IDS_WS_PRESET_CASH_LEVEL(preset, ws_name)))
```

### STAT_UW_TD_FINAL_AMP

```
LAMBDA(base, substat, base + substat)
```

### STAT_UW_TD_FINAL_BLOCK

```
LAMBDA(base, substat, MIN(0.85, base + substat))
```

### STAT_UW_TD_FINAL_CD

```
LAMBDA(base, substat, has_perk, MAX(1, (base + substat) * (1 - IF(has_perk, 20%, 0))))
```

### UNFORMAT_NUMBER

```
LAMBDA(number, IFERROR(LET(
  value1, VALUE(LEFT(number, LEN(number)-1)),
  value2, VALUE(LEFT(number, LEN(number)-2)), 
    SWITCH(RIGHT(number, 2),
    "aa", value2 * 10^36,
    "ab", value2 * 10^39,
    "ac", value2 * 10^42,
    "ad", value2 * 10^45,
    "ae", value2 * 10^48,
    "af", value2 * 10^51,
    "ag", value2 * 10^54,
    "ah", value2 * 10^57,
    "ai", value2 * 10^60,
    "aj", value2 * 10^63,
    "ak", value2 * 10^66,
    "al", value2 * 10^69,
    "am", value2 * 10^72,
    "an", value2 * 10^75,
    "ao", value2 * 10^78,
    "ap", value2 * 10^81,
    "aq", value2 * 10^84,
    "ar", value2 * 10^87,
    "as", value2 * 10^90,
    "at", value2 * 10^93,
    "au", value2 * 10^96,
    "av", value2 * 10^99,
    "aw", value2 * 10^102,
    "ax", value2 * 10^105,
    "ay", value2 * 10^108,
    "az", value2 * 10^111,
    SWITCH(CODE(RIGHT(number, 1)),
        CODE("K"), value1 * 10^3,
        CODE("M"), value1 * 10^6,
        CODE("B"), value1 * 10^9,
        CODE("T"), value1 * 10^12,
        CODE("q"), value1 * 10^15,
        CODE("Q"), value1 * 10^18,
        CODE("s"), value1 * 10^21,
        CODE("S"), value1 * 10^24,
        CODE("O"), value1 * 10^27,
        CODE("N"), value1 * 10^30,
        CODE("D"), value1 * 10^33,
        number)
)), 
    "Invalid input"
))
```

### VERSION_AT_LEAST

```
LAMBDA(currentversion, minimalversion, LET(
  currentV, SPLIT(REGEXREPLACE(currentVersion, "[^0-9.]", ""),"."),
  minimalV, SPLIT(REGEXREPLACE(minimalVersion, "[^0-9.]", ""),"."),
  maxLen, MAX(COUNTA(currentV), COUNTA(minimalV)),
  currentPad, ARRAYFORMULA(IF(SEQUENCE(1,maxLen)<=COUNTA(currentV), currentV, 0)),
  minimalPad, ARRAYFORMULA(IF(SEQUENCE(1,maxLen)<=COUNTA(minimalV), minimalV, 0)),
  comparison, ARRAYFORMULA(SIGN(currentPad - minimalPad)),
  SUMPRODUCT(ARRAYFORMULA(2^(SEQUENCE(1, maxLen, maxLen-1, -1))), comparison)>=0
))
```

### VERSION_CHECK

```
LAMBDA(id, currentversion, minimumversion, IFS(
  id="", "",
  REGEXREPLACE(minimumVersion, "[0-9.]", "")<>REGEXREPLACE(currentVersion, "[0-9.]", ""), "Wrong ID: "&REGEXREPLACE(minimumVersion, "[0-9.]", "")&"<->"&REGEXREPLACE(currentVersion, "[0-9.]", ""),
  NOT(VERSION_AT_LEAST(currentVersion, minimumVersion)), "Please Update",
  TRUE, "✅"
))
```

### _IDS_READY

```
LAMBDA(IDS!$D$7)
```

## Named ranges

| name | range |
|---|---|
| `AUW_BH_CD_ARRAY` | `'All UWs'!$BV$5:$BW$66` |
| `AUW_BH_CD_CST` | `'All UWs'!$BW$5:$BW$66` |
| `AUW_BH_CD_VAL` | `'All UWs'!$BV$5:$BV$66` |
| `AUW_BH_DUR_ARRAY` | `'All UWs'!$BT$5:$BU$66` |
| `AUW_BH_DUR_CST` | `'All UWs'!$BU$5:$BU$66` |
| `AUW_BH_DUR_VAL` | `'All UWs'!$BT$5:$BT$66` |
| `AUW_BH_SIZE_ARRAY` | `'All UWs'!$BR$5:$BS$66` |
| `AUW_BH_SIZE_CST` | `'All UWs'!$BS$5:$BS$66` |
| `AUW_BH_SIZE_VAL` | `'All UWs'!$BR$5:$BR$66` |
| `AUW_CF_CD_ARRAY` | `'All UWs'!$AL$5:$AM$66` |
| `AUW_CF_CD_CST` | `'All UWs'!$AM$5:$AM$66` |
| `AUW_CF_CD_VAL` | `'All UWs'!$AL$5:$AL$66` |
| `AUW_CF_CL_ARRAY` | `'All UWs'!$AN$5:$AO$66` |
| `AUW_CF_CL_CST` | `'All UWs'!$AO$5:$AO$66` |
| `AUW_CF_CL_VAL` | `'All UWs'!$AN$5:$AN$66` |
| `AUW_CF_DUR_ARRAY` | `'All UWs'!$AH$5:$AI$66` |
| `AUW_CF_DUR_CST` | `'All UWs'!$AI$5:$AI$66` |
| `AUW_CF_DUR_VAL` | `'All UWs'!$AH$5:$AH$66` |
| `AUW_CF_SR_ARRAY` | `'All UWs'!$AJ$5:$AK$66` |
| `AUW_CF_SR_CST` | `'All UWs'!$AK$5:$AK$66` |
| `AUW_CF_SR_VAL` | `'All UWs'!$AJ$5:$AJ$66` |
| `AUW_CL_Chance_ARRAY` | `'All UWs'!$K$5:$L$66` |
| `AUW_CL_Chance_CST` | `'All UWs'!$L$5:$L$66` |
| `AUW_CL_Chance_VAL` | `'All UWs'!$K$5:$K$66` |
| `AUW_CL_DMG_ARRAY` | `'All UWs'!$G$5:$H$66` |
| `AUW_CL_DMG_CST` | `'All UWs'!$H$5:$H$66` |
| `AUW_CL_DMG_VAL` | `'All UWs'!$G$5:$G$66` |
| `AUW_CL_QTY_ARRAY` | `'All UWs'!$I$5:$J$66` |
| `AUW_CL_QTY_CST` | `'All UWs'!$J$5:$J$66` |
| `AUW_CL_QTY_VAL` | `'All UWs'!$I$5:$I$66` |
| `AUW_CL_SMITE_ARRAY` | `'All UWs'!$M$5:$N$66` |
| `AUW_CL_SMITE_CST` | `'All UWs'!$N$5:$N$66` |
| `AUW_CL_SMITE_VAL` | `'All UWs'!$M$5:$M$66` |
| `AUW_DW_CD_ARRAY` | `'All UWs'!$AC$5:$AD$66` |
| `AUW_DW_CD_CST` | `'All UWs'!$AD$5:$AD$66` |
| `AUW_DW_CD_VAL` | `'All UWs'!$AC$5:$AC$42` |
| `AUW_DW_DMG_ARRAY` | `'All UWs'!$Y$5:$Z$66` |
| `AUW_DW_DMG_CST` | `'All UWs'!$Z$5:$Z$66` |
| `AUW_DW_DMG_VAL` | `'All UWs'!$Y$5:$Y$66` |
| `AUW_DW_KW_ARRAY` | `'All UWs'!$AE$5:$AF$66` |
| `AUW_DW_KW_CST` | `'All UWs'!$AF$5:$AF$66` |
| `AUW_DW_KW_VAL` | `'All UWs'!$AE$5:$AE$66` |
| `AUW_DW_PLUS_ARRAY` | `'All UWs'!$AE$5:$AF$66` |
| `AUW_DW_PLUS_CST` | `'All UWs'!$AF$5:$AF$66` |
| `AUW_DW_PLUS_VAL` | `'All UWs'!$AE$5:$AE$66` |
| `AUW_DW_QTY_ARRAY` | `'All UWs'!$AA$5:$AB$66` |
| `AUW_DW_QTY_CST` | `'All UWs'!$AB$5:$AB$66` |
| `AUW_DW_QTY_VAL` | `'All UWs'!$AA$5:$AA$66` |
| `AUW_GT_CD_ARRAY` | `'All UWs'!$BD$5:$BE$66` |
| `AUW_GT_CD_CST` | `'All UWs'!$BE$5:$BE$66` |
| `AUW_GT_CD_VAL` | `'All UWs'!$BD$5:$BD$66` |
| `AUW_GT_DUR_CST` | `'All UWs'!$BC$5:$BC$66` |
| `AUW_GT_DUR_VAL` | `'All UWs'!$BB$5:$BB$66` |
| `AUW_GT_GC_ARRAY` | `'All UWs'!$BF$5:$BG$66` |
| `AUW_GT_GC_CST` | `'All UWs'!$BG$5:$BG$66` |
| `AUW_GT_GC_VAL` | `'All UWs'!$BF$5:$BF$66` |
| `AUW_GT_MULT_ARRAY` | `'All UWs'!$AZ$5:$BA$66` |
| `AUW_GT_MULT_CST` | `'All UWs'!$BA$5:$BA$66` |
| `AUW_GT_MULT_VAL` | `'All UWs'!$AZ$5:$AZ$66` |
| `AUW_ILM_CD_ARRAY` | `'All UWs'!$AU$5:$AV$66` |
| `AUW_ILM_CD_CST` | `'All UWs'!$AV$5:$AV$66` |
| `AUW_ILM_CD_VAL` | `'All UWs'!$AU$5:$AU$66` |
| `AUW_ILM_DMG_ARRAY` | `'All UWs'!$AQ$5:$AR$66` |
| `AUW_ILM_DMG_CST` | `'All UWs'!$AR$5:$AR$66` |
| `AUW_ILM_DMG_VAL` | `'All UWs'!$AQ$5:$AQ$66` |
| `AUW_ILM_QTY_ARRAY` | `'All UWs'!$AS$5:$AT$66` |
| `AUW_ILM_QTY_CST` | `'All UWs'!$AT$5:$AT$66` |
| `AUW_ILM_QTY_VAL` | `'All UWs'!$AS$5:$AS$66` |
| `AUW_PS_CD_ARRAY` | `'All UWs'!$BM$5:$BN$66` |
| `AUW_PS_CD_CST` | `'All UWs'!$BN$5:$BN$66` |
| `AUW_PS_CD_VAL` | `'All UWs'!$BM$5:$BM$66` |
| `AUW_PS_DMG_ARRAY` | `'All UWs'!$BI$5:$BJ$42` |
| `AUW_PS_DMG_CST` | `'All UWs'!$BJ$5:$BJ$66` |
| `AUW_PS_DMG_VAL` | `'All UWs'!$BI$5:$BI$66` |
| `AUW_PS_Duration_ARRAY` | `'All UWs'!$BK$5:$BL$42` |
| `AUW_PS_Duration_CST` | `'All UWs'!$BL$5:$BL$42` |
| `AUW_PS_Duration_VAL` | `'All UWs'!$BK$5:$BK$42` |
| `AUW_PS_PLUS_ARRAY` | `'All UWs'!$BO$5:$BP$42` |
| `AUW_PS_PLUS_CST` | `'All UWs'!$BP$5:$BP$42` |
| `AUW_PS_PLUS_VAL` | `'All UWs'!$BO$5:$BO$42` |
| `AUW_SL_ANGLE_ARRAY` | `'All UWs'!$CC$5:$CD$66` |
| `AUW_SL_ANGLE_CST` | `'All UWs'!$CD$5:$CD$66` |
| `AUW_SL_ANGLE_VAL` | `'All UWs'!$CC$5:$CC$66` |
| `AUW_SL_DMG_ARRAY` | `'All UWs'!$CA$5:$CB$66` |
| `AUW_SL_DMG_CST` | `'All UWs'!$CB$5:$CB$66` |
| `AUW_SL_DMG_VAL` | `'All UWs'!$CA$5:$CA$66` |
| `AUW_SL_LR_ARRAY` | `'All UWs'!$CG$5:$CH$66` |
| `AUW_SL_LR_CST` | `'All UWs'!$CH$5:$CH$66` |
| `AUW_SL_LR_VAL` | `'All UWs'!$CG$5:$CG$66` |
| `AUW_SL_QTY_ARRAY` | `'All UWs'!$CE$5:$CF$66` |
| `AUW_SL_QTY_CST` | `'All UWs'!$CF$5:$CF$66` |
| `AUW_SL_QTY_VAL` | `'All UWs'!$CE$5:$CE$66` |
| `AUW_SM_CD_ARRAY` | `'All UWs'!$T$5:$U$66` |
| `AUW_SM_CD_CST` | `'All UWs'!$U$5:$U$66` |
| `AUW_SM_CD_VAL` | `'All UWs'!$T$5:$T$66` |
| `AUW_SM_CF_ARRAY` | `'All UWs'!$V$5:$W$66` |
| `AUW_SM_CF_CST` | `'All UWs'!$W$5:$W$66` |
| `AUW_SM_CF_VAL` | `'All UWs'!$V$5:$V$66` |
| `AUW_SM_DMG_ARRAY` | `'All UWs'!$P$5:$Q$66` |
| `AUW_SM_DMG_CST` | `'All UWs'!$Q$5:$Q$66` |
| `AUW_SM_DMG_VAL` | `'All UWs'!$P$5:$P$66` |
| `AUW_SM_QTY_ARRAY` | `'All UWs'!$R$5:$S$66` |
| `AUW_SM_QTY_CST` | `'All UWs'!$S$5:$S$66` |
| `AUW_SM_QTY_VAL` | `'All UWs'!$R$5:$R$66` |
| `DVT_GAR_UG_AL_COO` | `DVT_Guardians!$P$3:$P$1000` |
| `DVT_GAR_UG_AL_MAX` | `DVT_Guardians!$O$3:$O$1000` |
| `DVT_GAR_UG_AL_REC` | `DVT_Guardians!$N$3:$N$1000` |
| `DVT_GAR_UG_AT_COO` | `DVT_Guardians!$D$3:$D$1000` |
| `DVT_GAR_UG_AT_PER` | `DVT_Guardians!$C$3:$C$1000` |
| `DVT_GAR_UG_AT_TAR` | `DVT_Guardians!$E$3:$E$1000` |
| `DVT_GAR_UG_BO_COO` | `DVT_Guardians!$Z$3:$Z$1000` |
| `DVT_GAR_UG_BO_MUL` | `DVT_Guardians!$Y$3:$Y$1000` |
| `DVT_GAR_UG_BO_TAR` | `DVT_Guardians!$AA$3:$AA$1000` |
| `DVT_GAR_UG_FE_COO` | `DVT_Guardians!$AJ$3:$AJ$1000` |
| `DVT_GAR_UG_FE_DOU` | `DVT_Guardians!$AL$3:$AL$1000` |
| `DVT_GAR_UG_FE_FIN` | `DVT_Guardians!$AK$3:$AK$1000` |
| `DVT_GAR_UG_SU_CAS` | `DVT_Guardians!$AW$3:$AW$1000` |
| `DVT_GAR_UG_SU_COO` | `DVT_Guardians!$AU$3:$AU$1000` |
| `DVT_GAR_UG_SU_DUR` | `DVT_Guardians!$AV$3:$AV$1000` |
| `DVT_UW_DW_DMG` | `DVT_UWs!$AN$3:$AN$33` |
| `DVT_UW_UG_BH_C` | `DVT_UWs!$DD$3:$DD$49` |
| `DVT_UW_UG_BH_CD` | `DVT_UWs!$DC$3:$DC$49` |
| `DVT_UW_UG_BH_DU` | `DVT_UWs!$DB$3:$DB$49` |
| `DVT_UW_UG_BH_SZ` | `DVT_UWs!$DA$3:$DA$49` |
| `DVT_UW_UG_CF_CD` | `DVT_UWs!$AY$3:$AY$49` |
| `DVT_UW_UG_CF_CL` | `DVT_UWs!$AZ$3:$AZ$49` |
| `DVT_UW_UG_CF_DU` | `DVT_UWs!$AW$3:$AW$49` |
| `DVT_UW_UG_CF_SP` | `DVT_UWs!$AX$3:$AX$49` |
| `DVT_UW_UG_CL_CH` | `DVT_UWs!$I$3:$I$49` |
| `DVT_UW_UG_CL_DMG` | `DVT_UWs!$G$3:$G$49` |
| `DVT_UW_UG_CL_QNT` | `DVT_UWs!$H$3:$H$49` |
| `DVT_UW_UG_CL_SM` | `DVT_UWs!$J$3:$J$49` |
| `DVT_UW_UG_DW_CD` | `DVT_UWs!$AK$3:$AK$49` |
| `DVT_UW_UG_DW_DMG` | `DVT_UWs!$AI$3:$AI$49` |
| `DVT_UW_UG_DW_KW` | `DVT_UWs!$AL$3:$AL$49` |
| `DVT_UW_UG_DW_QNT` | `DVT_UWs!$AJ$3:$AJ$49` |
| `DVT_UW_UG_GT_CD` | `DVT_UWs!$CA$3:$CA$49` |
| `DVT_UW_UG_GT_DU` | `DVT_UWs!$BZ$3:$BZ$49` |
| `DVT_UW_UG_GT_GC` | `DVT_UWs!$CB$3:$CB$49` |
| `DVT_UW_UG_GT_M` | `DVT_UWs!$BY$3:$BY$49` |
| `DVT_UW_UG_ILM_CD` | `DVT_UWs!$BM$3:$BM$49` |
| `DVT_UW_UG_ILM_CM` | `DVT_UWs!$BN$3:$BN$49` |
| `DVT_UW_UG_ILM_DMG` | `DVT_UWs!$BK$3:$BK$49` |
| `DVT_UW_UG_ILM_QNT` | `DVT_UWs!$BL$3:$BL$49` |
| `DVT_UW_UG_PS_CH` | `DVT_UWs!$CO$3:$CO$49` |
| `DVT_UW_UG_PS_DC` | `DVT_UWs!$CP$3:$CP$49` |
| `DVT_UW_UG_PS_DMG` | `DVT_UWs!$CM$3:$CM$49` |
| `DVT_UW_UG_PS_DU` | `DVT_UWs!$CN$3:$CN$49` |
| `DVT_UW_UG_SL_AN` | `DVT_UWs!$DP$3:$DP$65` |
| `DVT_UW_UG_SL_LR` | `DVT_UWs!$DR$3:$DR$49` |
| `DVT_UW_UG_SL_MU` | `DVT_UWs!$DO$3:$DO$49` |
| `DVT_UW_UG_SL_QNT` | `DVT_UWs!$DQ$3:$DQ$49` |
| `DVT_UW_UG_SM_CD` | `DVT_UWs!$W$4:$W$49` |
| `DVT_UW_UG_SM_CF` | `DVT_UWs!$X$3:$X$49` |
| `DVT_UW_UG_SM_DMG` | `DVT_UWs!$U$4:$U$49` |
| `DVT_UW_UG_SM_QNT` | `DVT_UWs!$V$4:$V$49` |
| `DVT_UW_UG_TD_AMP` | `DVT_UWs!$ED$3:$ED$70` |
| `DVT_UW_UG_TD_BLOCK` | `DVT_UWs!$EC$3:$EC$70` |
| `DVT_UW_UG_TD_CD` | `DVT_UWs!$EE$3:$EE$70` |
| `DVT_UW_UG_TD_PR` | `DVT_UWs!$EF$3:$EF$70` |
| `RelicID` | `IDS!$E$9` |
| `RelicValidation` | `IDS!$F$7` |
