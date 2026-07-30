# Source-compatible examples

These examples are anonymized structural templates. Replace only text marked adaptable. Do not copy illustrative placeholders as approved project conventions.

## 1. Naming matrix

| Object type | Proposed name | Related object | Length | Valid |
| --- | --- | --- | ---: | --- |
| Table | `AP_CLIENT_SYNC` | — | 14 | YES |
| PK column | `ID_AP_CLIENT_SYNC` | `AP_CLIENT_SYNC` | 17 | YES |
| PK constraint | `AP_CLIENT_SYNC_PK` | `AP_CLIENT_SYNC` | 17 | YES |
| Sequence | `AP_CLIENT_SYNC_SEQ` | `AP_CLIENT_SYNC` | 18 | YES |
| Trigger | `AP_CLIENT_SYNC_TRG_AUDYT` | `AP_CLIENT_SYNC` | 24 | YES |

Adaptable: the resource term `CLIENT_SYNC`, using an abbreviation already present in the project. Immutable: prefixes/suffixes, full-table PK derivation, exact length calculation, and 30-character limit.

## 2. Table, sequence, key, and audit trigger

```sql
CREATE TABLE AP_CLIENT_SYNC
(
    ID_AP_CLIENT_SYNC NUMBER NOT NULL,
    EXTERNAL_ID       VARCHAR2(100 BYTE),
    STATUS            VARCHAR2(40 BYTE),
    AUDYT_DATA_INS    TIMESTAMP(6),
    AUDYT_DATA_UPD    TIMESTAMP(6),
    AUDYT_UZYT_INS    VARCHAR2(60 BYTE),
    AUDYT_UZYT_UPD    VARCHAR2(60 BYTE),
    CONSTRAINT AP_CLIENT_SYNC_PK PRIMARY KEY (ID_AP_CLIENT_SYNC)
);

CREATE SEQUENCE AP_CLIENT_SYNC_SEQ
    MINVALUE 1
    MAXVALUE 9999999999999999999999999999
    INCREMENT BY 1
    START WITH 1
    CACHE 20
    NOORDER
    NOCYCLE
    NOKEEP
    NOSCALE
    GLOBAL;

CREATE OR REPLACE TRIGGER AP_CLIENT_SYNC_TRG_AUDYT
BEFORE INSERT OR UPDATE ON AP_CLIENT_SYNC
FOR EACH ROW
BEGIN
    IF INSERTING THEN
        IF :NEW.ID_AP_CLIENT_SYNC IS NULL THEN
            :NEW.ID_AP_CLIENT_SYNC := AP_CLIENT_SYNC_SEQ.NEXTVAL;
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

Adaptable: table/resource columns and the five consistently derived identifiers. Immutable: PK/audit definitions, null-only sequence assignment, trigger timing/level, audit expressions, and separate insert/update blocks.

## 3. Configuration matrix and retrieval

```text
| Purpose       | PARAMETR value         | Retrieved by      | Used by              | Secret |
| API key       | API_KEY                | pobierz_parametr  | LAUNCH_API            | YES    |
| Wallet path   | WALLET_PATH            | pobierz_parametr  | LAUNCH_API            | NO     |
| Wallet secret | WALLET_PASSWORD        | pobierz_parametr  | LAUNCH_API            | YES    |
| Endpoint      | EXISTING_RESOURCE_KEY  | pobierz_parametr  | request operation     | NO     |
```

Call the existing helper; do not duplicate its SQL:

```sql
l_endpoint := pobierz_parametr('EXISTING_RESOURCE_KEY');

IF l_endpoint IS NULL THEN
    RAISE_APPLICATION_ERROR(-20010, 'Missing required API configuration.');
END IF;
```

`EXISTING_RESOURCE_KEY` is adaptable only after finding that exact row/key in repository seed data or the database. Do not expose the value. The call must ultimately read `AP_API_STALE`; resolve the immutable-helper conflict before compiling new code.

## 4. Endpoint and HTTP boundary

```sql
LAUNCH_API(
    P_ENDPOINT_IN       => l_endpoint,
    P_HTTP_METHOD_IN    => 'POST',
    P_REQUEST_IN        => l_request,
    P_PARM_NAME_IN      => l_param_names,
    P_PARM_VALUE_IN     => l_param_values,
    P_RESPONSE_OUT      => l_response,
    P_RESPONSE_CODE_OUT => l_response_code
);
```

Adaptable: configured endpoint key, payload members, and provider-specific parser. Immutable: direct configured endpoint use, explicit method, centralized `LAUNCH_API`, request/response types, and named arguments. Do not concatenate a base URL or path unless an authoritative helper is discovered.

## 5. Helper reuse

```text
Need configuration? -> call pobierz_parametr
Need REST execution? -> call LAUNCH_API
Need colon-list query parameters? -> call zaktualizujListeParametrow
Need chat history JSON? -> call F_BUILD_JSON_BODY
Need prebuilt JSON execution? -> call F_SEND_SINGLE_REQUEST_JSON
```

Never copy a helper into a new package or publish a private helper.

## 6. Response constants: proposed only

The source provides no global-constant convention. This is a review proposal, not an authorized implementation:

```sql
CREATE OR REPLACE PACKAGE AP_CHATGPT_API_PKG AS
    C_HTTP_OK CONSTANT VARCHAR2(50) := '200'; -- PROPOSED; obtain approval
    -- Existing public signatures remain unchanged.
END;
/
```

Before using this, search for an existing constant name/type/value. If none exists, stop and obtain approval. Once approved, replace body comparisons with the approved constant; do not scatter literals or create another package.

## 7. Safe error persistence

```sql
DECLARE
    l_error_message VARCHAR2(4000);
BEGIN
    -- Existing operation.
    NULL;
EXCEPTION
    WHEN OTHERS THEN
        l_error_message := SQLERRM;

        UPDATE AP_CLIENT_SYNC
           SET STATUS = 'ERROR'
         WHERE ID_AP_CLIENT_SYNC = l_id;

        -- Persist l_error_message only in an established, non-secret error field
        -- or logger; do not invent a logging contract.
        RAISE;
END;
/
```

The variable assignment and final `RAISE` are immutable safety rules. The table, status, key, and established error persistence target are adaptable. Never embed `SQLERRM` directly in SQL.

## 8. Package responsibility boundary

```text
AP_CHATGPT_API_PKG public operation
  validates the business identifier and owns persistence/commit
  -> private request builder owns payload shape
  -> pobierz_parametr owns configuration access
  -> LAUNCH_API owns headers, wallet, HTTP call, raw status/body
  -> provider-specific parser owns content extraction
```

Do not move validation into `LAUNCH_API`, HTTP into a business routine, or configuration SQL into arbitrary routines.

## 9. Realistic workflow

For “add a POST integration for client synchronization”:

1. Search all SQL for client-related package routines, endpoint keys, response constants, and logging helpers.
2. Confirm the one-package model and select the existing public operation to extend; stop if a new public routine/package is required without authorization.
3. Produce naming and configuration matrices.
4. Reuse `pobierz_parametr` for the existing endpoint key and `LAUNCH_API` for the call.
5. Construct JSON only with `JSON_OBJECT_T`/`JSON_ARRAY_T`; parse only with `JSON_TABLE`.
6. Keep persistence and commit in the public business operation.
7. Add a table only with the table/sequence/combined-trigger template above.
8. Compile in dependency order, inspect `USER_ERRORS`, run existing tests, run the bundled static validator, compare immutable helpers, and report every gate.

