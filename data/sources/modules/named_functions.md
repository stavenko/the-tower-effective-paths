# Named functions / ranges — Modules (Mv6.11)

Источник: defined names в xl/workbook.xml (116 LAMBDA, 24 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### CAP_MOD_LEVEL

```
LAMBDA(level, rarity, MIN(level,
     SWITCH(rarity,
       "Common",        20,
       "Rare",          30,
       "Rare+",         40,
       "Epic",          60,
       "Epic+",         80,
       "Legendary",     100,
       "Legendary+",    120,
       "Mythic",        140,
       "Mythic+",       160,
       "Ancestral",     200,
       "Ancestral 1*",  220,
       "Ancestral 2*",  240,
       "Ancestral 3*",  260,
       "Ancestral 4*",  280,
       "Ancestral 5*",  300,
       0              ) ))
```

### DVT_LAB_COST

```
LAMBDA(lab_name, lab_level, XLOOKUP(
    MAX(1, lab_level+1), 
    SEQUENCE(101, 1, 0, 1), 
    INDEX(
        DVT_Laboratory!$C$2:$ACX$102, 
        0, 
        MATCH(lab_name, DVT_Laboratory!$B$1:$1, 0)
    ), 
    "N/F", 
    0, 
    1
))
```

### DVT_LAB_DURATION

```
LAMBDA(lab_name, lab_level, XLOOKUP(
    lab_level, 
    SEQUENCE(100, 1, 1, 1), 
    INDEX(
        DVT_Laboratory!$B$3:$ACX$102, 
        0, 
        MATCH(lab_name, DVT_Laboratory!$B$1:$1, 0)
    ), 
    "N/F", 
    0, 
    1
))
```

### DVT_MODULE_CANNON_INCREMENT

```
LAMBDA(level, IFS(
  level=1, 0,
  level<=20, 0.002,
  level<=30, 0.004,
  level<=40, 0.006,
  level<=60, 0.008,
  level<=80, 0.012,
  level<=100,0.03,
  level<=120,0.07,
  level<=140,0.1,
  level<=160,0.12,
  TRUE, 0.2
))
```

### DVT_MODULE_CANNON_STAT

```
LAMBDA(rarity, level, ROUND(
  (INDEX(
    {0.012,0.032,0.052,0.072,0.102,0.132,0.162,0.202,0.252,0.302},
    MATCH(
      IF(LEFT(rarity,9)="Ancestral","Ancestral",rarity),
      {"Common","Rare","Rare+","Epic","Epic+","Legendary","Legendary+","Mythic","Mythic+","Ancestral"},
      0
    )
  )
  +
  SUM(
    ARRAYFORMULA(
      DVT_MODULE_CANNON_INCREMENT(ROW(INDIRECT("1:"&level)))
    )
  ))
  *
  IF(
    LEFT(rarity,9)="Ancestral",
    1 + IF(RIGHT(rarity,1)="*", VALUE(MID(rarity,11,1))*0.04,0),
    1
  )
  + 1,
3
))
```

### DVT_MODULE_COINS_COST

```
LAMBDA(level, IFS(
 level=1,0,
 level<=5,10000,
 level<=10,25000,
 level<=15,45000,
 level<=20,60000,
 level<=25,120000,
 level<=30,180000,
 level<=35,350000,
 level<=40,500000,
 level<=50,1000000,
 level<=60,3000000,
 level<=70,25000000,
 level<=80,100000000,
 level<=100,350000000,
 level<=120,8000000000,
 level<=140,32000000000,
 level<=160,500000000000,
 level<=200,10000000000000 + (level-161)*50000000000000,
 level<=240, ((((level-201)*(level-200))/2)+2)*1250000000000000,
 level<=300, ((((level-241)*(level-240))/2)+2)*500000000000000000,
 level=300,886000000000000000000
))
```

### DVT_MODULE_COINS_COST_CUMMULATIVE

```
LAMBDA(level, IF(level <= 1, 0, SUM(ARRAYFORMULA(DVT_MODULE_COINS_COST(ROW(INDIRECT("1:"&level)))))))
```

### DVT_MODULE_SHARDS_COST

```
LAMBDA(level, IFS(
 level=1,0,
 level<=5,7,
 level<=10,12,
 level<=15,20,
 level<=20,25,
 level<=25,40,
 level<=30,50,
 level<=35,75,
 level<=40,90,
 level<=50,120,
 level<=60,180,
 level<=70,250,
 level<=80,350,
 level<=90,500,
 level<=100,700,
 level<=110,1000,
 level<=120,1300,
 level<=130,1800,
 level<=140,2500,
 level<=150,3000,
 level<=160,4000,
 level<=200,5000 + (level-161)*125,
 level<=300,10000 + (level-201)*250,
 level=300,49500
))
```

### DVT_MODULE_SHARDS_COST_CUMMULATIVE

```
LAMBDA(level, IF(level <=1, 0, SUM(ARRAYFORMULA(DVT_MODULE_SHARDS_COST(ROW(INDIRECT("1:"&level)))))))
```

### FORMAT_NUMBER

```
LAMBDA(cell, IFS(
cell>=1E+60,ROUND(cell/1E+60,2)&" ai",
cell>=1E+57,ROUND(cell/1E+57,2)&" ah",
cell>=1E+54,ROUND(cell/1E+54,2)&" ag",
cell>=1E+51,ROUND(cell/1E+51,2)&" af",
cell>=1E+48,ROUND(cell/1E+48,2)&" ae",
cell>=1E+45,ROUND(cell/1E+45,2)&" ad",
cell>=1E+42,ROUND(cell/1E+42,2)&" ac",
cell>=1E+39,ROUND(cell/1E+39,2)&" ab",
cell>=1E+36,ROUND(cell/1E+36,2)&" aa",
cell>=1E+33,ROUND(cell/1E+33,2)&" D",
cell>=1E+30,ROUND(cell/1E+30,2)&" N",
cell>=1E+27,ROUND(cell/1E+27,2)&" O",
cell>=1E+24,ROUND(cell/1E+24,2)&" S",
cell>=1E+21,ROUND(cell/1E+21,2)&" s",
cell>=1000000000000000000,ROUND(cell/1000000000000000000,2)&" Q",
cell>=1000000000000000,ROUND(cell/1000000000000000,2)&" q",
cell>=1000000000000,ROUND(cell/1000000000000,2)&" T",
cell>=1000000000,ROUND(cell/1000000000,2)&" B",
cell>=1000000,ROUND(cell/1000000,2)&" M", 
cell>=1000,ROUND(cell/1000,2)&" K",
1,cell))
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
LAMBDA(duration, IF(
  duration,
  int(duration) & "d " & if(
    hour(mod(duration,1))<10,
    CHAR(8194)
    ,
  ) & hour(mod(duration,1))&"h " & if(
    minute(mod(duration,1))<10,
    CHAR(8194),)&minute(mod(duration,1))&"m"
    ,
  ))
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

### IDS_GUARDIAN_LEVEL

```
LAMBDA(guardian_name, guardian_stat, LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  VLOOKUP(guardian_stat, OFFSET('_IDS'!$CA$2, off, 0, 4, 3), 3, FALSE)
))
```

### IDS_GUARDIAN_OWN

```
LAMBDA(guardian_name, LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  OFFSET('_IDS'!$BY$4, off, 0, 1, 1)
))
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

### IDS_MOD_PRESET_NAMES

```
LAMBDA({'_IDS'!$BF$7,'_IDS'!$BF$11,'_IDS'!$BF$15,'_IDS'!$BF$19,'_IDS'!$BF$23})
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

### IDS_PS_COIN_MULTIPLIER

```
LAMBDA('_IDS'!$EH$14)
```

### IDS_PS_FARMING_TIER

```
LAMBDA('_IDS'!$EH$4)
```

### IDS_PS_STATS_GEMS

```
LAMBDA('_IDS'!$CV$8)
```

### IDS_PS_TIER_PB

```
LAMBDA(tiername, VLOOKUP(TierName, '_IDS'!$CM$3:$ED, 2))
```

### IDS_RELIC_STAT

```
LAMBDA(relic_stat, IFERROR(IF('_IDS'!$AP$1="✅", VLOOKUP(relic_stat,'_IDS'!$AN$2:$AO,2,FALSE), 0), 0))
```

### IDS_THEMES_BOOST

```
LAMBDA(#REF!)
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
  off, (MATCH(uw_name, '_IDS'!$Z$2:$Z$37, 0) - 1),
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

### LABCOST_SINGLE_ADJUSTED

```
LAMBDA(lab_name, lab_level, DVT_LAB_COST(lab_name, lab_level) * (1-LAB_COIN_DISCOUNT()))
```

### LABDURATION_SINGLE_ADJUSTED

```
LAMBDA(lab_name, lab_level, DVT_LAB_DURATION(lab_name, lab_level) / LAB_SPEED_TOTAL())
```

### LABDURATION_SINGLE_ADJUSTED_FORMATED

```
LAMBDA(lab_name, lab_level, XLOOKUP(lab_level,LR_LabLevel_Array,OFFSET(LR_LabSearchStartPoint,0,MATCH(lab_name,LR_LabName_Array,0),100,1),"N/F",0,1))
```

### LABDURATION_SINGLE_BASE

```
LAMBDA(lab_name, lab_level, XLOOKUP(lab_level,LABS_LabLevel_Array,OFFSET(LABS_LabSearchStartPoint,0,MATCH(lab_name,LABS_LabName_Array,0)-1,100,1),"N/F",0,1))
```

### LAB_COIN_DISCOUNT

```
LAMBDA(IDS_LAB_LEVEL("Labs Coin Discount")*0.003)
```

### LAB_SPEED_TOTAL

```
LAMBDA((1+(IDS_LAB_LEVEL("Labs Speed")*0.02))*(1+IDS_RELIC_STAT("Lab Speed"
)))
```

### MODSTAT_ARMOR

```
LAMBDA(rarity, level, IF(level=0,1,
ROUND(
(
  VLOOKUP(
    SPLIT(rarity, " "),
    MOD_BASE_STAT_ARRAY,3,false
  ) + SUMPRODUCT(
    IF(level > MOD_STEPS_INCREASE_NEXT, 
      MOD_STEPS_INCREASE_NEXT - MOD_STEPS_INCREASE,
      IF(level < MOD_STEPS_INCREASE, 
        0,
        level - MOD_STEPS_INCREASE
    )),
    MOD_ARMOR_INCREASE_ARRAY
  )
)*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3)
))
```

### MODSTAT_CANNON

```
LAMBDA(rarity, level, IF(level=0,1,
ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,2,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_CANNON_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3)
))
```

### MODSTAT_CORE

```
LAMBDA(rarity, level, IF(level=0,1,
ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,5,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_CORE_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3)
))
```

### MODSTAT_GENERATOR

```
LAMBDA(rarity, level, IF(level=0,1,
ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,4,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_GENERATOR_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3)
))
```

### MOD_EFFECT_POOL

```
LAMBDA(module_type, sub_rarity, LET(
  r,IFERROR(REGEXEXTRACT(sub_rarity,"^(Common|Rare|Epic|Legendary|Mythic|Ancestral)"),sub_rarity),
  IFS(
    module_type="Cannon",IF(r="Epic",10,13),
    module_type="Armor",IF(r="Epic",14,IF(r="Legendary",15,16)),
    module_type="Generator",12,
    module_type="Core",IF(r="Epic",11,22),
    TRUE,0
  )
))
```

### MOD_FREE_BANS

```
LAMBDA(module_type, IF(module_type<>"Core",0,
  LET(
    SLA,IF(IDS_UW_VALUE("Spotlight","Angle")=90,1,0),
    CF,IF(AND(
      IDS_UW_VALUE("Chrono Field","Cooldown")=60,
      IDS_UW_VALUE("Chrono Field","Duration")=40,
      IDS_LAB_LEVEL("Chrono Field Duration")=30
    ),2,0),
    SLA+CF
  )
))
```

### MOD_MODULE_TYPE

```
LAMBDA(module_name, LET(
  n,TRIM(REGEXREPLACE(module_name,"(?i)^Spare ","")),
  IF(ISNUMBER(MATCH(n,DVT_Modules!$S$3:$S$30,0)),"Cannon",
    IF(ISNUMBER(MATCH(n,DVT_Modules!$T$3:$T$30,0)),"Armor",
      IF(ISNUMBER(MATCH(n,DVT_Modules!$U$3:$U$30,0)),"Generator",
        IF(ISNUMBER(MATCH(n,DVT_Modules!$V$3:$V$30,0)),"Core",""))))
))
```

### MOD_RARITY_P

```
LAMBDA(substat_name, sub_rarity, module_rarity, LET(
  sr,MOD_RARITY_RANK(sub_rarity),
  mr,MOD_RARITY_RANK(module_rarity),
  IF(OR(sr=0,mr=0,sr>mr),0,
    IF(AND(MOD_RARITY_RANK("Epic")>=sr,MOD_RARITY_RANK("Epic")<=mr),0.1,0)+
    IF(AND(MOD_RARITY_RANK("Legendary")>=sr,MOD_RARITY_RANK("Legendary")<=mr),0.025,0)+
    IF(AND(MOD_RARITY_RANK("Mythic")>=sr,MOD_RARITY_RANK("Mythic")<=mr),0.01,0)+
    IF(AND(MOD_RARITY_RANK("Ancestral")>=sr,MOD_RARITY_RANK("Ancestral")<=mr),0.003,0)
  )
))
```

### MOD_RARITY_RANK

```
LAMBDA(rarity, IFERROR(
  MATCH(
    IFERROR(REGEXEXTRACT(rarity,"^(Common|Rare|Epic|Legendary|Mythic|Ancestral)"),rarity),
    {"Common";"Rare";"Epic";"Legendary";"Mythic";"Ancestral"},
    0
  ),
  0
))
```

### MOD_REROLL_COST

```
LAMBDA(locks, discount, ROUND(
  SWITCH(locks,0,10,1,40,2,160,3,500,4,1000,5,1600,6,2250,7,3000,0)
  *(1-IFERROR(discount,0))
))
```

### MOD_REROLL_DICE

```
LAMBDA(unlocked, desired, locks, module_name, module_rarity, substat_name, sub_rarity, confidence, IF(OR(ISBLANK(desired),desired=0),"",
  IF(NOT(MOD_SUBSTAT_RARITY_OK(substat_name,sub_rarity)),"",
    LET(
      type,MOD_MODULE_TYPE(module_name),
      effects,MOD_EFFECT_POOL(type,sub_rarity),
      lab,IFERROR(IDS_LAB_LEVEL(type&" Effect Bans"),0),
      free,MOD_FREE_BANS(type),
      disc,IFERROR(IDS_VAULT_STAT("Discount Rerolls"),0),
      rp,MOD_RARITY_P(substat_name,sub_rarity,module_rarity),
      pr,MOD_REROLL_P(unlocked,desired,locks,effects,lab,free,rp),
      rolls,MOD_REROLL_ROLLS(pr,confidence),
      IF(OR(rp<=0,rolls=""),"",rolls*MOD_REROLL_COST(locks,disc))
    )
  )
))
```

### MOD_REROLL_LINE

```
LAMBDA(planner_names, planner_rarities, this_name, this_rarity, name_flags, inv_rarities, module_name, module_rarity, confidence, IF(this_name="","",
  LET(
    names,planner_names,
    prars,planner_rarities,
    flags,name_flags,
    qrars,inv_rarities,
    n,ROWS(names),
    is_change,MAP(SEQUENCE(n),LAMBDA(i,
      AND(
        INDEX(names,i)<>"",
        OR(
          ISERROR(INDEX(flags,i)),
          MOD_RARITY_RANK(INDEX(prars,i))<>MOD_RARITY_RANK(INDEX(qrars,i))
        )
      )
    )),
    unlocked,COUNTA(names),
    changes,SUM(MAP(SEQUENCE(n),LAMBDA(i,IF(INDEX(is_change,i),1,0)))),
    keepers,unlocked-changes,
    row,IFERROR(MATCH(this_name,names,0),0),
    IF(OR(row=0,NOT(INDEX(is_change,row)),changes<=0),"",
      LET(
        prior,SUM(MAP(SEQUENCE(n),LAMBDA(i,IF(AND(i<=row,INDEX(is_change,i)),1,0)))),
        desired,changes-prior+1,
        locks,keepers+prior-1,
        MOD_REROLL_DICE(unlocked,desired,locks,module_name,module_rarity,this_name,this_rarity,confidence)
      )
    )
  )
))
```

### MOD_REROLL_P

```
LAMBDA(unlocked, desired, locks, effects, lab_bans, free_bans, rarity_p, LET(
  pool,effects-lab_bans-free_bans-locks,
  open,unlocked-locks,
  p_slot,IF(OR(pool<=0,open<=0,desired<=0,rarity_p<=0),0,MIN(1,desired/pool*rarity_p)),
  IF(open<=0,0,1-(1-p_slot)^open)
))
```

### MOD_REROLL_ROLLS

```
LAMBDA(p_roll, confidence, LET(
  conf,IF(OR(ISBLANK(confidence),confidence=0),1-1/EXP(1),IF(confidence>1,confidence/100,confidence)),
  IF(p_roll<=0,"",
    IF(p_roll>=1,1,
      CEILING(LN(1-conf)/LN(1-p_roll))
    )
  )
))
```

### MOD_SUBSTAT_LOOKUP

```
LAMBDA(substat_name, substat_rarity, formatted_text_option, IFNA(VLOOKUP(substat_name,DVT_Mod_SubStat_Value_Array,MATCH(substat_rarity,ARRAY_CONSTRAIN(DVT_Mod_SubStat_Value_Array,1,COLUMNS(DVT_Mod_SubStat_Value_Array)),0)+IF(formatted_text_option,1,0),0),))
```

### MOD_SUBSTAT_RARITY_OK

```
LAMBDA(substat_name, rarity, IF(OR(substat_name="",rarity=""),FALSE,
  IFERROR(
    MOD_SUBSTAT_LOOKUP(
      substat_name,
      IFERROR(REGEXEXTRACT(rarity,"^(Common|Rare|Epic|Legendary|Mythic|Ancestral)"),rarity),
      FALSE
    )<>"",
    FALSE
  )
))
```

### RELIC_STAT

```
LAMBDA(relic_name, IF(RelicValidation="✅", VLOOKUP(relic_name,'_IDS'!$A$1:$B,2,FALSE), 0))
```

### TIME_TO_RUSH_GEMS

```
LAMBDA(time, ROUNDUP(IFS(
   time*86400 > 31104000, 25000,
   time*86400 > 7776000, (17000 / 23328000) * (time * 86400 - 7776000) + 8000,
   time*86400 > 2592000, (4450 / 5184000) * (time * 86400 - 2592000) + 3550,
   time*86400 > 604800, (2550 / 1987200) * (time * 86400 - 604800) + 1000,
   time*86400 > 86400, (837 / 518400) * (time * 86400 - 86400) + 163,
   time*86400 > 3600, (155.5 / 82800) * (time * 86400 - 3600) + 7.5,
   time*86400 > 60, (7.375 / 3540) * (time * 86400 - 60) + 0.125,
   time*86400 > 1, (0.122917 / 59) * (time * 86400 - 1) + 0.002083,
   TRUE, 0
)))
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

## Named ranges

| name | range |
|---|---|
| `DVT_Mod_Armor_Substats` | `DVT_Modules!$AA$3:$AA$29` |
| `DVT_Mod_Assist_Bonus_Level` | `DVT_Modules!$L$2:$L$1000` |
| `DVT_Mod_Assist_Substat_Level` | `DVT_Modules!$M$2:$M$1000` |
| `DVT_Mod_Base_Rarity` | `DVT_Modules!$W$3:$W$18` |
| `DVT_Mod_Base_Rarity_Uniques` | `DVT_Modules!$X$3:$X$15` |
| `DVT_Mod_Cannon_Substats` | `DVT_Modules!$Z$3:$Z$29` |
| `DVT_Mod_Core_Substats` | `DVT_Modules!$AC$3:$AC$1000` |
| `DVT_Mod_Generator_Substats` | `DVT_Modules!$AB$3:$AB$29` |
| `DVT_Mod_Stat_Rarity` | `DVT_Modules!$Y$3:$Y$9` |
| `DVT_Mod_SubStat_Value_Array` | `DVT_Modules!$AE$2:$AR$80` |
| `LABS_LabLevel_Array` | `DVT_Laboratory!$A$3:$A$102` |
| `LABS_LabName_Array` | `DVT_Laboratory!$B$1:$LY$103` |
| `LABS_LabSearchStartPoint` | `DVT_Laboratory!$B$3` |
| `MOD_ARMORS_LIST` | `DVT_Modules!$T$4:$T$79` |
| `MOD_ARMOR_INCREASE_ARRAY` | `DVT_Modules!$D$21:$D$30` |
| `MOD_BASE_STAT_ARRAY` | `DVT_Modules!$B$3:$F$17` |
| `MOD_CANNONS_LIST` | `DVT_Modules!$S$4:$S$79` |
| `MOD_CANNON_INCREASE_ARRAY` | `DVT_Modules!$C$21:$C$30` |
| `MOD_CORES_LIST` | `DVT_Modules!$V$4:$V$79` |
| `MOD_CORE_INCREASE_ARRAY` | `DVT_Modules!$F$21:$F$30` |
| `MOD_GENERATORS_LIST` | `DVT_Modules!$U$4:$U$79` |
| `MOD_GENERATOR_INCREASE_ARRAY` | `DVT_Modules!$E$21:$E$30` |
| `MOD_STEPS_INCREASE` | `DVT_Modules!$B$21:$B$30` |
| `MOD_STEPS_INCREASE_NEXT` | `DVT_Modules!$B$22:$B$31` |
