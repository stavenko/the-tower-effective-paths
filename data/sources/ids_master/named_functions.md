# Named functions / ranges — IDS_Master (v4.4.2)

Источник: defined names в xl/workbook.xml (185 LAMBDA, 212 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### AVG_WAVE_DURATION

```
LAMBDA(game_speed, wave_accelorator_stars, tournament_state, Sum(((9*(WD_Base_NormalWave_Length+((WD_Base_NormalWave_CD/(1+tournament_state))*(1-(VLOOKUP(wave_accelorator_stars,WD_SpeedManipulatingCards_Array,3))))))+(WD_Base_BossWave_Length+((WD_Base_BossWave_CD/(1+tournament_state))*(1-(VLOOKUP(wave_accelorator_stars,WD_SpeedManipulatingCards_Array,3))))))/10/VLOOKUP(game_speed,WD_Real_GameSpeed_Array,2)))
```

### BULLET_PER_SECOND

```
LAMBDA(attack_speed, -(0.00242)*pow(attack_speed,2)+0.53678*attack_speed+0.0815)
```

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

### CONTAINS

```
LAMBDA(cell, range, NOT(ISERROR(MATCH(cell,range,0))))
```

### DVT_BOT_COST

```
LAMBDA(bot_name, stat_name, level, IF(level="Lo", 0, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$I$1:$DV$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$I$2:$2, 0, BotShift):INDEX(DVT_Bot!$I$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$I$4:$40, 1 + level, BotShift + PropShift)
)))
```

### DVT_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, bot_level, IF(bot_level="Lo", 0, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$I$1:$DV$1, 0),
    PropShift, MATCH(bot_property, INDEX(DVT_Bot!$I$2:$2, 0, BotShift):INDEX(DVT_Bot!$I$2:$2, 0, BotShift+9), 0),
    SUM(INDEX(DVT_Bot!$I$4:$40, 1, BotShift + PropShift):INDEX(DVT_Bot!$I$4:$40, 1 + bot_level, BotShift + PropShift))
)))
```

### DVT_BOT_STAT

```
LAMBDA(bot_name, stat_name, level, IF(level="Lo", "Locked", LET(
    BotShift, MATCH(bot_name, DVT_Bot!$I$1:$DV$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$I$2:$2, 0, BotShift):INDEX(DVT_Bot!$I$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$I$4:$40, 1 + level, BotShift + PropShift - 1)
)))
```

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
    INDEX(DVT_Guardians!$G$4:$110, 1 + guardian_level, GuardianShift + PropShift))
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

### DVT_IDS

```
LAMBDA(id_name, vlookup(id_name,DVT_IDS!$J$3:$K$30,2,FALSE))
```

### DVT_LAB_UNLOCK_AT

```
LAMBDA(lab_name, "T" & DVT_LAB_UNLOCK_AT_TIER(lab_name
) & " " & DVT_LAB_UNLOCK_AT_WAVE(lab_name))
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

### DVT_UW_COST

```
LAMBDA(uw_name, uw_stat, uw_level, IF(uw_level="Lo", "Locked",
  LET(
    colStart, MATCH(uw_name, DVT_UWs!$L$1:$1, 0),
    LET(
      colOffset, MATCH(TRIM(uw_stat),
        INDEX(DVT_UWs!$L$2:$2, colStart):INDEX(DVT_UWs!$L$2:$2, colStart+7), 0),
      IF(ISNA(colOffset), "Stat not found",
        INDEX(DVT_UWs!$M$4:$100, uw_level + 1, colStart + colOffset - 1)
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
        INDEX(DVT_UWs!$L$4:$100, uw_level + 1, colStart + colOffset - 1)
      )
    )
  )
))
```

### DVT_VAULT_COST

```
LAMBDA(upgrade, level, LET(
  Row, MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$199,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$199,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  INDEX(
    DVT_VAULT!$D$2:$AAA$199,
    Row,
    Lvl
  )
))
```

### DVT_VAULT_CUMMULATED_COST

```
LAMBDA(upgrade, level, IF(level=0, 0, LET(
  Row, MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$199,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$199,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  SUM(
    INDEX(
      DVT_VAULT!$D$2:$AAA$199,
      Row,
      1
    ):
    INDEX(
      DVT_VAULT!$D$2:$AAA$199,
      Row,
      Lvl
    )
  )
)))
```

### DVT_VAULT_MAX_LEVEL

```
LAMBDA(upgrade, INDEX(
  DVT_VAULT!$B$2:$B$199,
  MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$199,
    0
  )
))
```

### DVT_VAULT_STAT

```
LAMBDA(upgrade, level, LET(
  Base, IF(upgrade="Ad Gem Stack",1,0),
  Increase, XLOOKUP(upgrade, DVT_VAULT!$A$1:$A$133,DVT_VAULT!$C$1:$C$133),

IF(ISLOGICAL(Increase), , Base + level * Increase)))
```

### DVT_WSP_VALUE

```
LAMBDA(ws_stat, ws_level, SWITCH(ws_stat,
  "Land Mine Damage", 1+0.06*ws_level,
  1+0.01*ws_level
))
```

### EP_CL_DPS

```
LAMBDA(cl_damage, cl_quant, cl_chance, multi_rapid_bounce, bullet_per_second, cl_damage*cl_quant*cl_chance
*multi_rapid_bounce*bullet_per_second)
```

### EP_DW_DPS

```
LAMBDA(hasdw, dwdamage, dwquantity, dwcooldown, dwdamageamp, IF(hasdw, DWDamage/DWCooldown* DwQuantity* (5+ dwDamageAmp*1.5), 0))
```

### EP_SLM_DPS

```
LAMBDA(sm_damage, sl_damage, sm_cooldown, sm_heat, sm_aoe, sm_heat * sm_aoe * sm_damage * sl_damage / sm_cooldown)
```

### EP_SL_FINAL_BONUS

```
LAMBDA(sl_coverage, sl_bonus, 1 + (sl_bonus-1) * sl_coverage)
```

### EP_SM_DPS

```
LAMBDA(sm_damage, sm_quant, sm_cooldown, sm_coverfire, sm_heat, sm_aoe, sm_heat * sm_aoe * (sm_damage * sm_quant / sm_cooldown + sm_coverfire))
```

### EP_UW_SL_COVERAGE

```
LAMBDA(sl_quant, sl_angle, MIN(100%, sl_quant * sl_angle / 360))
```

### EP_UW_SM_HEATUP

```
LAMBDA(missile_amp, hit_on_same_target, SUM(ARRAYFORMULA(missile_amp * (ROW(INDIRECT("1:"&hit_on_same_target))-1) + 1)) / hit_on_same_target)
```

### EP_UW_TOTAL_DAMAGE

```
LAMBDA(dw, cl, sm, slm, sl, ps, ilm, uw_damage_boost, st_uw_mastery, uw_crit_card, uw_damage_boost * ((DW+SM+CL+PS+ILM) * SL * st_uw_mastery + SLM) * uw_crit_card * st_uw_mastery)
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

### IDS_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, DVT_BOT_CUMMULATED_COST(bot_name, bot_property, LEFT(IDS_BOT_LEVEL(bot_name, bot_property),2)))
```

### IDS_BOT_OWN

```
LAMBDA(preset, bot_name, LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, '_IDS'!$AT$3:$AT, FALSE),
  line_offset, bot_offset,
  INDEX('_IDS'!$AW$4:$BE, line_offset, preset_index)
))
```

### IDS_BOT_PRESET_LEVEL

```
LAMBDA(bot_name, bot_property, preset, LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, '_IDS'!$AT$3:$AT, FALSE),
  stat_offset, MATCH(bot_property, INDEX('_IDS'!$AU$3:$AU, bot_offset):INDEX('_IDS'!$AU$3:$AU, bot_offset +4), FALSE),
  line_offset, bot_offset + stat_offset -1,
  INDEX('_IDS'!$AV$3:$BE, line_offset, preset_index)
))
```

### IDS_BOT_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$AV$2:$BE$2, '_IDS'!$AV$2:$BE$2<>""))
```

### IDS_BOT_SYNC

```
LAMBDA(preset, bot_name, LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, '_IDS'!$AT$3:$AT, FALSE),
  line_offset, bot_offset,
  INDEX('_IDS'!$AW$7:$BE, line_offset, preset_index)
))
```

### IDS_BOT_VALUE

```
LAMBDA(bot_name, bot_property, LET( off, (MATCH(bot_name, '_IDS'!$AT$2:$AT$22, 0) - 1), VLOOKUP(bot_property, OFFSET('_IDS'!$AU$2, off, 0, 4, 2), 2, FALSE) ))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, COUNTIF(IDS_CARD_PRESET(preset)
, card_name) > 0)
```

### IDS_CARD_LEVEL

```
LAMBDA(card_name, IF(VLOOKUP(card_name,'_IDS'!$AF$2:$AH$1000, 2, FALSE)="Locked", 1, VLOOKUP(card_name,'_IDS'!$AF$2:$AH$1000, 2, FALSE)))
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

### IDS_DISSONANT_BOOST

```
LAMBDA(dissonance_type, current_tier, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CO$2:$DQ$2, FALSE),

  DissonantPB, VLOOKUP(current_tier, '_IDS'!$CM$3:$DQ$26, 2 + DissonanceOffset, FALSE),
  DissonantPBs, INDEX('_IDS'!$CO$3:$DQ$3, DissonanceOffset):INDEX('_IDS'!$CO$26:$DQ$26, DissonanceOffset),

TTG_DISSONANT_DEFENSE_BOOST(DissonantPB, DissonantPBs)))
```

### IDS_DISSONANT_PB

```
LAMBDA(dissonance_type, tier, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CM$2:$CR$2, FALSE),

VLOOKUP(tier, '_IDS'!$CM$3:$CR$26, DissonanceOffset, FALSE)))
```

### IDS_DISSONANT_PBS

```
LAMBDA(dissonance_type, LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CO$2:$CR$2, FALSE),

INDEX('_IDS'!$CO$3:$CR$3, DissonanceOffset):INDEX('_IDS'!$CO$26:$CR$26, DissonanceOffset)))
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

### IDS_LAB_GODLBOXED_COUNT

```
LAMBDA(SUMPRODUCT(--('_IDS'!$B$2:$B='_IDS'!$D$2:$D),--('_IDS'!$D$2:$D<>"")))
```

### IDS_LAB_LEVEL

```
LAMBDA(lab_name, IFERROR(IF('_IDS'!$C$1="✅", VLOOKUP(lab_name, '_IDS'!$A$2:$B, 2, FALSE), 0), 0))
```

### IDS_LAB_MAX

```
LAMBDA(lab_name, VLOOKUP(lab_name, '_IDS'!$A$2:$D, 4, FALSE))
```

### IDS_LAB_TARGET

```
LAMBDA(lab_name, IFERROR(IF('_IDS'!$C$1="✅", VLOOKUP(lab_name, '_IDS'!$A$2:$C, 3, FALSE), ), ))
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
LAMBDA(IDS_PS_PLAYERDATA("Coin Multiplier"))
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
LAMBDA('_IDS'!$AP$3)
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
LAMBDA(substat_name, substat_rarity, formatted_text_option, IFNA(VLOOKUP(substat_name,DVT_MOD_SubStat_Value_Array,MATCH(substat_rarity,ARRAY_CONSTRAIN(DVT_MOD_SubStat_Value_Array,1,COLUMNS(DVT_MOD_SubStat_Value_Array)),0)+IF(formatted_text_option,1,0),0),))
```

### MS_SUBSTAT_VALID_ACTIVE

```
LAMBDA(substat_name, IFNA(Vlookup(substat_name,MS_Mod_Substats_Active_Valid,2,0),0))
```

### RELIC_STAT

```
LAMBDA(relic_name, IF(RelicValidation="✅", VLOOKUP(relic_name,'_IDS'!$A$1:$B,2,FALSE), 0))
```

### SHORTSCALE

```
LAMBDA(cell, ROUND(cell/XLOOKUP(cell,#REF!,#REF!,1,-1),3) & " " & XLOOKUP(cell,#REF!,#REF!,,-1))
```

### SHORTSCALES

```
LAMBDA(cell, ROUND(cell/XLOOKUP(cell,#REF!,#REF!,1,-1),3) & " " & XLOOKUP(cell,#REF!,#REF!,,-1) & "/s")
```

### STAT_CARD_ULTCRIT_DMG

```
LAMBDA(card_level, mastery_level, crit_factor, LET(
  CardValue, FLOOR((200 + card_level * 100) / 3) / 10000,
  CardMastery, mastery_level * 0.33%,
  1 + (CardValue + CardMastery) * (crit_factor - 1)
))
```

### STAT_UW_CL_FINAL_CH

```
LAMBDA(base, substat, (base+substat))
```

### STAT_UW_CL_FINAL_DMG

```
LAMBDA(base, substat, hasperk, (base+substat)*IF(HasPerk,2,1))
```

### STAT_UW_CL_FINAL_QTY

```
LAMBDA(base, substat, hasdc, (base+substat) + IF(HasDC,0.6,0))
```

### STAT_UW_DW_FINAL_CD

```
LAMBDA(base, substat, gcompreduction, (base+substat)*gcompreduction)
```

### STAT_UW_DW_FINAL_CD_MVN

```
LAMBDA(base, substat, gcompreduction, mvn, IF(ISNUMBER(mvn), mvn,(base+substat)*gcompreduction))
```

### STAT_UW_DW_FINAL_DMG

```
LAMBDA(base, substat, base+substat)
```

### STAT_UW_DW_FINAL_QTY

```
LAMBDA(base, substat, hasperk, base+substat+IF(hasperk,1,0))
```

### STAT_UW_SL_FINAL_ANGLE

```
LAMBDA(base, substat, (base+substat))
```

### STAT_UW_SL_FINAL_DMG

```
LAMBDA(base, sl_lightrange, substat, relic, vault, has_perk, (base+substat)*(1+relic)*(1+vault)*
IF(has_perk, 1.5, 1)*sl_lightrange)
```

### STAT_UW_SL_FINAL_LR

```
LAMBDA(sl_lightrange, dpm, 1+IF(ISNUMBER(sl_lightrange), sl_lightrange * (dpm-1), 0))
```

### STAT_UW_SM_FINAL_CD

```
LAMBDA(base, substat, gcompreduction, (base+substat)*gcompreduction)
```

### STAT_UW_SM_FINAL_CF

```
LAMBDA(sm_damage, cf_time, IF(ISNUMBER(cf_time), sm_damage * (1 / cf_time), 0))
```

### STAT_UW_SM_FINAL_DMG

```
LAMBDA(base, substat, (base+substat))
```

### STAT_UW_SM_FINAL_QTY

```
LAMBDA(base, substat, has_perk, (base+substat) + IF(has_perk, 4, 0))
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

### UNFORMAT_DATE

```
LAMBDA(date, LET(
  y,REGEXREPLACE(date," days,?"," days"),
  d,IFERROR(VALUE(REGEXEXTRACT(y,"(\d+) days")),0),
  h,IFERROR(VALUE(REGEXEXTRACT(y,"(\d+)h")),0),
  years,IFERROR(VALUE(REGEXEXTRACT(y,"(\d+) year")),0),
  years*365+d+h/24
))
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

### WSPCOST_SINGLE_ADJUSTED_CUMULATIVE

```
LAMBDA(name, level, SUM(INDEX(DVT_Workshop!$I$2:$Z$602, 1, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)):INDEX(DVT_Workshop!$I$2:$Z$602, level, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)))*(1-IDS_VAULT_LEVEL("Enhancements Discount")*2.5%))
```

### WS_DABS_CALC

```
LAMBDA(level, IF(level=0, 
    0,
    IF(level=1,
        0.5,
        0.0049 * (level - 1)^2.63 + 0.5 * (level - 1) + level * 0.5 
        + IF(level >= 300, 0.08 * (level - 299)^2.18, 0)
        + IF(level >= 1300, 0.1 * (level - 1299)^2.2, 0)
        + IF(level >= 1800, 0.12 * (level - 1799)^2.27, 0)
        + IF(level >= 2500, 0.14 * (level - 2499)^2.42, 0)
    )
) 
* IF(level < 15, 1, 
    IF(level < 30, 1.01, 
        IF(level < 50, 1.02, 
            IF(level < 70, 1.03, 
                IF(level < 90, 1.04, 
                    IF(level < 110, 1.05, 1.06)
                )
            )
        )
    )
))
```

### WS_DMG_CALC

```
LAMBDA(cell, 0.077 * cell^2 + 2.8 * cell + 3 +
IF(cell >= 1000, 0.08 * (cell - 999)^2.1, 0) +
IF(cell >= 1500, 0.09 * (cell - 1499)^2.12, 0) +
IF(cell >= 2000, 0.1 * (cell - 1999)^2.18, 0) +
IF(cell >= 2500, 0.1 * (cell - 2499)^2.25, 0) +
IF(cell >= 3000, 0.15 * (cell - 2999)^2.3, 0) +
IF(cell >= 3500, 0.2 * (cell - 3499)^2.33, 0) +
IF(cell >= 4000, 0.2 * (cell - 3999)^2.34, 0))
```

### WS_HP_CALC

```
LAMBDA(level, IF(level=0, 5, (0.077 * (level-1)^(2.72) + 5 * (level-1) + 10)) *
 IF(level>5000, (1.0015^(level-5000)), 1) *
 IF(level>=3, IF(level<15, 0.98, IF(level<30, 0.975, IF(level<50, 0.985, IF(level<75, 1, IF(level<100, 1.01, IF(level<130, 1.02, 1.03)))))), 1))
```

### WS_REGEN_CALC

```
LAMBDA(level, IF(level=0,
    (0.0045 * (level - 1)^2 + 0.004 * (level - 1) + level * 0.04),
    (0.0045 * (level - 1)^2.39 + 0.004 * (level - 1) + level * 0.04)
) 
+ IF(level >= 250, 0.02 * (level - 249)^2.25, 0)
+ IF(level >= 500, 0.02 * (level - 499)^2.85, 0)

* IF(level > 5000, (1.0024^(level - 5000)), 1))
```

### X_VS_KV

```
LAMBDA(key, keys, vals, IFERROR(XLOOKUP(key, keys, vals), 0))
```

### X_VS_LAB_LEVELS

```
LAMBDA(lab_names, IF(
    CMP_ID = "",
    "",
    MAP(
        lab_names,
        LAMBDA(lab_name,
            IF(
                lab_name = "",
                "",
                X_VS_KV(lab_name, '_VS_IDS'!$A$2:$A, '_VS_IDS'!$B$2:$B)
            )
        )
    )
))
```

### X_VS_PRESET

```
LAMBDA(key, keys, hdr, grid, preset, shift, IFERROR(XLOOKUP(key, keys, INDEX(grid, 0, MATCH(preset, hdr, 0) + shift)), 0))
```

### _IDS_READY

```
LAMBDA(true)
```

## Named ranges

| name | range |
|---|---|
| `AUW_BH_CD_ARRAY` | `'All UWs'!$BV$5:$BW$1000` |
| `AUW_BH_CD_CST` | `'All UWs'!$BW$5:$BW$1000` |
| `AUW_BH_CD_VAL` | `'All UWs'!$BV$5:$BV$1000` |
| `AUW_BH_CON_ARRAY` | `'All UWs'!$BX$5:$BY$1000` |
| `AUW_BH_CON_CST` | `'All UWs'!$BY$5:$BY$1000` |
| `AUW_BH_CON_VAL` | `'All UWs'!$BX$5:$BX$1000` |
| `AUW_BH_DUR_ARRAY` | `'All UWs'!$BT$5:$BU$1000` |
| `AUW_BH_DUR_CST` | `'All UWs'!$BU$5:$BU$1000` |
| `AUW_BH_DUR_VAL` | `'All UWs'!$BT$5:$BT$1000` |
| `AUW_BH_SIZE_ARRAY` | `'All UWs'!$BR$5:$BS$1000` |
| `AUW_BH_SIZE_CST` | `'All UWs'!$BS$5:$BS$1000` |
| `AUW_BH_SIZE_VAL` | `'All UWs'!$BR$5:$BR$1000` |
| `AUW_CF_CD_ARRAY` | `'All UWs'!$AL$5:$AM$1000` |
| `AUW_CF_CD_CST` | `'All UWs'!$AM$5:$AM$1000` |
| `AUW_CF_CD_VAL` | `'All UWs'!$AL$5:$AL$1000` |
| `AUW_CF_CL_ARRAY` | `'All UWs'!$AN$5:$AO$1000` |
| `AUW_CF_CL_CST` | `'All UWs'!$AO$5:$AO$1000` |
| `AUW_CF_CL_VAL` | `'All UWs'!$AN$5:$AN$1000` |
| `AUW_CF_DUR_ARRAY` | `'All UWs'!$AH$5:$AI$1000` |
| `AUW_CF_DUR_CST` | `'All UWs'!$AI$5:$AI$1000` |
| `AUW_CF_DUR_VAL` | `'All UWs'!$AH$5:$AH$1000` |
| `AUW_CF_SR_ARRAY` | `'All UWs'!$AJ$5:$AK$1000` |
| `AUW_CF_SR_CST` | `'All UWs'!$AK$5:$AK$1000` |
| `AUW_CF_SR_VAL` | `'All UWs'!$AJ$5:$AJ$1000` |
| `AUW_CL_Chance_ARRAY` | `'All UWs'!$K$5:$L$1000` |
| `AUW_CL_Chance_CST` | `'All UWs'!$L$5:$L$1000` |
| `AUW_CL_Chance_VAL` | `'All UWs'!$K$5:$K$1000` |
| `AUW_CL_DMG_ARRAY` | `'All UWs'!$G$5:$H$1000` |
| `AUW_CL_DMG_CST` | `'All UWs'!$H$5:$H$1000` |
| `AUW_CL_DMG_VAL` | `'All UWs'!$G$5:$G$1000` |
| `AUW_CL_QTY_ARRAY` | `'All UWs'!$I$5:$J$1000` |
| `AUW_CL_QTY_CST` | `'All UWs'!$J$5:$J$1000` |
| `AUW_CL_QTY_VAL` | `'All UWs'!$I$5:$I$1000` |
| `AUW_CL_SMITE_ARRAY` | `'All UWs'!$M$5:$N$1000` |
| `AUW_CL_SMITE_CST` | `'All UWs'!$N$5:$N$1000` |
| `AUW_CL_SMITE_VAL` | `'All UWs'!$M$5:$M$1000` |
| `AUW_DW_CD_ARRAY` | `'All UWs'!$AC$5:$AD$1000` |
| `AUW_DW_CD_CST` | `'All UWs'!$AD$5:$AD$1000` |
| `AUW_DW_CD_VAL` | `'All UWs'!$AC$5:$AC$1000` |
| `AUW_DW_DMG_ARRAY` | `'All UWs'!$Y$5:$Z$1000` |
| `AUW_DW_DMG_CST` | `'All UWs'!$Z$5:$Z$1000` |
| `AUW_DW_DMG_VAL` | `'All UWs'!$Y$5:$Y$1000` |
| `AUW_DW_KW_ARRAY` | `'All UWs'!$AE$5:$AF$1000` |
| `AUW_DW_KW_CST` | `'All UWs'!$AF$5:$AF$1000` |
| `AUW_DW_KW_VAL` | `'All UWs'!$AE$5:$AE$1000` |
| `AUW_DW_QTY_ARRAY` | `'All UWs'!$AA$5:$AB$1000` |
| `AUW_DW_QTY_CST` | `'All UWs'!$AB$5:$AB$1000` |
| `AUW_DW_QTY_VAL` | `'All UWs'!$AA$5:$AA$1000` |
| `AUW_GT_CD_ARRAY` | `'All UWs'!$BD$5:$BE$1000` |
| `AUW_GT_CD_CST` | `'All UWs'!$BE$5:$BE$1000` |
| `AUW_GT_CD_VAL` | `'All UWs'!$BD$5:$BD$1000` |
| `AUW_GT_DUR_ARRAY` | `'All UWs'!$BB$5:$BC$1000` |
| `AUW_GT_DUR_CST` | `'All UWs'!$BC$5:$BC$1000` |
| `AUW_GT_DUR_VAL` | `'All UWs'!$BB$5:$BB$1000` |
| `AUW_GT_GC_ARRAY` | `'All UWs'!$BF$5:$BG$1000` |
| `AUW_GT_GC_CST` | `'All UWs'!$BG$5:$BG$1000` |
| `AUW_GT_GC_VAL` | `'All UWs'!$BF$5:$BF$1000` |
| `AUW_GT_MULT_ARRAY` | `'All UWs'!$AZ$5:$BA$1000` |
| `AUW_GT_MULT_CST` | `'All UWs'!$BA$5:$BA$1000` |
| `AUW_GT_MULT_VAL` | `'All UWs'!$AZ$5:$AZ$1000` |
| `AUW_ILM_CD_ARRAY` | `'All UWs'!$AU$5:$AV$1000` |
| `AUW_ILM_CD_CST` | `'All UWs'!$AV$5:$AV$1000` |
| `AUW_ILM_CD_VAL` | `'All UWs'!$AU$5:$AU$1000` |
| `AUW_ILM_CM_ARRAY` | `'All UWs'!$AW$5:$AX$1000` |
| `AUW_ILM_CM_CST` | `'All UWs'!$AX$5:$AX$1000` |
| `AUW_ILM_CM_VAL` | `'All UWs'!$AW$5:$AW$1000` |
| `AUW_ILM_DMG_ARRAY` | `'All UWs'!$AQ$5:$AR$1000` |
| `AUW_ILM_DMG_CST` | `'All UWs'!$AR$5:$AR$1000` |
| `AUW_ILM_DMG_VAL` | `'All UWs'!$AQ$5:$AQ$1000` |
| `AUW_ILM_QTY_ARRAY` | `'All UWs'!$AS$5:$AT$1000` |
| `AUW_ILM_QTY_CST` | `'All UWs'!$AT$5:$AT$1000` |
| `AUW_ILM_QTY_VAL` | `'All UWs'!$AS$5:$AS$1000` |
| `AUW_PS_CD_ARRAY` | `'All UWs'!$BM$5:$BN$1000` |
| `AUW_PS_CD_CST` | `'All UWs'!$BN$5:$BN$1000` |
| `AUW_PS_CD_VAL` | `'All UWs'!$BM$5:$BM$1000` |
| `AUW_PS_DMG_ARRAY` | `'All UWs'!$BI$5:$BJ$1000` |
| `AUW_PS_DMG_CST` | `'All UWs'!$BJ$5:$BJ$1000` |
| `AUW_PS_DMG_VAL` | `'All UWs'!$BI$5:$BI$1000` |
| `AUW_PS_Duration_ARRAY` | `'All UWs'!$BK$5:$BL$1000` |
| `AUW_PS_Duration_CST` | `'All UWs'!$BL$5:$BL$1000` |
| `AUW_PS_Duration_VAL` | `'All UWs'!$BK$5:$BK$1000` |
| `AUW_PS_PLUS_ARRAY` | `'All UWs'!$BO$5:$BP$1000` |
| `AUW_PS_PLUS_CST` | `'All UWs'!$BP$5:$BP$1000` |
| `AUW_PS_PLUS_VAL` | `'All UWs'!$BO$5:$BO$1000` |
| `AUW_SL_ANGLE_ARRAY` | `'All UWs'!$CC$5:$CD$1000` |
| `AUW_SL_ANGLE_CST` | `'All UWs'!$CD$5:$CD$1000` |
| `AUW_SL_ANGLE_VAL` | `'All UWs'!$CC$5:$CC$1000` |
| `AUW_SL_DMG_ARRAY` | `'All UWs'!$CA$5:$CB$1000` |
| `AUW_SL_DMG_CST` | `'All UWs'!$CB$5:$CB$1000` |
| `AUW_SL_DMG_VAL` | `'All UWs'!$CA$5:$CA$1000` |
| `AUW_SL_LR_ARRAY` | `'All UWs'!$CG$5:$CH$1000` |
| `AUW_SL_LR_CST` | `'All UWs'!$CH$5:$CH$1000` |
| `AUW_SL_LR_VAL` | `'All UWs'!$CG$5:$CG$1000` |
| `AUW_SL_QTY_ARRAY` | `'All UWs'!$CE$5:$CF$1000` |
| `AUW_SL_QTY_CST` | `'All UWs'!$CF$5:$CF$1000` |
| `AUW_SL_QTY_VAL` | `'All UWs'!$CE$5:$CE$1000` |
| `AUW_SM_CD_ARRAY` | `'All UWs'!$T$5:$U$1000` |
| `AUW_SM_CD_CST` | `'All UWs'!$U$5:$U$1000` |
| `AUW_SM_CD_VAL` | `'All UWs'!$T$5:$T$1000` |
| `AUW_SM_CF_ARRAY` | `'All UWs'!$V$5:$W$1000` |
| `AUW_SM_CF_CST` | `'All UWs'!$W$5:$W$1000` |
| `AUW_SM_CF_VAL` | `'All UWs'!$V$5:$V$1000` |
| `AUW_SM_DMG_ARRAY` | `'All UWs'!$P$5:$Q$1000` |
| `AUW_SM_DMG_CST` | `'All UWs'!$Q$5:$Q$1000` |
| `AUW_SM_DMG_VAL` | `'All UWs'!$P$5:$P$1000` |
| `AUW_SM_QTY_ARRAY` | `'All UWs'!$R$5:$S$1000` |
| `AUW_SM_QTY_CST` | `'All UWs'!$S$5:$S$1000` |
| `AUW_SM_QTY_VAL` | `'All UWs'!$R$5:$R$1000` |
| `CMP_ID` | `Compare!$G$3` |
| `DVT_BOT_UG_AB_BONUS` | `DVT_Bot!$BD$3:$BD$1000` |
| `DVT_BOT_UG_AB_CD` | `DVT_Bot!$BC$3:$BC$1000` |
| `DVT_BOT_UG_AB_DUR` | `DVT_Bot!$BB$3:$BB$1000` |
| `DVT_BOT_UG_AB_ECHOINGSHOT` | `DVT_Bot!$BF$3:$BF$1000` |
| `DVT_BOT_UG_AB_RANGE` | `DVT_Bot!$BE$3:$BE$1000` |
| `DVT_BOT_UG_BB_BONUS` | `DVT_Bot!$BU$3:$BU$1000` |
| `DVT_BOT_UG_BB_CD` | `DVT_Bot!$BT$3:$BT$1000` |
| `DVT_BOT_UG_BB_DUR` | `DVT_Bot!$BS$3:$BS$1000` |
| `DVT_BOT_UG_BB_MAXIMUMPOWER` | `DVT_Bot!$BW$3:$BW$1000` |
| `DVT_BOT_UG_BB_RANGE` | `DVT_Bot!$BV$3:$BV$1000` |
| `DVT_BOT_UG_FB_CD` | `DVT_Bot!$D$3:$D$1000` |
| `DVT_BOT_UG_FB_DMG` | `DVT_Bot!$E$3:$E$1000` |
| `DVT_BOT_UG_FB_DMGR` | `DVT_Bot!$C$3:$C$1000` |
| `DVT_BOT_UG_FB_RANGE` | `DVT_Bot!$F$3:$F$1000` |
| `DVT_BOT_UG_FB_WILDFIRE` | `DVT_Bot!$G$3:$G$1000` |
| `DVT_BOT_UG_GB_BONUS` | `DVT_Bot!$AM$3:$AM$1000` |
| `DVT_BOT_UG_GB_BONUSCELL` | `DVT_Bot!$AO$3:$AO$1000` |
| `DVT_BOT_UG_GB_CD` | `DVT_Bot!$AL$3:$AL$1000` |
| `DVT_BOT_UG_GB_DUR` | `DVT_Bot!$AK$3:$AK$1000` |
| `DVT_BOT_UG_GB_RANGE` | `DVT_Bot!$AN$3:$AN$1000` |
| `DVT_BOT_UG_TB_CD` | `DVT_Bot!$U$3:$U$1000` |
| `DVT_BOT_UG_TB_DUR` | `DVT_Bot!$T$3:$T$1000` |
| `DVT_BOT_UG_TB_LINGER` | `DVT_Bot!$V$3:$V$1000` |
| `DVT_BOT_UG_TB_RANGE` | `DVT_Bot!$W$3:$W$1000` |
| `DVT_BOT_UG_TB_TITANSHOCK` | `DVT_Bot!$X$3:$X$1000` |
| `DVT_GAR_UG_AL_COO` | `DVT_Guardians!$P$3:$P$1000` |
| `DVT_GAR_UG_AL_COO` | `DVT_Guardians!$R$3:$R$1000` |
| `DVT_GAR_UG_AL_MAX` | `DVT_Guardians!$O$3:$O$1000` |
| `DVT_GAR_UG_AL_MAX` | `DVT_Guardians!$Q$3:$Q$1000` |
| `DVT_GAR_UG_AL_REC` | `DVT_Guardians!$N$3:$N$1000` |
| `DVT_GAR_UG_AL_REC` | `DVT_Guardians!$P$3:$P$1000` |
| `DVT_GAR_UG_AT_COO` | `DVT_Guardians!$D$3:$D$1000` |
| `DVT_GAR_UG_AT_COO` | `DVT_Guardians!$F$3:$F$1000` |
| `DVT_GAR_UG_AT_PER` | `DVT_Guardians!$C$3:$C$1000` |
| `DVT_GAR_UG_AT_PER` | `DVT_Guardians!$E$3:$E$1000` |
| `DVT_GAR_UG_AT_TAR` | `DVT_Guardians!$E$3:$E$1000` |
| `DVT_GAR_UG_AT_TAR` | `DVT_Guardians!$G$3:$G$1000` |
| `DVT_GAR_UG_BO_COO` | `DVT_Guardians!$AB$3:$AB$1000` |
| `DVT_GAR_UG_BO_COO` | `DVT_Guardians!$Z$3:$Z$1000` |
| `DVT_GAR_UG_BO_MUL` | `DVT_Guardians!$AA$3:$AA$1000` |
| `DVT_GAR_UG_BO_MUL` | `DVT_Guardians!$Y$3:$Y$1000` |
| `DVT_GAR_UG_BO_TAR` | `DVT_Guardians!$AA$3:$AA$1000` |
| `DVT_GAR_UG_BO_TAR` | `DVT_Guardians!$AC$3:$AC$1000` |
| `DVT_GAR_UG_FE_COO` | `DVT_Guardians!$AJ$3:$AJ$1000` |
| `DVT_GAR_UG_FE_COO` | `DVT_Guardians!$AL$3:$AL$1000` |
| `DVT_GAR_UG_FE_DOU` | `DVT_Guardians!$AL$3:$AL$1000` |
| `DVT_GAR_UG_FE_DOU` | `DVT_Guardians!$AN$3:$AN$1000` |
| `DVT_GAR_UG_FE_FIN` | `DVT_Guardians!$AK$3:$AK$1000` |
| `DVT_GAR_UG_FE_FIN` | `DVT_Guardians!$AM$3:$AM$1000` |
| `DVT_GAR_UG_SC_COO` | `DVT_Guardians!$BF$3:$BF$1000` |
| `DVT_GAR_UG_SC_COO` | `DVT_Guardians!$BH$3:$BH$1000` |
| `DVT_GAR_UG_SC_DUR` | `DVT_Guardians!$BH$3:$BH$1000` |
| `DVT_GAR_UG_SC_DUR` | `DVT_Guardians!$BJ$3:$BJ$1000` |
| `DVT_GAR_UG_SC_RAN` | `DVT_Guardians!$BG$3:$BG$1000` |
| `DVT_GAR_UG_SC_RAN` | `DVT_Guardians!$BI$3:$BI$1000` |
| `DVT_GAR_UG_SU_CAS` | `DVT_Guardians!$AW$3:$AW$1000` |
| `DVT_GAR_UG_SU_CAS` | `DVT_Guardians!$AY$3:$AY$1000` |
| `DVT_GAR_UG_SU_COO` | `DVT_Guardians!$AU$3:$AU$1000` |
| `DVT_GAR_UG_SU_COO` | `DVT_Guardians!$AW$3:$AW$1000` |
| `DVT_GAR_UG_SU_DUR` | `DVT_Guardians!$AV$3:$AV$1000` |
| `DVT_GAR_UG_SU_DUR` | `DVT_Guardians!$AX$3:$AX$1000` |
| `DVT_UW_UG_BH_C` | `DVT_UWs!$DD$3:$DD$1000` |
| `DVT_UW_UG_BH_CD` | `DVT_UWs!$DC$3:$DC$1000` |
| `DVT_UW_UG_BH_DU` | `DVT_UWs!$DB$3:$DB$1000` |
| `DVT_UW_UG_BH_SZ` | `DVT_UWs!$DA$3:$DA$1000` |
| `DVT_UW_UG_CF_CD` | `DVT_UWs!$AY$3:$AY$1000` |
| `DVT_UW_UG_CF_CL` | `DVT_UWs!$AZ$3:$AZ$1000` |
| `DVT_UW_UG_CF_DU` | `DVT_UWs!$AW$3:$AW$1000` |
| `DVT_UW_UG_CF_SP` | `DVT_UWs!$AX$3:$AX$1000` |
| `DVT_UW_UG_CL_CH` | `DVT_UWs!$I$3:$I$1000` |
| `DVT_UW_UG_CL_DMG` | `DVT_UWs!$G$3:$G$1000` |
| `DVT_UW_UG_CL_QNT` | `DVT_UWs!$H$3:$H$1000` |
| `DVT_UW_UG_CL_SM` | `DVT_UWs!$J$3:$J$1000` |
| `DVT_UW_UG_DW_CD` | `DVT_UWs!$AK$3:$AK$1000` |
| `DVT_UW_UG_DW_DMG` | `DVT_UWs!$AI$3:$AI$1000` |
| `DVT_UW_UG_DW_KW` | `DVT_UWs!$AL$3:$AL$1000` |
| `DVT_UW_UG_DW_QNT` | `DVT_UWs!$AJ$3:$AJ$1000` |
| `DVT_UW_UG_GT_CD` | `DVT_UWs!$CA$3:$CA$1000` |
| `DVT_UW_UG_GT_DU` | `DVT_UWs!$BZ$3:$BZ$1000` |
| `DVT_UW_UG_GT_GC` | `DVT_UWs!$CB$3:$CB$1000` |
| `DVT_UW_UG_GT_M` | `DVT_UWs!$BY$3:$BY$1000` |
| `DVT_UW_UG_ILM_CD` | `DVT_UWs!$BM$3:$BM$1000` |
| `DVT_UW_UG_ILM_CM` | `DVT_UWs!$BN$3:$BN$1000` |
| `DVT_UW_UG_ILM_DMG` | `DVT_UWs!$BK$3:$BK$1000` |
| `DVT_UW_UG_ILM_QNT` | `DVT_UWs!$BL$3:$BL$1000` |
| `DVT_UW_UG_PS_CH` | `DVT_UWs!$CO$3:$CO$1000` |
| `DVT_UW_UG_PS_DC` | `DVT_UWs!$CP$3:$CP$1000` |
| `DVT_UW_UG_PS_DMG` | `DVT_UWs!$CM$3:$CM$1000` |
| `DVT_UW_UG_PS_DU` | `DVT_UWs!$CN$3:$CN$1000` |
| `DVT_UW_UG_SL_AN` | `DVT_UWs!$DP$3:$DP$1000` |
| `DVT_UW_UG_SL_LR` | `DVT_UWs!$DR$3:$DR$1000` |
| `DVT_UW_UG_SL_MU` | `DVT_UWs!$DO$3:$DO$1000` |
| `DVT_UW_UG_SL_QNT` | `DVT_UWs!$DQ$3:$DQ$1000` |
| `DVT_UW_UG_SM_CD` | `DVT_UWs!$W$3:$W$1000` |
| `DVT_UW_UG_SM_CF` | `DVT_UWs!$X$3:$X$1000` |
| `DVT_UW_UG_SM_DMG` | `DVT_UWs!$U$3:$U$1000` |
| `DVT_UW_UG_SM_QNT` | `DVT_UWs!$V$3:$V$1000` |
| `IDS_UW_ID` | `IDS!$E$11` |
| `IDS_UW_OK` | `IDS!$F$11` |
| `MS2_CMP` | `Compare!$G$3` |
| `MS_LabNamesOrder_Array` | `#REF!` |
| `MS_Labs_Array` | `#REF!` |
| `PC_CMP` | `Compare!$G$3` |
