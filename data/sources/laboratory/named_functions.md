# Named functions / ranges — Laboratory (Lv3.7.2)

Источник: defined names в xl/workbook.xml (109 LAMBDA, 10 диапазонов). Тела функций — как есть (Google Sheets).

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

### DVT_HAS_LAB_UNLOCKED

```
LAMBDA(lab_name, public_best, LET(
  targetTier, VALUE(REGEXEXTRACT(public_best,"T(\d+)")),
  targetWave, VALUE(REGEXEXTRACT(public_best,"\s(\d+)")),

  IFS(
    DVT_LAB_UNLOCK_AT(lab_name)="T0 ", TRUE,
    DVT_LAB_UNLOCK_AT_TIER(lab_name) < targetTier, TRUE,
    AND(
      DVT_LAB_UNLOCK_AT_TIER(lab_name) = targetTier,
      DVT_LAB_UNLOCK_AT_WAVE(lab_name) <= targetWave
    ), TRUE,
    TRUE, FALSE
  )
))
```

### DVT_LAB_COST

```
LAMBDA(lab_name, lab_level, XLOOKUP(
    MAX(1, lab_level+1), 
    SEQUENCE(101, 1, 0, 1), 
    INDEX(
        DVT_Laboratory!$C$2:$ADL$102, 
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
        DVT_Laboratory!$B$3:$ADL$102, 
        0, 
        MATCH(lab_name, DVT_Laboratory!$B$1:$1, 0)
    ), 
    "N/F", 
    0, 
    1
))
```

### DVT_LAB_UNLOCK_AT

```
LAMBDA(lab_name, "T" & DVT_LAB_UNLOCK_AT_TIER(lab_name
) & " " & DVT_LAB_UNLOCK_AT_WAVE(lab_name))
```

### DVT_LAB_UNLOCK_AT_TIER

```
LAMBDA(lab_name, LET(
  idx, MATCH(Lab_Name, DVT_Laboratory_Unlock!$A$2:$A, FALSE),
  VALUE(INDEX(DVT_Laboratory_Unlock!$B$2:$B, idx, 0))
))
```

### DVT_LAB_UNLOCK_AT_WAVE

```
LAMBDA(lab_name, LET(
  idx, MATCH(Lab_Name, DVT_Laboratory_Unlock!$A$2:$A, FALSE),
  INDEX(DVT_Laboratory_Unlock!$C$2:$C, idx, 0)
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
LAMBDA(duration, IF(duration,
  LET(
    d, INT(duration),
    h, HOUR(MOD(duration,1)),
    m, MINUTE(MOD(duration,1)),
    IF(d>364, INT(d/365)&"y ", "")
      &MOD(d,365)&"d "
      &IF(h<10, CHAR(8194), "")&h&"h "
      &IF(m<10, CHAR(8194), "")&m&"m"
  ),
""))
```

### FORMAT_TIME_YEAR

```
LAMBDA(duration, IF(duration,IF(int(duration)>364, FLOOR(int(duration)/365)&"y ", )
&mod(int(duration),365)&"d "&if(hour(mod(duration,1))<10,CHAR(8194),)&hour(mod(duration,1))&"h "&if(minute(mod(duration,1))<10,CHAR(8194),)&minute(mod(duration,1))&"m",))
```

### IDS_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, DVT_BOT_CUMMULATED_COST(bot_name, bot_property, LEFT(IDS_BOT_LEVEL(bot_name, bot_property),2)))
```

### IDS_BOT_PRESET_LEVEL

```
LAMBDA(bot_name, bot_property, preset, LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, #REF!, FALSE),
  stat_offset, MATCH(bot_property, INDEX('_IDS'!$AU$3:$AU, bot_offset):INDEX('_IDS'!$AU$3:$AU, bot_offset +4), FALSE),
  line_offset, bot_offset + stat_offset -1,
  INDEX('_IDS'!$AV$3:$BE, line_offset, preset_index)
))
```

### IDS_BOT_VALUE

```
LAMBDA(bot_name, bot_property, LET(
  off, (MATCH(bot_name, #REF!, 0) - 1),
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

### IDS_LAB_GODLBOXED_COUNT

```
LAMBDA(SUMPRODUCT(--('_IDS'!$B$2:$B='_IDS'!$D$2:$D),--('_IDS'!$D$2:$D<>"")))
```

### IDS_LAB_LEVEL

```
LAMBDA(lab_name, IF('_IDS'!$C$1="✅", VLOOKUP(lab_name, '_IDS'!$A$2:$B, 2, FALSE), 0))
```

### IDS_LAB_MAX

```
LAMBDA(lab_name, VLOOKUP(lab_name, '_IDS'!$A$2:$D, 4, FALSE))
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

### IDS_PS_COIN_MULTIPLIER

```
LAMBDA('_IDS'!$CR$14)
```

### IDS_PS_FARMING_TIER

```
LAMBDA('_IDS'!$CR$4)
```

### IDS_PS_PLAYERDATA

```
LAMBDA(key, VLOOKUP(key, '_IDS'!$CU$3:$CV, 2, FALSE))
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
LAMBDA('Master Sheet'!$C$7*0.003)
```

### LAB_SPEED_TOTAL

```
LAMBDA((1+('Master Sheet'!$C$8*0.02))*(1+IDS_RELIC_STAT("Lab Speed")))
```

### MODSTAT_ARMOR

```
LAMBDA(rarity, level, ROUND(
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
)*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3))
```

### MODSTAT_CANNON

```
LAMBDA(rarity, level, ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,2,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_CANNON_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3))
```

### MODSTAT_CORE

```
LAMBDA(rarity, level, ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,5,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_CORE_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3))
```

### MODSTAT_GENERATOR

```
LAMBDA(rarity, level, ROUND(
(VLOOKUP(SPLIT(rarity, " "),MOD_BASE_STAT_ARRAY,4,false)+SUMPRODUCT(IF(level>MOD_STEPS_INCREASE_NEXT,MOD_STEPS_INCREASE_NEXT-MOD_STEPS_INCREASE,IF(level<MOD_STEPS_INCREASE, 0, level-MOD_STEPS_INCREASE)), MOD_GENERATOR_INCREASE_ARRAY))*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3))
```

### MOD_SUBSTAT_LOOKUP

```
LAMBDA(substat_name, substat_rarity, formatted_text_option, IFNA(VLOOKUP(substat_name,DVT_Mod_SubStat_Value_Array,MATCH(substat_rarity,ARRAY_CONSTRAIN(DVT_Mod_SubStat_Value_Array,1,COLUMNS(DVT_Mod_SubStat_Value_Array)),0)+IF(formatted_text_option,1,0),0),))
```

### RELIC_STAT

```
LAMBDA(relic_name, IF(RelicValidation="✅", VLOOKUP(relic_name,'_IDS'!$A$1:$B,2,FALSE), 0))
```

### TIME_TO_RUSH_GEMS

```
LAMBDA(time, goldboxed_labs, ROUNDUP(IFS(
   time*86400 > 31104000, 25000,
   time*86400 > 7776000, (17000 / 23328000) * (time * 86400 - 7776000) + 8000,
   time*86400 > 2592000, (4450 / 5184000) * (time * 86400 - 2592000) + 3550,
   time*86400 > 604800, (2550 / 1987200) * (time * 86400 - 604800) + 1000,
   time*86400 > 86400, (837 / 518400) * (time * 86400 - 86400) + 163,
   time*86400 > 3600, (155.5 / 82800) * (time * 86400 - 3600) + 7.5,
   time*86400 > 60, (7.375 / 3540) * (time * 86400 - 60) + 0.125,
   time*86400 > 1, (0.122917 / 59) * (time * 86400 - 1) + 0.002083,
   TRUE, 0
) / (1 + goldboxed_labs * 1.5%)))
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
| `LABS_LabLevel_Array` | `DVT_Laboratory!$A$3:$A$102` |
| `LABS_LabName_Array` | `DVT_Laboratory!$B$1:$MY$1` |
| `LABS_LabSearchStartPoint` | `DVT_Laboratory!$B$3` |
| `LC_HideOption` | `'Lab Calculator'!$E$1` |
| `LC_LabLvls_Array` | `'Lab Calculator'!$D$3:$D$124` |
| `LC_LabNamesOrder_Array` | `'Lab Calculator'!$A$3:$A$124` |
| `LC_LabTargets_Array` | `'Lab Calculator'!$R$3:$R$124` |
| `MS_LabDisc_LabVal` | `'Master Sheet'!$C$7` |
| `MS_LabNamesOrder_Array` | `EXPORT!$B$5:$B$235` |
| `MS_Labs_Array` | `EXPORT!$B$5:$E$235` |
