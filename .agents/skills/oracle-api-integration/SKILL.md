---
name: oracle-api-integration
description: Implement and review Oracle PL/SQL REST API integrations that use Oracle APEX APEX_WEB_SERVICE, including API packages, configuration tables, and supporting Oracle tables, sequences, triggers, package specifications, and package bodies. Use for creating or modifying API-related database objects, adding endpoints, fixing API configuration or transport code, or checking API-related PL/SQL against this repository's conventions. Do not use for unrelated Oracle SQL, PL/SQL, reporting, tuning, execution-plan analysis, or APEX page work that has no API-integration or API-supporting database responsibility.
---

# Oracle API integration

Apply the repository architecture as a contract. Preserve source patterns even when another design appears cleaner or newer.

## Precedence

1. Follow explicit user requirements and non-negotiable rules.
2. Follow the supplied DDL, package specifications, and package bodies.
3. Follow patterns repeated in those sources.
4. Use official Oracle documentation only to clarify behavior not established locally.
5. Apply general best practices only when they do not conflict with items 1-4.

Do not silently reconcile contradictory sources. Identify the exact files and sections, retain the higher-precedence rule, report the discrepancy, and never invent a third implementation.

Treat `AP_API_STALE` as the canonical configuration table. `AP_API_OPENAI_STALE` is an obsolete example identifier and not a naming convention.

## Required references

Read every reference before editing API-related Oracle code:

- [Oracle object rules](references/oracle-object-rules.md)
- [Package manifest](references/package-manifest.md)
- [Immutable helpers](references/immutable-helpers.sql)
- [Approved API allowlist](references/approved-api-allowlist.md)
- [API integration pattern](references/api-integration-pattern.md)
- [Validation checklist](references/validation-checklist.md)

## Workflow

### 1. Inspect

1. Read the nearest `AGENTS.md` and applicable repository instructions.
2. Read all relevant DDL, specifications, bodies, tests, and deployment scripts before modifying code.
3. Read all six references listed above.
4. Identify the target package, its responsibility, and the closest existing endpoint.
5. Identify immutable helpers, approved APIs, exact configuration keys, HTTP response codes, validation, exception behavior, and transaction ownership.
6. Inventory every affected table, primary-key column, sequence, trigger, package member, dependency, endpoint, authentication setting, JSON path, and response code.

### 2. Plan

Create a concise plan covering files, objects, reused routines, configuration parameters, response-code constants, validations, compile/test steps, and source inconsistencies. Continue through implementation unless blocked by a decision that would materially change scope.

### 3. Implement

- Preserve the one-package architecture, its responsibilities, dependency direction, and public/private placement.
- Reuse `pobierz_parametr`, `LAUNCH_API`, and `zaktualizujListeParametrow` exactly as recorded.
- Use only APIs in the allowlist and standard PL/SQL/SQL constructs.
- Route HTTP through `LAUNCH_API` and `APEX_WEB_SERVICE`; never use or recommend `UTL_HTTP`.
- Load endpoints, API keys, wallet settings, endpoint components, and equivalent integration configuration from `AP_API_STALE`.
- Do not hardcode or log secrets, authorization headers, wallet passwords, bearer tokens, or complete sensitive payloads.
- Follow the established endpoint, query-parameter, JSON, parsing, validation, and exception flow.
- Declare each used HTTP status as a package-specification constant and compare against the constant in executable package-body code.
- Keep all unquoted uppercase Oracle identifiers at 30 characters or fewer.
- Apply the exact table, primary-key, sequence, trigger, and immutable audit rules.
- Preserve Polish identifiers/comments, signatures, exception numbers, return types, parameter lengths, and transaction ownership.
- Do not merge, split, or add integration packages; expose private helpers; add abstraction layers, overloads, object frameworks, dynamic SQL, new logging, retries, timeouts, authentication schemes, commits, or rollbacks without explicit authorization and an existing source precedent.
- Never use `SQLERRM` directly in SQL. Assign it to a PL/SQL variable before any `INSERT`, `UPDATE`, or `MERGE`.

### 4. Validate

Run every applicable deterministic check in `references/validation-checklist.md`.

When an approved Oracle connection/tool is available, compile every changed specification, body, table, sequence, and trigger; query compilation errors; run the narrowest relevant test; and confirm the change leaves no invalid objects.

Without a database connection, perform static validation and report runtime/compile checks as `NOT RUN`. Never claim compilation success from static inspection.

### 5. Report

Report:

- files and database objects changed;
- immutable helpers reused;
- configuration keys and response-code constants used;
- static, compile, and runtime validation results;
- unresolved source inconsistencies;
- confirmation that `UTL_HTTP` was not used.

Report conclusions and evidence, not private chain-of-thought.
