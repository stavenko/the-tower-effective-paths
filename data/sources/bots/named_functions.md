# Named functions / ranges — Bots (Bv3.4.0)

Источник: defined names в xl/workbook.xml (123 LAMBDA, 25 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### BOT_RANGE_COVERAGE

```
LAMBDA(tower_range, bot_range, LET(
  Rt, tower_range,
  Rb, TTG_BOT_RANGE(tower_range, bot_range),
  Rm, 1.3 * Rt,
  N, 200,
  Step, Rm / N,

  SUM(
    MAP(
      SEQUENCE(N),
      LAMBDA(i,
        LET(
          d, (i-0.5) * Step,
          inter, IFS(
            d>=Rt+Rb, 0,
            d<=ABS(Rt-Rb), PI()*MIN(Rt,Rb)^2,
            TRUE, Rt^2*ACOS((d^2+Rt^2-Rb^2)/(2*d*Rt))
              + Rb^2*ACOS((d^2+Rb^2-Rt^2)/(2*d*Rb))
              -0.5*SQRT((-d+Rt+Rb)*(d+Rt-Rb)*(d-Rt+Rb)*(d+Rt+Rb))
          ),
          inter * (2*d / Rm^2) * Step
        )
      )
    )
  ) / (PI()*Rt^2)
))
```

### BULLET_PER_SECOND

```
LAMBDA(attack_speed, -(0.00242)*pow(attack_speed,2)+0.53678*attack_speed+0.0815)
```

### CONTAINS

```
LAMBDA(cell, range, NOT(ISERROR(MATCH(cell,range,0))))
```

### DVT_BOT_COST

```
LAMBDA(bot_name, stat_name, level, IF(level="Lo", 0, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$K$1:$CJ$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$K$2:$2, 0, BotShift):INDEX(DVT_Bot!$K$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$K$4:$40, 1 + level, BotShift + PropShift)
)))
```

### DVT_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, bot_level, IF(bot_level="Lo", 0, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$K$1:$CJ$1, 0),
    PropShift, MATCH(bot_property, INDEX(DVT_Bot!$K$2:$2, 0, BotShift):INDEX(DVT_Bot!$K$2:$2, 0, BotShift+9), 0),
    SUM(INDEX(DVT_Bot!$K$4:$40, 1, BotShift + PropShift):INDEX(DVT_Bot!$K$4:$40, 1 + bot_level, BotShift + PropShift))
)))
```

### DVT_BOT_STAT

```
LAMBDA(bot_name, stat_name, level, IF(level="Lo", "Locked", LET(
    BotShift, MATCH(bot_name, DVT_Bot!$K$1:$CJ$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$K$2:$2, 0, BotShift):INDEX(DVT_Bot!$K$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$K$4:$40, 1 + level, BotShift + PropShift - 1)
)))
```

### DVT_BOT_UNLOCK_COST

```
LAMBDA(bot_count, VLOOKUP(bot_count, DVT_Bot!$B$4:$C, 2, FALSE))
```

### DVT_BOT_UNLOCK_CUMULATED_COST

```
LAMBDA(bot_count, SUM(DVT_Bot!$C$4:INDEX(DVT_Bot!$C$4:$C, bot_count+1)))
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
LAMBDA(cell, IFS(cell>=1E+33,ROUND(cell/1E+33,2)&" D", cell>=1E+30,ROUND(cell/1E+30,2)&" N", cell>=1E+27,ROUND(cell/1E+27,2)&" O", cell>=1E+24,ROUND(cell/1E+24,2)&" S", cell>=1E+21,ROUND(cell/1E+21,2)&" s", cell>=1000000000000000000,ROUND(cell/1000000000000000000,2)&" Q", cell>1000000000000000,ROUND(cell/1000000000000000,2)&" q", cell>=1000000000000,ROUND(cell/1000000000000,2)&" T",cell>=1000000000,ROUND(cell/1000000000,2)&" B", cell>=1000000,ROUND(cell/1000000,2)&" M", cell>=1000,ROUND(cell/1000,2)&" K",1,cell))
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

### IDS_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, DVT_BOT_CUMMULATED_COST(bot_name, bot_property, LEFT(IDS_BOT_LEVEL(bot_name, bot_property),2)))
```

### IDS_BOT_LEVEL

```
LAMBDA(preset, bot_name, bot_property, LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, '_IDS'!$AT$3:$AT, FALSE),
  stat_offset, MATCH(bot_property, INDEX('_IDS'!$AU$3:$AU, bot_offset):INDEX('_IDS'!$AU$3:$AU, bot_offset +4), FALSE),
  line_offset, bot_offset + stat_offset -1,
  INDEX('_IDS'!$AV$3:$BE, line_offset, preset_index)
))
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
LAMBDA(bot_name, bot_property, LET(
  off, (MATCH(bot_name, '_IDS'!$AT$2:$AT$17, 0) - 1),
  VLOOKUP(bot_property, OFFSET('_IDS'!$AU$2, off, 0, 4, 2), 2, FALSE)
))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, IF(_IDS_READY(),
COUNTIF(IDS_CARD_PRESET(preset), card_name) > 0,
"Loading..."))
```

### IDS_CARD_LEVEL

```
LAMBDA(card_name, IF(VLOOKUP(card_name,'_IDS'!$AF$2:$AH$31, 2, FALSE)="Locked", 1, VLOOKUP(card_name,'_IDS'!$AF$2:$AH$31, 2, FALSE)))
```

### IDS_CARD_MASTERY

```
LAMBDA(card_name, VLOOKUP(card_name,'_IDS'!$AF$2:$AH$31, 3, FALSE))
```

### IDS_CARD_PRESET

```
LAMBDA(preset, IF(_IDS_READY(), XLOOKUP(preset, '_IDS'!$AI$2:$AM$2, '_IDS'!$AI$3:$AM$30), "Loading..."))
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
LAMBDA(IF(_IDS_READY(), '_IDS'!$BH$2, "Loading..."))
```

### IDS_MOD_CANNON_ASSIST_MULT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BG$4, "Loading..."))
```

### IDS_MOD_CANNON_ASSIST_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BG$9:$BG$25, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0), 1), "Loading..."))
```

### IDS_MOD_CANNON_ASSIST_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_CANNON_ASSIST_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_CANNON_ASSIST_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BF$27:$BI,
  level, IDS_MOD_CANNON_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
```

### IDS_MOD_CANNON_ASSIST_SUBSTAT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BG$5, "Loading..."))
```

### IDS_MOD_CANNON_BONUS

```
LAMBDA(name, IF(_IDS_READY(), IF(name<>"", XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BH$29:$BH$229), 1), "Loading..."))
```

### IDS_MOD_CANNON_LEVEL

```
LAMBDA(name, IF(_IDS_READY(), IF(name<>"", XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BG$29:$BG$229), 1), "Loading..."))
```

### IDS_MOD_CANNON_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BG$8:$BL$24, MATCH(preset, '_IDS'!$BF$7:$BF$23, 0), 1), "Loading..."))
```

### IDS_MOD_CANNON_RARITY

```
LAMBDA(name, IF(_IDS_READY(), IFERROR(XLOOKUP(name, '_IDS'!$BF$27:$BF$227, '_IDS'!$BF$29:$BF$229), ""), "Loading..."))
```

### IDS_MOD_CANNON_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_CANNON_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_CANNON_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BF$27:$BI,
  level, IDS_MOD_CANNON_LEVEL(name), IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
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
LAMBDA(preset, INDEX('_IDS'!$BQ$9:$BQ$25, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0)))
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
LAMBDA(preset, INDEX('_IDS'!$BQ$8:$BQ$24, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0)))
```

### IDS_MOD_GENERATOR_RARITY

```
LAMBDA(name, IFERROR(INDEX('_IDS'!$BP$29:$BP, MATCH(name, '_IDS'!$BP$27:$BP, 0))))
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
LAMBDA(name, level, mods, IF(_IDS_READY(),
IFERROR(LET(
  relRow, MATCH(name, INDEX(mods, , 1), 0),
  maxSubs, IFS( level>=241, 8, level>=201, 7, level>=161, 6, level>=141, 5, level>=101, 4, level>=41, 3, TRUE, 2 ),
  startRow, relRow + 4,
  endRow, startRow + maxSubs - 1,
  (INDEX(mods, startRow, 1):INDEX(mods, endRow, 4)
)),),
"Loading..."))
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
LAMBDA(lab_name, lab_level, XLOOKUP(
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
) / LAB_SPEED_TOTAL())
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

### TTG_BOT_RANGE

```
LAMBDA(tower_range, bot_range, LET(
  MinRange, 30,
  MaxRange, 120,
  MinScale, 0.7,
  MaxScale, 1.3,
  Rangestat, MIN(tower_range, 120), 
  ILerp, (RangeStat - MinRange) / (MaxRange - MinRange),
  Lerp, (MaxScale - MinScale) * ILerp,
  (Lerp + MinScale) * bot_range
))
```

### TTG_RANGE

```
LAMBDA(range, LET(
  Cap, MIN(Range, 220),
  Overflow, MAX(Cap - 80, 0),
  OverflowRatio, ROUND(Overflow / (220-80), 4),
  Discount, ROUND(OverflowRatio * 16%, 4),
  RangeScalar, 1-Discount,
  Range * RangeScalar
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

### _IDS_READY

```
LAMBDA(OR(TRUE, IDS!$D$7))
```

## Named ranges

| name | range |
|---|---|
| `DVT_BOT_UG_AB_BONUS` | `DVT_Bot!$BF$3:$BF$77` |
| `DVT_BOT_UG_AB_CD` | `DVT_Bot!$BE$3:$BE$77` |
| `DVT_BOT_UG_AB_DUR` | `DVT_Bot!$BD$3:$BD$77` |
| `DVT_BOT_UG_AB_ECHOINGSHOT` | `DVT_Bot!$BH$3:$BH$77` |
| `DVT_BOT_UG_AB_RANGE` | `DVT_Bot!$BG$3:$BG$77` |
| `DVT_BOT_UG_BB_BONUS` | `DVT_Bot!$BW$3:$BW$77` |
| `DVT_BOT_UG_BB_CD` | `DVT_Bot!$BV$3:$BV$77` |
| `DVT_BOT_UG_BB_DUR` | `DVT_Bot!$BU$3:$BU$77` |
| `DVT_BOT_UG_BB_MAXIMUMPOWER` | `DVT_Bot!$BY$3:$BY$77` |
| `DVT_BOT_UG_BB_RANGE` | `DVT_Bot!$BX$3:$BX$77` |
| `DVT_BOT_UG_FB_CD` | `DVT_Bot!$F$3:$F$77` |
| `DVT_BOT_UG_FB_DMG` | `DVT_Bot!$G$3:$G$77` |
| `DVT_BOT_UG_FB_DMGR` | `DVT_Bot!$E$3:$E$77` |
| `DVT_BOT_UG_FB_RANGE` | `DVT_Bot!$H$3:$H$77` |
| `DVT_BOT_UG_FB_WILDFIRE` | `DVT_Bot!$I$3:$I$77` |
| `DVT_BOT_UG_GB_BONUS` | `DVT_Bot!$AO$3:$AO$77` |
| `DVT_BOT_UG_GB_BONUSCELL` | `DVT_Bot!$AQ$3:$AQ$77` |
| `DVT_BOT_UG_GB_CD` | `DVT_Bot!$AN$3:$AN$77` |
| `DVT_BOT_UG_GB_DUR` | `DVT_Bot!$AM$3:$AM$77` |
| `DVT_BOT_UG_GB_RANGE` | `DVT_Bot!$AP$3:$AP$77` |
| `DVT_BOT_UG_TB_CD` | `DVT_Bot!$W$3:$W$77` |
| `DVT_BOT_UG_TB_DUR` | `DVT_Bot!$V$3:$V$77` |
| `DVT_BOT_UG_TB_LINGER` | `DVT_Bot!$X$3:$X$77` |
| `DVT_BOT_UG_TB_RANGE` | `DVT_Bot!$Y$3:$Y$77` |
| `DVT_BOT_UG_TB_TITANSHOCK` | `DVT_Bot!$Z$3:$Z$77` |
