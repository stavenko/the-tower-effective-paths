# Named Functions / Defined Names — Копия Effective Paths v5.13.03

Total defined names: 341; LAMBDA functions: 277; plain named ranges/values: 64

Macros/scripts: no xl/vbaProject.bin or other script parts in the xlsx (Apps Script is never exported to xlsx).

## Sheet formulas: _xludf. references (functions unknown to Excel export)

- DUMMYFUNCTION: 4830 — Google wraps Sheets-only formulas (IMPORTRANGE, FILTER, ARRAYFORMULA, SPARKLINE, REGEXMATCH...). Inner formulas only use built-ins plus defined names; no Apps Script custom functions found.

## Custom-looking function names called in formulas but with NO definedName body

- DVT_BOT_CUMMULATED_COST — truly missing: called only inside IDS_BOT_CUMMULATED_COST body, no definition (dangling; DVT_BOT_COST exists)
- MOD — built-in Excel/Sheets function, not custom
- MODULEMULTIPLIER — false positive: local LET-lambda `moduleMultiplier` inside 580 formulas on sheet "eDamage Stone"

## Plain named ranges

| Name | Scope | Ref |
|---|---|---|
| DVT_GAR_UG_AL_COO | sheet 23 | `DVT_Guardians!$P$3:$P$1000` |
| DVT_GAR_UG_AL_MAX | sheet 23 | `DVT_Guardians!$O$3:$O$1000` |
| DVT_GAR_UG_AL_REC | sheet 23 | `DVT_Guardians!$N$3:$N$1000` |
| DVT_GAR_UG_AT_COO | sheet 23 | `DVT_Guardians!$D$3:$D$1000` |
| DVT_GAR_UG_AT_PER | sheet 23 | `DVT_Guardians!$C$3:$C$1000` |
| DVT_GAR_UG_AT_TAR | sheet 23 | `DVT_Guardians!$E$3:$E$1000` |
| DVT_GAR_UG_BO_COO | sheet 23 | `DVT_Guardians!$Z$3:$Z$1000` |
| DVT_GAR_UG_BO_MUL | sheet 23 | `DVT_Guardians!$Y$3:$Y$1000` |
| DVT_GAR_UG_BO_TAR | sheet 23 | `DVT_Guardians!$AA$3:$AA$1000` |
| DVT_GAR_UG_FE_COO | sheet 23 | `DVT_Guardians!$AJ$3:$AJ$1000` |
| DVT_GAR_UG_FE_DOU | sheet 23 | `DVT_Guardians!$AL$3:$AL$1000` |
| DVT_GAR_UG_FE_FIN | sheet 23 | `DVT_Guardians!$AK$3:$AK$1000` |
| DVT_GAR_UG_SU_CAS | sheet 23 | `DVT_Guardians!$AW$3:$AW$1000` |
| DVT_GAR_UG_SU_COO | sheet 23 | `DVT_Guardians!$AU$3:$AU$1000` |
| DVT_GAR_UG_SU_DUR | sheet 23 | `DVT_Guardians!$AV$3:$AV$1000` |
| DVT_Mod_Base_Rarity | workbook | `DVT_Modules!$P$4:$P$19` |
| DVT_UW_DW_DMG | sheet 25 | `DVT_UWs!$AN$3:$AN$33` |
| DVT_UW_UG_BH_C | sheet 25 | `DVT_UWs!$DD$3:$DD$49` |
| DVT_UW_UG_BH_CD | sheet 25 | `DVT_UWs!$DC$3:$DC$49` |
| DVT_UW_UG_BH_DU | sheet 25 | `DVT_UWs!$DB$3:$DB$49` |
| DVT_UW_UG_BH_SZ | sheet 25 | `DVT_UWs!$DA$3:$DA$49` |
| DVT_UW_UG_CF_CD | sheet 25 | `DVT_UWs!$AY$3:$AY$49` |
| DVT_UW_UG_CF_CL | sheet 25 | `DVT_UWs!$AZ$3:$AZ$49` |
| DVT_UW_UG_CF_DU | sheet 25 | `DVT_UWs!$AW$3:$AW$49` |
| DVT_UW_UG_CF_SP | sheet 25 | `DVT_UWs!$AX$3:$AX$49` |
| DVT_UW_UG_CL_CH | sheet 25 | `DVT_UWs!$I$3:$I$49` |
| DVT_UW_UG_CL_DMG | sheet 25 | `DVT_UWs!$G$3:$G$49` |
| DVT_UW_UG_CL_QNT | sheet 25 | `DVT_UWs!$H$3:$H$49` |
| DVT_UW_UG_CL_SM | sheet 25 | `DVT_UWs!$J$3:$J$49` |
| DVT_UW_UG_DW_CD | sheet 25 | `DVT_UWs!$AK$3:$AK$49` |
| DVT_UW_UG_DW_DMG | sheet 25 | `DVT_UWs!$AI$3:$AI$49` |
| DVT_UW_UG_DW_KW | sheet 25 | `DVT_UWs!$AL$3:$AL$49` |
| DVT_UW_UG_DW_QNT | sheet 25 | `DVT_UWs!$AJ$3:$AJ$49` |
| DVT_UW_UG_GT_CD | sheet 25 | `DVT_UWs!$CA$3:$CA$49` |
| DVT_UW_UG_GT_DU | sheet 25 | `DVT_UWs!$BZ$3:$BZ$49` |
| DVT_UW_UG_GT_GC | sheet 25 | `DVT_UWs!$CB$3:$CB$49` |
| DVT_UW_UG_GT_M | sheet 25 | `DVT_UWs!$BY$3:$BY$49` |
| DVT_UW_UG_ILM_CD | sheet 25 | `DVT_UWs!$BM$3:$BM$49` |
| DVT_UW_UG_ILM_CM | sheet 25 | `DVT_UWs!$BN$3:$BN$49` |
| DVT_UW_UG_ILM_DMG | sheet 25 | `DVT_UWs!$BK$3:$BK$49` |
| DVT_UW_UG_ILM_QNT | sheet 25 | `DVT_UWs!$BL$3:$BL$49` |
| DVT_UW_UG_PS_CH | sheet 25 | `DVT_UWs!$CO$3:$CO$49` |
| DVT_UW_UG_PS_DC | sheet 25 | `DVT_UWs!$CP$3:$CP$49` |
| DVT_UW_UG_PS_DMG | sheet 25 | `DVT_UWs!$CM$3:$CM$49` |
| DVT_UW_UG_PS_DU | sheet 25 | `DVT_UWs!$CN$3:$CN$49` |
| DVT_UW_UG_SL_AN | sheet 25 | `DVT_UWs!$DP$3:$DP$65` |
| DVT_UW_UG_SL_LR | sheet 25 | `DVT_UWs!$DR$3:$DR$49` |
| DVT_UW_UG_SL_MU | sheet 25 | `DVT_UWs!$DO$3:$DO$49` |
| DVT_UW_UG_SL_QNT | sheet 25 | `DVT_UWs!$DQ$3:$DQ$49` |
| DVT_UW_UG_SM_CD | sheet 25 | `DVT_UWs!$W$4:$W$49` |
| DVT_UW_UG_SM_CF | sheet 25 | `DVT_UWs!$X$3:$X$49` |
| DVT_UW_UG_SM_DMG | sheet 25 | `DVT_UWs!$U$4:$U$49` |
| DVT_UW_UG_SM_QNT | sheet 25 | `DVT_UWs!$V$4:$V$49` |
| EPD_TARGET_MODE | workbook | `eDamage!$AX$46` |
| LABS_LabLevel_Array | sheet 21 | `DVT_Laboratory!$A$3:$A$102` |
| LABS_LabName_Array | sheet 21 | `DVT_Laboratory!$B$1:$LW$1` |
| LABS_LabSearchStartPoint | sheet 21 | `DVT_Laboratory!$B$3` |
| MOD_ARMOR_INCREASE_ARRAY | workbook | `DVT_Modules!$C$21:$C$30` |
| MOD_BASE_STAT_ARRAY | workbook | `DVT_Modules!$A$3:$E$17` |
| MOD_CANNON_INCREASE_ARRAY | workbook | `DVT_Modules!$B$21:$B$30` |
| MOD_CORE_INCREASE_ARRAY | workbook | `DVT_Modules!$E$21:$E$30` |
| MOD_GENERATOR_INCREASE_ARRAY | workbook | `DVT_Modules!$D$21:$D$30` |
| MOD_STEPS_INCREASE | workbook | `DVT_Modules!$A$21:$A$30` |
| MOD_STEPS_INCREASE_NEXT | workbook | `DVT_Modules!$A$22:$A$31` |

## LAMBDA functions

### BULLET_PER_SECOND

```
LAMBDA(attack_speed, LET(
  s, MAX(attack_speed, 0),
  K, {0,1,2,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10,11,12,13,14,15,16},
  R, {1,1,0.96,0.93,0.9,0.87,0.84,0.81,0.79,0.77,0.75,0.73,0.71,0.69,0.67,0.65,0.63,0.61,0.58,0.56,0.54,0.53,0.52,0.51,0.505},
  B, ARRAYFORMULA(K*R),
  IF(s>=42, s*0.375,
    IF(s>=16,
      LET(
        k, INT(s),
        fzero, k*(0.505-0.005*(k-16)),
        fone, (k+1)*(0.505-0.005*(k-15)),
        fzero + (s-k)*(fone-fzero)),
      LET(
        xzero, XLOOKUP(s, K, K, , -1),
        xone,  XLOOKUP(s, K, K, , 1),
        yzero, XLOOKUP(s, K, B, , -1),
        yone,  XLOOKUP(s, K, B, , 1),
        IF(xone=xzero, yzero,
           yzero + (s-xzero)*(yone-yzero)/(xone-xzero)))))))
```

### BULLET_PER_SECOND_ORIGINAL

```
LAMBDA(attack_speed, LET(
  r, IF(attack_speed>=42, 0.375,
     IF(attack_speed>=16, 0.505-0.005*INT(attack_speed-16),
        XLOOKUP(attack_speed,
          {0,2,2.5,3,3.5,4,4.5,5,5.5,6,6.5,7,7.5,8,8.5,9,9.5,10,11,12,13,14,15},
          {1,0.96,0.93,0.9,0.87,0.84,0.81,0.79,0.77,0.75,0.73,0.71,0.69,0.67,0.65,0.63,0.61,0.58,0.56,0.54,0.53,0.52,0.51},
          , -1))),
attack_speed*r))
```

### CONTAINS

```
LAMBDA(cell, range, NOT(ISERROR(MATCH(cell,range,0))))
```

### DVT_BOT_COST

```
LAMBDA(bot_name, stat_name, level, IF(level="Lo", 0, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$I$1:$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$I$2:$2, 0, BotShift):INDEX(DVT_Bot!$I$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$I$4:$40, 1 + level, BotShift + PropShift)
)))
```

### DVT_BOT_STAT

```
LAMBDA(bot_name, stat_name, level, LET(
    BotShift, MATCH(bot_name, DVT_Bot!$I$1:$1, 0),
    PropShift, MATCH(stat_name, INDEX(DVT_Bot!$I$2:$2, 0, BotShift):INDEX(DVT_Bot!$I$2:$2, 0, BotShift+9), 0),
    INDEX(DVT_Bot!$I$4:$40, 1 + level, BotShift + PropShift - 1)
))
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
    DVT_VAULT!$A$2:$A$100,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$100,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  INDEX(
    DVT_VAULT!$C$2:$ZZ$100,
    Row,
    Lvl
  )
))
```

### DVT_VAULT_CUMMULATED_COST

```
LAMBDA(upgrade, level, LET(
  Row, MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$100,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$100,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  SUM(
    INDEX(
      DVT_VAULT!$C$2:$ZZ$100,
      Row,
      1
    ):
    INDEX(
      DVT_VAULT!$C$2:$ZZ$100,
      Row,
      Lvl
    )
  )
))
```

### DVT_VAULT_MAX_LEVEL

```
LAMBDA(upgrade, INDEX(
  DVT_VAULT!$B$2:$B$100,
  MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$100,
    0
  )
))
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
    ISNUMBER(WsOffset), INDEX(DVT_Workshop!$B$2:$G, ws_level+1, WsOffset),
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

### EPC_BHCB

```
LAMBDA(lab_lvl, kill_pct, ((1+0.5*lab_lvl)-1)*kill_pct+1)
```

### EPC_BHCD

```
LAMBDA(has_bh, stone_lvl, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 200-10*stone_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,

IF(has_bh, STONE+SUBSTAT, 0)))
```

### EPC_BHD

```
LAMBDA(stone_lvl, has_perk, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 15+stone_lvl,
  PERK, IF(has_perk, 12, 0),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,

STONE+PERK+SUBSTAT))
```

### EPC_CARD_COINS

```
LAMBDA(has_card, card_val, has_mastery, mastery_lvl, IF(has_card, card_val*IF(has_mastery, 1+0.03*(1+mastery_lvl), 1), 1))
```

### EPC_CARD_EOM

```
LAMBDA(has_eom, mastery_lvl, hit_pct, IF(has_eom, 1+0.04*(1+mastery_lvl)*MIN(1, hit_pct), 1))
```

### EPC_CARD_WS

```
LAMBDA(skip, has_ws, card_lvl, has_mastery, mastery_lvl, LET(
  offset, IF(has_ws,
    IF(has_mastery, 9+mastery_lvl, 1+card_lvl)
  ,1),

  XLOOKUP(
    skip,
    EP_HELPER!$A$2:$A$15,
    INDEX(EP_HELPER!$B$2:$S$15, ,offset))
))
```

### EPC_CPK

```
LAMBDA(ws_val, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, has_perk, spb_lvl, has_cto, ito_lvl, vault_lvl, LET(
  WS, ws_val,
  LAB, 1+0.02*lab_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  WSE, (1+0.01*wse_lvl)^2,
  PERK, IF(has_perk, (1+0.15*5)*(1+0.01*spb_lvl), 1),
  CTO, IF(has_cto, 1.8*(1+0.01*ito_lvl), 1),
  VAULT, 1+vault_lvl*5%,

(WS*LAB+SUBSTAT)*WSE*PERK*CTO*VAULT))
```

### EPC_DWCB

```
LAMBDA(lab_lvl, 1.5+0.05*lab_lvl)
```

### EPC_FUP

```
LAMBDA(ws_val, has_card, card_val, has_perk, spb_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, relic_pct, vault_lvl, LET(
  WS, ws_val,
  CARD, IF(has_card, card_val, 0),
  PERK, IF(has_perk, 5%*5*(1+1%*spb_lvl), 0),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  WSE, 1+0.01*wse_lvl,
  RELIC, 1+relic_pct,
  VAULT, 1+vault_lvl*5%,

(WS+CARD+PERK+SUBSTAT)*WSE*RELIC*VAULT))
```

### EPC_GCOMP

```
LAMBDA(ws_val, lab_lvl, has_card, card_val, stone_sac, lab_sac, prim_sub, ass_sub, pab_lvl, boss_wave, gcomp_val, wave_dur, LET(
  WS, ws_val,
  LAB, 0.2%*lab_lvl,
  CARD, IF(has_card, card_val, 0),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
    RPC, WS+LAB+CARD+SUBSTAT,

  RPCB, IF(pab_lvl=1, (RPC*(boss_wave-1)+1)/boss_wave, RPC),

  PTG, -IF(gcomp_val=0, 0, (gcomp_val)*RPCB),

1-PTG/(wave_dur+PTG)))
```

### EPC_GTB

```
LAMBDA(stone_lvl, lab_lvl, has_perk, stone_sac, lab_sac, prim_sub, ass_sub, vault_lvl, LET(
  STONE, 5+0.8*stone_lvl,
  LAB, 0.15*lab_lvl,
  PERK, IF(has_perk, 1.5, 1),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  VAULT, 1+vault_lvl*1%,

(STONE+LAB)*PERK+SUBSTAT*VAULT))
```

### EPC_GTCD

```
LAMBDA(has_gt, stone_lvl, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 300-10*stone_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,

IF(has_gt, STONE+SUBSTAT, 0)))
```

### EPC_GTD

```
LAMBDA(stone_lvl, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 15+stone_lvl,
  LAB, lab_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,

STONE+LAB+SUBSTAT))
```

### EPC_GTGC

```
LAMBDA(has_gc, stone_lvl, kps, gtd, IF(has_gc, POW(1+0.03%*(1+stone_lvl), kps*gtd), 1))
```

### EPC_LAB_DISCOUNT

```
LAMBDA(lab_level, LET(
  labCost, LAMBDA(x, IF(x="", 0, EP_LAB_TOTAL_COST(
    IF(REGEXMATCH(x, "Mastery"), "Card Mastery", x),
    x
  ))),
  SWITCH('eEcon Discount'!$J$3,
    "All Labs", SUM(MAP(DVT_Laboratory_Unlock!$A$2:$A, labCost)),
    "Main Researches", SUM(MAP(DVT_Laboratory_Unlock!$A$2:$A$23, labCost)),
    "Attack", SUM(MAP(DVT_Laboratory_Unlock!$A$24:$A$32, labCost)),
    "Defense", SUM(MAP(DVT_Laboratory_Unlock!$A$33:$A$48, labCost)),
    "Utility", SUM(MAP(DVT_Laboratory_Unlock!$A$49:$A$60, labCost)),
    "Ultimate Weapons", SUM(MAP(DVT_Laboratory_Unlock!$A$61:$A$99, labCost)),
    "Cards", SUM(MAP(DVT_Laboratory_Unlock!$A$100:$A$108, labCost))+SUM(MAP(DVT_Laboratory_Unlock!$A$180:$A$211, labCost)),
    "Perks", SUM(MAP(DVT_Laboratory_Unlock!$A$109:$A$117, labCost)),
    "Bots", SUM(MAP(DVT_Laboratory_Unlock!$A$118:$A$127, labCost)),
    "Enemies", SUM(MAP(DVT_Laboratory_Unlock!$A$128:$A$155, labCost)),
    "Modules", SUM(MAP(DVT_Laboratory_Unlock!$A$156:$A$175, labCost)),
    "Battle Condition", SUM(MAP(DVT_Laboratory_Unlock!$A$212:$A$231, labCost)),
  0)*(1-(lab_level)*0.3%)
))
```

### EPC_MOD_DISCOUNT

```
LAMBDA(preset, lab_level, LET(
  PCanN, IDS_MOD_CANNON_NAME(preset),
  PCanL, IDS_MOD_CANNON_LEVEL(PCanN),
    PCanC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, PCanL)),
  ACanL, IDS_MOD_CANNON_ASSIST_LEVEL(),
    ACanC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, ACanL)),

  PGenN, IDS_MOD_GENERATOR_NAME(preset),
  PGenL, IDS_MOD_GENERATOR_LEVEL(PGenN),
    PGenC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, PGenL)),
  AGenL, IDS_MOD_GENERATOR_ASSIST_LEVEL(),
    AGenC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, AGenL)),

  PArmN, IDS_MOD_ARMOR_NAME(preset),
  PArmL, IDS_MOD_ARMOR_LEVEL(PArmN),
    PArmC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, PArmL)),
  AArmL, IDS_MOD_ARMOR_ASSIST_LEVEL(),
    AArmC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, AArmL)),

  PCoreN, IDS_MOD_CORE_NAME(preset),
  PCoreL, IDS_MOD_CORE_LEVEL(PCoreN),
    PCoreC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, PCoreL)),
  ACoreL, IDS_MOD_CORE_ASSIST_LEVEL(),
    ACoreC, SUM(INDEX(DVT_Modules!$N$4:$N, 1):INDEX(DVT_Modules!$N$4:$N, ACoreL)),

SUM(PCanC, ACanC, PGenC, AGenC, PArmC, AArmC, PCoreC, ACoreC)*(1-(lab_level)*1%)))
```

### EPC_MVN

```
LAMBDA(mvn, assmvn, gtcd, bhcd, dwcd, uwcount, LET(
  PMOD, mvn,
  AMOD, assmvn,

  CD, SUM(gtcd, bhcd, dwcd)/uwcount+IF(PMOD<>0, mvn, assmvn),

IF(PMOD+AMOD<>0, IF(MOD(CD, 1)=0.5, IF(MOD(FLOOR(CD), 2)=0, FLOOR(CD), CEILING(CD)), ROUND(CD)), 0)))
```

### EPC_SLA

```
LAMBDA(stone_lvl, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 30+stone_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  EnemyMinSize, 4,

STONE + SUBSTAT + EnemyMinSize))
```

### EPC_SLCB

```
LAMBDA(lab_lvl, 1+0.1*lab_lvl)
```

### EPC_SLQ

```
LAMBDA(stone_lvl, 1+stone_lvl)
```

### EPC_SYNC

```
LAMBDA(hasgt, gtm, gtd, gtcd, gtgc, hasbh, bhm, bhd, bhcd, hasdw, dwm, dwd, dwcd, hasgb, gbm, gbd, gbcd, LET(
  AVG_BLOCK, LAMBDA(vec, w, BYROW(WRAPCOLS(vec, w), LAMBDA(r, AVERAGE(r)))) ,

  nGT, IF(HASGT, GTCD, 1),
  nBH, IF(HASBH, BHCD, 1),
  nDW, IF(HASDW, DWCD, 1),
  nGB, IF(HASGB, GBCD, 1),

  GTA, IF(HASGT, MAKEARRAY(nGT,1,LAMBDA(r,c, IF(r<=nGT-GTD,1,GTM*GTGC))), 1),
  BHA, IF(HASBH, MAKEARRAY(nBH,1,LAMBDA(r,c, IF(r<=nBH-BHD,1,BHM))), 1),
  DWA, IF(HASDW, MAKEARRAY(nDW,1,LAMBDA(r,c, IF(r<=nDW-DWD,1,DWM))), 1),
  GBA, IF(HASGB, MAKEARRAY(nGB,1,LAMBDA(r,c, IF(r<=nGB-GBD,1,GBM))), 1),

  wGT, IF(HASGT, MAX(IF(HASBH,GCD(nGT,nBH)), IF(HASDW,GCD(nGT,nDW)), IF(HASGB,GCD(nGT,nGB)), 1), 1),
  wBH, IF(HASBH, MAX(IF(HASGT,GCD(nBH,nGT)), IF(HASDW,GCD(nBH,nDW)), IF(HASGB,GCD(nBH,nGB)), 1), 1),
  wDW, IF(HASDW, MAX(IF(HASGT,GCD(nDW,nGT)), IF(HASBH,GCD(nDW,nBH)), IF(HASGB,GCD(nDW,nGB)), 1), 1),
  wGB, IF(HASGB, MAX(IF(HASGT,GCD(nGB,nGT)), IF(HASBH,GCD(nGB,nBH)), IF(HASDW,GCD(nGB,nDW)), 1), 1),

  GTB, IF(HASGT, AVG_BLOCK(GTA, wGT), 1),
  BHB, IF(HASBH, AVG_BLOCK(BHA, wBH), 1),
  DWB, IF(HASDW, AVG_BLOCK(DWA, wDW), 1),
  GBB, IF(HASGB, AVG_BLOCK(GBA, wGB), 1),

  rGT, IF(HASGT, ROWS(GTB), 1),
  rBH, IF(HASBH, ROWS(BHB), 1),
  rDW, IF(HASDW, ROWS(DWB), 1),
  rGB, IF(HASGB, ROWS(GBB), 1),
  LOWCM, LCM(rGT, rBH, rDW, rGB),

  PROD, MAP(SEQUENCE(LOWCM), LAMBDA(i,
    (IF(HASGT, INDEX(GTB, 1+MOD(i-1, rGT)), 1)) *
    (IF(HASBH, INDEX(BHB, 1+MOD(i-1, rBH)), 1)) *
    (IF(HASDW, INDEX(DWB, 1+MOD(i-1, rDW)), 1)) *
    (IF(HASGB, INDEX(GBB, 1+MOD(i-1, rGB)), 1)))),

AVERAGE(PROD)))
```

### EPC_SYNC_OLD

```
LAMBDA(hasgt, gtm, gtd, gtcd, gtgc, hasbh, bhm, bhd, bhcd, hasdw, dwm, dwd, dwcd, hasgb, gbm, gbd, gbcd, LET(
  AVG_BLOCK, LAMBDA(vec, w, BYROW(WRAPCOLS(vec, w), LAMBDA(r, AVERAGE(r)))) ,
  REPEAT, LAMBDA(vec, k, IF(k=1, vec, REDUCE(vec, SEQUENCE(k-1), LAMBDA(a, c, VSTACK(a, vec))))),

  nGT, IF(HASGT, GTCD, 1),
  nBH, IF(HASBH, BHCD, 1),
  nDW, IF(HASDW, DWCD, 1),
  nGB, IF(HASGB, GBCD, 1),

  GTA, IF(HASGT, MAKEARRAY(nGT,1,LAMBDA(r,c, IF(r<=nGT-GTD,1,GTM*GTGC))), 1),
  BHA, IF(HASBH, MAKEARRAY(nBH,1,LAMBDA(r,c, IF(r<=nBH-BHD,1,BHM))), 1),
  DWA, IF(HASDW, MAKEARRAY(nDW,1,LAMBDA(r,c, IF(r<=nDW-DWD,1,DWM))), 1),
  GBA, IF(HASGB, MAKEARRAY(nGB,1,LAMBDA(r,c, IF(r<=nGB-GBD,1,GBM))), 1),

  wGT, IF(HASGT, MAX(IF(HASBH,GCD(nGT,nBH)), IF(HASDW,GCD(nGT,nDW)), IF(HASGB,GCD(nGT,nGB)), 1), 1),
  wBH, IF(HASBH, MAX(IF(HASGT,GCD(nBH,nGT)), IF(HASDW,GCD(nBH,nDW)), IF(HASGB,GCD(nBH,nGB)), 1), 1),
  wDW, IF(HASDW, MAX(IF(HASGT,GCD(nDW,nGT)), IF(HASBH,GCD(nDW,nBH)), IF(HASGB,GCD(nDW,nGB)), 1), 1),
  wGB, IF(HASGB, MAX(IF(HASGT,GCD(nGB,nGT)), IF(HASBH,GCD(nGB,nBH)), IF(HASDW,GCD(nGB,nDW)), 1), 1),

  GTB, IF(HASGT, AVG_BLOCK(GTA, wGT), 1),
  BHB, IF(HASBH, AVG_BLOCK(BHA, wBH), 1),
  DWB, IF(HASDW, AVG_BLOCK(DWA, wDW), 1),
  GBB, IF(HASGB, AVG_BLOCK(GBA, wGB), 1),

  rGT, IF(HASGT, ROWS(GTB), 1),
  rBH, IF(HASBH, ROWS(BHB), 1),
  rDW, IF(HASDW, ROWS(DWB), 1),
  rGB, IF(HASGB, ROWS(GBB), 1),
  LOWCM, LCM(rGT, rBH, rDW, rGB),

  PROD, MAP(SEQUENCE(LOWCM), LAMBDA(i,
    (IF(HASGT, INDEX(GTB, 1+MOD(i-1, rGT)), 1)) *
    (IF(HASBH, INDEX(BHB, 1+MOD(i-1, rBH)), 1)) *
    (IF(HASDW, INDEX(DWB, 1+MOD(i-1, rDW)), 1)) *
    (IF(HASGB, INDEX(GBB, 1+MOD(i-1, rGB)), 1)))),

AVERAGE(PROD)))
```

### EPC_WSM

```
LAMBDA(skips, has_card, card_lvl, has_mastery, mastery_lvl, wam, isd, IF(has_card, SUMPRODUCT(SEQUENCE(skips), MAP(SEQUENCE(skips),
  LAMBDA(Skip, EPC_CARD_WS(Skip, has_card, card_lvl, has_mastery, mastery_lvl))))*(wam-isd), 0))
```

### EPC_WS_FUP

```
LAMBDA(skips, has_card, card_lvl, has_mastery, mastery_lvl, SUMPRODUCT(SEQUENCE(skips), MAP(SEQUENCE(skips, 1, 0),
  LAMBDA(Skip, EPC_CARD_WS(Skip, has_card, card_lvl, has_mastery, mastery_lvl)))))
```

### EPD_AOE_CARD_BOOST

```
LAMBDA(has_card, card_level, IF(has_card, 1+INDEX({5%;8%;11%;14%;17%;20%;25%}, card_level), 1))
```

### EPD_ASPD

```
LAMBDA(ws_level, wsp_level, lab_level, has_card, card_level, substat, relic, vault, has_mastery, mastery_level, LET(
  WS, 1 + 0.05 * ws_level,
  WSPlus, 1 + 0.01 * wsp_level,
  Lab, 1 + 0.02 * lab_level,
  CardASPD, IF(has_card, (1.1 + card_level * 0.15) * IF(has_mastery, 1+0.03*(1+mastery_level), 1), 1),
  RelicBonus, 1 + relic,
  VaultBonus, 1 + vault,

(WS * Lab * CardASPD + Substat) * WSPlus * RelicBonus * VaultBonus))
```

### EPD_BOUNCESHOT

```
LAMBDA(bsc, bst, astral_delivrance, (1 + SUM(ARRAYFORMULA(BSC^(SEQUENCE(BST)) * (1+Astral_Delivrance)^SEQUENCE(BST)))))
```

### EPD_BSC

```
LAMBDA(ws_level, substat, vault, LET(
  WS, ws_level * 0.8%,

MIN(1, WS + Substat + vault)))
```

### EPD_BST

```
LAMBDA(ws_level, perk, substat, LET(
  WS, 1 + ws_level,
  VaultBonus, 1 + vault,

WS + Perk + FLOOR(Substat)))
```

### EPD_CRITICAL

```
LAMBDA(cc, cf, scc, scm, being_annihilator, LET(
  CCm, MIN(1, CC),
  normalCrit, (1-CCm) + (CCm*CF*(1-SCC) + CCm*CF*SCC*SCM),

  Streak, being_annihilator,
  StreakChance, CCm * SCC,
  piZero, 1 / (1 + Streak * StreakChance),
  pistreak, (Streak * StreakChance) / (1 + Streak * StreakChance),
  BACritF, CF * SCM,

piZero * normalCrit + pistreak * BACritF))
```

### EPD_CRIT_CHANCE

```
LAMBDA(ws_level, has_card, card_level, relic, vault, substat, has_mastery, mastery_level, LET(
  WS, (1%+(1%*ws_level)),
  CardCC, IF(has_card, 4%+ 1% * card_level+IF(has_mastery, 1% * (1+mastery_level), 0), 0),

WS + relic + vault + Substat + CardCC))
```

### EPD_DPM

```
LAMBDA(ws_level, wsp_level, lab_level, substat, relic, vault, has_mastery, mastery_level, LET(
  WS, VLOOKUP(ws_level, WSValues!$C:$D, 2, FALSE)/1000,
  Lab, 1 + 2% * lab_level,
  WSPlus, 1 + 0.01 * wsp_level,
  RelicBonus, 1 + relic,
  VaultBonus, 1 + vault,
  CardRNGMastery, IF(has_mastery, 1 + 0.2 * (1+mastery_level), 1),

(WS * Lab + Substat) * WSPlus * RelicBonus * VaultBonus * CardRNGMastery))
```

### EPD_ILM_MINES_PER_SECOND

```
LAMBDA(quantity, cooldown, min_cooldown, spawn_per_second, mine_chance, displacer_chance, quantity / MAX(min_cooldown, cooldown)
  + spawn_per_second * mine_chance * displacer_chance)
```

### EPD_MAXREND

```
LAMBDA(has_rend, lab_level, substat, wsp_level, LET(
  Lab, lab_level * 25%,
  Wsp, 1+(wsp_level * 1%),
IF(has_rend, (8 + Substat + Lab) * Wsp, 1)))
```

### EPD_MSC

```
LAMBDA(ws_level, substat, vault, LET(
  WS, ws_level * 0.5%,
WS + Substat + vault))
```

### EPD_MST

```
LAMBDA(ws_level, substat, LET(
  WS, 2 + ws_level,
WS + FLOOR(Substat)))
```

### EPD_MULTISHOT

```
LAMBDA(msc, mst, 1 + MSC * (MST-1))
```

### EPD_RANGE

```
LAMBDA(ws_level, has_card, card_level, lab_level, substat, LET(
  WS, 30 + 0.5 * ws_level,
  CardRNG, IF(has_card, 1.1 + 0.05 * card_level, 1),
  Lab, 1 + 2% * lab_level,

FUDDSMATH_RANGE(WS * CardRNG * Lab + Substat)))
```

### EPD_RANGEDPM

```
LAMBDA(range, dpm, kill_at_range, 1 + range * dpm * kill_at_range)
```

### EPD_RAPIDFIRE

```
LAMBDA(chance, duration, attack_speed, fps, speed, lss, LET(
  s, BULLET_PER_SECOND(attack_speed),
  ts, TTG_GAME_SPEED(speed),
  cap, IF(lss, 1E+300, fps/ts),
  base, MIN(s, cap),
  m, IF(attack_speed<2.3, 3.75, IF(attack_speed<4, 3.65, IF(attack_speed<8, 3.5, 3.35))),
IF(OR(chance<=0, duration<=0, base<=0), 1, LET(
  active, 0.9*duration,
  uptime, active / (active + 0.75 + 1/(chance*base)),
((1-uptime)*base + uptime*MIN(m*s, cap)) / base))))
```

### EPD_RFC

```
LAMBDA(ws_level, substat, vault, LET(
  WS, ws_level * 0.4%,
WS + Substat + vault))
```

### EPD_RFD

```
LAMBDA(ws_level, substat, LET(
  WS, 0.6 + ws_level * 0.05,
WS + Substat))
```

### EPD_SHOCKWAVE_DAMAGE

```
LAMBDA(acp, sw_size_ws, sw_size_lab, sw_frequency_ws, sw_frequency_vault, sw_frequency_sub, IF(acp=0, 1, LET(
  SWsizeWs, 0.6 + 0.05 * sw_size_ws,
  SWsizeLab, sw_size_lab/20,
  SWsize, SWsizeWs + SWsizeLab,

  SWFreqWs, 20 - 0.15 * sw_frequency_ws,
  SWFreq, MAX(7, SWFreqWs + sw_frequency_vault + sw_frequency_sub) + SWsize/2,
1+(acp-1)*(7/SWFreq))))
```

### EPD_SM_HEATUP

```
LAMBDA(missile_amp, tactical_barrage, hit_on_same_target, EP_UW_HEATUP(
  1 + (1.5 * missile_amp * IF(tactical_barrage, 2, 1)),
  MAX(1, hit_on_same_target)
))
```

### EPD_SPB

```
LAMBDA(has_perk, lab_spb, damage_quantity, IF(has_perk,
  (1+0.15*damage_quantity)*EPG_SPB(lab_spb),
  1
))
```

### EPD_SUPERTOWER_BONUS

```
LAMBDA(card_level, lab_level, LET(
  cardBonus, 2.1 + card_level * 0.4 + IF(card_level="7", 0.1, 0),
  labBonus, 1 + (3% * lab_level),
  cardBonus * labBonus))
```

### EPD_SUPERTOWER_COOLDOWN

```
LAMBDA(has_stm, stm_level, 45 - 3 * IF(has_stm, 1 + stm_level, 0))
```

### EPD_SUPERTOWER_EFFECTIVE_BONUS

```
LAMBDA(has_card, has_mastery, st_bonus, st_cooldown, has_sl, sl_quantity, sl_angle, LET(
  ST_SLb, IF(has_mastery, 1 + (35% * (ST_bonus - 1)), 1),
  SLC, IF(eDamage!$BG$34, EP_UW_SL_COVERAGE(SL_quantity, SL_angle), 0),

IF(has_card, 1 + (15 * (ST_bonus * (1 + (ST_SLb - 1) * SLC) - 1))/st_cooldown, 1)))
```

### EPD_SUPERTOWER_EFFECTIVE_UWBONUS

```
LAMBDA(has_card, has_mastery, st_bonus, st_cooldown, IF(
  AND(has_card, has_mastery),
  1 + (15 * (35% * ST_bonus - 1)) / ST_cooldown,
  1
))
```

### EPD_UWCRITICAL

```
LAMBDA(cc, cf, scc, scm, (1+CC*CF)*(1+CC*SCC*SCM))
```

### EPG_ASSIST_SUB_CAP

```
LAMBDA(has_assist, stone_cap, lab_cap, IF(has_assist, (1 + stone_cap + lab_cap) / 100, 0))
```

### EPG_AVERAGE_MASTERY_LEVEL

```
LAMBDA(IFERROR(ROUND(
    SUMIF('_IDS'!$A$2:$A, "*Mastery", '_IDS'!$B$2:$B)
      / COUNTIF('_IDS'!$AH$2:$AH, TRUE)
), 0))
```

### EPG_LAB_COST

```
LAMBDA(lab_name, current_level, lab_speed, coins_per_day, path_mode, LET(
  duration, LABDURATION_SINGLE_ADJUSTED(lab_name, current_level + 1) / lab_speed,
  coin_days, IFERROR(LABCOST_SINGLE_ADJUSTED(lab_name, current_level) / coins_per_day, 0),

  IF(coin_days <= 0, duration, SWITCH(UPPER(path_mode),
    "FTO", coin_days,
    "DO", duration,
    "MAX(D,FT)", MAX(duration, coin_days),
    duration + coin_days))
))
```

### EPG_LEVEL_CHECK

```
LAMBDA(currentlevel, targetlevel, maxlevel, currentLevel > IF(LEN(targetLevel), targetLevel, maxLevel))
```

### EPG_MODULE_BONUS

```
LAMBDA(prim_bonus, prim_lab, has_ass, ass_bonus, stone_bac, lab_bac, ((prim_bonus-1)*(1+prim_lab/100)+1)*IF(has_ass, ((ass_bonus-1)*(1+stone_bac+lab_bac)*0.01)+1, 1))
```

### EPG_MODULE_LEVEL_LIMIT

```
LAMBDA(input_text, LET(
  raw, IFERROR(INDEX(SPLIT(input_text, " "), 1), input_text),
  IFS(
    raw="none", 0,
    raw="all", 300,
    ISNUMBER(raw), raw,
    TRUE, 0
  )
))
```

### EPG_ROI

```
LAMBDA(old, new, cost, LET(
  factor, new/old-1,

  factor / cost
))
```

### EPG_SPB

```
LAMBDA(lab_level, 1+lab_level/100)
```

### EPG_UW_TARGET_LEVEL

```
LAMBDA(current_level, uw_name, uw_stat, no_target, IF(_IDS_READY(), LET(
  nameOffset, (MATCH(uw_name, '_IDS'!$Z$2:$Z$37, 0)),
  statRange, INDEX('_IDS'!$AB$2:$AB$37, nameOffset, 0):INDEX('_IDS'!$AE$2:$AE$37, nameOffset + 3, 0),
  target, VLOOKUP(uw_stat, statRange, 4, 0),
  targetLevel, IF(LEFT(target, 2)="Lo", -1, VALUE(LEFT(target, 2))),
                 IF(OR(no_target, ISBLANK(target)), FALSE, VALUE(current_level) > targetLevel)),
"Loading..."))
```

### EPH_ARMOR

```
LAMBDA(prim_bonus, has_ass, ass_bonus, stone_bac, lab_bac, prim_bonus*IF(has_ass, ((ass_bonus-1)*(1+stone_bac+lab_bac)*0.01)+1, 1))
```

### EPH_DABS

```
LAMBDA(ws_val, lab_lvl, has_card, card_val, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, has_perk, spb_lvl, relic_pct, vault_pct, LET(
  WS, ws_val,
  LAB, 1+0.03*lab_lvl,
  CARD, IF(has_card, card_val, 1),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, 1+prim_sub+ass_sub*SAC,
  WSE, 1+0.01*wse_lvl,
  PERKDABS, IF(has_perk, (1+0.15*5)*(1+1%*spb_lvl), 1),
  RELIC, 1+relic_pct,
  VAULT, 1+vault_pct,

WS*LAB*CARD*SUBSTAT*WSE*PERKDABS*RELIC*VAULT))
```

### EPH_DEF_PCT

```
LAMBDA(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, stone_sac, lab_sac, prim_sub, ass_sub, has_perk, spb_lvl, relic_pct, vault_pct, LET(
  WS, ws_val,
  LAB, 0.2%*lab_lvl,
  CARD, IF(has_card, card_val+IF(has_mastery, 0.7%*(1+mastery_lvl), 0), 0),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  PERKDEF, IF(has_perk, (4%*5)*(1+1%*spb_lvl), 0),
  RELIC, relic_pct,
  VAULT, vault_pct,

MIN(98%, WS+LAB+CARD+SUBSTAT+PERKDEF+RELIC+VAULT)))
```

### EPH_DMGRED

```
LAMBDA(def_percent, chrono_field, chain_thunder, def_percent * chrono_field * chain_thunder)
```

### EPH_EHP

```
LAMBDA(health, module, dabs, wall, package, trade_off, damage_reduction, LET(
  SideHp, IF(wall+package>1, wall+package, 1),
  (health * module * SideHp + dabs) * damage_reduction * trade_off))
```

### EPH_HEALTH

```
LAMBDA(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, wse_lvl, has_perk, spb_lvl, has_cto, has_rto, relic_pct, vault_pct, has_dwhp, dwhp_lvl, disco, LET(
  WS, ws_val,
  LAB, 1+0.03*lab_lvl,
  CARD, IF(has_card, card_val*IF(has_mastery, 1+0.2*(1+mastery_lvl), 1), 1),
  WSE, 1+0.01*wse_lvl,
  PERKHP, IF(has_perk, (1+0.2*5)*(1+1%*spb_lvl), 1),
  CTO, IF(has_cto, 0.3, 1),
  RTO, IF(has_rto, 0.4, 1),
  RELIC, 1+relic_pct,
  VAULT, 1+vault_pct,
  DWHP, IF(has_dwhp, 500%+25%*dwhp_lvl, 1),

WS*LAB*CARD*WSE*PERKHP*CTO*RTO*RELIC*VAULT*DWHP*Disco))
```

### EPH_MAX_RCVR

```
LAMBDA(ws_val, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, vault_pct, LET(
  WS, ws_val,
  LAB, 1%*lab_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  WSE, 1+0.01*wse_lvl,
  VAULT, 1+vault_pct,

(WS+LAB+SUBSTAT)*WSE*VAULT))
```

### EPH_REGEN

```
LAMBDA(ws_val, lab_lvl, has_card, card_val, has_mastery, mastery_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, has_perk, spb_lvl, has_rgnto, has_rto, ito_lvl, relic_pct, vault_pct, has_swm, swm_lvl, LET(
  WS, ws_val,
  LAB, 1+0.03*lab_lvl,
  CARD, IF(has_card, card_val*IF(has_mastery, 1+0.4*(1+mastery_lvl), 1), 1),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, 1+prim_sub+ass_sub*SAC,
  WSE, 1+0.01*wse_lvl,
  PERKREGEN, IF(has_perk, (1+0.75*5)*(1+1%*spb_lvl), 1),
  RGNTO, IF(has_rgnto, 0.1, 1),
  RTO, IF(has_rto, 8*(1+1%*ito_lvl), 1),
  RELIC, 1+relic_pct,
  VAULT, 1+vault_pct,
  SWM, IF(has_swm, 1+0.9*(1+swm_lvl), 1),

WS*LAB*CARD*SUBSTAT*WSE*PERKREGEN*RGNTO*RTO*RELIC*VAULT*SWM))
```

### EPH_UW_DOME_BLOCK

```
LAMBDA(block, amplification, cooldown, preserved_stacks, hit_interval_seconds, LET(
  StacksAtHit, preserved_stacks + IF(hit_interval_seconds > 0, hit_interval_seconds / cooldown, 0),
  MIN(0.9999, 1 - (1 - block) * (1 - amplification) ^ StacksAtHit)
))
```

### EPH_WALL_HEALTH

```
LAMBDA(ws_val, lab_lvl, stone_sac, lab_sac, prim_sub, ass_sub, wse_lvl, prim_effect, ass_effect, fort_lvl, LET(
  WS, ws_val,
  LAB, 2%*lab_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,
  WSE, 1+0.01*wse_lvl,
  SF, IF(prim_effect+ass_effect<>0, prim_effect+ass_effect, 1),
    WALLHP, (WS+LAB+SUBSTAT)*WSE*SF,

  FORT, 1+0.2*fort_lvl,

WALLHP*FORT))
```

### EPH_WALL_REGEN

```
LAMBDA(lab_lvl, prim_effect, ass_effect, LET(
  LAB, 10%*lab_lvl,
  SF, IF(prim_effect+ass_effect<>0, prim_effect+ass_effect, 1),

LAB*SF))
```

### EPP_ASSIST_SUBSTAT_BEST_ROI

```
LAMBDA(currentlevel, breakpointlevel, damageatlevel, currentdamage, LET(
  roiToLevel, LAMBDA(targetLevel, LET(
    stoneCost, 3 * (targetLevel * (targetLevel + 1) - currentLevel * (currentLevel + 1)) / 2
      + 12 * (targetLevel - currentLevel),

    (damageAtLevel(targetLevel) / currentDamage - 1) / stoneCost
  )),

  nextLevel, currentLevel + 1,
  bestRoi, IF(breakpointLevel > nextLevel,
    MAX(roiToLevel(nextLevel), roiToLevel(breakpointLevel)),
    roiToLevel(nextLevel)
  ),

  IF(bestRoi > 0, bestRoi, "")
))
```

### EPP_BEST_ROI_OVER_NEXT_LEVELS

```
LAMBDA(currentlevel, highestlevel, costtoreach, gainatlevel, LET(
  lastLevel, MIN(highestLevel, COUNT(costToReach)),

  IF(currentLevel >= lastLevel,
    "",
    LET(
      targetLevels, SEQUENCE(lastLevel - currentLevel, 1, currentLevel + 1),

      gainsPerCost, MAP(targetLevels, LAMBDA(targetLevel,
        gainAtLevel(targetLevel)
          / (INDEX(costToReach, targetLevel) - INDEX(costToReach, currentLevel))
      )),

      bestGainPerCost, MAX(gainsPerCost),

      IF(bestGainPerCost > 0, bestGainPerCost, "")
    )
  )
))
```

### EPP_COIN_COST

```
LAMBDA(timerange, rowscount, LET(
  rng, INDEX(timerange, 1,):INDEX(timerange, rowscount,),
  ARRAYFORMULA(IF(rng="", "", FORMAT_NUMBER(rng)))
))
```

### EPP_COIN_CUMUL_COST

```
LAMBDA(timerange, rowscount, LET(
  rng, INDEX(timerange, 1,):INDEX(timerange, rowscount,),
  cumul, SCAN(0, rng, LAMBDA(accum, current, SUM(accum, current))),
  ARRAYFORMULA(IF(rng="", "", FORMAT_NUMBER(cumul)))
))
```

### EPP_ITEM_EVALUE

```
LAMBDA(labrange, evalrange, rowscount, LET(
  labnames, INDEX(labrange, 1,):INDEX(labrange, rowscount,),
  evalues, INDEX(evalrange, 1,):INDEX(evalrange, rowscount,),
MAP(labnames, evalues, LAMBDA(name, eval, IF(name = "", "", FORMAT_NUMBER(eval))))
))
```

### EPP_ITEM_LEVEL

```
LAMBDA(matrixrange, levelrange, rowscount, LET(
  rows, MIN(ROWS(matrixRange)-1, rowsCount),
  data, INDEX(matrixRange, 2, ):INDEX(matrixRange, rows + 1, ),
  levelsData, INDEX(levelRange, 2, ):INDEX(levelRange, rows + 1, ),
  MAKEARRAY(rows, 1,
    LAMBDA(r, c,
      LET(
        rowdata, INDEX(data, r, ),
        first1col, IFNA(MATCH(1, rowdata, 0), -1),
        IF(first1col = -1, "", INDEX(levelsData, r, first1col)+1)
      )
    )
  )
))
```

### EPP_ITEM_NAME

```
LAMBDA(matrixrange, rowscount, LET(
  header, INDEX(matrixRange, 1, ),
  data, INDEX(matrixRange, 2, ):INDEX(matrixRange, MIN(ROWS(matrixRange)-1, rowsCount) + 1, ),
  BYROW(data, LAMBDA(row, IFNA(INDEX(header, MATCH(1, row, 0)), )))
))
```

### EPP_ITEM_ROI

```
LAMBDA(matrixrange, roirange, rowscount, timemult, LET(
  rows, MIN(ROWS(matrixRange)-1, rowsCount),
  data, INDEX(matrixRange, 2, ):INDEX(matrixRange, rows + 1, ),
  levelsData, INDEX(roiRange, 2, ):INDEX(roiRange, rows + 1, ),
  mult, IF(timemult<>1, RIGHT(timemult, LEN(timemult)-1), 1),
  MAKEARRAY(rows, 1,
    LAMBDA(r, c,
      LET(
        rowdata, INDEX(data, r, ),
        first1col, IFNA(MATCH(1, rowdata, 0), -1),
        IF(first1col = -1, "", INDEX(levelsData, r, first1col)*mult)
      )
    )
  )
))
```

### EPP_KEYS_COST

```
LAMBDA(datarange, rowscount, LET(
  datarng, INDEX(datarange, 1,):INDEX(datarange, rowscount,),
  costRng, INDEX(datarng, , 1),
  nameRng, INDEX(datarng, , 2),
  tierRng, INDEX(datarng, , 3),
  MAP(costRng, nameRng, tierRng,
    LAMBDA(cost, name, tier,
      FORMAT_NUMBER(cost*POW(2, MAX(0,tier-1)))
      
    )
  )
))
```

### EPP_KEYS_CUMUL_COST

```
LAMBDA(keysrange, rowscount, LET(
  rng, INDEX(keysrange, 1,):
INDEX(keysrange, rowscount,),
  cumul, SCAN(0, rng, LAMBDA(accum, current, SUM(accum, current))),
  ARRAYFORMULA(FORMAT_NUMBER(cumul))
))
```

### EPP_KEYS_DEFAULT_COST

```
LAMBDA(costrange, lookuprange, enhancementrange, rowscount, LET(
 enhancementrng, INDEX(enhancementrange, 1,):INDEX(enhancementrange, rowscount),
 BYROW(enhancementrng,
    LAMBDA(enhancement,
      INDEX(costrange, MATCH(enhancement,lookuprange, 0))
    )
  )
))
```

### EPP_LAB_COST

```
LAMBDA(matrixrange, rowscount, LET(
  rng, INDEX(matrixrange, 1,):INDEX(matrixrange, rowscount,),
  BYROW(
    rng,
    LAMBDA(rowVals,
      IF(INDEX(rowVals, 1) = "", "",
        FORMAT_NUMBER(
          LABCOST_SINGLE_ADJUSTED(
            IF(
              ISNUMBER(SEARCH("Mastery", INDEX(rowVals,1))),
              "Card Mastery",
              INDEX(rowVals,1)),
            INDEX(rowVals,2)-1
          )
        )
      )
    )
  )
))
```

### EPP_LAB_CPX

```
LAMBDA(range, rowscount, boost, time, tf, LET(
  rng, INDEX(range, 1):INDEX(range, rowscount),
  BYROW(rng,
    LAMBDA(rowVals,
      LET(
        name, INDEX(rowVals, 1),
        gen, INDEX(rowVals, 2)-1,
        adjName, IF(ISNUMBER(SEARCH("Mastery", name)), "Card Mastery", name),
        cost, LABCOST_SINGLE_ADJUSTED(adjName, gen),
        dur, LABDURATION_SINGLE_ADJUSTED(adjName, gen),
        IFERROR(IF(name="", "", FORMAT_NUMBER(ROUND(cost/(dur/boost)/time, 2))&tf), FORMAT_NUMBER(cost))
      )
    )
  )
))
```

### EPP_LAB_DUR

```
LAMBDA(timerange, rowscount, LET(
  rng, INDEX(timerange, 1,):INDEX(timerange, rowscount,),
  ARRAYFORMULA(IF(rng="", "", FORMAT_TIME(rng)))
))
```

### EPP_LAB_DUR_NON_FORMAT

```
LAMBDA(namerange, levelrange, rowscount, labspeed, LET(
  labnames, INDEX(namerange, 1,):INDEX(namerange, rowscount,),
  lablevels, INDEX(levelrange, 1,):INDEX(levelrange, rowscount,),
  MAP(labnames, lablevels, LAMBDA(name, level, IF(name="", "", LABDURATION_SINGLE_ADJUSTED(IF(ISNUMBER(SEARCH("Mastery", name)), "Card Mastery", name), level)/labspeed)))
))
```

### EPP_LAB_RUNNING_TIME

```
LAMBDA(timerange, rowscount, LET(
  rng, INDEX(timerange, 1, ):INDEX(timerange, rowscount,),
  cumul, SCAN(0, rng, LAMBDA(accum, current, SUM(accum, current))),
  ARRAYFORMULA(IF(rng="", "", FORMAT_TIME_YEAR(cumul)))
))
```

### EPP_MATRIX

```
LAMBDA(line_roi, LET(
  maxROI, MAX(FILTER(line_roi, line_roi<>"")),
  firstMaxCol, MIN(FILTER(COLUMN(line_roi), line_roi=maxROI)),
  ARRAYFORMULA(
    IF(line_roi="","",
      IF((line_roi=maxROI)*(COLUMN(line_roi)=firstMaxCol),1,"")
    )
  )
))
```

### EPP_NEXT_BREAKPOINT_LEVEL

```
LAMBDA(currentlevel, lookaheadlevels, maxlevel, quantityatlevel, LET(
  nextLevel, currentLevel + 1,
  lastLevel, MIN(maxLevel, currentLevel + lookAheadLevels),

  IF(lastLevel <= nextLevel,
    nextLevel,
    LET(
      laterLevels, SEQUENCE(lastLevel - nextLevel, 1, nextLevel + 1),
      isBreakpoint, MAP(laterLevels, LAMBDA(level,
        quantityAtLevel(level) > quantityAtLevel(level - 1)
      )),

      IFNA(INDEX(FILTER(laterLevels, isBreakpoint), 1), nextLevel)
    )
  )
))
```

### EPP_STONE_CUMUL_COST

```
LAMBDA(timerange, rowscount, LET(
  rng, INDEX(timerange, 1,):INDEX(timerange, rowscount,),
  cumul, SCAN(0, rng, LAMBDA(accum, current, SUM(accum, current))),
  ARRAYFORMULA(FORMAT_NUMBER(cumul)&" ⧌")
))
```

### EPU_DWCD

```
LAMBDA(has_dw, stone_lvl, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 300-10*stone_lvl,
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+ass_sub*SAC,

IF(has_dw, STONE+SUBSTAT, 0)))
```

### EPU_DWQ

```
LAMBDA(stone_lvl, has_perk, stone_sac, lab_sac, prim_sub, ass_sub, LET(
  STONE, 1+stone_lvl,
  PERK, IF(has_perk, 1, 0),
  SAC, (1+stone_sac+lab_sac)*0.01,
  SUBSTAT, prim_sub+FLOOR(ass_sub*SAC),

STONE+PERK+SUBSTAT))
```

### EP_CL_DPS

```
LAMBDA(cl_damage, cl_quant, cl_chance, aspd, rapid_fire, multishot, bounce, gamespeed, fps, lss, LET(
  speed, TTG_GAME_SPEED(gamespeed),
  fire_rate, aspd * rapid_fire,
  frames, fps,
IF(lss,
  LET(N, fire_rate * speed / frames,
    cl_damage * cl_quant * multishot * bounce * (1 - (1 - cl_chance)^N) * N * frames / speed),
  cl_damage * cl_quant * multishot * bounce * cl_chance * fire_rate)))
```

### EP_CL_DPS_AMP

```
LAMBDA(damage, quantity, chance, attack_speed, rapid_fire, multishot, bounce, game_speed, fps, lss, coverage, amp_bonus, echo_hits, (1 - coverage) * EP_CL_DPS(damage, quantity, chance, attack_speed, rapid_fire, multishot, bounce, game_speed, fps, lss)
  + coverage * amp_bonus * EP_CL_DPS(damage, quantity, chance, attack_speed * echo_hits, rapid_fire, multishot, bounce, game_speed, fps, lss))
```

### EP_DW_DPS

```
LAMBDA(hasdw, dwdamage, dwquantity, dwcooldown, dw_kw, dwdamageamp, IF(hasdw, DWDamage/DWCooldown* DwQuantity* (5+ dwDamageAmp*1.5) * IF(ISNUMBER(dw_kw), dw_kw, 1), 0))
```

### EP_ILM_DPS

```
LAMBDA(has_ilm, ilm_damage, detonation_per_sec, chrono_jump, ilm_charged_mines, ilm_aoe, has_aoe_card, aoe_card_level, IF(has_ilm, ilm_damage * detonation_per_sec * (1 + chrono_jump*ilm_charged_mines) * ilm_aoe * EPD_AOE_CARD_BOOST(has_aoe_card, aoe_card_level), 0))
```

### EP_LAB_TOTAL_COST

```
LAMBDA(dvt_lab_name, ids_lab_name, SUM(
  INDEX(DVT_Laboratory!$B$3:$OI$103, 1, MATCH(dvt_lab_name, DVT_Laboratory!$B$1:$OI$1, 0)+1):
  INDEX(DVT_Laboratory!$B$3:$OI$103, 101, MATCH(dvt_lab_name, DVT_Laboratory!$B$1:$OI$1, 0)+1))-
SUM(
  INDEX(DVT_Laboratory!$B$3:$OI$103, 1, MATCH(dvt_lab_name, DVT_Laboratory!$B$1:$OI$1, 0)+1):
  INDEX(DVT_Laboratory!$B$3:$OI$103, IDS_LAB_LEVEL(ids_lab_name)+1, MATCH(dvt_lab_name, DVT_Laboratory!$B$1:$OI$1, 0)+1)))
```

### EP_NEXT_UWP_COST

```
LAMBDA(EP_NEXT_UWP_COST_OFFSET(0))
```

### EP_NEXT_UWP_COST_OFFSET

```
LAMBDA(offset, IF(
  _IDS_READY(),
  INDEX(
    DVT_UWs!$E$6:$E$15,
    COUNTIF(
      {'_IDS'!$AD$5, '_IDS'!$AD$9, '_IDS'!$AD$13, '_IDS'!$AD$17, '_IDS'!$AD$21, '_IDS'!$AD$25, '_IDS'!$AD$29, '_IDS'!$AD$33, '_IDS'!$AD$37},
      "<>Lo | Locked"
    ) + 1 + offset
  ),
  "Loading..."
))
```

### EP_PS_DPS

```
LAMBDA(hasps, psdamage, psduration, pscooldown, psdeathcreep, psrend, has_aoe_card, aoe_card_level, IF(hasPs, psDamage * (psDuration / psCooldown) * psDeathCreep * psRend * EPD_AOE_CARD_BOOST(has_aoe_card, aoe_card_level), 0))
```

### EP_SLM_DPS

```
LAMBDA(sm_damage, sl_damage, sm_cooldown, sm_heat, sm_aoe, tactical_barrage, has_aoe_card, aoe_card_level, sm_heat * sm_aoe * IF(tactical_barrage, 2, 1) * sm_damage * sl_damage / sm_cooldown * EPD_AOE_CARD_BOOST(has_aoe_card, aoe_card_level))
```

### EP_SL_FINAL_BONUS

```
LAMBDA(sl_coverage, sl_bonus, 1 + (sl_bonus-1) * sl_coverage)
```

### EP_SM_DPS

```
LAMBDA(sm_damage, sm_quant, sm_cooldown, sm_coverfire, sm_heat, sm_aoe, tactical_barrage, has_aoe_card, aoe_card_level, sm_heat * sm_aoe * IF(tactical_barrage, 2, 1) * (sm_damage * sm_quant / sm_cooldown + sm_coverfire) * EPD_AOE_CARD_BOOST(has_aoe_card, aoe_card_level))
```

### EP_UW_HEATUP

```
LAMBDA(missile_amp, hit_on_same_target, IFERROR(missile_amp * (hit_on_same_target - 1) / 2 + 1, 1))
```

### EP_UW_SL_COVERAGE

```
LAMBDA(sl_quant, sl_angle, LET(
  EnemyMinSize, 4,
  MIN(100%, sl_quant * (sl_angle + EnemyMinSize) / 360)
))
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

### FUDDSMATH_RANGE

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

### IDS_BOT_CUMMULATED_COST

```
LAMBDA(bot_name, bot_property, DVT_BOT_CUMMULATED_COST(bot_name, bot_property, LEFT(IDS_BOT_LEVEL(bot_name, bot_property),2)))
```

### IDS_BOT_LEVEL

```
LAMBDA(preset, bot_name, bot_property, IF(_IDS_READY(),
LET(
  preset_index, MATCH(preset, '_IDS'!$AV$2:$BE$2, 0),
  bot_offset, MATCH(bot_name, '_IDS'!$AT$3:$AT, FALSE),
  stat_offset, MATCH(bot_property, INDEX('_IDS'!$AU$3:$AU, bot_offset):INDEX('_IDS'!$AU$3:$AU, bot_offset +4), FALSE),
  line_offset, bot_offset + stat_offset -1,
  INDEX('_IDS'!$AV$3:$BE, line_offset, preset_index)
), "Loading..."))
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
LAMBDA(bot_name, bot_stat, IF(_IDS_READY(), LET(nameOffset, (MATCH(bot_name, '_IDS'!$AT$3:$AT$18, 0)), statRange, INDEX('_IDS'!$AU$3:$AU$18, nameOffset, 0):INDEX('_IDS'!$AU$3:$AU$18, nameOffset+3, 0), VLOOKUP(bot_stat, statRange, 2, 0)), "Loading..."))
```

### IDS_CARDS_IN_PRESET

```
LAMBDA(preset, card_name, IF(_IDS_READY(),
COUNTIF(IDS_CARD_PRESET(preset), card_name) > 0,
"Loading..."))
```

### IDS_CARD_LEVEL

```
LAMBDA(card_name, IF(_IDS_READY(), LET(level, XLOOKUP(card_name, '_IDS'!$AF$2:$AF$40, '_IDS'!$AG$2:$AG$40), IF(level="Locked", 1, level)), "Loading..."))
```

### IDS_CARD_MASTERY

```
LAMBDA(card_name, IF(_IDS_READY(), XLOOKUP(card_name, '_IDS'!$AF$2:$AF$40, '_IDS'!$AH$2:$AH$40), "Loading..."))
```

### IDS_CARD_PRESET

```
LAMBDA(preset, IF(_IDS_READY(), XLOOKUP(preset, '_IDS'!$AI$2:$AM$2, '_IDS'!$AI$3:$AM$30), "Loading..."))
```

### IDS_CARD_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$AI$2:$AM$2, '_IDS'!$AI$2:$AM$2<>""))
```

### IDS_DISSONANT_BOOST

```
LAMBDA(dissonance_type, current_tier, IF(_IDS_READY(), LET(DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CO$2:$CR$2, FALSE), DissonantPB, VLOOKUP(current_tier, '_IDS'!$CM$3:$CM$23, 2 + DissonanceOffset, FALSE), DissonantPBs, INDEX('_IDS'!$CO$3:$CR$3, DissonanceOffset):INDEX('_IDS'!$CO$26:$CR$26, DissonanceOffset), TTG_DISSONANT_UTILITY_BOOST(DissonantPB, DissonantPBs)), "Loading..."))
```

### IDS_DISSONANT_PB

```
LAMBDA(dissonance_type, tier, IF(_IDS_READY(),
LET(
  DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CO$2:$CR$2, FALSE),

VLOOKUP(tier, '_IDS'!$CM$3:$CR, 2 + DissonanceOffset, FALSE)),
"Loading..."))
```

### IDS_DISSONANT_PBS

```
LAMBDA(dissonance_type, IF(_IDS_READY(), LET(DissonanceOffset, MATCH(dissonance_type,'_IDS'!$CO$2:$CR$2, FALSE), INDEX('_IDS'!$CO$3:$CR$3, DissonanceOffset):INDEX('_IDS'!$CO$26:$CR$26, DissonanceOffset)), "Loading..."))
```

### IDS_GUARDIAN_LEVEL

```
LAMBDA(guardian_name, guardian_stat, IF(_IDS_READY(), LET(nameOffset, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0)), statRange, INDEX('_IDS'!$CA$2:$CC, nameOffset, 0):INDEX('_IDS'!$CA$2:$CC, nameOffset+3, 0), VLOOKUP(guardian_stat, statRange, 3, 0)), "Loading..."))
```

### IDS_GUARDIAN_OWN

```
LAMBDA(guardian_name, LET(
  off, (MATCH(guardian_name, '_IDS'!$BY$2:$BY, 0)),
  INDEX('_IDS'!$BY$4:$BY, off, 1)
))
```

### IDS_GUARDIAN_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CC$2:$CL$2, '_IDS'!$CC$2:$CL$2<>""))
```

### IDS_LAB_HAS_UNLOCKED

```
LAMBDA(lab_name, IF(_IDS_READY(),
LET(
  LabTierUnlock, DVT_LAB_UNLOCK_AT_TIER(lab_name),
  PlayerPbAtTier, IDS_PS_TIER_PB("Tier "&LabTierUnlock),
  PlayerPb, "T"&LabTierUnlock&" "&PlayerPbAtTier,
  DVT_HAS_LAB_UNLOCKED(lab_name, PlayerPb)),
"Loading..."))
```

### IDS_LAB_LEVEL

```
LAMBDA(lab_name, IFERROR(IF(_IDS_READY(),
XLOOKUP(lab_name, '_IDS'!$A$2:$A, '_IDS'!$B$2:$B),
"Loading..."), 0))
```

### IDS_LAB_TARGET

```
LAMBDA(lab_name, IFERROR(IF(_IDS_READY(),
XLOOKUP(lab_name, '_IDS'!$A$2:$A, '_IDS'!$C$2:$C),
"Loading..."), ))
```

### IDS_MOD_ARMOR_ASSIST_LEVEL

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BM$2, "Loading..."))
```

### IDS_MOD_ARMOR_ASSIST_MULT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BL$4, "Loading..."))
```

### IDS_MOD_ARMOR_ASSIST_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BL$9:$BL$25, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0), 1), "Loading..."))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_ARMOR_ASSIST_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BK$27:$BN,
  level, IDS_MOD_ARMOR_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
```

### IDS_MOD_ARMOR_ASSIST_SUBSTAT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BL$5, "Loading..."))
```

### IDS_MOD_ARMOR_BONUS

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BM$29:$BM$229), "Loading..."))
```

### IDS_MOD_ARMOR_LEVEL

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BL$29:$BL$229), "Loading..."))
```

### IDS_MOD_ARMOR_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BL$8:$BL$24, MATCH(preset, '_IDS'!$BK$7:$BK$23, 0), 1), "Loading..."))
```

### IDS_MOD_ARMOR_RARITY

```
LAMBDA(name, IF(_IDS_READY(), IFERROR(XLOOKUP(name, '_IDS'!$BK$27:$BK$227, '_IDS'!$BK$29:$BK$229), ""), "Loading..."))
```

### IDS_MOD_ARMOR_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_ARMOR_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_ARMOR_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BK$27:$BN,
  level, IDS_MOD_ARMOR_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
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
LAMBDA(IF(_IDS_READY(), '_IDS'!$BW$2, "Loading..."))
```

### IDS_MOD_CORE_ASSIST_MULT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BV$4, "Loading..."))
```

### IDS_MOD_CORE_ASSIST_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BV$9:$BV$25, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0), 1), "Loading..."))
```

### IDS_MOD_CORE_ASSIST_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_CORE_ASSIST_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_CORE_ASSIST_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BU$27:$BX,
  level, IDS_MOD_CORE_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
```

### IDS_MOD_CORE_ASSIST_SUBSTAT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BV$5, "Loading..."))
```

### IDS_MOD_CORE_BONUS

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BW$29:$BW$229), "Loading..."))
```

### IDS_MOD_CORE_LEVEL

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BV$29:$BV$229), "Loading..."))
```

### IDS_MOD_CORE_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BV$8:$BV$24, MATCH(preset, '_IDS'!$BU$7:$BU$23, 0), 1), "Loading..."))
```

### IDS_MOD_CORE_RARITY

```
LAMBDA(name, IF(_IDS_READY(), IFERROR(XLOOKUP(name, '_IDS'!$BU$27:$BU$227, '_IDS'!$BU$29:$BU$229), ""), "Loading..."))
```

### IDS_MOD_CORE_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_CORE_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_CORE_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BU$27:$BX,
  level, IDS_MOD_CORE_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_LEVEL

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BR$2, "Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_MULT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BQ$4, "Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BQ$9:$BQ$25, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0), 1), "Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_GENERATOR_ASSIST_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BP$27:$BS,
  level, IDS_MOD_GENERATOR_ASSIST_LEVEL(),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
```

### IDS_MOD_GENERATOR_ASSIST_SUBSTAT_CAP

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$BQ$5, "Loading..."))
```

### IDS_MOD_GENERATOR_BONUS

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BR$29:$BR$229), "Loading..."))
```

### IDS_MOD_GENERATOR_LEVEL

```
LAMBDA(name, IF(_IDS_READY(), XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BQ$29:$BQ$229), "Loading..."))
```

### IDS_MOD_GENERATOR_NAME

```
LAMBDA(preset, IF(_IDS_READY(), INDEX('_IDS'!$BQ$8:$BQ$24, MATCH(preset, '_IDS'!$BP$7:$BP$23, 0), 1), "Loading..."))
```

### IDS_MOD_GENERATOR_RARITY

```
LAMBDA(name, IF(_IDS_READY(), IFERROR(XLOOKUP(name, '_IDS'!$BP$27:$BP$227, '_IDS'!$BP$29:$BP$229), ""), "Loading..."))
```

### IDS_MOD_GENERATOR_SUBSTAT

```
LAMBDA(modname, statname, IF(_IDS_READY(),
LET(
  substats, IDS_MOD_GENERATOR_SUBSTATS(modname),
  substatNames, INDEX(substats, , 1),
  substatValues, INDEX(substats, , 4),
  IFERROR(XLOOKUP(statname, substatNames, substatValues), 0)
),
"Loading..."))
```

### IDS_MOD_GENERATOR_SUBSTATS

```
LAMBDA(name, IF(_IDS_READY(),
LET(
  mods, '_IDS'!$BP$27:$BS,
  level, IDS_MOD_GENERATOR_LEVEL(name),
  IDS_MOD_SUBSTATS_HELPER(name, level, mods)
),
"Loading..."))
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
LAMBDA(FILTER('_IDS'!$CW$2:$DA$2, '_IDS'!$CW$2:$DA$2<>""))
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
LAMBDA(usage, IFERROR(VLOOKUP(usage, '_IDS'!$DM$2:$DN$8, 2, FALSE), '_IDS'!$DN$2
))
```

### IDS_PS_COIN_MULTIPLIER

```
LAMBDA(IF(_IDS_READY(), IDS_PS_PLAYERDATA("Coin Multiplier"), "Loading..."))
```

### IDS_PS_FARMING_TIER

```
LAMBDA(IF(_IDS_READY(), '_IDS'!$CV$4, "Loading..."))
```

### IDS_PS_PLAYERDATA

```
LAMBDA(key, VLOOKUP(key, '_IDS'!$CU$3:$CV, 2, FALSE))
```

### IDS_PS_TIER_PB

```
LAMBDA(tiername, IF(_IDS_READY(),
XLOOKUP(TierName, '_IDS'!$CM$3:$CM, '_IDS'!$CN$3:$CN
),
"Loading..."))
```

### IDS_RELIC_STAT

```
LAMBDA(relic_stat, IF(_IDS_READY(),
IFERROR(XLOOKUP(relic_stat, '_IDS'!$AN$2:$AN, '_IDS'!$AO$2:$AO
), 0),
"Loading..."))
```

### IDS_THEMES_BOOST

```
LAMBDA(IF(_IDS_READY(), #REF!, "Loading..."))
```

### IDS_UW_COUNT

```
LAMBDA(COUNTIF('_IDS'!$Z:$Z, TRUE))
```

### IDS_UW_LEVEL

```
LAMBDA(uw_name, uw_stat, IFERROR(
  LET(
    nameOffset, (MATCH(uw_name, '_IDS'!$Z$2:$Z$41, 0)),
    statRange, INDEX('_IDS'!$AB$2:$AD$41, nameOffset, 0):INDEX('_IDS'!$AB$2:$AD$41, nameOffset+3, 0),
    
    VLOOKUP(uw_stat, statRange, 3, 0)
  ),
  0
))
```

### IDS_UW_OWN

```
LAMBDA(uw_name, IFERROR(LET(
  offset, MATCH(uw_name, '_IDS'!$Z$2:$Z$41, 0),
  INDEX('_IDS'!$Z$4:$Z$40, offset, 0)
), FALSE))
```

### IDS_UW_VALUE

```
LAMBDA(uw_name, uw_stat, IF(
  _IDS_READY(),
  DVT_UW_STAT(uw_name, uw_stat, LEFT(IDS_UW_LEVEL(uw_name, uw_stat), 2)),
  "Loading..."
))
```

### IDS_VAULT_LEVEL

```
LAMBDA(vault_stat, IF(_IDS_READY(),
XLOOKUP(vault_stat, '_IDS'!$AQ$2:$AQ, '_IDS'!$AR$2:$AR),
"Loading..."))
```

### IDS_WSE_LEVEL

```
LAMBDA(wse_name, IF(_IDS_READY(),
IFERROR(VLOOKUP(wse_name, '_IDS'!$R$2:$T, 3, FALSE), 0),
"Loading..."))
```

### IDS_WSE_PRESET_LEVEL

```
LAMBDA(preset, wse_name, IF(_IDS_READY(), LET(preset_index, MATCH(preset, '_IDS'!$T$2:$X$2, 0), wse_stats, '_IDS'!$R$4:$R$21, wse_values, INDEX('_IDS'!$T$4:$X$21, 0, preset_index), XLOOKUP(wse_name, wse_stats, wse_values)), "Loading..."))
```

### IDS_WS_PRESET_CASH_LEVEL

```
LAMBDA(preset, ws_name, IF(_IDS_READY(), LET(preset_index, MATCH(preset, '_IDS'!$G$2:$P$2, 0), ws_stats, '_IDS'!$F$4:$F$51, ws_values, INDEX('_IDS'!$G$4:$P$51, 0, preset_index + 1), XLOOKUP(ws_name, ws_stats, ws_values)), "Loading..."))
```

### IDS_WS_PRESET_COIN_LEVEL

```
LAMBDA(preset, ws_name, IF(_IDS_READY(), LET(preset_index, MATCH(preset, '_IDS'!$G$2:$P$2, 0), ws_stats, '_IDS'!$F$4:$F$51, ws_values, INDEX('_IDS'!$G$4:$P$51, 0, preset_index), XLOOKUP(ws_name, ws_stats, ws_values)), "Loading..."))
```

### IDS_WS_PRESET_LEVEL

```
LAMBDA(preset, ws_name, IF(_IDS_READY(),
MAX(IDS_WS_PRESET_COIN_LEVEL(preset, ws_name), IDS_WS_PRESET_CASH_LEVEL(preset, ws_name)),
"Loading..."))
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

### LAB_COIN_DISCOUNT

```
LAMBDA(IDS_LAB_LEVEL("Labs Coin Discount")*0.003)
```

### LAB_SPEED_TOTAL

```
LAMBDA((1+(IDS_LAB_LEVEL("Labs Speed")*0.02))*(1+IDS_RELIC_STAT("Lab Speed")))
```

### MODSTAT_ARMOR

```
LAMBDA(rarity, level, IF(AND(rarity<>"", level>0), ROUND(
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
)*IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1)+1, 3), 1))
```

### MODSTAT_CANNON

```
LAMBDA(rarity, level, IF(AND(rarity <> "", level > 0),
  ROUND(
    (
      VLOOKUP(
        SPLIT(rarity, " "),
        MOD_BASE_STAT_ARRAY, 2, false
      ) + SUMPRODUCT(
        IF(level > MOD_STEPS_INCREASE_NEXT,
          MOD_STEPS_INCREASE_NEXT - MOD_STEPS_INCREASE,
          IF(level < MOD_STEPS_INCREASE,
            0,
            level - MOD_STEPS_INCREASE
          )
        ),
        MOD_CANNON_INCREASE_ARRAY
      )
    ) * IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1) + 1,
    3
  ),
  1
))
```

### MODSTAT_CORE

```
LAMBDA(rarity, level, IF(AND(rarity <> "", level > 0),
  ROUND(
    (
      VLOOKUP(
        SPLIT(rarity, " "),
        MOD_BASE_STAT_ARRAY, 5, false
      ) + SUMPRODUCT(
        IF(level > MOD_STEPS_INCREASE_NEXT,
          MOD_STEPS_INCREASE_NEXT - MOD_STEPS_INCREASE,
          IF(level < MOD_STEPS_INCREASE,
            0,
            level - MOD_STEPS_INCREASE
          )
        ),
        MOD_CORE_INCREASE_ARRAY
      )
    ) * IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1) + 1,
    3
  ),
  1
))
```

### MODSTAT_GENERATOR

```
LAMBDA(rarity, level, IF(AND(rarity <> "", level > 0),
  ROUND(
    (
      VLOOKUP(
        SPLIT(rarity, " "),
        MOD_BASE_STAT_ARRAY, 4, false
      ) + SUMPRODUCT(
        IF(level > MOD_STEPS_INCREASE_NEXT,
          MOD_STEPS_INCREASE_NEXT - MOD_STEPS_INCREASE,
          IF(level < MOD_STEPS_INCREASE,
            0,
            level - MOD_STEPS_INCREASE
          )
        ),
        MOD_GENERATOR_INCREASE_ARRAY
      )
    ) * IF(RIGHT(rarity, 1) = "*", 1 + MID(rarity, 11, 1) * 0.04, 1) + 1,
    3
  ),
  1
))
```

### MOD_TOTAL_COINS_INVESTED

```
LAMBDA(preset, LET(
  START, DVT_Modules!$N$4,
  RANGE, DVT_Modules!$N$4:$N,
  INV, LAMBDA(lvl, IFERROR(IF(lvl>1, SUM(START:INDEX(RANGE, lvl-1)), 0), 0)),
  SUM(
    INV(IDS_MOD_CANNON_LEVEL(IDS_MOD_CANNON_NAME(preset))),
    INV(IDS_MOD_CANNON_ASSIST_LEVEL()),
    INV(IDS_MOD_ARMOR_LEVEL(IDS_MOD_ARMOR_NAME(preset))),
    INV(IDS_MOD_ARMOR_ASSIST_LEVEL()),
    INV(IDS_MOD_GENERATOR_LEVEL(IDS_MOD_GENERATOR_NAME(preset))),
    INV(IDS_MOD_GENERATOR_ASSIST_LEVEL()),
    INV(IDS_MOD_CORE_LEVEL(IDS_MOD_CORE_NAME(preset))),
    INV(IDS_MOD_CORE_ASSIST_LEVEL())
  )
))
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
LAMBDA(base, substat, hasperk, vault, (base+substat)*IF(HasPerk,2,1)*(1+vault*5%))
```

### STAT_UW_CL_FINAL_QTY

```
LAMBDA(base, substat, hasdc, FLOOR(base+substat) + IF(HasDC,0.6,0))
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
LAMBDA(base, substat, vault, (base+substat)*(1+vault*5%))
```

### STAT_UW_DW_FINAL_QTY

```
LAMBDA(base, substat, hasperk, FLOOR(base+substat+IF(hasperk,1,0)))
```

### STAT_UW_ILM_FINAL_DMG

```
LAMBDA(base, substat, vault, (base+substat)*(1+vault*5%))
```

### STAT_UW_ILM_FINAL_QTY

```
LAMBDA(base, substat, hasperk, FLOOR(base+substat+IF(hasperk,6,0)))
```

### STAT_UW_PS_FINAL_DMG

```
LAMBDA(base, substat, vault, (base+substat)*(1+vault*5%))
```

### STAT_UW_SL_FINAL_ANGLE

```
LAMBDA(base, substat, (base+substat))
```

### STAT_UW_SL_FINAL_DMG

```
LAMBDA(base, sl_lightrange, substat, relic, vault_uw, vault, has_perk, (base+substat)*(1+relic)*(1+vault_uw*5%)*(1+vault*5%)
*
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
LAMBDA(base, substat, vault, (base+substat)*(1+vault*5%))
```

### STAT_UW_SM_FINAL_QTY

```
LAMBDA(base, substat, has_perk, FLOOR((base+substat) + IF(has_perk, 4, 0)))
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

### TTG_DISSONANT_ATTACK_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + 4 * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_DISSONANT_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + 4 * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_DISSONANT_DEFENSE_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + 4 * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_DISSONANT_UTILITY_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + 2 * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_DISSONANT_UW_BOOST

```
LAMBDA(tier_pb, tiers_pb, echo_level, LET(
  waveToBonus, LAMBDA(x, (MIN(5000, VALUE(x))/5000)^1.75),
  current, waveToBonus(tier_pb),
  others, SUM(MAP(tiers_pb, waveToBonus)) - current,
  1 + 4 * (others * ((echo_level+1) * 0.5%) + current)
))
```

### TTG_GAME_SPEED

```
LAMBDA(displayed_speed, displayed_speed * IFS(
  displayed_speed >= 5, 0.8,
  displayed_speed >= 4.5, 0.82,
  displayed_speed >= 4, 0.84,
  displayed_speed >= 3.5, 0.88,
  displayed_speed >= 3, 0.92,
  displayed_speed >= 2.5, 0.95,
  displayed_speed >= 2, 1,
  displayed_speed >= 1, 1.07,
  TRUE, 1.07
))
```

### TTG_SPAWN_PER_SEC

```
LAMBDA(spawn_rate, has_eb, spawn_rate/100 * 8 *
IF(has_eb, 1.8, 1))
```

### UNFORMAT_NUMBER

```
LAMBDA(number, IFERROR(LET(
  CleanedNumber, SUBSTITUTE(number, ",", "."),
  value1, VALUE(LEFT(CleanedNumber, LEN(CleanedNumber)-1)),
  value2, VALUE(LEFT(CleanedNumber, LEN(CleanedNumber)-2)), 
    SWITCH(RIGHT(CleanedNumber, 2),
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
    SWITCH(CODE(RIGHT(CleanedNumber, 1)),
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
        CleanedNumber)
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
  ISERROR(currentVersion), "ID Error / Authorize",
  REGEXREPLACE(minimumVersion, "[0-9.]", "")<>REGEXREPLACE(currentVersion, "[0-9.]", ""), "Wrong ID: "&REGEXREPLACE(minimumVersion, "[0-9.]", "")&"<->"&REGEXREPLACE(currentVersion, "[0-9.]", ""),
  NOT(VERSION_AT_LEAST(currentVersion, minimumVersion)), "Please Update",
  TRUE, "✅"
))
```

### WSPATTACK_TOTAL_COINS_INVESTED

```
LAMBDA(level_range, name_range, LET(
  DMGPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage", FILTER(level_range, name_range="Damage +")+1),
  RAMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Rend Armor", FILTER(level_range, name_range="Rend Armor Mult +")+1),
  CFPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Critical Factor", FILTER(level_range, name_range="Critical Factor +")+1),
  DPMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Damage/Meter", FILTER(level_range, name_range="Damage / Meter +")+1),
  SCMPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Super Crit Mult", FILTER(level_range, name_range="Super Crit Multi +")+1),
  ASPDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Attack Speed", FILTER(level_range, name_range="Attack Speed +")+1),

SUM(DMGPlus, RAMPlus, CFPlus, DPMPlus, SCMPlus, ASPDPlus)))
```

### WSPCOST_SINGLE_ADJUSTED

```
LAMBDA(name, level, INDEX(
  DVT_Workshop!$I$3:$Z$602, 
  level, 
  MATCH(
    name,
    DVT_Workshop!$I$1:$Z$1, 
    0)
)*(1-IDS_VAULT_LEVEL("Enhancements Discount")*2.5%)*(1-0.3%*
IFS(
    ISNUMBER(MATCH(name, DVT_Workshop!$I$1:$N$1, 0)), IDS_LAB_LEVEL("Enhancement Attack - Coin Discount"),
    ISNUMBER(
MATCH(name, DVT_Workshop!$O$1:$T$1, 0)),
IDS_LAB_LEVEL("Enhancement Defense - Coin Discount"),
    ISNUMBER(
MATCH(name, DVT_Workshop!$U$1:$Z$1, 0)), 
IDS_LAB_LEVEL("Enhancement Utility - Coin Discount"),
    TRUE, 0
)))
```

### WSPCOST_SINGLE_ADJUSTED_CUMULATIVE

```
LAMBDA(name, level, SUM(INDEX(DVT_Workshop!$I$2:$Z$602, 1, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)):INDEX(DVT_Workshop!$I$2:$Z$602, level, MATCH(name, DVT_Workshop!$I$1:$Z$1, 0)))*(1-IDS_VAULT_LEVEL("Enhancements Discount")*2.5%))
```

### WSPDEFENSE_TOTAL_COINS_INVESTED

```
LAMBDA(level_range, name_range, LET(
  HPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health", FILTER(level_range, name_range="Health +")+1),
  HPRegenPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Health Regen", FILTER(level_range, name_range="Health Regen +")+1),
  DABSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Defense Absolute", FILTER(level_range, name_range="Defense Absolute +")+1),
  LMDPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Land Mine Damage", FILTER(level_range, name_range="Land Mine Damage +")+1),
  WallPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Wall Health", FILTER(level_range, name_range="Wall Health +")+1),
  OrbPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Orb Size", FILTER(level_range, name_range="Orb Size +")+1),

SUM(HPPlus, HPRegenPlus, DABSPlus, LMDPlus, WallPlus, OrbPlus)))
```

### WSPUTILITY_TOTAL_COINS_INVESTED

```
LAMBDA(level_range, name_range, LET(
  CashPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cash Bonus", FILTER(level_range, name_range="Cash Bonus +")+1),
  CoinPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Coin Bonus", FILTER(level_range, name_range="Coin Bonus +")+1),
  CPKPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Cells / Kill Bonus", FILTER(level_range, name_range="Cells / Kill Bonus +")+1),
  FUPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Free Upgrades", FILTER(level_range, name_range="Free Upgrades +")+1),
  RPPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Recovery Package", FILTER(level_range, name_range="Recovery Package +")+1),
  ELSPlus, WSPCOST_SINGLE_ADJUSTED_CUMULATIVE("Enemy Level Skips", FILTER(level_range, name_range="Enemy Level Skips +")+1),

SUM(CashPlus, CoinPlus, CPKPlus, FUPlus, RPPlus, ELSPlus)))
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
LAMBDA(IDS!$D$7)
```

