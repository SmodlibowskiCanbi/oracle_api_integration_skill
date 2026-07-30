# Validation checklist

## Gate 1: Source completeness

- [ ] Every supplied/repository SQL and supporting file is inventoried.
- [ ] Every object, routine, dependency, helper, configuration key, and call site is recorded.
- [ ] The full source set was searched before declaring an item absent.

## Gate 2: Architecture preservation

- [ ] Package count remains one unless the user explicitly authorized a change.
- [ ] `AP_CHATGPT_API_PKG` keeps its meaning and public/private boundaries.
- [ ] Dependency and call direction match `architecture.md`.
- [ ] No duplicated validation, configuration, endpoint, parser, or HTTP responsibility exists.

## Gate 3: API whitelist

- [ ] Every integration-specific API is listed in `oracle-api-whitelist.md`.
- [ ] `APEX_WEB_SERVICE.MAKE_REST_REQUEST` uses the supplied overload/argument pattern.
- [ ] No alternate HTTP/JSON/LOB/wallet/credential API appears.

## Gate 4: Helper integrity

- [ ] The leading three private helpers were compared with `immutable-helpers.sql`.
- [ ] Newline encoding was the only normalization.
- [ ] Every mismatch is failed or explicitly authorized.
- [ ] The `AP_API_OPENAI_STALE`/exception conflict is reported, not silently rewritten.

## Gate 5: Naming

- [ ] Every project object is uppercase, unquoted, `AP_`-prefixed where applicable, and at most 30 characters.
- [ ] Every table name is at most 27 characters.
- [ ] Every PK column is exactly `ID_{FULL_TABLE_NAME}`.
- [ ] Every trigger identifies its table and follows `_TRG_AUDYT`.
- [ ] Every sequence follows `_SEQ`.
- [ ] A calculated naming matrix is attached.

## Gate 6: Keys and auditing

- [ ] Every table has exactly one sequence-backed PK.
- [ ] Null-only sequence assignment occurs in the combined row trigger.
- [ ] All four exact audit columns/types exist.
- [ ] Audit values are assigned only in the trigger.
- [ ] Exact `NVL(V('APP_USER'), USER)` and `SYSDATE` statements and separate blocks remain.

## Gate 7: Configuration and secrets

- [ ] A configuration matrix maps every runtime value to `AP_API_STALE`.
- [ ] Existing keys were searched before proposing any key.
- [ ] No API key, endpoint, base URL, wallet value, token, or configurable value is hardcoded.
- [ ] No secret or full confidential payload appears in logs/errors/comments/tests.
- [ ] Missing configuration has no fallback.

## Gate 8: Response normalization

- [ ] Existing global response constants were searched.
- [ ] Approved constants are declared globally in `AP_CHATGPT_API_PKG` and used consistently.
- [ ] If the source still has no convention, implementation stopped instead of inventing one.
- [ ] Unexpected parse/HTTP errors are not silently suppressed in new code.

## Gate 9: Compilation and tests

- [ ] Objects were compiled in dependency order.
- [ ] Complete `USER_ERRORS` diagnostics were captured.
- [ ] No created/modified object is invalid.
- [ ] Existing tests passed.
- [ ] Key, audit, configuration, response, malformed JSON, auth/server error, and redaction behavior was tested where an environment exists.
- [ ] Unavailable runtime checks are identified without being mislabeled as passes.

## Gate 10: Regression review

- [ ] `scripts/validate_oracle_sql.py` passed for changed SQL.
- [ ] Every rule in `source-derived-conventions.md` was reviewed.
- [ ] No anti-drift stop condition was crossed.
- [ ] Diff contains no unrelated source change.

## Required final report

Use this exact status list:

```text
Skill creation: PASS/FAIL
All source files analyzed: PASS/FAIL
Package count preserved: PASS/FAIL
Package responsibilities preserved: PASS/FAIL
Oracle API whitelist created: PASS/FAIL
Immutable helpers preserved: PASS/FAIL
AP_ naming rules encoded: PASS/FAIL
30-character checks encoded: PASS/FAIL
Sequence/trigger PK rules encoded: PASS/FAIL
Audit rules encoded exactly: PASS/FAIL
AP_API_STALE rules encoded: PASS/FAIL
Response constants encoded: PASS/FAIL
SQLERRM safety rule encoded: PASS/FAIL
Examples created: PASS/FAIL
Skill validation completed: PASS/FAIL
```

For each failure, include the file, object, exact reason, and recommended correction. Then state exactly one:

```text
COMPLETE — SKILL CREATED AND VALIDATED
```

or:

```text
INCOMPLETE — VALIDATION FAILED
```

