# Named functions / ranges — Workshop (Wv3.4.0)

Источник: defined names в xl/workbook.xml (78 LAMBDA, 2 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### DVT_VAULT_STAT

```
LAMBDA(upgrade, IF(upgrade="Ad Gem Stack",1,0)+
IDS_VAULT_LEVEL(upgrade)*XLOOKUP(upgrade,DVT_VAULT!$A$1:$A$131,DVT_VAULT!$C$1:$C$131))
```

### DVT_WSP_COST

```
LAMBDA(ws_stat, ws_level, OFFSET(DVT_Workshop!$I$2,
  ws_level, MATCH(SUBSTITUTE(ws_stat, " +", ""), DVT_Workshop!$I$1:$Z$1, 0)-1,
  1, 1))
```

### DVT_WSP_VALUE

```
LAMBDA(ws_stat, ws_level, SWITCH(ws_stat,
  "Land Mine Damage", 1+0.06*ws_level,
  1+0.01*ws_level
))
```

### DVT_WS_VALUE

```
LAMBDA(ws_stat, ws_level, LET(
  WsOffset, MATCH(ws_stat, DVT_Workshop!$B$1:$G$1, 0),

  IFS(
    ISNUMBER(WsOffset), OFFSET(DVT_Workshop!$B$2, ws_level, WsOffset-1, 1, 1),
    TRUE, SWITCH(ws_stat,
      "Attack Speed", 1+0.05*ws_level,
      "Critical Chance", 1%+(1%* ws_level),
      "Critical Factor", 1.2+(0.1*ws_level),
      "Range", 30+(0.5*ws_level),
      "Multishot Chance", 0.5%*ws_level,
      "Multishot Targets", 2+ws_level,
      "Rapid Fire Chance", 0.4%*ws_level,
      "Rapid Fire Duration", 0.6+0.05*ws_level,
      "Bounce Shot Chance", 0.8%*ws_level,
      "Bounce Shot Targets", 1+ws_level,
      "Bounce Shot Range", "",
      "Super Critical Chance", 0.2%*ws_level,
      "Super Critical Mult", 1.2+(0.1*ws_level),
      "Rend Armor Chance", 0.5%+0.1%*ws_level,
      "Rend Armor Mult", 0.001+0.001*ws_level,
      "Defense %", 0.5%*ws_level,
      "Thorn Damage", 1%*ws_level,
      "Knockback Chance", 1%*ws_level,
      "Knockback Force", 0.4+0.15*ws_level,
      "Orb Speed", 0.4+0.15*ws_level,
      "Orbs", ws_level,
      "Shockwave Size", 0.6+0.05*ws_level,
      "Shockwave Frequency", 17-0.15*ws_level,
      "Land Mine Chance", 12%+6%*ws_level,
      "Land Mine Damage", 100+10*ws_level,
      "Land Mine Radius", 0.5+0.02*ws_level,
      "Death Defy", 0.4%*ws_level,
      "Wall Health", 20%+0.1%*ws_level,
      "Wall Rebuild", 1200%-1%*ws_level,
      "Cash Bonus", 1+0.01%*ws_level,
      "Cash / Wave", 4*ws_level,
      "Coin / Kill Bonus", 1+0.01%*ws_level,
      "Coin / Wave", 1+ws_level,
      "Free Attack Upgrade", 0.5%*ws_level,
      "Free Defense Upgrade", 0.5%*ws_level,
      "Free Utility Upgrade", 0.5%*ws_level,
      "Interest / Wave", 0.06%*ws_level,
      "Recovery Amount", 0.14%+0.004%*ws_level,
      "Max Recovery", 1.5+0.03*ws_level,
      "Package Chance", 6%+0.4%*ws_level,
      "Enemy Attack Level Skip", 0.5%+0.5%*ws_level,
      "Enemy Health Level Skip", 0.5%+0.5%*ws_level,
      0
    )
  )
))
```

### FORMAT_NUMBER

```
LAMBDA(cell, IFS(cell>=1E+33,ROUND(cell/1E+33,2)&" D", cell>=1E+30,ROUND(cell/1E+30,2)&" N", cell>=1E+27,ROUND(cell/1E+27,2)&" O", cell>=1E+24,ROUND(cell/1E+24,2)&" S", cell>=1E+21,ROUND(cell/1E+21,2)&" s", cell>=1000000000000000000,ROUND(cell/1000000000000000000,2)&" Q", cell>1000000000000000,ROUND(cell/1000000000000000,2)&" q", cell>=1000000000000,ROUND(cell/1000000000000,2)&" T",cell>=1000000000,ROUND(cell/1000000000,2)&" B", cell>=1000000,ROUND(cell/1000000,2)&" M", cell>=1000,ROUND(cell/1000,2)&" K",1,cell))
```

### FORMAT_TIME

```
LAMBDA(duration, IF(duration,int(duration)&"d "&if(hour(mod(duration,1))<10,CHAR(8194),)&hour(mod(duration,1))&"h "&if(minute(mod(duration,1))<10,CHAR(8194),)&minute(mod(duration,1))&"m",))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, COUNTIF(IDS_CARD_PRESET(preset)
, card_name) > 0)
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
LAMBDA(preset, OFFSET('_IDS'!$AI$3, 0, MATCH(preset, '_IDS'!$AI$2:$AM$2, 0)-1, 28, 1))
```

### IDS_CARD_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$AI$2:$AM$2, '_IDS'!$AI$2:$AM$2<>""))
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

### WSPATTACK_TOTAL_COINS_INVESTED

```
LAMBDA(LET(
  DMGPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage", 'Master Sheet'!$R$3+1
),
  RAMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Rend Armor", 'Master Sheet'!$R$4+1
),
  CFPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Critical Factor", 'Master Sheet'!$R$5+1
),
  DPMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage/Meter", 'Master Sheet'!$R$6+1
),
  SCMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Super Crit Mult", 'Master Sheet'!$R$7+1
),
  ASPDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Attack Speed", 'Master Sheet'!$R$8+1
),

SUM(DMGPlus, RAMPlus, CFPlus, DPMPlus, SCMPlus, ASPDPlus)))
```

### WSPATTACK_TOTAL_COINS_INVESTED_PRESETS

```
LAMBDA(preset_name, LET(
  PresetNameArray, 'Master Sheet'!$R$1:$W$1,
  EnhancementLevelArray, 'Master Sheet'!$R$3:$W$21,
  DMGPlus,  WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage",          INDEX(EnhancementLevelArray,1,MATCH(preset_name,PresetNameArray,0))+1),
  RAMPlus,  WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Rend Armor",      INDEX(EnhancementLevelArray,2,MATCH(preset_name,PresetNameArray,0))+1),
  CFPlus,   WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Critical Factor", INDEX(EnhancementLevelArray,3,MATCH(preset_name,PresetNameArray,0))+1),
  DPMPlus,  WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage/Meter",    INDEX(EnhancementLevelArray,4,MATCH(preset_name,PresetNameArray,0))+1),
  SCMPlus,  WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Super Crit Mult", INDEX(EnhancementLevelArray,5,MATCH(preset_name,PresetNameArray,0))+1),
  ASPDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Attack Speed",    INDEX(EnhancementLevelArray,6,MATCH(preset_name,PresetNameArray,0))+1),

SUM(DMGPlus, RAMPlus, CFPlus, DPMPlus, SCMPlus, ASPDPlus)))
```

### WSPCOST_SINGLE_ADJUSTED

```
LAMBDA(name, level, INDEX(
DVT_Workshop!$I$3:$Z$602, 
level, 
MATCH(
  name,
  DVT_Workshop!$I$1:$Z$1, 0))*(1-IDS_VAULT_LEVEL("Enhancements Discount")*2.5%))
```

### WSPCOST_SINGLE_ADJUSTED_CUMULATIVE

```
LAMBDA(name, level, SUM(INDEX(DVT_Workshop!$I$2:$Z$602, 1, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)):INDEX(DVT_Workshop!$I$2:$Z$602, level, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)))*(1-IDS_VAULT_LEVEL("Enhancements Discount")*2.5%))
```

### WSPDEFENSE_TOTAL_COINS_INVESTED

```
LAMBDA(LET(
  HPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health", 'Master Sheet'!$R$9+1
),
  HPRegenPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health Regen", 'Master Sheet'!$R$10+1
),
  DABSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Defense Absolute", 'Master Sheet'!$R$11+1
),
  LMDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Land Mine Damage", 'Master Sheet'!$R$12+1
),
  WallPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Wall Health", 'Master Sheet'!$R$13+1
),
  OrbPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Orb Size", 'Master Sheet'!$R$14+1
),

SUM(HPPlus, HPRegenPlus, DABSPlus, LMDPlus, WallPlus, OrbPlus)))
```

### WSPDEFENSE_TOTAL_COINS_INVESTED_PRESETS

```
LAMBDA(preset_name, LET(
  PresetNameArray, 'Master Sheet'!$R$1:$W$1,
  EnhancementLevelArray, 'Master Sheet'!$R$3:$W$21,
  HPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health", INDEX(EnhancementLevelArray,7,MATCH(preset_name,PresetNameArray,0))+1),
  HPRegenPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health Regen", INDEX(EnhancementLevelArray,8,MATCH(preset_name,PresetNameArray,0))+1),
  DABSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Defense Absolute", INDEX(EnhancementLevelArray,9,MATCH(preset_name,PresetNameArray,0))+1),
  LMDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Land Mine Damage", INDEX(EnhancementLevelArray,10,MATCH(preset_name,PresetNameArray,0))+1),
  WallPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Wall Health", INDEX(EnhancementLevelArray,11,MATCH(preset_name,PresetNameArray,0))+1),
  OrbPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Orb Size", INDEX(EnhancementLevelArray,12,MATCH(preset_name,PresetNameArray,0))+1),

SUM(HPPlus, HPRegenPlus, DABSPlus, LMDPlus, WallPlus, OrbPlus)))
```

### WSPUTILITY_TOTAL_COINS_INVESTED

```
LAMBDA(LET(
  CashPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cash Bonus", 'Master Sheet'!$R$15+1),
  CoinPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Coin Bonus", 'Master Sheet'!$R$16+1),
  CPKPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cells / Kill Bonus", 'Master Sheet'!$R$17+1
),
  FUPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Free Upgrades", 'Master Sheet'!$R$18+1
),
  RPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Recovery Package", 'Master Sheet'!$R$19+1
),
  ELSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Enemy Level Skips", 'Master Sheet'!$R$20+1
),

SUM(CashPlus, CoinPlus, CPKPlus, FUPlus, RPPlus, ELSPlus)))
```

### WSPUTILITY_TOTAL_COINS_INVESTED_PRESETS

```
LAMBDA(preset_name, LET(
  PresetNameArray, 'Master Sheet'!$R$1:$W$1,
  EnhancementLevelArray, 'Master Sheet'!$R$3:$W$21,
  CashPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cash Bonus", INDEX(EnhancementLevelArray,13,MATCH(preset_name,PresetNameArray,0))+1),
  CoinPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Coin Bonus", INDEX(EnhancementLevelArray,14,MATCH(preset_name,PresetNameArray,0))+1),
  CPKPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cells / Kill Bonus", INDEX(EnhancementLevelArray,15,MATCH(preset_name,PresetNameArray,0))+1),
  FUPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Free Upgrades", INDEX(EnhancementLevelArray,16,MATCH(preset_name,PresetNameArray,0))+1),
  RPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Recovery Package", INDEX(EnhancementLevelArray,17,MATCH(preset_name,PresetNameArray,0))+1),
  ELSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Enemy Level Skips", INDEX(EnhancementLevelArray,18,MATCH(preset_name,PresetNameArray,0))+1),

SUM(CashPlus, CoinPlus, CPKPlus, FUPlus, RPPlus, ELSPlus)))
```

### _IDS_READY

```
LAMBDA(TRUE)
```

## Named ranges

| name | range |
|---|---|
| `RelicID` | `IDS!$E$9` |
| `RelicValidation` | `IDS!$F$7` |
