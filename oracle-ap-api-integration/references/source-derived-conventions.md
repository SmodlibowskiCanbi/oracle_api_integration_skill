# Source-derived conventions

| Rule | Evidence | Strength | Applies when | Exceptions/conflicts |
| --- | --- | --- | --- | --- |
| Prefix public functions `F_` and public procedures `P_` | All seven public routines in `AP_CHATGPT_API_PKG` | Mandatory | Adding an authorized public routine to the existing package | No public constants exist |
| Use `PI_` for primary input identifiers/models and `P_` for other parameters | Package spec/body signatures | Contextual | Matching an adjacent signature | Source is inconsistent (`P_PROVIDER`, `P_MESSAGE`) |
| Use `l_` for local low-level request/JSON variables and `v_` for business locals | Package body | Contextual | Adding locals near analogous code | Mixed usage exists; follow nearest routine |
| Use `e_` for local exception names | Request functions | Contextual | Adding an authorized named exception | Existing named exceptions are partly unused |
| Keep private helpers before public implementations | Body order | Mandatory | Modifying the package body | Private JSON helpers occur between public routines; retain established order |
| Separate routine blocks with a long hyphen comment | Package body | Contextual | Formatting additions | Hyphen counts vary |
| Use named notation for `APEX_WEB_SERVICE.MAKE_REST_REQUEST` | `LAUNCH_API` | Mandatory | Every REST call | No other overload is authorized |
| Centralize all REST calls in `LAUNCH_API` | Both request functions | Mandatory | HTTP execution | No direct call elsewhere |
| Clear global request headers before setting them | `LAUNCH_API` | Mandatory | Every request | None |
| Build JSON with `JSON_OBJECT_T`/`JSON_ARRAY_T`; parse with SQL `JSON_TABLE` | Request/body functions | Mandatory | JSON request/response work | No alternate library permitted |
| Represent chat messages with roles `system`, `user`, `assistant` | Both JSON builders | Contextual | Chat-style providers | Provider-specific API may require existing mapped roles |
| For Ollama, calculate `num_ctx` from serialized JSON length + 2000 and set `stream` false | Both JSON builders | Mandatory for the existing Ollama flow | Ollama requests | Do not generalize to other providers |
| Use `APEX_UTIL.STRING_TO_TABLE` and `VC_ARR2` for query parameters | Both request functions | Mandatory | Parameter arrays | Helper that builds colon lists is unused |
| Retrieve endpoints/configuration before request construction | Request functions and `LAUNCH_API` | Mandatory | Integration calls | Correct source table to `AP_API_STALE` |
| Persist chat/task data in public orchestration routines, not in `LAUNCH_API` | Body | Mandatory | Business operations | None |
| Commit in existing chat/task orchestration routines | Five public routines | Contextual/binding for current routines | Maintaining those routines | Do not add commits to HTTP helpers or new flows |
| Validate chat/task existence with `COUNT(*)` and `-20020` | Public orchestration routines | Contextual | Same entity validation | Do not duplicate validation in `LAUNCH_API` |
| Assign trigger-generated IDs via `RETURNING ... INTO` after insert | `F_NEW_CHAT`, `F_NEW_CHAT_W_SYSTEM` | Contextual | Insert requiring immediate ID | Table trigger must own assignment |
| Use a single combined `_TRG_AUDYT` trigger | Both supplied tables | Mandatory | New tables | Exact audit types/statements from prompt override source `CHAR` semantics |
| Use sequence suffix `_SEQ` and PK suffix `_PK` | Both supplied tables | Mandatory | New tables | Subject to 30-character gate |
| Use `%TYPE` for configuration variables | `LAUNCH_API` and request routines | Contextual | Variables anchored to `AP_API_STALE.WARTOSC` | Correct invalid source table name |
| Avoid retries/timeouts not already present | No source implementation | Mandatory anti-drift | HTTP behavior | Stop if required |
| Do not infer a logging procedure from the table alone | `AP_API_LOG` exists; no write calls | Mandatory anti-drift | Logging changes | Reuse target logger if discovered |

## JSON ordering

Build `messages` first, then the root request with `model` and `messages`; add Ollama `options` and `stream` afterward. For chat history, order system messages first, then other messages by `ID_AP_OPENAI_CHAT_MESSAGES ASC`, and append the new user message last.

## Error rules

The source mixes `RAISE_APPLICATION_ERROR`, named exception mappings, and generic string fallbacks. Explicit requirements override the unsafe parts:

- preserve existing exception numbers and caller-visible behavior unless remediation is authorized;
- do not add new `WHEN OTHERS` suppression;
- do not place `SQLERRM` directly in SQL;
- when persisting an unexpected error, assign `SQLERRM` to `VARCHAR2(4000)` first, persist the variable, then `RAISE`;
- do not log secrets or full confidential payloads.

## Generalization boundary

Generalize structural roles—configuration lookup, request builder, centralized HTTP executor, provider parser, public persistence—not business-specific table names, the fixed SQL-generating system prompt, provider model literals, or task-mail wording.

