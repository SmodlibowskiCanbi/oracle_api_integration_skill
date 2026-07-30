# Architecture and responsibility matrix

## Contents

- Binding package model
- Call direction
- Responsibility matrix
- Conflicts and precedence decisions
- Stop conditions

## Binding package model

The supplied implementation contains exactly one project package, `AP_CHATGPT_API_PKG`. Preserve that count and the following layers inside the package:

1. Public business operations in the specification.
2. Private configuration lookup.
3. Private centralized HTTP execution.
4. Private JSON/history helpers.
5. Public persistence/orchestration routines.

Do not introduce separate client, gateway, service, repository, adapter, mapper, validator, logging, or utility packages.

## Call direction

```text
Public chat/mail operation
  -> private request/history builder
  -> public or private single-request operation
  -> private configuration lookup
  -> private LAUNCH_API
  -> APEX_WEB_SERVICE
  -> provider-specific JSON_TABLE parsing
  -> caller-owned persistence/commit
```

`P_GROUP_MAIL_GENERATION` calls public `P_MAIL_TASK_AGENT`. `P_MAIL_TASK_AGENT` calls public `F_SEND_SINGLE_REQUEST`. Chat message persistence calls the private history builder and private JSON request function. Do not bypass these established interfaces.

## Responsibility matrix

| Package | Visibility | Routine/group | Responsibility | Configuration | Endpoint | Validation | HTTP | Parse | Persistence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `AP_CHATGPT_API_PKG` | Public | `F_SEND_SINGLE_REQUEST` | One-off provider request | Uses helper | Resolves provider key | Response status | Delegates | Provider-specific | None |
| `AP_CHATGPT_API_PKG` | Public | Chat lifecycle routines | Create/validate chat and persist messages | Indirect | Indirect | Chat existence/system-message count | Indirect | Indirect | Chat tables, commit |
| `AP_CHATGPT_API_PKG` | Public | Mail routines | Validate task, generate/persist mail content, process queue | Uses helper | Indirect | Task/queue state | Indirect | Indirect | AI task/queue tables, commit |
| `AP_CHATGPT_API_PKG` | Private | `pobierz_parametr` | Key/value lookup | Owns lookup | Returns configured values | None | No | No | Read only |
| `AP_CHATGPT_API_PKG` | Private | `LAUNCH_API` | Wallet/auth/header setup and REST execution | Reads through helper | Consumes resolved endpoint | None | Owns | Returns raw response/status | None |
| `AP_CHATGPT_API_PKG` | Private | `F_BUILD_JSON_BODY` | Chat history and provider payload | None | None | None | No | No | Reads chat messages |
| `AP_CHATGPT_API_PKG` | Private | `F_SEND_SINGLE_REQUEST_JSON` | Execute prebuilt request and parse content | Uses helper | Resolves provider key | Source omits status check | Delegates | Owns | None |
| `AP_CHATGPT_API_PKG` | Private | `zaktualizujListeParametrow` | Colon-list query parameter accumulation | None | None | Null filtering | No | No | None |

No inbound callers outside this package were supplied, so external dependency compatibility must be searched in the target repository before changing a public signature.

## Conflicts and precedence decisions

| Conflict | Evidence | Decision |
| --- | --- | --- |
| Configuration table name | DDL defines `AP_API_STALE`; package body references unsupplied `AP_API_OPENAI_STALE` | Explicit brief wins. Generated/runtime lookup must use `AP_API_STALE`. Preserve the raw helper excerpt for evidence, but do not propagate the invalid table reference. |
| Configuration helper swallows all exceptions | `pobierz_parametr` returns null for `WHEN OTHERS`; brief prohibits silent suppression | Do not edit an existing helper automatically and do not copy this behavior into new code. Report the conflict. Use existing helper only where already binding; missing configuration must be validated explicitly at the caller boundary without inventing another helper. |
| Parser swallows unexpected exceptions | Both parser blocks return a generic string for `WHEN OTHERS` | Do not add new suppression. Preserve existing code unless the user authorizes remediation; new parsing must propagate unexpected errors using the established package boundary. |
| Audit types | Supplied DDL uses `VARCHAR2(60 CHAR)`; explicit rule requires `VARCHAR2(60 BYTE)` | Explicit rule wins for every new table. Do not silently modify supplied DDL. |
| Quoted identifiers | Supplied exports quote names; explicit rule prohibits quoted identifiers | Generate uppercase unquoted identifiers. Treat quotes as export formatting, not a convention to reproduce. |
| Global response constants absent | Spec declares no constants; body compares literal `'200'` and declares local exceptions | Do not invent authoritative names/normalized values. Search the target repository. If still absent, stop and request a naming/value decision. A proposed, clearly non-authoritative template is in `examples.md`. |
| Logging implementation absent | `AP_API_LOG` DDL exists; no package DML or logging routine exists | Do not invent a logger or claim a logging payload contract. Reuse a target-repository logger if found; otherwise report the gap. |
| Endpoint composition absent | Configuration appears to store complete endpoints; no base/path concatenation helper exists | Reuse complete configured endpoint values. Do not invent concatenation or normalization logic. |
| Provider defaults hardcoded | `gpt-4.1`, `gemma3:27b`, and provider defaults are literals | Preserve existing defaults when maintaining current operations. For a new configurable model/provider, require an existing `AP_API_STALE` key or stop before inventing one. |

These decisions are not permission to refactor the source. They define how future generated work avoids propagating known conflicts.

## Stop conditions

Stop and report before:

- changing the single-package count or any responsibility above;
- changing a public signature without all inbound callers;
- altering an immutable helper;
- adding a configuration helper/table/source;
- introducing endpoint composition when no source helper exists;
- inventing response-constant names or normalized values;
- inventing a logging routine or payload contract;
- using a non-whitelisted Oracle integration API;
- changing transaction ownership, audit logic, or key generation.

