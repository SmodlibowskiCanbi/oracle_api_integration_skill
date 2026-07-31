# Approved Oracle and APEX API allowlist

This allowlist is derived from executable code in `pkg_body.sql` and `table.sql`. Standard PL/SQL control structures and ordinary SQL statements remain allowed. Do not add a different Oracle/APEX API merely because it is newer or more convenient.

## HTTP and REST

- `APEX_WEB_SERVICE.G_REQUEST_HEADERS.DELETE`
- `APEX_WEB_SERVICE.G_REQUEST_HEADERS(<index>).NAME`
- `APEX_WEB_SERVICE.G_REQUEST_HEADERS(<index>).VALUE`
- `APEX_WEB_SERVICE.MAKE_REST_REQUEST`
- `APEX_WEB_SERVICE.G_STATUS_CODE`

All HTTP calls must flow through the private `LAUNCH_API` helper. `UTL_HTTP`, `DBMS_CLOUD`, Java/external procedures, ORDS outbound calls, APEX REST Data Sources, APEX automations, and new HTTP wrappers are prohibited.

## APEX utilities

- `APEX_APPLICATION_GLOBAL.VC_ARR2`
- `APEX_UTIL.STRING_TO_TABLE`
- `V('APP_USER')`

## JSON construction

- `JSON_OBJECT_T`
- `JSON_OBJECT_T.PUT`
- `JSON_OBJECT_T.TO_STRING`
- `JSON_OBJECT_T.TO_CLOB`
- `JSON_ARRAY_T`
- `JSON_ARRAY_T.APPEND`

## JSON parsing

- SQL/JSON `JSON_TABLE`
- JSON path projections used by the source:
  - `$.choices[*]` with `$.message.content`
  - `$.message` with `$.content`

Do not substitute string-built JSON, another parser, or new response properties.

## CLOB and LOB handling

- `CLOB`
- `DBMS_LOB.GETLENGTH`

## String handling

- `SUBSTR`
- `UPPER`
- `REGEXP_REPLACE`
- Concatenation operator `||`

## SQL functions and expressions

- `COUNT`
- `NVL`
- `CASE`
- `USER`
- Sequence `<sequence>.NEXTVAL`
- `INSERT ... RETURNING ... INTO`

## Exception handling

- `RAISE_APPLICATION_ERROR`
- `PRAGMA EXCEPTION_INIT`
- `NO_DATA_FOUND`
- `WHEN OTHERS`

The source does not execute `SQLERRM`. If an explicitly requested repair must retain existing `SQLERRM`-based persistence, first assign `SQLERRM` to a PL/SQL variable and then use that variable in SQL; never embed `SQLERRM` directly in a SQL statement.

## Date and timestamp handling

- `SYSDATE`
- `TIMESTAMP(6)` data type

Do not replace `SYSDATE` with `SYSTIMESTAMP` in audit triggers.

## Diagnostic handling

No executable diagnostic package is source-derived. `DBMS_OUTPUT.PUT_LINE` appears only in comments and is not approved. Do not add logging, stack-formatting, or diagnostic APIs without explicit authorization and a source precedent.

## Source-derived SQL operations

The implementation uses static `SELECT`, `INSERT`, and `UPDATE`, cursor `FOR` loops, and `ORDER BY`. It uses explicit `COMMIT` only in routines whose transaction ownership is listed in `package-manifest.md`. `UNION ALL` and `INTERSECT` occur only inside prompt text, not executable SQL. No `DELETE`, `MERGE`, `ROLLBACK`, or dynamic SQL appears in executable package code.
