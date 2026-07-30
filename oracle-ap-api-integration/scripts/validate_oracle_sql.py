#!/usr/bin/env python3
"""Static guardrails for source-compatible AP_ Oracle integration SQL.

This supplements, but never replaces, Oracle compilation and runtime tests.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path


ALLOWED_INTEGRATION_APIS = {
    "APEX_APPLICATION_GLOBAL",
    "APEX_UTIL",
    "APEX_WEB_SERVICE",
    "DBMS_LOB",
    "JSON_ARRAY_T",
    "JSON_OBJECT_T",
    "JSON_TABLE",
}

FORBIDDEN_INTEGRATION_APIS = {
    "APEX_EXEC",
    "APEX_JSON",
    "DBMS_CLOUD",
    "DBMS_JSON",
    "UTL_HTTP",
}

AUDIT_COLUMNS = {
    "AUDYT_DATA_INS": r"TIMESTAMP\s*\(\s*6\s*\)",
    "AUDYT_DATA_UPD": r"TIMESTAMP\s*\(\s*6\s*\)",
    "AUDYT_UZYT_INS": r"VARCHAR2\s*\(\s*60\s+BYTE\s*\)",
    "AUDYT_UZYT_UPD": r"VARCHAR2\s*\(\s*60\s+BYTE\s*\)",
}

OBJECT_RE = re.compile(
    r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:EDITIONABLE\s+)?"
    r"(PACKAGE\s+BODY|PACKAGE|TABLE|SEQUENCE|TRIGGER|VIEW|INDEX)\s+"
    r'(?P<quoted>")?(?P<name>[A-Z][A-Z0-9_$#]*)(?(quoted)")',
    re.IGNORECASE,
)
CONSTRAINT_RE = re.compile(
    r"\bCONSTRAINT\s+(?P<quoted>\")?(?P<name>[A-Z][A-Z0-9_$#]*)(?(quoted)\")",
    re.IGNORECASE,
)
TABLE_RE = re.compile(
    r"\bCREATE\s+TABLE\s+\"?(?P<name>[A-Z][A-Z0-9_$#]*)\"?\s*"
    r"\((?P<body>.*?)\)\s*;",
    re.IGNORECASE | re.DOTALL,
)
TRIGGER_RE = re.compile(
    r"\bCREATE\s+(?:OR\s+REPLACE\s+)?(?:EDITIONABLE\s+)?TRIGGER\s+"
    r"\"?(?P<name>[A-Z][A-Z0-9_$#]*)\"?.*?"
    r"\bON\s+\"?(?P<table>[A-Z][A-Z0-9_$#]*)\"?"
    r"(?P<body>.*?)(?=(?:\n\s*/\s*(?:\n|$))|"
    r"(?:\n\s*CREATE\b)|(?:\n\s*ALTER\s+TABLE\b)|\Z)",
    re.IGNORECASE | re.DOTALL,
)


@dataclass
class Finding:
    level: str
    path: Path
    message: str


def without_comments(text: str) -> str:
    text = re.sub(r"/\*.*?\*/", " ", text, flags=re.DOTALL)
    return re.sub(r"--[^\r\n]*", " ", text)


def iter_sql_files(inputs: list[Path]) -> list[Path]:
    result: set[Path] = set()
    for item in inputs:
        if item.is_dir():
            result.update(p for p in item.rglob("*.sql") if p.is_file())
        elif item.is_file():
            result.add(item)
        else:
            raise FileNotFoundError(item)
    return sorted(result)


def add(findings: list[Finding], level: str, path: Path, message: str) -> None:
    findings.append(Finding(level, path, message))


def validate_names(path: Path, text: str, findings: list[Finding]) -> set[str]:
    packages: set[str] = set()
    for match in list(OBJECT_RE.finditer(text)) + list(CONSTRAINT_RE.finditer(text)):
        kind = match.group(1).upper() if match.re is OBJECT_RE else "CONSTRAINT"
        name = match.group("name").upper()
        if match.groupdict().get("quoted"):
            add(findings, "ERROR", path, f"{kind} {name}: quoted identifier is prohibited")
        if not name.startswith("AP_"):
            add(findings, "ERROR", path, f"{kind} {name}: project object must start with AP_")
        if len(name) > 30:
            add(findings, "ERROR", path, f"{kind} {name}: identifier length {len(name)} exceeds 30")
        if kind in {"PACKAGE", "PACKAGE BODY"}:
            packages.add(name)
    return packages


def validate_tables(path: Path, text: str, findings: list[Finding]) -> dict[str, str]:
    tables: dict[str, str] = {}
    for match in TABLE_RE.finditer(text):
        table = match.group("name").upper()
        body = match.group("body")
        tables[table] = body
        expected_pk = f"ID_{table}"
        if len(table) > 27:
            add(
                findings,
                "ERROR",
                path,
                f"TABLE {table}: length {len(table)} makes required PK name exceed 30",
            )
        pk_columns = re.findall(
            r"\bPRIMARY\s+KEY\s*\(\s*\"?([A-Z][A-Z0-9_$#]*)\"?\s*\)",
            body,
            flags=re.IGNORECASE,
        )
        if not pk_columns:
            # Inline/ALTER PK is checked against the complete file.
            pk_columns = re.findall(
                rf"\bALTER\s+TABLE\s+\"?{re.escape(table)}\"?.*?"
                r"\bPRIMARY\s+KEY\s*\(\s*\"?([A-Z][A-Z0-9_$#]*)\"?\s*\)",
                text,
                flags=re.IGNORECASE | re.DOTALL,
            )
        if len(pk_columns) != 1 or pk_columns[0].upper() != expected_pk:
            add(
                findings,
                "ERROR",
                path,
                f"TABLE {table}: expected exactly one PK column {expected_pk}, found {pk_columns or 'none'}",
            )
        if not re.search(
            rf"\"?{re.escape(expected_pk)}\"?\s+NUMBER\b", body, re.IGNORECASE
        ):
            add(findings, "ERROR", path, f"TABLE {table}: missing numeric {expected_pk}")
        for column, datatype in AUDIT_COLUMNS.items():
            if not re.search(
                rf"\"?{column}\"?\s+{datatype}", body, re.IGNORECASE
            ):
                add(
                    findings,
                    "ERROR",
                    path,
                    f"TABLE {table}: missing exact {column} datatype contract",
                )
        if re.search(r"\bGENERATED\b.*?\bIDENTITY\b", body, re.IGNORECASE | re.DOTALL):
            add(findings, "ERROR", path, f"TABLE {table}: identity columns are prohibited")
    return tables


def validate_triggers(
    path: Path, text: str, tables: dict[str, str], findings: list[Finding]
) -> None:
    trigger_tables: set[str] = set()
    for match in TRIGGER_RE.finditer(text):
        name = match.group("name").upper()
        table = match.group("table").upper()
        body = match.group("body")
        trigger_tables.add(table)
        expected_pk = f"ID_{table}"
        if table not in name:
            add(findings, "ERROR", path, f"TRIGGER {name}: does not identify table {table}")
        if not name.endswith("_TRG_AUDYT"):
            add(findings, "ERROR", path, f"TRIGGER {name}: expected _TRG_AUDYT suffix")
        if not re.search(r"\bBEFORE\s+INSERT\s+OR\s+UPDATE\b", match.group(0), re.IGNORECASE):
            add(findings, "ERROR", path, f"TRIGGER {name}: must be BEFORE INSERT OR UPDATE")
        if not re.search(r"\bFOR\s+EACH\s+ROW\b", match.group(0), re.IGNORECASE):
            add(findings, "ERROR", path, f"TRIGGER {name}: must be row-level")
        required_fragments = [
            rf":NEW\.{re.escape(expected_pk)}\s+IS\s+NULL",
            rf":NEW\.{re.escape(expected_pk)}\s*:=\s*{re.escape(table)}_SEQ\.NEXTVAL",
            r":NEW\.AUDYT_UZYT_INS\s*:=\s*NVL\s*\(\s*V\s*\(\s*'APP_USER'\s*\)\s*,\s*USER\s*\)",
            r":NEW\.AUDYT_DATA_INS\s*:=\s*SYSDATE",
            r":NEW\.AUDYT_UZYT_UPD\s*:=\s*NVL\s*\(\s*V\s*\(\s*'APP_USER'\s*\)\s*,\s*USER\s*\)",
            r":NEW\.AUDYT_DATA_UPD\s*:=\s*SYSDATE",
        ]
        for fragment in required_fragments:
            if not re.search(fragment, body, re.IGNORECASE):
                add(findings, "ERROR", path, f"TRIGGER {name}: missing required key/audit fragment")
    for table in tables:
        if table not in trigger_tables:
            add(findings, "ERROR", path, f"TABLE {table}: no combined key/audit trigger found in input")


def validate_integration(path: Path, text: str, findings: list[Finding]) -> None:
    active = without_comments(text)
    upper = active.upper()
    if "AP_API_OPENAI_STALE" in upper:
        add(
            findings,
            "ERROR",
            path,
            "AP_API_OPENAI_STALE is prohibited; runtime configuration must use AP_API_STALE",
        )
    if re.search(r"https?://", active, re.IGNORECASE):
        add(findings, "ERROR", path, "hardcoded HTTP(S) URL detected")
    for api in sorted(FORBIDDEN_INTEGRATION_APIS):
        if re.search(rf"\b{re.escape(api)}\b", upper):
            add(findings, "ERROR", path, f"unapproved integration API detected: {api}")
    candidates = set(
        re.findall(
            r"\b(APEX_[A-Z0-9_]+|DBMS_[A-Z0-9_]+|JSON_[A-Z0-9_]+|UTL_[A-Z0-9_]+)\b",
            upper,
        )
    )
    for api in sorted(candidates - ALLOWED_INTEGRATION_APIS):
        # Standard DBMS_OUTPUT is not active in the source and remains disallowed for logging.
        add(findings, "ERROR", path, f"integration/API token is outside whitelist: {api}")
    if re.search(r"\bWHEN\s+OTHERS\s+THEN\s+(?:NULL|RETURN\s+NULL)\b", active, re.IGNORECASE):
        add(findings, "ERROR", path, "silent WHEN OTHERS suppression detected")
    if re.search(
        r"\b(?:INSERT|UPDATE|MERGE)\b(?:(?!;).){0,2000}\bSQLERRM\b",
        active,
        re.IGNORECASE | re.DOTALL,
    ):
        add(findings, "ERROR", path, "SQLERRM appears directly inside a SQL statement")
    if re.search(r"\b(?:MAX\s*\([^)]*\)\s*\+\s*1|SYS_GUID\s*\(|RANDOM\b)", active, re.IGNORECASE):
        add(findings, "ERROR", path, "prohibited application/random/MAX+1 key pattern detected")
    if re.search(r"\b\w*RESPONSE_CODE\w*\s*(?:=|<>|!=)\s*'?\d{3}'?", active, re.IGNORECASE):
        add(
            findings,
            "WARN",
            path,
            "response-code magic literal detected; use an approved global constant or report missing convention",
        )


def validate_immutable_helpers(
    package_body: Path, reference: Path, findings: list[Finding]
) -> None:
    source = package_body.read_text(encoding="utf-8-sig", errors="replace").replace(
        "\r\n", "\n"
    )
    reference_text = reference.read_text(
        encoding="utf-8-sig", errors="replace"
    ).replace("\r\n", "\n")
    blocks = re.findall(
        r"(?ms)^-- BEGIN IMMUTABLE: (?P<name>[^\n]+)\n"
        r"(?P<body>.*?)\n-- END IMMUTABLE: (?P=name)$",
        reference_text,
    )
    if not blocks:
        add(findings, "ERROR", reference, "no marked immutable helper blocks found")
        return
    for name, body in blocks:
        if body not in source:
            add(
                findings,
                "ERROR",
                package_body,
                f"immutable helper differs or is absent: {name}",
            )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Statically validate AP_ Oracle integration SQL guardrails."
    )
    parser.add_argument("paths", nargs="+", type=Path, help="SQL file(s) or directories")
    parser.add_argument(
        "--package-body",
        type=Path,
        help="Package body to compare with marked immutable helper blocks",
    )
    parser.add_argument(
        "--immutable-reference",
        type=Path,
        help="Marked immutable-helpers.sql reference used with --package-body",
    )
    args = parser.parse_args()

    if bool(args.package_body) != bool(args.immutable_reference):
        parser.error("--package-body and --immutable-reference must be supplied together")

    try:
        files = iter_sql_files(args.paths)
    except FileNotFoundError as exc:
        print(f"ERROR: path does not exist: {exc}", file=sys.stderr)
        return 2
    if not files:
        print("ERROR: no .sql files found", file=sys.stderr)
        return 2

    findings: list[Finding] = []
    all_packages: set[str] = set()
    texts: list[str] = []
    for path in files:
        text = path.read_text(encoding="utf-8-sig", errors="replace")
        texts.append(text)
        all_packages.update(validate_names(path, text, findings))
        validate_integration(path, text, findings)

    combined = "\n\n".join(texts)
    combined_path = Path("<all inputs>")
    tables = validate_tables(combined_path, combined, findings)
    validate_triggers(combined_path, combined, tables, findings)
    if args.package_body and args.immutable_reference:
        if not args.package_body.is_file() or not args.immutable_reference.is_file():
            add(
                findings,
                "ERROR",
                Path("<immutable comparison>"),
                "package body or immutable reference file does not exist",
            )
        else:
            validate_immutable_helpers(
                args.package_body, args.immutable_reference, findings
            )

    if len(all_packages) > 1:
        joined = ", ".join(sorted(all_packages))
        add(
            findings,
            "ERROR",
            Path("<all inputs>"),
            f"package count drift: found {len(all_packages)} distinct packages ({joined})",
        )

    for finding in findings:
        print(f"{finding.level}: {finding.path}: {finding.message}")
    errors = sum(f.level == "ERROR" for f in findings)
    warnings = sum(f.level == "WARN" for f in findings)
    print(f"Checked {len(files)} SQL file(s): {errors} error(s), {warnings} warning(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
