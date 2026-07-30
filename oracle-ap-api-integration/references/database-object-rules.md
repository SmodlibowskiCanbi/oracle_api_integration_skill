# Database object rules

## Naming matrix gate

Calculate names before writing DDL:

| Object type | Proposed name | Related object | Length | Valid |
| --- | --- | --- | ---: | --- |
| Table | `AP_...` | — | `LENGTH(...)` | YES/NO |
| PK column | `ID_AP_...` | Full table name | `LENGTH(...)` | YES/NO |
| PK constraint | `AP_..._PK` | Table | `LENGTH(...)` | YES/NO |
| Sequence | `AP_..._SEQ` | Table | `LENGTH(...)` | YES/NO |
| Trigger | `AP_..._TRG_AUDYT` | Table | `LENGTH(...)` | YES/NO |
| Package | `AP_...` | — | `LENGTH(...)` | YES/NO |

Require uppercase, unquoted, meaningful identifiers with an `AP_` prefix and at most 30 characters. The PK column must be exactly `ID_{FULL_TABLE_NAME}`; therefore the table name may contain at most 27 characters. Shorten the table name itself using an abbreviation already found in the repository.

## Dominant derived names

- Sequence: `{FULL_TABLE_NAME}_SEQ`
- Combined key/audit trigger: `{FULL_TABLE_NAME}_TRG_AUDYT`
- PK constraint: `{FULL_TABLE_NAME}_PK`

The two supplied tables use these patterns consistently. Never shorten only the trigger's table component unless the full derived trigger exceeds 30 characters. If shortening is required, use a repository abbreviation and document the relationship.

## Table contract

Every table has one numeric PK column and the four audit columns:

```sql
ID_AP_EXAMPLE NUMBER NOT NULL,
AUDYT_DATA_INS TIMESTAMP(6),
AUDYT_DATA_UPD TIMESTAMP(6),
AUDYT_UZYT_INS VARCHAR2(60 BYTE),
AUDYT_UZYT_UPD VARCHAR2(60 BYTE)
```

Use explicit PK constraint DDL consistent with the target deployment style. Do not use identity columns, default sequence expressions, GUIDs, UUIDs, random values, `MAX(ID)+1`, or package/application assignment.

## Sequence contract

The supplied sequence options are:

```sql
MINVALUE 1
MAXVALUE 9999999999999999999999999999
INCREMENT BY 1
START WITH 1
CACHE 20
NOORDER
NOCYCLE
NOKEEP
NOSCALE
GLOBAL
```

Reproduce these options when the target database version supports them and the target repository uses the same export form. Do not introduce a different suffix or identity syntax.

## Combined key/audit trigger

Use one row-level combined trigger because both supplied tables do. The only adaptable identifiers are trigger, table, PK column, and sequence names.

```sql
CREATE OR REPLACE TRIGGER AP_EXAMPLE_TRG_AUDYT
BEFORE INSERT OR UPDATE ON AP_EXAMPLE
FOR EACH ROW
BEGIN
    IF INSERTING THEN
        IF :NEW.ID_AP_EXAMPLE IS NULL THEN
            :NEW.ID_AP_EXAMPLE := AP_EXAMPLE_SEQ.NEXTVAL;
        END IF;

        :NEW.AUDYT_UZYT_INS := NVL(V('APP_USER'), USER);
        :NEW.AUDYT_DATA_INS := SYSDATE;
    END IF;

    IF UPDATING THEN
        :NEW.AUDYT_UZYT_UPD := NVL(V('APP_USER'), USER);
        :NEW.AUDYT_DATA_UPD := SYSDATE;
    END IF;
END;
/
```

Preserve exactly:

- `BEFORE INSERT OR UPDATE`;
- `FOR EACH ROW`;
- null-only PK assignment inside the insert block;
- `NVL(V('APP_USER'), USER)`;
- `SYSDATE`;
- separate `IF INSERTING` and `IF UPDATING` blocks;
- no insert-audit update during update and no update-audit assignment during insert.

Do not populate audit columns in packages, APEX processes, clients, seed loaders, or tests.

## Dependency order

Create/compile in this order:

1. Tables.
2. PK and other constraints/indexes.
3. Sequences.
4. Combined triggers.
5. Package specifications.
6. Package bodies.
7. Other dependent objects.

After compilation, query:

```sql
SELECT name, type, line, position, text
  FROM user_errors
 WHERE name IN (<UPPERCASE_CHANGED_OBJECT_NAMES>)
 ORDER BY name, sequence;
```

Any row is a failed compilation gate.

