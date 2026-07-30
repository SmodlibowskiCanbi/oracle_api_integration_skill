# Source inventory

## Contents

- Supplied files
- Database objects
- Package routines
- Dependencies and calls
- Configuration and HTTP flow
- Logging, exceptions, and transactions

All three supplied files were inspected in full. No seed data, views, indexes beyond primary-key indexes, tests, or database connection were supplied.

## Supplied files

| File | Object(s) | Responsibility |
| --- | --- | --- |
| `table.sql` | `AP_API_LOG`, `AP_API_STALE`, two PK constraints, two sequences, two combined audit/key triggers | Logging storage and key/value integration configuration |
| `pkg_spec.sql` | `AP_CHATGPT_API_PKG` specification | Seven public chat/request/mail operations |
| `pkg_body.sql` | `AP_CHATGPT_API_PKG` body | Configuration lookup, APEX REST execution, JSON request/response handling, chat persistence, and task-mail generation |

## Database objects

| Object | Type | Responsibility | Dependencies | Length |
| --- | --- | --- | --- | ---: |
| `AP_API_LOG` | Table | Stores endpoint, method, request/response, SQL error, call stack, additional text, error message, and audit data | APEX `V` function through trigger | 10 |
| `AP_API_LOG_PK` | PK constraint | Primary key on `ID_AP_API_LOG` | `AP_API_LOG` | 13 |
| `AP_API_LOG_SEQ` | Sequence | Generates `AP_API_LOG` identifiers | Trigger | 14 |
| `AP_API_LOG_TRG_AUDYT` | Trigger | Assigns null PK from sequence; maintains insert/update audit fields | `AP_API_LOG`, `AP_API_LOG_SEQ`, `V`, `USER`, `SYSDATE` | 20 |
| `AP_API_STALE` | Table | Key/value runtime configuration in `PARAMETR`, `WARTOSC` | APEX `V` function through trigger | 12 |
| `AP_API_STALE_PK` | PK constraint | Primary key on `ID_AP_API_STALE` | `AP_API_STALE` | 15 |
| `AP_API_STALE_SEQ` | Sequence | Generates `AP_API_STALE` identifiers | Trigger | 16 |
| `AP_API_STALE_TRG_AUDYT` | Trigger | Assigns null PK from sequence; maintains insert/update audit fields | `AP_API_STALE`, `AP_API_STALE_SEQ`, `V`, `USER`, `SYSDATE` | 22 |
| `AP_CHATGPT_API_PKG` | Package | Sole integration/business package | Objects and APIs below | 18 |

Both supplied tables have exactly one PK named `ID_{FULL_TABLE_NAME}`. The dominant key/audit structure is one combined row trigger with sequence suffix `_SEQ` and trigger suffix `_TRG_AUDYT`.

## Package routines

### Public specification

| Routine | Responsibility | Inbound/outbound calls |
| --- | --- | --- |
| `F_SEND_SINGLE_REQUEST` | Build one OpenAI/Ollama request, execute it, parse response content | Calls `pobierz_parametr`, `LAUNCH_API`; uses JSON object/array APIs and `JSON_TABLE` |
| `F_NEW_CHAT` | Insert a chat instance and return its trigger-generated ID | DML on `AP_OPENAI_CHAT_INSTANCE`; commits |
| `P_ADD_CHAT_MESSAGE` | Validate chat, persist user message, build history, execute request, persist answer | Calls `F_BUILD_JSON_BODY`, `F_SEND_SINGLE_REQUEST_JSON`; DML on chat tables; commits |
| `P_ADD_SYS_MESSAGE` | Validate chat; insert or update its single system message | DML on chat tables; commits |
| `F_NEW_CHAT_W_SYSTEM` | Build a fixed system prompt from table metadata; create chat and system message | Reads `AP_TABLE_PARAMETERS`; writes chat tables; commits |
| `P_MAIL_TASK_AGENT` | Validate task, choose system prompt, persist messages, request completion | Calls `pobierz_parametr` and public `F_SEND_SINGLE_REQUEST`; reads `TASKS`; writes `AP_AI_TASKS`; commits |
| `P_GROUP_MAIL_GENERATION` | Process planned queue rows and mark them completed | Calls public `P_MAIL_TASK_AGENT`; reads/updates `AP_AI_TASKS_QUEUE`; commits |

### Private body routines

| Routine | Kind | Responsibility | Status |
| --- | --- | --- | --- |
| `pobierz_parametr` | Function | Select one configuration value by key | Immutable reference; contains source table-name conflict and silent exception swallowing |
| `LAUNCH_API` | Procedure | Load wallet/key, set headers, call `APEX_WEB_SERVICE`, return body/status | Immutable reference |
| `zaktualizujListeParametrow` | Procedure | Append non-null colon-delimited request parameter names/values | Immutable reference; unused in supplied body |
| `F_SEND_SINGLE_REQUEST_JSON` | Function | Execute a prebuilt JSON request and parse provider-specific content | Private architecture routine |
| `F_BUILD_JSON_BODY` | Function | Build chat-history JSON and Ollama options | Private architecture routine |

Local naming is mixed: helpers use Polish descriptive names; public routines use `F_`/`P_`; parameters use `P_` and `PI_`; locals use `l_` and `v_`; exceptions use `e_`.

## Dependencies and calls

### Project-owned database objects

`AP_CHATGPT_API_PKG` references:

- `AP_API_OPENAI_STALE` in `%TYPE` anchors and configuration SQL (not supplied; conflicts with required `AP_API_STALE`)
- `AP_OPENAI_CHAT_INSTANCE`
- `AP_OPENAI_CHAT_MESSAGES`
- `AP_TABLE_PARAMETERS`
- `AP_AI_TASKS`
- `AP_AI_TASKS_QUEUE`
- `TASKS`
- itself through qualified calls to `AP_CHATGPT_API_PKG.F_SEND_SINGLE_REQUEST` and `AP_CHATGPT_API_PKG.P_MAIL_TASK_AGENT`

Only `AP_API_STALE` and `AP_API_LOG` DDL were supplied. The other table definitions and package dependencies cannot be validated.

### Oracle/APEX integration APIs

- `APEX_WEB_SERVICE.G_REQUEST_HEADERS.DELETE`
- indexed `APEX_WEB_SERVICE.G_REQUEST_HEADERS(n).NAME` and `.VALUE`
- `APEX_WEB_SERVICE.MAKE_REST_REQUEST` with named arguments `p_url`, `p_http_method`, `p_parm_name`, `p_parm_value`, `p_wallet_path`, `p_wallet_pwd`, `p_body`
- `APEX_WEB_SERVICE.G_STATUS_CODE`
- `APEX_APPLICATION_GLOBAL.VC_ARR2`
- `APEX_UTIL.STRING_TO_TABLE`
- `JSON_OBJECT_T`, `JSON_ARRAY_T`, their constructors and `PUT`, `APPEND`, `TO_STRING`, `TO_CLOB`
- SQL/JSON `JSON_TABLE`
- `DBMS_LOB.GETLENGTH`

`DBMS_OUTPUT.PUT_LINE` appears only in commented diagnostic lines and is not an active integration dependency.

## Configuration and HTTP flow

Observed parameter keys:

| Key | Purpose | Retrieved by | Used by | Secret |
| --- | --- | --- | --- | --- |
| `WALLET_PATH` | Oracle wallet filesystem path | `pobierz_parametr` | `LAUNCH_API` | Contextual |
| `WALLET_PASSWORD` | Wallet password | `pobierz_parametr` | `LAUNCH_API` | Yes |
| `API_KEY` | Bearer token/API key | `pobierz_parametr` | `LAUNCH_API` | Yes |
| `ENDPOINT_chat_completion` | OpenAI chat-completions URL/path | `pobierz_parametr` | Single-request functions | No |
| `ENDPOINT_OLLAMA_CHAT` | Ollama chat URL/path | `pobierz_parametr` | Single-request functions | No |
| `MAIL_SYSTEM_PROMPT` | Default mail system prompt | `pobierz_parametr` | Mail routines | Potentially sensitive |

No configuration seed rows were supplied. Exact spelling and case above come from call sites.

HTTP execution is centralized in `LAUNCH_API`: clear global request headers; set bearer authorization and JSON content type; call `MAKE_REST_REQUEST`; return the response CLOB and `G_STATUS_CODE`. Both providers use `POST`. No timeout or retry API appears.

## Validation, parsing, logging, exceptions, and transactions

- Chat/task validation uses `SELECT COUNT(*)` followed by `RAISE_APPLICATION_ERROR(-20020, ...)`.
- The single-message function checks response code string `'200'` and raises `-20010`; the JSON variant does not check status before parsing.
- OpenAI parsing uses `JSON_TABLE(... '$.choices[*]' ... '$.message.content')`.
- Ollama parsing uses `JSON_TABLE(... '$.message' ... '$.content')` then `REGEXP_REPLACE` to strip a `<think>` segment.
- Parse blocks return literal fallback messages for `NO_DATA_FOUND` and all other errors. This suppresses unexpected parsing exceptions and is noncompliant for new code under the explicit brief.
- Exceptions `e_response_code`/`e_response_status` are locally declared with `PRAGMA EXCEPTION_INIT(-20010/-20011)` but never explicitly raised by name.
- `AP_API_LOG` exists, but no supplied package routine writes it. There is no source logging procedure or request identifier model to reuse.
- Explicit `COMMIT` appears in chat creation/message/system-message and task-mail routines. HTTP-only functions do not commit. Preserve this observed ownership only when extending the same business operations; do not add commits elsewhere.

