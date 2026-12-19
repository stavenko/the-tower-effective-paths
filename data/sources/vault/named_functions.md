# Named functions / ranges — Vault (Vv4.2.0)

Источник: defined names в xl/workbook.xml (8 LAMBDA, 2 диапазонов). Тела функций — как есть (Google Sheets).

## LAMBDA functions

### DVT_VAULT_COST

```
LAMBDA(upgrade, level, LET(
  Row, MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$200,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$200,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  INDEX(
    DVT_VAULT!$D$2:$AAA$200,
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
    DVT_VAULT!$A$2:$A$200,
    0
  ),
  MaxLevel, INDEX(
    DVT_VAULT!$B$2:$B$200,
    Row
  ),
  Lvl, MIN(
    level,
    MaxLevel
  ),
  SUM(
    INDEX(
      DVT_VAULT!$D$2:$AAA$200,
      Row,
      1
    ):
    INDEX(
      DVT_VAULT!$D$2:$AAA$200,
      Row,
      Lvl
    )
  )
)))
```

### DVT_VAULT_MAX_LEVEL

```
LAMBDA(upgrade, INDEX(
  DVT_VAULT!$B$2:$B$200,
  MATCH(
    upgrade,
    DVT_VAULT!$A$2:$A$200,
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

### IDS_PS_PLAYERDATA

```
LAMBDA(key, VLOOKUP(key, '_IDS'!$CU$3:$CV, 2, FALSE))
```

### IDS_VAULT_LEVEL

```
LAMBDA(upgrade, IF(_IDS_READY(),
XLOOKUP(upgrade, '_IDS'!$AQ$2:$AQ, '_IDS'!$AR$2:$AR),
"Loading..."))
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
| `RelicID` | `IDS!$E$9` |
| `RelicValidation` | `IDS!$F$7` |
