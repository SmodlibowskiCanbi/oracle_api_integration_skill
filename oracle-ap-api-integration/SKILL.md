---
name: oracle-ap-api-integration
description: Develop, extend, review, or validate Oracle Database PL/SQL REST API integrations that must preserve the supplied AP_ project architecture, AP_API_STALE configuration model, APEX_WEB_SERVICE and Oracle JSON calling patterns, package boundaries, immutable helpers, sequence/trigger keys, and exact audit behavior. Use for new endpoints, packages, tables, triggers, configuration, response handling, JSON/CLOB work, error handling, architecture reviews, or drift checks in this project family. Do not use for generic Oracle design, ORDS endpoint publication, non-database clients, or redesigns that intentionally replace the source architecture.
---

# Oracle AP API Integration

Treat the supplied repository SQL as the architectural source of truth. Apply explicit requirements in this skill before source patterns, then official Oracle/APEX documentation, then general practice. Preserve architecture; do not modernize it incidentally.

## Required references

Load references only when their topic is in scope:

- Read [source-inventory.md](references/source-inventory.md) before deciding a source object, dependency, key, helper, or convention is absent.
- Read [architecture.md](references/architecture.md) before creating or changing any package, public routine, validation, persistence, or HTTP flow.
- Read [database-object-rules.md](references/database-object-rules.md) before creating a table, sequence, trigger, constraint, index, view, or package.
- Read [oracle-api-whitelist.md](references/oracle-api-whitelist.md) before calling an Oracle/APEX integration, JSON, HTTP, LOB, encoding, wallet, or credential API.
- Read [immutable-helpers.md](references/immutable-helpers.md) and compare against [immutable-helpers.sql](references/immutable-helpers.sql) before generating or modifying the package body.
- Read [configuration-and-response.md](references/configuration-and-response.md) before adding configuration, endpoints, authentication, models, or response handling.
- Read [source-derived-conventions.md](references/source-derived-conventions.md) before implementing PL/SQL or reviewing formatting, parameters, transactions, JSON, and exceptions.
- Read [examples.md](references/examples.md) when a source-compatible template is needed.
- Read [validation-checklist.md](references/validation-checklist.md) before implementation and again before reporting completion.
- Read [creation-validation-report.md](references/creation-validation-report.md) only when auditing how this skill was derived and validated.

Search the target repository and all supplied source files with `rg` before asserting that a helper, constant, parameter, package, or pattern does not exist.

## Mandatory workflow

Execute these gates in order:

1. Inspect the target repository and locate all DDL, package specs/bodies, triggers, sequences, configuration seed data, tests, and deployment scripts.
2. Inventory every supplied source-of-truth file and object. Record responsibilities, dependencies, calls, helpers, configuration, endpoint/HTTP/JSON behavior, exceptions, logging, transactions, and naming.
3. Search all source files for relevant existing packages, routines, constants, parameter keys, and immutable helpers.
4. Load the package responsibility matrix in `architecture.md`.
5. Load the permitted API list in `oracle-api-whitelist.md`.
6. Prepare a configuration matrix mapping every runtime value to an existing `AP_API_STALE.PARAMETR`.
7. Prepare an object naming matrix with exact character counts for every proposed identifier.
8. Reject the plan while any identifier exceeds 30 characters, lacks the required `AP_` prefix, or yields an invalid `ID_{FULL_TABLE_NAME}`.
9. Prepare a file-by-file implementation plan in dependency order. Keep the package count and responsibility boundaries unchanged.
10. Implement by adapting only resource-specific parts. Reuse existing public interfaces and immutable helpers; never duplicate HTTP, endpoint, validation, or configuration logic.
11. Compile objects in dependency order: tables, constraints, sequences, triggers, package specifications, package bodies, then dependent objects.
12. Query `USER_ERRORS` or capture equivalent complete compiler diagnostics for every created or modified PL/SQL object.
13. Run existing tests. When a database is unavailable, run static validation and state which runtime checks were not executed.
14. Compare generated files against every reference and run `scripts/validate_oracle_sql.py` on the changed SQL.
15. Report evidence for source completeness, architecture, whitelist, helper integrity, naming, keys/audit, configuration, response normalization, compilation, tests, and regression review.

Do not begin implementation until the naming and configuration matrices are complete. Do not report success while a created or modified object is invalid.

## Architecture rule

The supplied baseline has exactly one project package: `AP_CHATGPT_API_PKG`. Preserve one package and its direction of calls. Public operations remain in its specification; configuration lookup, HTTP execution, request-history construction, and internal response parsing remain private in its body. Do not infer permission to create another package.

The baseline contains source conflicts recorded in `architecture.md`. Apply the documented decision; do not invent a third pattern. A stop-and-report outcome is correct when the source lacks an authoritative convention.

## NON-NEGOTIABLE PROHIBITIONS

- No project table or applicable project object without an uppercase `AP_` prefix.
- No identifier longer than 30 characters and no quoted or case-sensitive identifier.
- No primary key other than `ID_{FULL_TABLE_NAME}` and no table name that makes that column exceed 30 characters.
- No identity, GUID/UUID, random, `MAX(ID)+1`, caller-managed, package-managed, or application-managed primary key.
- No missing mandatory audit column and no audit assignment outside the row trigger.
- No audit logic that differs from the exact statements and separate insert/update blocks in `database-object-rules.md`.
- No hardcoded API key, token, authorization value, base URL, endpoint path, wallet value, or configurable integration value.
- No configuration source other than `AP_API_STALE(PARAMETR, WARTOSC)`.
- No Oracle/APEX HTTP, JSON, LOB, wallet, credential, header, body, or response API outside `oracle-api-whitelist.md`.
- No modification, renaming, duplication, visibility change, or relocation of an immutable helper.
- No package addition, deletion, merge, split, or responsibility change.
- No duplicate validation, endpoint construction, configuration lookup, response parsing, or HTTP execution.
- No response-code magic number when an approved global constant exists.
- No invented response-constant name or normalized value when the source has no authoritative pattern; stop and report the gap.
- No API keys, bearer tokens, authorization headers, passwords, secrets, or full confidential payloads in logs, errors, comments, documentation, or tests.
- No `WHEN OTHERS THEN NULL`, silent unexpected-exception suppression, or new code patterned on the baseline's noncompliant swallowing helper.
- No direct `SQLERRM` expression inside `INSERT`, `UPDATE`, `MERGE`, or other SQL; assign it to a PL/SQL variable first.
- No accidental commit, retry loop, dynamic SQL, Java stored procedure, external procedure, or third-party library.

Stop and report before violating any prohibition. A perceived improvement is not authorization.

## Exact key and audit contract

Use a row-level `BEFORE INSERT OR UPDATE` table trigger. In its insert block, assign `TABLE_SEQ.NEXTVAL` only when `:NEW.ID_<TABLE>` is null. Preserve these audit statements exactly:

```sql
IF INSERTING THEN
    :NEW.AUDYT_UZYT_INS := NVL(V('APP_USER'), USER);
    :NEW.AUDYT_DATA_INS := SYSDATE;
END IF;

IF UPDATING THEN
    :NEW.AUDYT_UZYT_UPD := NVL(V('APP_USER'), USER);
    :NEW.AUDYT_DATA_UPD := SYSDATE;
END IF;
```

Use exactly:

```sql
AUDYT_DATA_INS TIMESTAMP(6);
AUDYT_DATA_UPD TIMESTAMP(6);
AUDYT_UZYT_INS VARCHAR2(60 BYTE);
AUDYT_UZYT_UPD VARCHAR2(60 BYTE);
```

The dominant supplied pattern uses one combined trigger with suffix `_TRG_AUDYT` for sequence assignment and audit maintenance, and a sequence suffix `_SEQ`.

## Configuration and secrets

Resolve every runtime integration value through the existing `pobierz_parametr` access path, backed by `AP_API_STALE`. Search existing `PARAMETR` values before proposing one. Never use the source body's unresolved `AP_API_OPENAI_STALE` reference in generated code.

If a required parameter or seed convention is absent, report it and stop. Generate seed DDL only when the target repository already uses seed DDL. Never add a hardcoded fallback.

## Validation and evidence

Use the bundled validator:

```text
python scripts/validate_oracle_sql.py <changed.sql> [<changed.sql> ...]
  --package-body <package-body.sql>
  --immutable-reference references/immutable-helpers.sql
```

Treat static validation as supplemental to Oracle compilation. With a database connection, test sequence assignment, insert/update audit behavior, configuration lookup, success and non-success responses, malformed JSON, missing configuration, authentication failure, server errors, and secret redaction without touching production data.

End with the PASS/FAIL report defined in `validation-checklist.md`. List every failed file/object, exact reason, and correction. Report `COMPLETE` only when every mandatory skill-creation gate passes; distinguish unavailable runtime checks from failures.
