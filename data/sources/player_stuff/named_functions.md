# Named functions / ranges — Player_Stuff (Pv4.7.3)

Источник: defined names в xl/workbook.xml (111 LAMBDA, 3 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### DVT_PS_BC_LEVEL

```
LAMBDA(run, battle_condition, wave, IF(
  run = "None", 0,
  IFERROR(
    INDEX(
      DVT_BattleConditions!$D$2:$V,
      MATCH(run & "|" & battle_condition, DVT_BattleConditions!$A$2:$A, 0),
      MATCH(wave, DVT_BattleConditions!$D$1:$V$1, 1)
    ), 0
  )
))
```

### DVT_PS_DAILYM_BOX_COINS

```
LAMBDA(tier, box, VLOOKUP(box, DVT_PlayerAndStuff!$I$3:$O$23, 3, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_DAILYM_BOX_GEMS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$I$3:$O$23, 4, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_DAILYM_BOX_MEDALS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$I$3:$O$23, 5, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_DAILYM_BOX_STONES

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$I$3:$O$23, 6, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_DAILYM_BOX_TOKENS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$I$3:$O$23, 7, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_DAILYM_COINS

```
LAMBDA(tier, VLOOKUP(tier, DVT_PlayerAndStuff!$E$3:$H$23, 2, FALSE))
```

### DVT_PS_DAILYM_SHARDS

```
LAMBDA(tier, VLOOKUP(tier, DVT_PlayerAndStuff!$E$3:$H$23, 3, FALSE))
```

### DVT_PS_GUILD_BOX_BITS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$Q$3:$V$23, 4, FALSE))
```

### DVT_PS_GUILD_BOX_COINS

```
LAMBDA(tier, box, VLOOKUP(box, DVT_PlayerAndStuff!$Q$3:$V$23, 5, FALSE)*DVT_PS_DAILYM_COINS(tier))
```

### DVT_PS_GUILD_BOX_GEMS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$Q$3:$V$23, 6, FALSE))
```

### DVT_PS_GUILD_BOX_TOKENS

```
LAMBDA(box, VLOOKUP(box, DVT_PlayerAndStuff!$Q$3:$V$23, 3, FALSE))
```

### DVT_PS_TIER_LIST

```
LAMBDA(istourney, IF(isTourney, {DVT_PlayerAndStuff!$C$3:$C}, {DVT_PlayerAndStuff!$B$3:$B}))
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
LAMBDA(bot_name, bot_property, LET(
  off, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0) - 1),
  VLOOKUP(bot_property, OFFSET('_IDS'!$AU$2, off, 0, 4, 3), 3, FALSE)
))
```

### IDS_BOT_OWN

```
LAMBDA(bot_name, LET(
  off, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0) - 1),
  OFFSET('_IDS'!$AT$5, off, 0, 1, 1)
))
```

### IDS_BOT_VALUE

```
LAMBDA(bot_name, bot_property, LET(
  off, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0) - 1),
  VLOOKUP(bot_property, OFFSET('_IDS'!$AU$2, off, 0, 4, 2), 2, FALSE)
))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, COUNTIF(OFFSET('_IDS'!$AI$3, 0, MATCH(preset, '_IDS'!$AI$2:$AM$2, 0)-1, 30, 1)
, card_name) > 0)
```

### IDS_CARD_LEVEL

```
LAMBDA(card_name, IF(VLOOKUP(card_name,'_IDS'!$AF$2:$AH$31, 2, FALSE)="Locked", 1, VLOOKUP(card_name,'_IDS'!$AF$2:$AH, 2, FALSE)))
```

### IDS_CARD_MASTERY

```
LAMBDA(card_name, VLOOKUP(card_name,'_IDS'!$AF$2:$AH, 3, FALSE))
```

### IDS_CARD_PRESET

```
LAMBDA(preset, OFFSET('_IDS'!$AI$3, 0, MATCH(preset, '_IDS'!$AI$2:$AM$2, 0)-1, 27, 1))
```

### IDS_DISSONANT_BOOST

```
LAMBDA(dissonance_type, current_tier, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CP$2:$ER$2, FALSE),

  DissonantPB, VLOOKUP(current_tier, '_IDS'!$CN$3:$ER$26, 2 + DissonanceOffset, FALSE),
  DissonantPBs, INDEX('_IDS'!$CP$3:$ER$3, DissonanceOffset):INDEX('_IDS'!$CP$26:$ER$26, DissonanceOffset),

TTG_DISSONANT_DEFENSE_BOOST(DissonantPB, DissonantPBs)))
```

### IDS_DISSONANT_PB

```
LAMBDA(dissonance_type, tier, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CP$2:$ER$2, FALSE),

VLOOKUP(tier, '_IDS'!$CN$3:$ER$26, 2 + DissonanceOffset, FALSE)))
```

### IDS_DISSONANT_PBS

```
LAMBDA(dissonance_type, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CP$2:$ER$2, FALSE),

INDEX('_IDS'!$CP$3:$ER$3, DissonanceOffset):INDEX('_IDS'!$CP$23:$ER$26, DissonanceOffset)))
```

### IDS_GUARDIAN_LEVEL

```
LAMBDA(guardian_name, guardian_stat, IFERROR(LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  VLOOKUP(guardian_stat, OFFSET('_IDS'!$CA$2, off, 0, 4, 3), 3, FALSE)
),))
```

### IDS_GUARDIAN_OWN

```
LAMBDA(guardian_name, IFERROR(LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  OFFSET('_IDS'!$BY$4, off, 0, 1, 1)
), FALSE))
```

### IDS_LAB_GODLBOXED_COUNT

```
LAMBDA(SUMPRODUCT(--('_IDS'!$B$2:$B='_IDS'!$D$2:$D),--('_IDS'!$D$2:$D<>"")))
```

### IDS_LAB_LEVEL

```
LAMBDA(lab_name, IF('_IDS'!$C$1="✅", VLOOKUP(lab_name, '_IDS'!$A$2:$B, 2, FALSE), 0))
```

### IDS_LAB_TARGET

```
LAMBDA(lab_name, IF('_IDS'!$C$1="✅", VLOOKUP(lab_name, '_IDS'!$A$2:$C, 3, FALSE), ))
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
LAMBDA(preset, OFFSET('_IDS'!$BL$9, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTATS

```
LAMBDA(name, IFERROR(
  OFFSET(
    '_IDS'!$BK$31,
    MATCH(name, '_IDS'!$BK$27:$BK, 0)-1,
    0,
    LET(
      level, IDS_MOD_ARMOR_ASSIST_LEVEL(),
      IFS(
        level>=241, 8,
        level>=201, 7,
        level>=161, 6,
        level>=141, 5,
        level>=101, 4,
        level>=41, 3,
        TRUE, 2
      )
    ),
    4
  )
))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BL$5)
```

### IDS_MOD_ARMOR_BONUS

```
LAMBDA(name, OFFSET('_IDS'!$BM$29, MATCH(name, '_IDS'!$BK$27:$BK, 0)-1, 0, 1, 1))
```

### IDS_MOD_ARMOR_LEVEL

```
LAMBDA(name, OFFSET('_IDS'!$BL$29, MATCH(name, '_IDS'!$BK$27:$BK, 0)-1, 0, 1, 1))
```

### IDS_MOD_ARMOR_NAME

```
LAMBDA(preset, OFFSET('_IDS'!$BL$8, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_ARMOR_RARITY

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BK$29, MATCH(name, '_IDS'!$BK$27:$BK, 0)-1, 0, 1, 1)))
```

### IDS_MOD_ARMOR_SUBSTAT

```
LAMBDA(preset, substat_name, IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_ARMOR_SUBSTATS(IDS_MOD_ARMOR_NAME(preset))
  ,4, FALSE), 0)
+IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_ARMOR_SUBSTATS(IDS_MOD_ARMOR_ASSIST_NAME(preset))
  ,4, FALSE), 0)
*(IDS_MOD_ARMOR_ASSIST_SUBSTAT_CAP()+IDS_LAB_LEVEL("Assist Module Substats - Armor")/100
))
```

### IDS_MOD_ARMOR_SUBSTATS

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BK$31, MATCH(name, '_IDS'!$BK$27:$BK, 0)-1, 0, 8, 4)))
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
LAMBDA(preset, OFFSET('_IDS'!$BG$9, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_CANNON_ASSIST_SUBSTATS

```
LAMBDA(name, IFERROR(
  OFFSET(
    '_IDS'!$BF$31,
    MATCH(name, '_IDS'!$BF$27:$BF, 0)-1,
    0,
    LET(
      level, IDS_MOD_CANNON_ASSIST_LEVEL(),
      IFS(
        level>=241, 8,
        level>=201, 7,
        level>=161, 6,
        level>=141, 5,
        level>=101, 4,
        level>=41, 3,
        TRUE, 2
      )
    ),
    4
  )
))
```

### IDS_MOD_CANNON_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BG$5)
```

### IDS_MOD_CANNON_BONUS

```
LAMBDA(name, OFFSET('_IDS'!$BH$29, MATCH(name, '_IDS'!$BF$27:$BF, 0)-1, 0, 1, 1))
```

### IDS_MOD_CANNON_LEVEL

```
LAMBDA(name, OFFSET('_IDS'!$BG$29, MATCH(name, '_IDS'!$BF$27:$BF, 0)-1, 0, 1, 1))
```

### IDS_MOD_CANNON_NAME

```
LAMBDA(preset, OFFSET('_IDS'!$BG$8, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_CANNON_RARITY

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BF$29, MATCH(name, '_IDS'!$BF$27:$BF, 0)-1, 0, 1, 1)))
```

### IDS_MOD_CANNON_SUBSTAT

```
LAMBDA(preset, substat_name, IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_CANNON_SUBSTATS(IDS_MOD_CANNON_NAME(preset))
  ,4, FALSE), 0)
+IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_CANNON_SUBSTATS(IDS_MOD_CANNON_ASSIST_NAME(preset))
  ,4, FALSE), 0)
*(IDS_MOD_CANNON_ASSIST_SUBSTAT_CAP()+IDS_LAB_LEVEL("Assist Module Substats - Cannon")/100
))
```

### IDS_MOD_CANNON_SUBSTATS

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BF$31, MATCH(name, '_IDS'!$BF$27:$BF, 0)-1, 0, 8, 4)))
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
LAMBDA(preset, OFFSET('_IDS'!$BV$9, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_CORE_ASSIST_SUBSTATS

```
LAMBDA(name, IFERROR(
  OFFSET(
    '_IDS'!$BU$31,
    MATCH(name, '_IDS'!$BU$27:$BU, 0)-1,
    0,
    LET(
      level, IDS_MOD_CORE_ASSIST_LEVEL(),
      IFS(
        level>=241, 8,
        level>=201, 7,
        level>=161, 6,
        level>=141, 5,
        level>=101, 4,
        level>=41, 3,
        TRUE, 2
      )
    ),
    4
  )
))
```

### IDS_MOD_CORE_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BV$5)
```

### IDS_MOD_CORE_BONUS

```
LAMBDA(name, OFFSET('_IDS'!$BW$29, MATCH(name, '_IDS'!$BU$27:$BU, 0)-1, 0, 1, 1))
```

### IDS_MOD_CORE_LEVEL

```
LAMBDA(name, OFFSET('_IDS'!$BV$29, MATCH(name, '_IDS'!$BU$27:$BU, 0)-1, 0, 1, 1))
```

### IDS_MOD_CORE_NAME

```
LAMBDA(preset, OFFSET('_IDS'!$BV$8, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_CORE_RARITY

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BU$29, MATCH(name, '_IDS'!$BU$27:$BU, 0)-1, 0, 1, 1)))
```

### IDS_MOD_CORE_SUBSTAT

```
LAMBDA(preset, substat_name, IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_CORE_SUBSTATS(IDS_MOD_CORE_NAME(preset))
  ,4, FALSE), 0)
+IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_CORE_SUBSTATS(IDS_MOD_CORE_ASSIST_NAME(preset))
  ,4, FALSE), 0)
*(IDS_MOD_CORE_ASSIST_SUBSTAT_CAP()+IDS_LAB_LEVEL("Assist Module Substats - Core")/100
))
```

### IDS_MOD_CORE_SUBSTATS

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BU$31, MATCH(name, '_IDS'!$BU$27:$BU, 0)-1, 0, 8, 4)))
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
LAMBDA(preset, OFFSET('_IDS'!$BQ$9, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTATS

```
LAMBDA(name, IFERROR(
  OFFSET(
    '_IDS'!$BP$31,
    MATCH(name, '_IDS'!$BP$27:$BP, 0)-1,
    0,
    LET(
      level, IDS_MOD_GENERATOR_ASSIST_LEVEL(),
      IFS(
        level>=241, 8,
        level>=201, 7,
        level>=161, 6,
        level>=141, 5,
        level>=101, 4,
        level>=41, 3,
        TRUE, 2
      )
    ),
    4
  )
))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTAT_CAP

```
LAMBDA('_IDS'!$BQ$5)
```

### IDS_MOD_GENERATOR_BONUS

```
LAMBDA(name, OFFSET('_IDS'!$BR$29, MATCH(name, '_IDS'!$BP$27:$BP, 0)-1, 0, 1, 1))
```

### IDS_MOD_GENERATOR_LEVEL

```
LAMBDA(name, OFFSET('_IDS'!$BQ$29, MATCH(name, '_IDS'!$BP$27:$BP, 0)-1, 0, 1, 1))
```

### IDS_MOD_GENERATOR_NAME

```
LAMBDA(preset, OFFSET('_IDS'!$BQ$8, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0)-1, 0, 1, 1))
```

### IDS_MOD_GENERATOR_RARITY

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BP$29, MATCH(name, '_IDS'!$BP$27:$BP, 0)-1, 0, 1, 1)))
```

### IDS_MOD_GENERATOR_SUBSTAT

```
LAMBDA(preset, substat_name, IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_GENERATOR_SUBSTATS(IDS_MOD_GENERATOR_NAME(preset))
  ,4, FALSE), 0)
+IFERROR(VLOOKUP(
  substat_name,
  IDS_MOD_GENERATOR_SUBSTATS(IDS_MOD_GENERATOR_ASSIST_NAME(preset))
  ,4, FALSE), 0)
*(IDS_MOD_GENERATOR_ASSIST_SUBSTAT_CAP()+IDS_LAB_LEVEL("Assist Module Substats - Generator")/100
))
```

### IDS_MOD_GENERATOR_SUBSTATS

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BP$31, MATCH(name, '_IDS'!$BP$27:$BP, 0)-1, 0, 8, 4)))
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

### IDS_PERK_BANNED_PRESET

```
LAMBDA(preset, IF(_IDS_READY(), XLOOKUP("Farming", '_IDS'!$CW$2:$DA$2, '_IDS'!$CW$40:$DA$47), "Loading..."))
```

### IDS_PERK_IN_BAN_PRESET

```
LAMBDA(preset, perk_name, COUNTIF(IDS_PERK_BANNED_PRESET(preset)
, perk_name) > 0)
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

### IDS_PS_COIN_MULTIPLIER

```
LAMBDA('_IDS'!$CR$14)
```

### IDS_PS_FARMING_TIER

```
LAMBDA('_IDS'!$CR$4)
```

### IDS_PS_TIER_PB

```
LAMBDA(tiername, VLOOKUP(TierName, '_IDS'!$CM$3:$CN, 2, FALSE))
```

### IDS_RELIC_STAT

```
LAMBDA(relic_stat, IFERROR(IF('_IDS'!$AP$1="✅", VLOOKUP(relic_stat,'_IDS'!$AN$2:$AO,2,FALSE), 0), 0))
```

### IDS_THEMES_BOOST

```
LAMBDA(#REF!)
```

### IDS_UW_COUNT

```
LAMBDA(COUNTIF('_IDS'!$Z:$Z, TRUE))
```

### IDS_UW_LEVEL

```
LAMBDA(uw_name, uw_stat, LET(
  off, (MATCH(uw_name, '_IDS'!$Z$2:$Z$37, 0) - 1),
  VLOOKUP(uw_stat, OFFSET('_IDS'!$AB$2, off, 0, 4, 3), 3, FALSE)
))
```

### IDS_UW_OWN

```
LAMBDA(uw_name, LET(
  off, (MATCH(uw_name, '_IDS'!$Z$2:$Z$41, 0) - 1),
  OFFSET('_IDS'!$Z$4, off, 0, 1, 1)
))
```

### IDS_UW_VALUE

```
LAMBDA(uw_name, uw_stat, LET(
  off, (MATCH(uw_name, '_IDS'!$Z$2:$Z$37, 0) - 1),
  VLOOKUP(uw_stat, OFFSET('_IDS'!$AB$2, off, 0, 4, 2), 2, FALSE)
))
```

### IDS_VAULT_STAT

```
LAMBDA(vault_stat, IFERROR(IF('_IDS'!$AS$1="✅", VLOOKUP(vault_stat,'_IDS'!$AQ$2:$AR,2,FALSE), 0), 0))
```

### IDS_WSE_LEVEL

```
LAMBDA(wse_name, IF('_IDS'!$G$1="✅", IFERROR(VLOOKUP(wse_name, '_IDS'!$R$2:$T, 3, FALSE), 0), 0))
```

### IDS_WSE_PRESET_LEVEL

```
LAMBDA(preset, wse_name, IF('_IDS'!$G$1="✅", IFERROR(OFFSET('_IDS'!$T$4, MATCH(wse_name, '_IDS'!$R$4:$R, 0)-1, MATCH(preset, '_IDS'!$T$2:$X$2, 0)-1, 1, 1), 0), 0))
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
LAMBDA(preset, ws_name, IF('_IDS'!$G$1="✅", IFERROR(OFFSET('_IDS'!$H$4, MATCH(ws_name, '_IDS'!$F$4:$F, 0)-1, MATCH(preset, '_IDS'!$G$2:$P$2, 0)-1, 1, 1), 0), 0))
```

### IDS_WS_PRESET_COIN_LEVEL

```
LAMBDA(preset, ws_name, IF('_IDS'!$G$1="✅", IFERROR(OFFSET('_IDS'!$G$4, MATCH(ws_name, '_IDS'!$F$4:$F, 0)-1, MATCH(preset, '_IDS'!$G$2:$P$2, 0)-1, 1, 1), 0), 0))
```

### IDS_WS_PRESET_LEVEL

```
LAMBDA(preset, ws_name, MAX(IDS_WS_PRESET_COIN_LEVEL(preset, ws_name), IDS_WS_PRESET_CASH_LEVEL(preset, ws_name)))
```

### TTG_DISSONANT_ATTACK_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, TTG_DISSONANT_BOOST(tier_pb, tiers_pb, echo_level, 4))
```

### TTG_DISSONANT_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, max_boost, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + max_boost * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_DISSONANT_DEFENSE_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, TTG_DISSONANT_BOOST(tier_pb, tiers_pb, echo_level, 4))
```

### TTG_DISSONANT_ECHOBOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, max_boost, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  max_boost * (others * ((echo_level+1) * 0.5%))
))
```

### TTG_DISSONANT_TIERBOOST

```
LAMBDA(tier_pb, echo_level, max_boost, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  1 + max_boost * current
))
```

### TTG_DISSONANT_UTILITY_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, TTG_DISSONANT_BOOST(tier_pb, tiers_pb, echo_level, 2))
```

### TTG_DISSONANT_UW_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, TTG_DISSONANT_BOOST(tier_pb, tiers_pb, echo_level, 4))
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
LAMBDA(true)
```

## Named ranges

| name | range |
|---|---|
| `IDS_UW_ID` | `#REF!` |
| `IDS_UW_OK` | `#REF!` |
| `MS_LabDisc_LabVal` | `#REF!` |
