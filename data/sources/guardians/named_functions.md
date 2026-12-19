# Named functions / ranges — Guardians (Gv3.1.3)

Источник: defined names в xl/workbook.xml (26 LAMBDA, 18 диапазонов). Тела функций — как есть (Google Sheets).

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

### IDS_GUARDIAN_ALLY_COOLDOWN_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AL_COO,0)-2)
```

### IDS_GUARDIAN_ALLY_MAX_RECOVERY_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AL_MAX,0)-2)
```

### IDS_GUARDIAN_ALLY_RECOVERY_AMOUNT_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AL_REC,0)-2)
```

### IDS_GUARDIAN_ATTACK_COOLDOWN_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AT_COO,0)-2)
```

### IDS_GUARDIAN_ATTACK_PERCENTAGE_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AT_PER,0)-2)
```

### IDS_GUARDIAN_ATTACK_TARGETS_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_AT_TAR,0)-2)
```

### IDS_GUARDIAN_BOUNTY_COOLDOWN_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_BO_COO,0)-2)
```

### IDS_GUARDIAN_BOUNTY_MULTIPLIER_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_BO_MUL,0)-2)
```

### IDS_GUARDIAN_BOUNTY_TARGETS_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_BO_TAR,0)-2)
```

### IDS_GUARDIAN_FETCH_COOLDOWN_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_FE_COO,0)-2)
```

### IDS_GUARDIAN_FETCH_DOUBLE_FIND_CHANCE_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_FE_DOU,0)-2)
```

### IDS_GUARDIAN_FETCH_FIND_CHANCE_LEVEL

```
LAMBDA(level, MATCH(level,DVT_GAR_UG_FE_FIN,0)-2)
```

### IDS_GUARDIAN_PRESET_NAMES

```
LAMBDA(FILTER('_IDS'!$CC$2:$CL$2, '_IDS'!$CC$2:$CL$2<>""))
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
| `DVT_GAR_UG_AL_COO` | `DVT_Guardians!$R$3:$R$1000` |
| `DVT_GAR_UG_AL_MAX` | `DVT_Guardians!$Q$3:$Q$1000` |
| `DVT_GAR_UG_AL_REC` | `DVT_Guardians!$P$3:$P$1000` |
| `DVT_GAR_UG_AT_COO` | `DVT_Guardians!$F$3:$F$1000` |
| `DVT_GAR_UG_AT_PER` | `DVT_Guardians!$E$3:$E$1000` |
| `DVT_GAR_UG_AT_TAR` | `DVT_Guardians!$G$3:$G$1000` |
| `DVT_GAR_UG_BO_COO` | `DVT_Guardians!$AB$3:$AB$1000` |
| `DVT_GAR_UG_BO_MUL` | `DVT_Guardians!$AA$3:$AA$1000` |
| `DVT_GAR_UG_BO_TAR` | `DVT_Guardians!$AC$3:$AC$1000` |
| `DVT_GAR_UG_FE_COO` | `DVT_Guardians!$AL$3:$AL$1000` |
| `DVT_GAR_UG_FE_DOU` | `DVT_Guardians!$AN$3:$AN$1000` |
| `DVT_GAR_UG_FE_FIN` | `DVT_Guardians!$AM$3:$AM$1000` |
| `DVT_GAR_UG_SC_COO` | `DVT_Guardians!$BH$3:$BH$1000` |
| `DVT_GAR_UG_SC_DUR` | `DVT_Guardians!$BJ$3:$BJ$1000` |
| `DVT_GAR_UG_SC_RAN` | `DVT_Guardians!$BI$3:$BI$1000` |
| `DVT_GAR_UG_SU_CAS` | `DVT_Guardians!$AY$3:$AY$1000` |
| `DVT_GAR_UG_SU_COO` | `DVT_Guardians!$AW$3:$AW$1000` |
| `DVT_GAR_UG_SU_DUR` | `DVT_Guardians!$AX$3:$AX$1000` |
