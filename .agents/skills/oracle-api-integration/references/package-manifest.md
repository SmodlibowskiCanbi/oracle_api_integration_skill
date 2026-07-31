# Package manifest

## Package-count invariant

The exact supplied integration package count is **1**. Future work may not add, remove, split, merge, or replace integration packages unless the user explicitly authorizes an architectural change.

## Package

| Package | Specification | Body | Purpose | Public routines | Immutable private helpers | Called packages/APIs | Configuration keys | Supported endpoints | Response codes | Important validations |
|---|---|---|---|---|---|---|---|---|---|---|
| `AP_CHATGPT_API_PKG` | `pkg_spec.sql` | `pkg_body.sql` | Owns configuration lookup, HTTP transport, endpoint selection, request JSON, provider-specific response parsing, chat persistence, task-mail generation, and their validations. | `F_SEND_SINGLE_REQUEST`; `F_NEW_CHAT`; `P_ADD_CHAT_MESSAGE`; `P_ADD_SYS_MESSAGE`; `F_NEW_CHAT_W_SYSTEM`; `P_MAIL_TASK_AGENT`; `P_GROUP_MAIL_GENERATION` | `pobierz_parametr`; `LAUNCH_API`; `zaktualizujListeParametrow` | `APEX_WEB_SERVICE`; `APEX_UTIL`; `APEX_APPLICATION_GLOBAL`; `JSON_OBJECT_T`; `JSON_ARRAY_T`; `JSON_TABLE`; `DBMS_LOB`; self-qualified calls to `AP_CHATGPT_API_PKG` | `WALLET_PATH`; `WALLET_PASSWORD`; `API_KEY`; `ENDPOINT_chat_completion`; `ENDPOINT_OLLAMA_CHAT`; `MAIL_SYSTEM_PROMPT` | Complete endpoint values selected by provider for OpenAI chat completion and Ollama chat; HTTP method `POST` (helper default is `GET`) | `'200'` means success in legacy `F_SEND_SINGLE_REQUEST`; future executable comparisons must use `GC_HTTP_OK CONSTANT VARCHAR2(3) := '200'` in the spec | Provider normalization with `UPPER`; OpenAI aliases `OPENAI`/`OPEN_AI`; optional system message; default provider/model selection; chat/task existence via `COUNT(*)`; local JSON parse exception handling; `-20010` non-200 response; `-20020` invalid chat/task |

## Public interface

| Routine | Signature/responsibility | Transaction behavior |
|---|---|---|
| `F_SEND_SINGLE_REQUEST` | Builds a single-message chat request, calls the provider endpoint, checks HTTP 200, parses provider-specific content, and returns up to 3999 characters. | No explicit commit. |
| `F_NEW_CHAT` | Inserts a chat instance and returns its sequence/trigger-generated ID. | Commits. |
| `P_ADD_CHAT_MESSAGE` | Validates a chat, stores the user message, rebuilds full history, calls the API, and stores the response. | Commits. |
| `P_ADD_SYS_MESSAGE` | Validates a chat, inserts its first system message or updates the only existing one. | Commits. |
| `F_NEW_CHAT_W_SYSTEM` | Creates a chat with a generated system prompt based on `AP_TABLE_PARAMETERS`. | Commits. |
| `P_MAIL_TASK_AGENT` | Validates a task, resolves/stores a system prompt, calls the API, and stores generated mail content. | Commits. |
| `P_GROUP_MAIL_GENERATION` | Processes `PLANNED` rows from `AP_AI_TASKS_QUEUE`, invokes `P_MAIL_TASK_AGENT`, and marks each row `COMPLETED`. | The called routine commits; this routine also commits. |

## Private routines

| Routine | Responsibility | Visibility/immutability |
|---|---|---|
| `pobierz_parametr` | Selects `WARTOSC` from `AP_API_STALE` by exact `PARAMETR`; returns `NULL` for every exception. | Private and immutable. |
| `LAUNCH_API` | Loads wallet/key settings, resets and sets two headers, calls `APEX_WEB_SERVICE.MAKE_REST_REQUEST`, and returns the body/status through `IN OUT` parameters. | Private and immutable. |
| `zaktualizujListeParametrow` | Appends non-null query parameter names/values to parallel colon-delimited strings. | Private and immutable. |
| `F_SEND_SINGLE_REQUEST_JSON` | Converts a supplied `JSON_OBJECT_T` to CLOB, calls the selected endpoint, and parses provider-specific content. | Private; not one of the three immutable helper extracts. |
| `F_BUILD_JSON_BODY` | Builds a provider-compatible JSON request from persisted chat history plus the new user message. | Private; not one of the three immutable helper extracts. |

Do not expose private routines in the specification.

## Responsibility and dependency direction

All integration responsibilities remain inside `AP_CHATGPT_API_PKG`:

1. Endpoint/business routines call the private JSON and transport routines.
2. `F_SEND_SINGLE_REQUEST` and `F_SEND_SINGLE_REQUEST_JSON` call `pobierz_parametr` and `LAUNCH_API`.
3. `LAUNCH_API` alone configures headers/wallets and calls `APEX_WEB_SERVICE`.
4. Database tables never call package transport logic.

Do not add an HTTP client, utility, JSON, validation, or logging package.

## Data dependencies

- Canonical configuration: `AP_API_STALE`.
- Chat state: `AP_OPENAI_CHAT_INSTANCE`, `AP_OPENAI_CHAT_MESSAGES`.
- Prompt metadata: `AP_TABLE_PARAMETERS`.
- Task mail: `TASKS`, `AP_AI_TASKS`, `AP_AI_TASKS_QUEUE`.
- Supplied but not called by the package: `AP_API_LOG`.

## Endpoint, JSON, and validation details

- `ENDPOINT_chat_completion` and `ENDPOINT_OLLAMA_CHAT` are treated as complete configured endpoint values; no base URL/path builder appears.
- Query parameter strings are converted with `APEX_UTIL.STRING_TO_TABLE` into `APEX_APPLICATION_GLOBAL.VC_ARR2`.
- Requests use `JSON_OBJECT_T`, `JSON_ARRAY_T`, `put`, `append`, `to_string`, and `to_clob`.
- OpenAI responses use `$.choices[*].message.content`; Ollama responses use `$.message.content`.
- Content projection is `VARCHAR2(4000 CHAR)` and returned through `SUBSTR(..., 1, 3999)`.
- Ollama output is cleaned with `REGEXP_REPLACE(..., '<think>.*?</think>[\s\S]*', '', 1, 1, 'n')`.
- Local parsing returns `No content found in response` for `NO_DATA_FOUND` and `Error occurred while parsing response` for other exceptions.
- Legacy declarations associate `-20010` and `-20011` with local exceptions but do not raise those named exceptions; `-20011` is unused.

## Response-code constant rule

The supplied body contains a raw `'200'` comparison and the supplied specification contains no constant style. Explicit task rules take precedence for future edits: declare only the actually used constant:

```sql
GC_HTTP_OK CONSTANT VARCHAR2(3) := '200';
```

Use `GC_HTTP_OK` in the body. Do not add unused constants or retain raw executable HTTP status literals.
