# Validation checklist

Mark every applicable item `PASS`, `FAIL`, or `NOT RUN`, with evidence. Explain every `FAIL` and `NOT RUN`.

## Contents

1. File and source scope
2. Object naming and audit implementation
3. Configuration, security, and package architecture
4. Immutable helpers and HTTP/API use
5. Responses, JSON, PL/SQL safety, and transactions
6. Compile/runtime validation and final report assertions

## 1. File and source scope

- [ ] Read the nearest `AGENTS.md`, relevant SQL files, and all skill references.
- [ ] Modify only files required by the API-integration request.
- [ ] Record every affected database object and source inconsistency.

## 2. Object naming

- [ ] Every new table, sequence, trigger, and package starts with `AP_`.
- [ ] All new identifiers are uppercase, unquoted, and no longer than 30 characters.
- [ ] Each trigger name contains its complete table name.
- [ ] Each table's primary-key column is exactly `ID_<FULL_TABLE_NAME>`.
- [ ] Each table has one dedicated `<FULL_TABLE_NAME>_SEQ`.
- [ ] No identity, GUID/UUID, application-generated, or `MAX(id) + 1` key exists.
- [ ] The trigger assigns `NEXTVAL` only when the incoming primary key is null.

Static search examples:

```text
Search CREATE TABLE|SEQUENCE|TRIGGER|PACKAGE and measure every captured identifier.
Search GENERATED.*IDENTITY|SYS_GUID|MAX\s*\(.*\)\s*\+\s*1.
```

## 3. Audit implementation

- [ ] All four required audit columns exist with exact names.
- [ ] Types are `TIMESTAMP(6)`, `TIMESTAMP(6)`, `VARCHAR2(60 BYTE)`, `VARCHAR2(60 BYTE)`.
- [ ] Audit columns have no defaults.
- [ ] The trigger contains the immutable insert and update statements.
- [ ] The two branches are separate `IF` statements, not `ELSIF`.
- [ ] No package, application SQL, or APEX process assigns audit columns.

Compare the trigger text to `oracle-object-rules.md`; differences in `V('APP_USER')`, `USER`, `NVL`, `SYSDATE`, assignment target, or branch structure are failures.

## 4. Configuration and security

- [ ] `AP_API_STALE` is the only configuration-table identifier.
- [ ] No `AP_API_OPENAI_STALE` occurrence remains in generated Oracle code.
- [ ] Every endpoint/component, API key, wallet path/password, and equivalent setting is loaded through `pobierz_parametr`.
- [ ] Configuration-key spelling/capitalization matches an approved project key.
- [ ] No endpoint URL/path, real API key, wallet password, token, authorization header value, client secret, or complete sensitive payload is hardcoded or logged.
- [ ] No package constant duplicates a configuration value.

## 5. Package architecture

- [ ] Integration package count remains exactly one: `AP_CHATGPT_API_PKG`.
- [ ] No utility, HTTP client, JSON, validation, transport, or logging package was added.
- [ ] Package responsibilities and dependency direction match `package-manifest.md`.
- [ ] No routine moved between packages or changed public/private visibility without authorization.
- [ ] Public signatures remain compatible unless explicitly changed.
- [ ] Polish identifiers/comments and established capitalization remain intact.

## 6. Immutable helpers

- [ ] `pobierz_parametr`, `LAUNCH_API`, and `zaktualizujListeParametrow` match `immutable-helpers.sql`.
- [ ] No parameters, modes, defaults, local declarations, headers/order, wallet handling, API call arguments, status assignment, exceptions, comments, or control flow changed.
- [ ] The only accepted source-extract token normalization is `AP_API_OPENAI_STALE` to canonical `AP_API_STALE`.

Use a whitespace-preserving diff after applying only that canonical table-name substitution to the source extract.

## 7. HTTP and API use

- [ ] `UTL_HTTP` appears nowhere in generated code, dynamic SQL, wrappers, examples, or recommendations.
- [ ] No `DBMS_CLOUD`, Java/external procedure, ORDS outbound, REST Data Source, APEX automation, or new HTTP abstraction was introduced.
- [ ] Every HTTP call uses `LAUNCH_API` and its `APEX_WEB_SERVICE` route.
- [ ] Header and wallet setup exist only in `LAUNCH_API`.
- [ ] Query parameters use colon-delimited parallel strings, `APEX_UTIL.STRING_TO_TABLE`, and `APEX_APPLICATION_GLOBAL.VC_ARR2`.
- [ ] Only APIs in `approved-api-allowlist.md` are used.

## 8. Responses and JSON

- [ ] Each actually used HTTP code has one package-specification constant of the correct string type.
- [ ] No raw HTTP status literal appears in an executable package-body comparison.
- [ ] No unused HTTP constants exist.
- [ ] JSON uses the established object types, `put`, `append`, and `to_clob`/`to_string` choices.
- [ ] JSON property names and `JSON_TABLE` paths match the documented endpoint schema.
- [ ] Projection widths, `SUBSTR` limit, cleanup, and local parse exceptions match the closest source routine.
- [ ] The response body remains available for established error handling.

Static search examples:

```text
Search comparisons for ['"]\d{3}['"] in package bodies.
Search JSON_OBJECT_T|JSON_ARRAY_T|JSON_TABLE|to_clob|to_string.
```

## 9. PL/SQL safety and transactions

- [ ] Existing exception numbers and meanings are preserved.
- [ ] `SQLERRM` is never called directly inside `INSERT`, `UPDATE`, `MERGE`, or `DELETE`.
- [ ] No unauthorized `COMMIT` or `ROLLBACK` was added.
- [ ] No dynamic SQL, retry, timeout, overload, new object type, or new framework was introduced.
- [ ] No apparently unused helper was removed without evidence and approval.

## 10. Compile and runtime validation

When an approved database connection is available:

- [ ] Compile changed tables and sequences in dependency order.
- [ ] Compile changed triggers.
- [ ] Compile each changed package specification before its body.
- [ ] Query `USER_ERRORS` for each changed object.
- [ ] Query `USER_OBJECTS` and confirm no affected object is `INVALID`.
- [ ] Run the narrowest endpoint test with fake/non-sensitive data.
- [ ] Confirm the expected response code, JSON mapping, and exception path.
- [ ] Confirm inserted/updated rows receive sequence and audit values from triggers.

Without a database connection, mark every compile/runtime item `NOT RUN` and state that validation was static only.

## 11. Final report assertions

- [ ] List files and objects changed.
- [ ] List helpers reused, keys referenced, and response constants added/used.
- [ ] Report static, compile, and runtime checks separately.
- [ ] List exact unresolved inconsistencies or state none.
- [ ] Confirm `UTL_HTTP` was not used.
