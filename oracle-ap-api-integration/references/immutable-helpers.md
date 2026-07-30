# Immutable helper catalog

The first three private routines in the supplied package body are immutable reference implementations. Their exact source text is stored in [immutable-helpers.sql](immutable-helpers.sql).

| Order | Helper | Signature/result | Side effects | Call sites | Exception behavior |
| ---: | --- | --- | --- | --- | --- |
| 1 | `pobierz_parametr` | `(p_parametr_nazwa IN VARCHAR2) RETURN VARCHAR2` | Reads one configuration row | `LAUNCH_API`, both request functions, mail routines | Returns null for every exception |
| 2 | `LAUNCH_API` | Endpoint/request/method/parameter arrays plus NOCOPY response/status outputs | Clears and sets APEX global headers; performs HTTP request | Both single-request functions | No local exception handler |
| 3 | `zaktualizujListeParametrow` | Four `VARCHAR2` parameters; two `IN OUT` lists | Mutates colon-delimited name/value lists | No supplied call site | No local exception handler |

Private `F_SEND_SINGLE_REQUEST_JSON` and `F_BUILD_JSON_BODY` are architecture-sensitive operational functions, but they are not part of the leading immutable-helper block. Preserve their visibility, responsibility, and call direction; adapt only provider/resource payload details when authorized.

## Integrity procedure

1. Locate the original package body in the target repository.
2. Extract each helper from its declaration through its terminating `END;`.
3. Normalize newline encoding only; do not normalize whitespace, case, comments, signatures, or statement text.
4. Compare it with the corresponding marked block in `immutable-helpers.sql`.
5. Fail on any difference unless the user explicitly authorized that exact helper change.

Never copy a helper under a new name, move it to the specification, add parameters, change modes/types, consolidate it, or replace its Oracle API.

## Mandatory conflict handling

The raw `pobierz_parametr` block references `AP_API_OPENAI_STALE`, while the explicit contract permits only `AP_API_STALE`. It also swallows all exceptions. Preserve the raw block as evidence and do not silently rewrite an existing source file.

For generated code:

- never introduce or retain `AP_API_OPENAI_STALE` as the runtime configuration source;
- never create another lookup helper;
- never reproduce silent exception swallowing in new code;
- stop and report that the existing immutable helper requires an explicitly authorized compatibility correction before a new package body can simultaneously satisfy helper integrity and the non-negotiable configuration/exception rules.

This stop condition resolves the contradictory requirements without inventing a third architecture.

