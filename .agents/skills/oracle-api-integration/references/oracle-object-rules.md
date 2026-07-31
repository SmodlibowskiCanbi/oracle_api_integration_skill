# Oracle object rules

## Contents

- Source inventory
- Source table shapes
- Identifier rules
- Tables and primary keys
- Sequences and triggers
- Immutable audit contract
- Configuration table
- Package naming and scope

## Source inventory

The supplied source defines these objects:

| Object type | Name | Source | Purpose |
|---|---|---|---|
| Table | `AP_API_LOG` | `table.sql` | Stores API call/error details and audit metadata. |
| Primary-key column | `ID_AP_API_LOG` | `table.sql` | Sequence-backed numeric key for `AP_API_LOG`. |
| PK constraint | `AP_API_LOG_PK` | `table.sql` | Primary-key constraint on `ID_AP_API_LOG`. |
| Sequence | `AP_API_LOG_SEQ` | `table.sql` | Generates `AP_API_LOG` keys. |
| Trigger | `AP_API_LOG_TRG_AUDYT` | `table.sql` | Generates missing keys and maintains audit columns. |
| Table | `AP_API_STALE` | `table.sql` | Canonical `PARAMETR`/`WARTOSC` API configuration store. |
| Primary-key column | `ID_AP_API_STALE` | `table.sql` | Sequence-backed numeric key for `AP_API_STALE`. |
| PK constraint | `AP_API_STALE_PK` | `table.sql` | Primary-key constraint on `ID_AP_API_STALE`. |
| Sequence | `AP_API_STALE_SEQ` | `table.sql` | Generates `AP_API_STALE` keys. |
| Trigger | `AP_API_STALE_TRG_AUDYT` | `table.sql` | Generates missing keys and maintains audit columns. |
| Package spec/body | `AP_CHATGPT_API_PKG` | `pkg_spec.sql`, `pkg_body.sql` | Owns transport, configuration lookup, request/response JSON, chat persistence, validation, and queued mail generation. |

The package also depends on database objects not defined in the supplied DDL: `AP_OPENAI_CHAT_INSTANCE`, `AP_OPENAI_CHAT_MESSAGES`, `AP_TABLE_PARAMETERS`, `AP_AI_TASKS`, `AP_AI_TASKS_QUEUE`, and `TASKS`. Do not infer their DDL.

## Source table shapes

`AP_API_LOG` contains:

| Column | Type/constraint |
|---|---|
| `ID_AP_API_LOG` | `NUMBER NOT NULL`, primary key |
| `ENDPOINT` | `VARCHAR2(500 CHAR)` |
| `HTTP_METHOD` | `VARCHAR2(20 CHAR)` |
| `RESPONSE_CODE` | `VARCHAR2(40 CHAR)` |
| `REQUEST_PARAMETERS` | `VARCHAR2(1000 CHAR)` |
| `REQUEST` | `CLOB` |
| `RESPONSE` | `CLOB` |
| `SQL_ERROR` | `VARCHAR2(4000 CHAR)` |
| `CALL_STACK` | `CLOB` |
| `ADDITIONAL_TEXT` | `CLOB` |
| `ERRMESSAGE` | `VARCHAR2(4000 CHAR)` |
| `AUDYT_UZYT_INS` | `VARCHAR2(60 CHAR)` |
| `AUDYT_DATA_INS` | `TIMESTAMP(6)` |
| `AUDYT_UZYT_UPD` | `VARCHAR2(60 CHAR)` |
| `AUDYT_DATA_UPD` | `TIMESTAMP(6)` |

`AP_API_STALE` contains:

| Column | Type/constraint |
|---|---|
| `ID_AP_API_STALE` | `NUMBER NOT NULL`, primary key |
| `PARAMETR` | `VARCHAR2(400 CHAR)` |
| `WARTOSC` | `VARCHAR2(4000 CHAR)` |
| `AUDYT_UZYT_INS` | `VARCHAR2(60 CHAR)` |
| `AUDYT_DATA_INS` | `TIMESTAMP(6)` |
| `AUDYT_UZYT_UPD` | `VARCHAR2(60 CHAR)` |
| `AUDYT_DATA_UPD` | `TIMESTAMP(6)` |

## Identifier rules

- Start every application table, sequence, trigger, and package with `AP_`.
- Use uppercase unquoted identifiers only.
- Keep every Oracle identifier at 30 characters or fewer.
- Because a trigger/sequence name must contain the complete table name, normally keep a newly designed table name at 26 characters or fewer.
- Do not rename or translate established identifiers.

## Tables and primary keys

- Name every new table `AP_<PURPOSE>`.
- Give every table one numeric primary-key column named exactly `ID_<FULL_TABLE_NAME>`.
- Populate the key with the table's dedicated sequence, only in its trigger.
- Do not use identity columns, GUID/UUID values, application-generated keys, or `MAX(id) + 1`.
- Allow an approved migration to provide a key; only call `NEXTVAL` when `:NEW.ID_<FULL_TABLE_NAME> IS NULL`.
- Follow the supplied PK-constraint style `<FULL_TABLE_NAME>_PK` when a constraint name is required.

## Sequences

- Use one sequence per table.
- Name it `<FULL_TABLE_NAME>_SEQ`, starting with `AP_`.
- Keep the complete name at 30 characters or fewer.
- Follow the source attributes unless the task explicitly requires different deployment attributes:
  `MINVALUE 1`, large numeric `MAXVALUE`, `INCREMENT BY 1`, `CACHE 20`, `NOORDER`, `NOCYCLE`, `NOKEEP`, `NOSCALE`, `GLOBAL`.

## Triggers

- Use one `BEFORE INSERT OR UPDATE ... FOR EACH ROW` trigger per table.
- The established source suffix is `_TRG_AUDYT`; use `<FULL_TABLE_NAME>_TRG_AUDYT` only when it fits within 30 characters. If it does not, shorten the table name rather than omit the complete table name.
- Assign a missing sequence-backed key at the beginning of the `INSERTING` branch.
- Keep insert and update audit handling in two independent `IF` blocks.

Required structure:

```sql
IF INSERTING THEN
    IF :NEW.ID_<FULL_TABLE_NAME> IS NULL THEN
        :NEW.ID_<FULL_TABLE_NAME> := <FULL_TABLE_NAME>_SEQ.NEXTVAL;
    END IF;

    :NEW.AUDYT_UZYT_INS := NVL(V('APP_USER'), USER);
    :NEW.AUDYT_DATA_INS := SYSDATE;
END IF;

IF UPDATING THEN
    :NEW.AUDYT_UZYT_UPD := NVL(V('APP_USER'), USER);
    :NEW.AUDYT_DATA_UPD := SYSDATE;
END IF;
```

## Immutable audit contract

Every new table must contain exactly:

```sql
AUDYT_DATA_INS TIMESTAMP(6);
AUDYT_DATA_UPD TIMESTAMP(6);
AUDYT_UZYT_INS VARCHAR2(60 BYTE);
AUDYT_UZYT_UPD VARCHAR2(60 BYTE);
```

Do not rename, translate, resize, retype, default, or populate these columns outside the trigger. Preserve `V('APP_USER')`, `USER`, `NVL`, `SYSDATE`, and the separate `IF INSERTING` / `IF UPDATING` blocks. Do not substitute `SYS_CONTEXT`, `COALESCE`, `SYSTIMESTAMP`, `ELSIF`, application SQL, page processes, or column defaults.

The supplied DDL spells its existing character-length semantics as `CHAR`; the explicit rule for newly created tables is `BYTE`. Do not rewrite existing DDL solely for that difference.

## Configuration table

`AP_API_STALE` is canonical. Its configuration columns are:

```text
PARAMETR VARCHAR2(400 CHAR)
WARTOSC VARCHAR2(4000 CHAR)
```

Retrieve every endpoint, endpoint component, API key, wallet path, wallet password, and equivalent integration setting with `pobierz_parametr`. Preserve key capitalization exactly. Never introduce `AP_API_OPENAI_STALE`.

Do not put secrets or real sensitive payloads in DDL, packages, examples, logs, fixtures, JavaScript, APEX processes, or source control.

## Package naming and scope

- Start package names with `AP_`, keep them uppercase/unquoted, and limit them to 30 characters.
- Preserve `AP_CHATGPT_API_PKG` as the only integration package in this architecture.
- Do not reorganize routines into generic utility, transport, JSON, logging, or validation packages.
