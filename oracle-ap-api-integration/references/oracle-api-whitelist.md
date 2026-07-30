# Oracle integration API whitelist

This is a closed integration-specific whitelist extracted from active supplied code. General SQL and PL/SQL constructs remain allowed. Search all source files again before concluding that another API is necessary; if it remains absent, stop and report the gap.

## HTTP, headers, wallet, and response

| API/pattern | Permitted use | Required calling pattern |
| --- | --- | --- |
| `APEX_WEB_SERVICE.G_REQUEST_HEADERS.DELETE` | Clear session-global request headers | Call immediately before assigning request headers |
| `APEX_WEB_SERVICE.G_REQUEST_HEADERS(n).NAME/.VALUE` | Set request headers | Index 1 authorization, index 2 JSON content type in the baseline |
| `APEX_WEB_SERVICE.MAKE_REST_REQUEST` | Perform REST call | Named args: `p_url`, `p_http_method`, `p_parm_name`, `p_parm_value`, `p_wallet_path`, `p_wallet_pwd`, `p_body` |
| `APEX_WEB_SERVICE.G_STATUS_CODE` | Read HTTP response status | Assign to caller-owned response-code variable after request |
| `APEX_APPLICATION_GLOBAL.VC_ARR2` | Query parameter arrays | Preserve declared type |
| `APEX_UTIL.STRING_TO_TABLE` | Convert colon-delimited parameter strings to `VC_ARR2` | Use same overload as supplied |

The wallet path is passed as `'file:' || l_wallet_path`; the password is passed through `p_wallet_pwd`. Do not log either. No timeout, retry, credential-store, OAuth, proxy, BLOB, or cookie API appears.

## JSON and LOB

| API/pattern | Permitted use |
| --- | --- |
| `JSON_OBJECT_T()` | Construct JSON objects |
| `JSON_OBJECT_T.PUT` | Add scalar/object/array members |
| `JSON_OBJECT_T.TO_STRING` | Serialize for length calculation |
| `JSON_OBJECT_T.TO_CLOB` | Serialize request body |
| `JSON_ARRAY_T()` | Construct arrays |
| `JSON_ARRAY_T.APPEND` | Append message objects |
| SQL `JSON_TABLE` | Parse provider response content |
| `DBMS_LOB.GETLENGTH` | Calculate serialized request length |

No `APEX_JSON`, `JSON_ELEMENT_T.PARSE`, `DBMS_JSON`, `UTL_HTTP`, `DBMS_CLOUD`, or third-party JSON/HTTP client is authorized.

## Language and SQL operations used with integration flow

The source uses `UPPER`, `NVL`, `SUBSTR`, `REGEXP_REPLACE`, `V('APP_USER')`, `USER`, `SYSDATE`, `SELECT INTO`, cursor `FOR` loops, `COUNT(*)`, DML with `RETURNING INTO`, `RAISE_APPLICATION_ERROR`, `PRAGMA EXCEPTION_INIT`, and standard exceptions such as `NO_DATA_FOUND`. These are language/SQL patterns, not permission to add another integration API.

## Project-owned calls

Permitted only in the responsibility described in `architecture.md`:

- `pobierz_parametr`
- `LAUNCH_API`
- `zaktualizujListeParametrow`
- `F_SEND_SINGLE_REQUEST_JSON`
- `F_BUILD_JSON_BODY`
- public calls within `AP_CHATGPT_API_PKG`

Search the target repository for additional existing project helpers before adding functionality. Do not create a substitute helper.

## Explicitly unapproved

Unless newly found in authoritative project source, do not use:

- `UTL_HTTP`;
- `DBMS_CLOUD`;
- `APEX_EXEC`;
- `APEX_JSON`;
- alternate overloads of `APEX_WEB_SERVICE.MAKE_REST_REQUEST`;
- Java/external stored procedures;
- dynamic SQL for HTTP/JSON/configuration;
- external or third-party libraries;
- new retry, timeout, wallet, credential, encoding, BLOB, multipart, or OAuth APIs.

`DBMS_OUTPUT.PUT_LINE` occurs only in comments and is not whitelisted for production logging.

