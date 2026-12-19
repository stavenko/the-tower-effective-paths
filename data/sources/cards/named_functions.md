# Named functions / ranges — Cards (Cv3.2.3)

Источник: defined names в xl/workbook.xml (123 LAMBDA, 14 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### DVT_GUARDIAN_COST

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$I$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift+5), 0),
    INDEX(DVT_Guardians!$I$4:$110, 1 + guardian_level, GuardianShift + PropShift)
)))
```

### DVT_GUARDIAN_CUMULATED_COST

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$I$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift+5), 0),
    SUM(INDEX(DVT_Guardians!$I$4:$110, 1, GuardianShift + PropShift):
    INDEX(DVT_Guardians!$I$4:$110, 1 + guardian_level, GuardianShift + PropShift))
)))
```

### DVT_GUARDIAN_STAT

```
LAMBDA(guardian_name, guardian_stat, guardian_level, IFERROR(LET(
    GuardianShift, MATCH(guardian_name, DVT_Guardians!$I$1:$1, 0),
    PropShift, MATCH(guardian_stat, INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift):INDEX(DVT_Guardians!$I$2:$2, 0, GuardianShift+5), 0),
    INDEX(DVT_Guardians!$I$4:$110, 1 + guardian_level, GuardianShift + PropShift - 1)
)))
```

### DVT_GUARDIAN_UNLOCK_COST

```
LAMBDA(chip_count, VLOOKUP(chip_count, DVT_Guardians!$B$4:$C, 2, FALSE))
```

### DVT_GUARDIAN_UNLOCK_CUMULATED_COST

```
LAMBDA(chip_count, SUM(DVT_Guardians!$C$4:INDEX(DVT_Guardians!$C$4:$C, chip_count+1)))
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
LAMBDA(level, SUM(ARRAYFORMULA(DVT_MODULE_COINS_COST(ROW(INDIRECT("1:"&level))))))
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
LAMBDA(level, SUM(ARRAYFORMULA(DVT_MODULE_SHARDS_COST(ROW(INDIRECT("1:"&level))))))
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
LAMBDA(tier, VLOOKUP(tier, DVT_PlayerAndStuff!$E$3:$H$26, 2, FALSE))
```

### DVT_PS_DAILYM_SHARDS

```
LAMBDA(tier, VLOOKUP(tier, DVT_PlayerAndStuff!$E$3:$H$26, 3, FALSE))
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

### DVT_VAULT_MAX_LEVEL

```
LAMBDA(upgrade, INDEX(
  DVT_VAULT!$B$2:$B$198,
  MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$198,
    0
  )
))
```

### DVT_VAULT_STAT

```
LAMBDA(upgrade, IF(upgrade="Ad Gem Stack",1,0)+
IDS_VAULT_LEVEL(upgrade)*XLOOKUP(upgrade,DVT_VAULT!$A$1:$A$131,DVT_VAULT!$C$1:$C$131))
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

### IDS_BOT_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$AV$2:$BE$2, '_IDS'!$AV$2:$BE$2<>""))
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
LAMBDA(card_name, IF(VLOOKUP(card_name,'_IDS'!$AF$2:$AH, 2, FALSE)="Locked", 1, VLOOKUP(card_name,'_IDS'!$AF$2:$AH, 2, FALSE)))
```

### IDS_CARD_MASTERY

```
LAMBDA(card_name, VLOOKUP(card_name,'_IDS'!$AF$2:$AH, 3, FALSE))
```

### IDS_CARD_PRESET

```
LAMBDA(preset, OFFSET('_IDS'!$AI$3, 0, MATCH(preset, '_IDS'!$AI$2:$AM$2, 0)-1, 28, 1))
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
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  VLOOKUP(guardian_stat, OFFSET('_IDS'!$CA$2, off, 0, 4, 3), 3, FALSE)
))
```

### IDS_GUARDIAN_OWN

```
LAMBDA(guardian_name, IFERROR(LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0) - 1),
  OFFSET('_IDS'!$BY$4, off, 0, 1, 1)
), FALSE))
```

### IDS_GUARDIAN_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CC$2:$CL$2, '_IDS'!$CC$2:$CL$2<>""))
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

### IDS_MOD_GENERATOR_SUBSTATS

```
LAMBDA(name, IFERROR(OFFSET('_IDS'!$BP$31, MATCH(name, '_IDS'!$BP$27:$BP, 0)-1, 0, 8, 4)))
```

### IDS_MOD_PRESET_NAMES

```
LAMBDA({'_IDS'!$BF$7,'_IDS'!$BF$11,'_IDS'!$BF$15,'_IDS'!$BF$19,'_IDS'!$BF$23})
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
LAMBDA('_IDS'!$CV$14)
```

### IDS_PS_FARMING_TIER

```
LAMBDA('_IDS'!$CV$4)
```

### IDS_PS_HIGHEST_TIER

```
LAMBDA(IFERROR(INDEX(FILTER('_IDS'!$CM$3:$CM,'_IDS'!$CN$3:$CN<>0),ROWS(FILTER('_IDS'!$CM$3:$CM,'_IDS'!$CN$3:$CN<>0))), "Tier 1"))
```

### IDS_PS_PERK_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CW$2:$DA$2, '_IDS'!$CW$2:$DA$2<>""))
```

### IDS_PS_TIER_PB

```
LAMBDA(tiername, VLOOKUP(TierName, '_IDS'!$CM$3:$CR, 2))
```

### IDS_RELIC_STAT

```
LAMBDA(relic_stat, IFERROR(IF('_IDS'!$AP$1="✅", VLOOKUP(relic_stat,'_IDS'!$AN$2:$AO,2,FALSE), 0), 0))
```

### IDS_THEMES_BOOST

```
LAMBDA('_IDS'!$BE$2)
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

### IDS_VAULT_LEVEL

```
LAMBDA(upgrade, IF(_IDS_READY(),
XLOOKUP(upgrade, '_IDS'!$AQ$2:$AQ, '_IDS'!$AR$2:$AR),
"Loading..."))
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

### IDS_WS_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$G$2:$O$2, '_IDS'!$G$2:$O$2<>""))
```

### LABCOST_SINGLE_ADJUSTED

```
LAMBDA(lab_name, lab_level, XLOOKUP(
    MAX(1, lab_level+1), 
    SEQUENCE(101, 1, 0, 1), 
    INDEX(
        #REF!, 
        0, 
        MATCH(lab_name, #REF!, 0)
    ), 
    "N/F", 
    0, 
    1
) * (1-LAB_COIN_DISCOUNT()))
```

### LABDURATION_SINGLE_ADJUSTED

```
LAMBDA(lab_name, lab_level, LET(
  Labspeed, IF(lab_name ="Labs Speed", 1+#REF!, LAB_SPEED_TOTAL()),
XLOOKUP(
    lab_level, 
    SEQUENCE(100, 1, 1, 1), 
    INDEX(
        #REF!, 
        0, 
        MATCH(lab_name, #REF!, 0)
    ), 
    "N/F", 
    0, 
    1
) / Labspeed))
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
LAMBDA(#REF!*0.003)
```

### LAB_SPEED_TOTAL

```
LAMBDA((1+(#REF!*0.02))*(1+#REF!))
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

### _IDS_READY

```
LAMBDA(TRUE)
```

## Named ranges

| name | range |
|---|---|
| `LABS_LabLevel_Array` | `#REF!` |
| `LABS_LabName_Array` | `#REF!` |
| `LABS_LabSearchStartPoint` | `#REF!` |
| `LC_HideOption` | `#REF!` |
| `LC_LabLvls_Array` | `#REF!` |
| `LC_LabNamesOrder_Array` | `#REF!` |
| `LC_LabTargets_Array` | `#REF!` |
| `MS_LabDisc_LabVal` | `#REF!` |
| `MS_LabNamesOrder_Array` | `EXPORT!$B$5:$B$35` |
| `MS_Labs_Array` | `EXPORT!$B$5:$D$35` |
| `RelicID` | `#REF!` |
| `RelicID` | `IDS!$E$9` |
| `RelicValidation` | `#REF!` |
| `RelicValidation` | `IDS!$F$7` |
