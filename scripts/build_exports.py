#!/usr/bin/env python3
"""Build the machine-readable export layer of the observatory.

The canonical records live in ``data/`` as hand-maintained JSON. This script
derives a flat, ingestion-friendly export layer in ``exports/``:

- CSV files for spreadsheet and dataframe consumption. Multi-value cells are
  compact JSON arrays so no information is silently lost to delimiter
  splitting; deeply nested collections become their own CSVs keyed by the
  parent entity id.
- JSONL files (one full-fidelity record per line) for streaming ingestion by
  tools, agents, and data pipelines.
- YAML mirrors of the canonical JSON files for human diff review.
- ``evidence.jsonl`` / ``evidence.csv``: every evidence object in the
  repository flattened with its source entity, because provenance auditing
  should be a first-class operation, not an afterthought.
- ``manifest.json``: a deterministic index of the generated files with
  record counts and SHA-256 digests.

Exports are byte-for-byte deterministic: no timestamps, no random ordering,
no environment-dependent formatting. ``--check`` verifies that committed
exports match a fresh build without rewriting them, which is what CI uses.

These exports are derived views, not new evidence. They deliberately do not
compute aggregate scores: numerical benchmark results are one evidence type,
and flattening oracle strength, engineering validity, or reproducibility
into a composite number would be precisely the failure mode this repository
exists to document.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import sys
from pathlib import Path

EXPORT_FORMAT = "applied-ai-observatory-exports/0.1"

# column order is part of the export contract; append new columns at the end
# rather than reordering so downstream diffs stay readable


def json_cell(value) -> str:
    """Encode a multi-value CSV cell as a compact JSON array."""
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def make_csv(header: list[str], rows: list[list]) -> str:
    # LF line endings on every platform: byte-determinism of the committed
    # exports must survive git line-ending normalization, and LF-terminated
    # CSV is accepted by Excel, pandas, and the python csv module alike.
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Minimal deterministic YAML emitter (block style)
# ---------------------------------------------------------------------------
#
# PyYAML output style is version- and environment-dependent, which would break
# byte-determinism of the committed exports. This emitter covers exactly the
# JSON data model (objects, arrays, strings, numbers, booleans, null) and
# emits strings as YAML double-quoted scalars in JSON syntax, which is valid
# YAML 1.2 for every character the JSON data model can represent.


def yaml_scalar(value) -> str:
    if value is None:
        return "null"
    if value is True:
        return "true"
    if value is False:
        return "false"
    if isinstance(value, (int, float)):
        return json.dumps(value)
    return json.dumps(value, ensure_ascii=False)


def yaml_key(key: str) -> str:
    if key and all(c.isalnum() or c in "_-" for c in key) and not key[0].isdigit():
        return key
    return json.dumps(key, ensure_ascii=False)


def yaml_lines(value, indent: int) -> list[str]:
    pad = " " * indent
    if isinstance(value, dict):
        if not value:
            return [pad + "{}"]
        lines: list[str] = []
        for key, sub in value.items():
            k = yaml_key(key)
            if isinstance(sub, dict) and sub:
                lines.append(f"{pad}{k}:")
                lines.extend(yaml_lines(sub, indent + 2))
            elif isinstance(sub, list) and sub:
                lines.append(f"{pad}{k}:")
                lines.extend(yaml_lines(sub, indent + 2))
            elif isinstance(sub, dict):
                lines.append(f"{pad}{k}: {{}}")
            elif isinstance(sub, list):
                lines.append(f"{pad}{k}: []")
            else:
                lines.append(f"{pad}{k}: {yaml_scalar(sub)}")
        return lines
    if isinstance(value, list):
        if not value:
            return [pad + "[]"]
        lines = []
        for item in value:
            if isinstance(item, dict) and item:
                # conventional "- key: value" style: first mapping key inline
                # with the dash, remaining keys indented beneath it
                sublines = yaml_lines(item, indent + 2)
                lines.append(pad + "- " + sublines[0][indent + 2:])
                lines.extend(sublines[1:])
            elif isinstance(item, (dict, list)) and item:
                lines.append(pad + "-")
                lines.extend(yaml_lines(item, indent + 2))
            elif isinstance(item, dict):
                lines.append(pad + "- {}")
            elif isinstance(item, list):
                lines.append(pad + "- []")
            else:
                lines.append(pad + "- " + yaml_scalar(item))
        return lines
    return [pad + yaml_scalar(value)]


def make_yaml(document) -> str:
    return "\n".join(yaml_lines(document, 0)) + "\n"


# ---------------------------------------------------------------------------
# Export construction
# ---------------------------------------------------------------------------


def collect_evidence(data: dict[str, dict]) -> list[dict]:
    """Flatten every evidence object with the entity it supports."""
    rows = []

    def add(source_file, entity_kind, entity_id, ev):
        rows.append(
            {
                "source_file": source_file,
                "entity_kind": entity_kind,
                "entity_id": entity_id,
                "url": ev["url"],
                "retrieval_date": ev["retrieval_date"],
                "confidence": ev["confidence"],
                "note": ev["note"],
            }
        )

    for dom in data["domains"].get("domains", []):
        for ev in dom.get("evidence", []):
            add("data/domains.json", "domain", dom["id"], ev)
    for orc in data["oracles"].get("oracles", []):
        for ev in orc.get("evidence", []):
            add("data/oracles.json", "oracle", orc["id"], ev)
    for tool in data["agent_operations_tools"].get("tools", []):
        for ev in tool.get("evidence", []):
            add("data/agent_operations_tools.json", "operations_tool", tool["id"], ev)
    rows.sort(key=lambda r: (r["entity_kind"], r["entity_id"], r["url"]))
    return rows


def build_files(root: Path) -> dict[str, bytes]:
    def load(rel):
        return json.loads((root / rel).read_text(encoding="utf-8"))

    data = {
        "domains": load("data/domains.json"),
        "oracles": load("data/oracles.json"),
        "agent_operations_tools": load("data/agent_operations_tools.json"),
    }
    files: dict[str, str] = {}

    # -- CSV ----------------------------------------------------------------
    dom_rows = []
    for d in data["domains"]["domains"]:
        op = d["oracle_profile"]
        bi = d["business_impact"]
        dom_rows.append(
            [
                d["id"], d["slug"], d["name"], d["status"], d["coverage"], d["domain_map"],
                d["engineering_problem"],
                json_cell(d["why_agents_are_hard"]),
                op["dominant_oracle_type"],
                json_cell(op["primary_oracle_ids"]),
                json_cell(op["binary_components"]),
                json_cell(op["continuous_components"]),
                json_cell(op["non_claims"]),
                json_cell(d["implementation_primitives"]),
                len(d["representative_open_source_tools"]),
                len(d["evaluation_benchmarks"]),
                bi["summary"], bi["confidence"], bi["evidence_note"],
                json_cell(d["unresolved_problems"]),
                len(d["evidence"]),
            ]
        )
    files["exports/domains.csv"] = make_csv(
        [
            "id", "slug", "name", "status", "coverage", "domain_map",
            "engineering_problem", "why_agents_are_hard", "dominant_oracle_type",
            "primary_oracle_ids", "binary_components", "continuous_components",
            "non_claims", "implementation_primitives", "n_tools", "n_benchmarks",
            "business_impact_summary", "business_impact_confidence",
            "business_impact_evidence_note", "unresolved_problems", "n_evidence",
        ],
        dom_rows,
    )

    files["exports/roadmap_domains.csv"] = make_csv(
        ["id", "slug", "name", "seed_question", "candidate_oracle_types"],
        [
            [r["id"], r["slug"], r["name"], r["seed_question"], json_cell(r["candidate_oracle_types"])]
            for r in data["domains"]["roadmap_domains"]
        ],
    )

    files["exports/oracles.csv"] = make_csv(
        [
            "id", "name", "oracle_type", "strength", "domain_ids", "input_artifacts",
            "output", "proves", "does_not_prove", "reward_hacking_modes",
            "implementation_hint", "n_evidence",
        ],
        [
            [
                o["id"], o["name"], o["oracle_type"], o["strength"],
                json_cell(o["domain_ids"]), json_cell(o["input_artifacts"]), o["output"],
                json_cell(o["proves"]), json_cell(o["does_not_prove"]),
                json_cell(o["reward_hacking_modes"]), o["implementation_hint"], len(o["evidence"]),
            ]
            for o in data["oracles"]["oracles"]
        ],
    )

    files["exports/oracle_types.csv"] = make_csv(
        ["id", "name", "definition", "typical_strength", "reward_use", "typical_failure_modes"],
        [
            [t["id"], t["name"], t["definition"], t["typical_strength"], t["reward_use"], json_cell(t["typical_failure_modes"])]
            for t in data["oracles"]["oracle_types"]
        ],
    )

    files["exports/capabilities.csv"] = make_csv(
        ["id", "name", "problem", "design_invariant", "evaluation_questions"],
        [
            [c["id"], c["name"], c["problem"], c["design_invariant"], json_cell(c["evaluation_questions"])]
            for c in data["agent_operations_tools"]["capabilities"]
        ],
    )

    files["exports/operations_tools.csv"] = make_csv(
        [
            "id", "name", "url", "capability_ids", "open_source", "deployment_model",
            "role", "production_relevance", "cautions", "n_evidence",
        ],
        [
            [
                t["id"], t["name"], t["url"], json_cell(t["capability_ids"]),
                "" if t["open_source"] is None else str(t["open_source"]).lower(),
                t["deployment_model"], t["role"], t["production_relevance"],
                json_cell(t["cautions"]), len(t["evidence"]),
            ]
            for t in data["agent_operations_tools"]["tools"]
        ],
    )

    tool_rows = []
    bench_rows = []
    for d in data["domains"]["domains"]:
        for t in d["representative_open_source_tools"]:
            tool_rows.append([d["id"], t["id"], t["name"], t["url"], t["role"], t["confidence"], t["evidence_note"]])
        for b in d["evaluation_benchmarks"]:
            bench_rows.append([d["id"], b["id"], b["name"], b["url"], b["evaluation_type"], b["confidence"], b["evidence_note"]])
    files["exports/domain_tools.csv"] = make_csv(
        ["domain_id", "id", "name", "url", "role", "confidence", "evidence_note"], tool_rows
    )
    files["exports/benchmarks.csv"] = make_csv(
        ["domain_id", "id", "name", "url", "evaluation_type", "confidence", "evidence_note"], bench_rows
    )

    evidence_rows = collect_evidence(data)
    files["exports/evidence.csv"] = make_csv(
        ["source_file", "entity_kind", "entity_id", "url", "retrieval_date", "confidence", "note"],
        [
            [r["source_file"], r["entity_kind"], r["entity_id"], r["url"], r["retrieval_date"], r["confidence"], r["note"]]
            for r in evidence_rows
        ],
    )

    # -- JSONL ----------------------------------------------------------------
    def jsonl(records) -> str:
        return "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records)

    files["exports/domains.jsonl"] = jsonl(data["domains"]["domains"])
    files["exports/roadmap_domains.jsonl"] = jsonl(data["domains"]["roadmap_domains"])
    files["exports/oracles.jsonl"] = jsonl(data["oracles"]["oracles"])
    files["exports/oracle_types.jsonl"] = jsonl(data["oracles"]["oracle_types"])
    files["exports/capabilities.jsonl"] = jsonl(data["agent_operations_tools"]["capabilities"])
    files["exports/operations_tools.jsonl"] = jsonl(data["agent_operations_tools"]["tools"])
    files["exports/evidence.jsonl"] = jsonl(evidence_rows)

    # -- YAML mirrors ------------------------------------------------------------
    files["exports/domains.yaml"] = make_yaml(data["domains"])
    files["exports/oracles.yaml"] = make_yaml(data["oracles"])
    files["exports/agent_operations_tools.yaml"] = make_yaml(data["agent_operations_tools"])

    # -- manifest ----------------------------------------------------------------
    entries = []
    for path in sorted(files):
        raw = files[path].encode("utf-8")
        entries.append(
            {
                "path": path,
                "format": path.rsplit(".", 1)[-1],
                "sha256": hashlib.sha256(raw).hexdigest(),
                "bytes": len(raw),
            }
        )
    manifest = {
        "export_format": EXPORT_FORMAT,
        "source_schema_version": data["domains"].get("schema_version"),
        "source_retrieval_date": data["domains"].get("retrieval_date"),
        "canonical_source": (
            "data/ contains the canonical hand-maintained records; exports/ is a "
            "derived, deterministic view. No aggregate or composite scores are "
            "computed here or anywhere else in this repository."
        ),
        "generated_with": "scripts/build_exports.py",
        "files": entries,
    }
    files["exports/manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"

    return {name: content.encode("utf-8") for name, content in files.items()}


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="repository root (default: parent of this script)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="verify committed exports match a fresh build; write nothing",
    )
    parser.add_argument(
        "--outdir",
        type=Path,
        default=None,
        help="write exports under this directory instead of the repository root",
    )
    args = parser.parse_args()
    root = args.root.resolve()

    built = build_files(root)

    if args.check:
        stale, missing, extra = [], [], []
        generated = set(built)
        static_files = {"exports/README.md"}
        for name, content in sorted(built.items()):
            target = root / name
            if not target.is_file():
                missing.append(name)
            elif target.read_bytes() != content:
                stale.append(name)
        exports_dir = root / "exports"
        if exports_dir.is_dir():
            for existing in sorted(exports_dir.rglob("*")):
                if existing.is_file():
                    rel = existing.relative_to(root).as_posix()
                    if rel not in generated and rel not in static_files:
                        extra.append(rel)
        for name in missing:
            print(f"MISSING:  {name}")
        for name in stale:
            print(f"STALE:    {name} (run scripts/build_exports.py)")
        for name in extra:
            print(f"NOTE:     {name} is present but not generated by this script")
        if missing or stale:
            print(f"\nexport check FAILED: {len(missing)} missing, {len(stale)} stale")
            return 1
        print(f"export check PASSED: {len(built)} files match a fresh build")
        return 0

    outdir = args.outdir.resolve() if args.outdir else root
    written = 0
    for name, content in sorted(built.items()):
        target = outdir / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
        written += 1
    print(f"wrote {written} export files under {outdir / 'exports'}")

    # opportunistic round-trip verification of the YAML emitter when PyYAML
    # happens to be installed; the emitter itself has no dependency on it
    try:
        import yaml  # type: ignore

        for name in ("exports/domains.yaml", "exports/oracles.yaml", "exports/agent_operations_tools.yaml"):
            reparsed = yaml.safe_load(built[name].decode("utf-8"))
            original = json.loads((root / "data" / Path(name).name.replace(".yaml", ".json")).read_text(encoding="utf-8"))
            if reparsed != original:
                print(f"ERROR: YAML round-trip mismatch in {name}")
                return 1
        print("YAML round-trip verification passed (PyYAML available)")
    except ImportError:
        print("note: PyYAML not installed; skipping YAML round-trip verification")

    return 0


if __name__ == "__main__":
    sys.exit(main())
