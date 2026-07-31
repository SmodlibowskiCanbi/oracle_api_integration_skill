# API integration pattern

## Configuration and endpoint model

`AP_API_STALE` stores configuration as exact `PARAMETR`/`WARTOSC` pairs. `pobierz_parametr` selects a single `WARTOSC` by exact key and returns `NULL` on every exception.

Known keys:

| Key | Role |
|---|---|
| `WALLET_PATH` | Wallet filesystem path; `LAUNCH_API` prefixes it with `file:`. |
| `WALLET_PASSWORD` | Wallet password passed to `APEX_WEB_SERVICE`. |
| `API_KEY` | Bearer API key. |
| `ENDPOINT_chat_completion` | Complete OpenAI chat-completion endpoint value. |
| `ENDPOINT_OLLAMA_CHAT` | Complete Ollama chat endpoint value. |
| `MAIL_SYSTEM_PROMPT` | Default mail-generation system prompt. |

Preserve key spelling and capitalization. The source does not build endpoints from base URLs and paths. Do not concatenate, normalize slashes, hardcode paths, or invent a URL builder. For a new endpoint, require an exact user/project-approved configuration key and retrieve its value with `pobierz_parametr`.

## Transport contract

`LAUNCH_API` alone:

1. Loads `WALLET_PATH`, `WALLET_PASSWORD`, and `API_KEY`.
2. Deletes existing `APEX_WEB_SERVICE.G_REQUEST_HEADERS`.
3. Sets header 1 to `Authorization: Bearer <API key>`.
4. Sets header 2 to `Content-Type: application/json`.
5. Calls `APEX_WEB_SERVICE.MAKE_REST_REQUEST` with URL, method, parallel query arrays, wallet path/password, and CLOB body.
6. Assigns the response CLOB to `P_RESPONSE_OUT`.
7. Assigns `APEX_WEB_SERVICE.G_STATUS_CODE` to `P_RESPONSE_CODE_OUT`.

Do not duplicate header/wallet logic in endpoint routines. Do not add authentication schemes, headers, retries, timeouts, logging, exception handling, commits, or fallback transports to this helper.

## Endpoint routine sequence

Use the closest existing endpoint and retain this order:

1. Normalize provider selection with `UPPER`.
2. Resolve the complete endpoint with `pobierz_parametr`.
3. Resolve optional model/input behavior without changing accepted inputs.
4. Build optional colon-delimited query strings with `zaktualizujListeParametrow` when parameters exist.
5. Convert both strings with `APEX_UTIL.STRING_TO_TABLE` to parallel `APEX_APPLICATION_GLOBAL.VC_ARR2` arrays, even when the strings are null.
6. Construct JSON with `JSON_OBJECT_T` and `JSON_ARRAY_T`; use `put` and `append`.
7. Convert the request to CLOB with `to_clob`.
8. Call `LAUNCH_API` with named arguments and the configured endpoint.
9. Retain the response CLOB and response-code string.
10. Compare the response code to a used package-specification constant such as `GC_HTTP_OK`, never a raw executable literal.
11. Raise the established application error for an unacceptable status.
12. Parse the response with the matching `JSON_TABLE` projection.
13. Apply the established `SUBSTR` limit and provider-specific cleanup.
14. Return or map the result.
15. Preserve the matching local parse exception behavior and transaction ownership.

Do not force a chat JSON shape onto a non-chat endpoint; copy only the transport and structural flow, then use the endpoint schema explicitly supplied by the user/project.

## `F_SEND_SINGLE_REQUEST` structural example

### Request

- Optional system message: `{ "role": "system", "content": P_SYSTEM_MESSAGE }`.
- Required user message: `{ "role": "user", "content": P_MESSAGE }`.
- Root properties: `model`, `messages`.
- Ollama-only properties:
  - Calculate `num_ctx` as `DBMS_LOB.GETLENGTH(l_request_json.to_string()) + 2000`.
  - Put it inside `options`.
  - Put `stream` as `FALSE`.
- Method: `POST`.

The legacy source hardcodes fallback models `gpt-4.1` and `gemma3:27b`. Preserve these in untouched legacy code. Do not invent a model configuration key for new work; use an exact existing/project-approved key if configuration is requested.

### Response and errors

- A response code other than 200 raises `RAISE_APPLICATION_ERROR(-20010, 'Kod response <> 200.')`.
- OpenAI: project `$.choices[*].message.content`.
- Ollama: project `$.message.content`, then remove the established `<think>...</think>` segment with the existing regular expression.
- Project into `VARCHAR2(4000 CHAR)` and return `SUBSTR(..., 1, 3999)`.
- Local `NO_DATA_FOUND` returns `No content found in response`.
- Other local parsing errors return `Error occurred while parsing response`.

`F_SEND_SINGLE_REQUEST_JSON` follows the same endpoint, array, transport, and parsing patterns but the supplied legacy version does not check its HTTP response code. Do not silently treat that omission as a universal pattern; when modifying endpoint code, apply the explicit response-constant rule and preserve/report behavioral changes.

## Validation and persistence patterns

- Accept OpenAI provider aliases `OPENAI` and `OPEN_AI`; otherwise follow the source's Ollama branch.
- Validate chat/task existence with `SELECT COUNT(*)` before persistence.
- Use error `-20020` with the existing Polish message for invalid chat/task IDs.
- Preserve explicit commits only in the routines listed as transaction owners in `package-manifest.md`.
- Do not move validation to a shared helper or add new validation that changes accepted input unless explicitly requested.

## Security

- Never emit or log the resolved `API_KEY`, bearer header, wallet password, or complete sensitive request.
- `AP_API_LOG` exists in the DDL, but the package does not write it. Do not infer a logging requirement or add logging.
