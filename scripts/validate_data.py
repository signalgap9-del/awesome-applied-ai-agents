#!/usr/bin/env python3
"""Validate the Applied AI Engineering Observatory knowledge layer.

This script is the repository's integrity gate. It checks the machine-readable
records in ``data/`` against the published JSON Schemas in ``schemas/`` and
against the semantic rules in ``data/schema.md`` that a schema cannot express:

- JSON syntax and UTF-8 decodability of every data/schema file
- structural conformance to the draft 2020-12 schemas in ``schemas/``
- stable identifier format and prefix discipline (``dom-``, ``orc-``,
  ``otype-``, ``tool-``, ``bench-``, ``cap-``)
- identifier uniqueness within and across collections
- cross-file reference integrity (oracle references, oracle-type references,
  domain references, capability references), including back-reference
  consistency between domains and oracles
- confidence labels limited to the controlled vocabulary
- retrieval-date shape and calendar validity
- existence of referenced local files (domain maps)
- well-formedness of source URLs
- ``datapackage.json`` resource paths resolve to real files

The validator runs dependency-free on the Python standard library. When the
``jsonschema`` package is importable it is additionally used as a second,
independent validation engine and to meta-validate the schema files
themselves; CI installs it, so schema bugs cannot hide inside the built-in
subset engine.

Exit code is 0 when no errors are found, 1 otherwise. Warnings are reported
but do not affect the exit code.
"""

from __future__ import annotations

import argparse
import datetime
import json
import re
import sys
from pathlib import Path

SCHEMA_VERSION = "applied-ai-observatory/0.1"
CONFIDENCE_LABELS = {"verified-public", "vendor-reported", "inference", "unknown"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
ID_RE = re.compile(r"^[a-z][a-z0-9]*(-[a-z0-9]+)*$")
URL_RE = re.compile(r"^https?://[^\s]+$")
ID_PREFIXES = ("dom-", "orc-", "otype-", "tool-", "bench-", "cap-")

DATA_FILES = {
    "domains": ("data/domains.json", "schemas/domains.schema.json"),
    "oracles": ("data/oracles.json", "schemas/oracles.schema.json"),
    "agent_operations_tools": (
        "data/agent_operations_tools.json",
        "schemas/agent-operations-tools.schema.json",
    ),
}


# ---------------------------------------------------------------------------
# Minimal JSON Schema (draft 2020-12 subset) validation engine
# ---------------------------------------------------------------------------
#
# The observatory's schemas intentionally use a small subset of draft
# 2020-12: type, required, properties, additionalProperties, items, enum,
# const, pattern, minLength, minItems, $defs, and local/cross-file $ref.
# Implementing that subset here keeps the integrity gate dependency-free
# while guaranteeing that the checks track the published schema files
# exactly. When the reference ``jsonschema`` package is available it is run
# as an independent second engine over the same schemas.


class SchemaResolutionError(Exception):
    pass


class MiniSchemaValidator:
    """Dependency-free validator for the schema subset used by this repo."""

    def __init__(self, schemas_dir: Path):
        self.schemas_dir = schemas_dir
        self._cache: dict[str, dict] = {}

    def load_schema(self, filename: str) -> dict:
        if filename not in self._cache:
            path = self.schemas_dir / filename
            self._cache[filename] = json.loads(path.read_text(encoding="utf-8"))
        return self._cache[filename]

    def resolve(self, ref: str, base_file: str) -> tuple[dict, str]:
        if "#" in ref:
            file_part, _, fragment = ref.partition("#")
        else:
            file_part, fragment = ref, ""
        target_file = file_part if file_part else base_file
        doc = self.load_schema(target_file)
        node = doc
        if fragment:
            if not fragment.startswith("/"):
                raise SchemaResolutionError(f"unsupported fragment {fragment!r} in {ref!r}")
            for raw_part in fragment[1:].split("/"):
                part = raw_part.replace("~1", "/").replace("~0", "~")
                if not isinstance(node, dict) or part not in node:
                    raise SchemaResolutionError(
                        f"unresolvable $ref {ref!r}: missing {part!r}"
                    )
                node = node[part]
        return node, target_file

    def validate(self, instance, schema: dict, base_file: str, path: str, errors: list[str]):
        if not isinstance(schema, dict):
            errors.append(f"{path}: schema node is not an object")
            return
        if "$ref" in schema:
            try:
                resolved, target_file = self.resolve(schema["$ref"], base_file)
            except SchemaResolutionError as exc:
                errors.append(f"{path}: {exc}")
                return
            self.validate(instance, resolved, target_file, path, errors)
            return

        type_spec = schema.get("type")
        if type_spec is not None:
            types = type_spec if isinstance(type_spec, list) else [type_spec]
            if not any(self._type_matches(instance, t) for t in types):
                errors.append(
                    f"{path}: expected type {'/'.join(types)}, got {self._json_type(instance)}"
                )
                return

        if "const" in schema and instance != schema["const"]:
            errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
        if "enum" in schema and instance not in schema["enum"]:
            errors.append(f"{path}: {instance!r} not in enum {schema['enum']!r}")

        if isinstance(instance, str):
            if "minLength" in schema and len(instance) < schema["minLength"]:
                errors.append(f"{path}: string shorter than minLength {schema['minLength']}")
            if "pattern" in schema and not re.search(schema["pattern"], instance):
                errors.append(f"{path}: {instance!r} does not match pattern {schema['pattern']!r}")

        if isinstance(instance, list):
            if "minItems" in schema and len(instance) < schema["minItems"]:
                errors.append(f"{path}: fewer than minItems {schema['minItems']}")
            item_schema = schema.get("items")
            if isinstance(item_schema, dict):
                for index, item in enumerate(instance):
                    self.validate(item, item_schema, base_file, f"{path}/{index}", errors)

        if isinstance(instance, dict):
            for key in schema.get("required", []):
                if key not in instance:
                    errors.append(f"{path}: missing required key {key!r}")
            properties = schema.get("properties", {})
            for key, subschema in properties.items():
                if key in instance:
                    self.validate(
                        instance[key], subschema, base_file, f"{path}/{key}", errors
                    )
            if schema.get("additionalProperties") is False:
                extra = sorted(set(instance) - set(properties))
                for key in extra:
                    errors.append(f"{path}: unexpected additional property {key!r}")

    @staticmethod
    def _type_matches(instance, type_name: str) -> bool:
        if type_name == "string":
            return isinstance(instance, str)
        if type_name == "object":
            return isinstance(instance, dict)
        if type_name == "array":
            return isinstance(instance, list)
        if type_name == "boolean":
            return isinstance(instance, bool)
        if type_name == "null":
            return instance is None
        if type_name == "integer":
            return isinstance(instance, int) and not isinstance(instance, bool)
        if type_name == "number":
            return isinstance(instance, (int, float)) and not isinstance(instance, bool)
        return False

    @staticmethod
    def _json_type(instance) -> str:
        if instance is None:
            return "null"
        if isinstance(instance, bool):
            return "boolean"
        if isinstance(instance, str):
            return "string"
        if isinstance(instance, list):
            return "array"
        if isinstance(instance, dict):
            return "object"
        if isinstance(instance, (int, float)):
            return "number"
        return type(instance).__name__


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def load_json(path: Path, errors: list[str]):
    try:
        raw = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        errors.append(f"{path}: unreadable or not UTF-8: {exc}")
        return None
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        errors.append(f"{path}: invalid JSON: {exc}")
        return None


def valid_calendar_date(value: str) -> bool:
    if not DATE_RE.match(value):
        return False
    try:
        datetime.date.fromisoformat(value)
    except ValueError:
        return False
    return True


def walk_strings(obj, key=None):
    """Yield (key, value) for every string value in a nested structure."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield from walk_strings(v, k)
    elif isinstance(obj, list):
        for item in obj:
            yield from walk_strings(item, key)
    else:
        yield key, obj


# ---------------------------------------------------------------------------
# Main validation
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repository root (default: parent of this script)",
    )
    parser.add_argument("--verbose", action="store_true", help="print each check as it runs")
    args = parser.parse_args()
    root = args.root.resolve()

    errors: list[str] = []
    warnings: list[str] = []

    def note(msg: str):
        if args.verbose:
            print(f"  check: {msg}")

    # -- 1. load data files -------------------------------------------------
    data: dict[str, dict] = {}
    for name, (data_rel, _schema_rel) in DATA_FILES.items():
        obj = load_json(root / data_rel, errors)
        if obj is not None:
            data[name] = obj
            note(f"{data_rel} parses as JSON")

    schema_files = sorted((root / "schemas").glob("*.schema.json"))
    if not schema_files:
        errors.append("schemas/: no .schema.json files found")
    schema_docs = {}
    for schema_path in schema_files:
        obj = load_json(schema_path, errors)
        if obj is not None:
            schema_docs[schema_path.name] = obj
            note(f"{schema_path.relative_to(root)} parses as JSON")

    # -- 2. schema-conformance validation -----------------------------------
    validator = MiniSchemaValidator(root / "schemas")
    for name, (data_rel, schema_rel) in DATA_FILES.items():
        if name not in data:
            continue
        schema_name = Path(schema_rel).name
        if schema_name not in schema_docs:
            errors.append(f"{schema_rel}: missing or unparsable schema")
            continue
        before = len(errors)
        validator.validate(data[name], schema_docs[schema_name], schema_name, f"/{name}", errors)
        if len(errors) == before:
            note(f"{data_rel} conforms to {schema_rel} (built-in engine)")

    # second, independent engine when available
    try:
        import jsonschema  # type: ignore
        from referencing import Registry, Resource  # type: ignore
        from referencing.jsonschema import DRAFT202012  # type: ignore

        for schema_name, doc in schema_docs.items():
            try:
                jsonschema.Draft202012Validator.check_schema(doc)
                note(f"schemas/{schema_name} is itself valid draft 2020-12")
            except jsonschema.SchemaError as exc:
                errors.append(f"schemas/{schema_name}: invalid schema: {exc.message}")

        registry = Registry()
        for schema_name, doc in schema_docs.items():
            resource = Resource.from_contents(doc, default_specification=DRAFT202012)
            registry = registry.with_resource(doc.get("$id", schema_name), resource)
        for name, (data_rel, schema_rel) in DATA_FILES.items():
            if name not in data or Path(schema_rel).name not in schema_docs:
                continue
            ref_engine = jsonschema.Draft202012Validator(
                schema_docs[Path(schema_rel).name], registry=registry
            )
            for err in ref_engine.iter_errors(data[name]):
                loc = "/" + "/".join(str(p) for p in err.absolute_path)
                errors.append(f"{data_rel}{loc}: jsonschema engine: {err.message}")
        note("reference jsonschema engine ran as a second opinion")
    except ImportError:
        warnings.append(
            "jsonschema package not installed; used only the built-in subset engine. "
            "CI installs jsonschema, so run `pip install jsonschema` locally for the "
            "independent second engine."
        )

    if not data:
        report(errors, warnings)
        return 1

    # -- 3. schema version + retrieval dates --------------------------------
    for name, obj in data.items():
        if obj.get("schema_version") != SCHEMA_VERSION:
            errors.append(
                f"{name}: schema_version {obj.get('schema_version')!r} != {SCHEMA_VERSION!r}"
            )
        rd = obj.get("retrieval_date", "")
        if not valid_calendar_date(rd):
            errors.append(f"{name}: invalid file-level retrieval_date {rd!r}")
        note(f"{name}: schema_version and retrieval_date checked")

    # -- 4. confidence labels + url shape + evidence dates everywhere -------
    for name, obj in data.items():
        for key, value in walk_strings(obj):
            if key == "confidence" and isinstance(value, str):
                if value not in CONFIDENCE_LABELS:
                    errors.append(f"{name}: unknown confidence label {value!r}")
            if key == "url" and isinstance(value, str):
                if not URL_RE.match(value):
                    errors.append(f"{name}: malformed url {value!r}")
                elif value.startswith("http://"):
                    warnings.append(f"{name}: non-https url {value}")
            if key == "retrieval_date" and isinstance(value, str):
                if not valid_calendar_date(value):
                    errors.append(f"{name}: invalid retrieval_date {value!r}")
    note("confidence labels, URL shapes, and retrieval dates checked across all files")

    # -- 5. identifier format, prefix discipline, uniqueness -----------------
    all_ids: dict[str, list[str]] = {}

    def register_id(id_value: str, origin: str, expected_prefix: str | None = None):
        if not ID_RE.match(id_value):
            errors.append(f"{origin}: id {id_value!r} violates the slug format rule")
        if expected_prefix and not id_value.startswith(expected_prefix):
            errors.append(
                f"{origin}: id {id_value!r} must carry the {expected_prefix!r} prefix"
            )
        all_ids.setdefault(id_value, []).append(origin)

    domains_doc = data.get("domains", {})
    oracles_doc = data.get("oracles", {})
    ops_doc = data.get("agent_operations_tools", {})

    domain_ids: set[str] = set()
    for record in domains_doc.get("domains", []) + domains_doc.get("roadmap_domains", []):
        register_id(record["id"], f"domains:{record['id']}", "dom-")
        domain_ids.add(record["id"])
        if record["id"] != "dom-" + record.get("slug", ""):
            warnings.append(
                f"domains:{record['id']}: id does not equal 'dom-' + slug "
                f"({record.get('slug')!r}); keep this relationship unless there is a reason"
            )

    seeded_ids = {d["id"] for d in domains_doc.get("domains", [])}
    for record in domains_doc.get("domains", []):
        for tool in record.get("representative_open_source_tools", []):
            register_id(tool["id"], f"domains:{record['id']}:tool", "tool-")
        for bench in record.get("evaluation_benchmarks", []):
            register_id(bench["id"], f"domains:{record['id']}:benchmark", "bench-")

    oracle_ids: set[str] = set()
    oracle_type_ids: set[str] = set()
    for record in oracles_doc.get("oracle_types", []):
        register_id(record["id"], f"oracles:{record['id']}", "otype-")
        oracle_type_ids.add(record["id"])
    for record in oracles_doc.get("oracles", []):
        register_id(record["id"], f"oracles:{record['id']}", "orc-")
        oracle_ids.add(record["id"])

    capability_ids: set[str] = set()
    for record in ops_doc.get("capabilities", []):
        register_id(record["id"], f"ops:{record['id']}", "cap-")
        capability_ids.add(record["id"])
    for record in ops_doc.get("tools", []):
        register_id(record["id"], f"ops:{record['id']}", "tool-")

    for id_value, origins in sorted(all_ids.items()):
        if len(origins) > 1:
            errors.append(
                f"duplicate id {id_value!r} registered in: {', '.join(origins)}"
            )
    note(f"identifier format/prefix/uniqueness checked ({len(all_ids)} ids)")

    # -- 6. cross-file reference integrity -----------------------------------
    referenced_oracles: dict[str, set[str]] = {}
    for record in domains_doc.get("domains", []):
        refs = record.get("oracle_profile", {}).get("primary_oracle_ids", [])
        referenced_oracles[record["id"]] = set(refs)
        for ref in refs:
            if ref not in oracle_ids:
                errors.append(
                    f"domains:{record['id']}: primary_oracle_ids references unknown oracle {ref!r}"
                )

    oracle_domains: dict[str, set[str]] = {}
    for record in oracles_doc.get("oracles", []):
        oracle_domains[record["id"]] = set(record.get("domain_ids", []))
        for ref in record.get("domain_ids", []):
            if ref not in domain_ids:
                errors.append(
                    f"oracles:{record['id']}: domain_ids references unknown domain {ref!r}"
                )
        if record.get("oracle_type") not in oracle_type_ids:
            errors.append(
                f"oracles:{record['id']}: oracle_type references unknown type "
                f"{record.get('oracle_type')!r}"
            )

    # back-reference consistency: a domain's primary oracle must list that domain
    for dom_id, refs in referenced_oracles.items():
        for ref in refs:
            if ref in oracle_domains and dom_id not in oracle_domains[ref]:
                errors.append(
                    f"domains:{dom_id} lists {ref} as a primary oracle, but "
                    f"oracles:{ref} does not list {dom_id} in domain_ids"
                )
    # softer asymmetries are warnings only
    for orc_id, doms in oracle_domains.items():
        for dom_id in doms:
            if dom_id in referenced_oracles and orc_id not in referenced_oracles[dom_id]:
                warnings.append(
                    f"oracles:{orc_id} lists {dom_id} but is not among its primary oracles; "
                    "fine if intentional"
                )
        if not any(orc_id in refs for refs in referenced_oracles.values()):
            warnings.append(
                f"oracles:{orc_id} is not referenced as a primary oracle by any seeded domain"
            )

    for record in ops_doc.get("tools", []):
        for ref in record.get("capability_ids", []):
            if ref not in capability_ids:
                errors.append(
                    f"ops:{record['id']}: capability_ids references unknown capability {ref!r}"
                )
    used_caps = {c for t in ops_doc.get("tools", []) for c in t.get("capability_ids", [])}
    for cap in capability_ids - used_caps:
        warnings.append(f"ops capability {cap!r} has no representative tool yet")
    note("cross-file reference integrity checked")

    # -- 7. roadmap honesty ---------------------------------------------------
    for record in domains_doc.get("roadmap_domains", []):
        if record["id"] in seeded_ids:
            errors.append(
                f"domains:{record['id']}: appears in both domains and roadmap_domains"
            )
    note("seeded/roadmap separation checked")

    # -- 8. referenced local files exist --------------------------------------
    for record in domains_doc.get("domains", []):
        rel = record.get("domain_map", "")
        if rel and not (root / rel).is_file():
            errors.append(f"domains:{record['id']}: domain_map file missing: {rel}")
    note("referenced local files checked")

    # -- 9. datapackage.json ---------------------------------------------------
    dp = load_json(root / "datapackage.json", errors)
    if isinstance(dp, dict):
        for resource in dp.get("resources", []):
            rel = resource.get("path", "")
            if rel and not (root / rel).is_file():
                warnings.append(
                    f"datapackage.json: resource path {rel!r} does not exist yet "
                    "(run scripts/build_exports.py if it is a generated export)"
                )
        license_names = {lic.get("name") for lic in dp.get("licenses", [])}
        if "Apache-2.0" not in license_names:
            errors.append("datapackage.json: licenses must include Apache-2.0")
        note("datapackage.json checked")

    report(errors, warnings)
    return 1 if errors else 0


def report(errors: list[str], warnings: list[str]):
    print()
    for msg in warnings:
        print(f"WARNING: {msg}")
    for msg in errors:
        print(f"ERROR:   {msg}")
    print()
    if errors:
        print(f"validation FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
    else:
        print(f"validation PASSED: 0 errors, {len(warnings)} warning(s)")


if __name__ == "__main__":
    sys.exit(main())
