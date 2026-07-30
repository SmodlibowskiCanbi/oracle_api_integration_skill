# Configuration and response rules

## Configuration matrix gate

Before implementing an endpoint, produce:

| Purpose | `PARAMETR` value | Retrieved by | Used by | Secret |
| --- | --- | --- | --- | --- |
| API key | Existing key | `pobierz_parametr` | `LAUNCH_API` | YES |
| Wallet path | Existing key | `pobierz_parametr` | `LAUNCH_API` | Contextual |
| Wallet password | Existing key | `pobierz_parametr` | `LAUNCH_API` | YES |
| Endpoint | Existing key | `pobierz_parametr` | Request function | NO |
| Other runtime value | Existing key | Existing owner | Existing owner | Classify |

Every row must resolve to `AP_API_STALE(PARAMETR, WARTOSC)`. Search DDL and seed data before proposing a key. When a key is missing, report it; generate seed DDL only if an established seed mechanism exists. Never substitute a literal fallback.

## Authoritative observed keys

The supplied package call sites use:

- `WALLET_PATH`
- `WALLET_PASSWORD`
- `API_KEY`
- `ENDPOINT_chat_completion`
- `ENDPOINT_OLLAMA_CHAT`
- `MAIL_SYSTEM_PROMPT`

Case is source evidence; do not normalize key spelling without existing rows or a migration. The source contains no seed rows, so presence and uniqueness remain runtime checks.

`AP_API_OPENAI_STALE` is not permitted. It appears only as an inconsistent package-body reference.

## Authentication and redaction

The baseline retrieves `API_KEY`, forms `Bearer <value>`, and assigns it to the `Authorization` request header. It sets `Content-Type` to `application/json`.

Never emit or persist:

- the key/token;
- the constructed authorization header;
- wallet password;
- full confidential request or response payloads;
- secret configuration values in compiler logs, tests, comments, examples, or documentation.

When logging metadata through an already existing target logger, log only a redacted endpoint classification, HTTP method, normalized status, request identifier, safe size/timing metadata, and a redacted error summary supported by that logger's contract.

## Endpoint behavior

The baseline retrieves complete provider-specific endpoint values and passes them directly as `p_url`. It contains no base URL + path composition helper and no URL normalization rules.

Therefore:

- reuse complete configured endpoints;
- keep provider selection in the request routine;
- do not concatenate hardcoded paths;
- do not invent an endpoint resolver/helper;
- stop if a new requirement needs base/path composition and the target repository has no established implementation.

## Response behavior found in source

| Provider | Success parse | Existing status behavior |
| --- | --- | --- |
| OpenAI | `JSON_TABLE` over `$.choices[*]`, content at `$.message.content` | One function requires string `'200'`; JSON-body function omits the status check |
| Ollama | `JSON_TABLE` over `$.message`, content at `$.content`, then `REGEXP_REPLACE` | Same inconsistency |

Existing parse fallbacks return `No content found in response` or `Error occurred while parsing response`. Do not introduce new silent exception conversion. Unexpected errors must propagate unless an established target error-mapping routine is found.

## Response-code constant map

No global response-code constant exists in the supplied specification. The only observed values are:

| Source symbol/literal | Meaning | HTTP/project association | Owner | Caller behavior |
| --- | --- | --- | --- | --- |
| `'200'` | HTTP success | HTTP 200 | Literal in `F_SEND_SINGLE_REQUEST` | Continue parsing |
| `-20010` | Non-200 response | Raised with message `Kod response <> 200.` | Local exception mapping/body call | Propagates |
| `-20011` | Intended response-status exception | No active raise/use supplied | Local `PRAGMA EXCEPTION_INIT` | Undefined |
| `-20020` | Invalid chat/task identifier | Business validation error | Public chat/mail routines | Propagates |

The brief requires normalized response codes as global constants in the existing package specification, but supplies no naming, data-type, normalized-category, or mapping convention. Do not declare invented constants as authoritative.

Required process:

1. Search the target repository for global response constants and their callers.
2. If found, reproduce names, types, values, ownership, and mappings exactly in `AP_CHATGPT_API_PKG`.
3. If absent, stop and report the gap with the observed table above.
4. Obtain explicit authorization for a proposed convention before replacing magic literals.

The proposed template in `examples.md` is illustrative only and must not be committed without that authorization.

