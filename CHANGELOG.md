# Changelog

All notable changes to this repository are documented here. The format is
informed by [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
this project does not yet use semantic versioning for the content itself —
the machine-readable contract is versioned as `applied-ai-observatory/0.1`
in [`data/schema.md`](data/schema.md).

Because this repository is a knowledge layer, "changed" usually means
"the evidence or its interpretation changed." Entries should say what
evidence motivated the change, not just what text moved.

## [Unreleased]

### Added

- Repository infrastructure for the observatory knowledge layer:
  - `LICENSE` — Apache License 2.0, verbatim text.
  - `CITATION.cff` — citation metadata (cff-version 1.2.0).
  - `schemas/` — JSON Schema (draft 2020-12) contracts for the domain
    catalog, the oracle catalog, the agent operations catalog, and a shared
    evidence definition. Schema descriptions encode the repository's core
    position: numerical results are one evidence type, while oracle
    strength, engineering validity, implementation fidelity,
    reproducibility, and explicit non-claims are first-class.
  - `scripts/validate_data.py` — dependency-free integrity gate: JSON
    syntax, schema conformance (built-in draft 2020-12 subset engine plus
    the reference `jsonschema` engine when installed), identifier format
    and uniqueness, cross-file reference integrity including domain/oracle
    back-references, confidence-label vocabulary, retrieval-date validity,
    and local-file existence.
  - `scripts/build_exports.py` — deterministic export builder producing
    CSV, JSONL, and YAML views in `exports/` plus a hashed
    `exports/manifest.json`; `--check` verifies freshness without writing.
  - `scripts/check_links.py` — offline link/reference checker (URL shapes,
    Markdown file links, same-page anchors) with an optional `--online`
    network mode that distinguishes broken links from bot-blocked ones.
  - `exports/` — generated machine-readable exports: CSV/JSONL/YAML forms
    of every collection, plus `evidence.jsonl`/`evidence.csv` flattening
    every evidence object with its source entity for provenance auditing.
  - `datapackage.json` — Frictionless-style package metadata pointing at
    canonical data and derived exports, Apache-2.0 licensed.
  - `.github/workflows/validate.yml` — CI running data validation, offline
    link checking, export freshness verification, citation validation, and
    schema meta-validation.
  - `CONTRIBUTING.md` — the evidence-first contribution contract.

## [0.1.0] - 2026-12-05

Initial public seed of the observatory.

### Added

- Curated README map of the applied AI agent engineering stack: harnesses,
  tool use/MCP, post-training, RL/RLVR, evaluation, RL environments and
  data engines, physical/scientific oracles, inference serving, retrieval,
  training strategy, Python/Rust infrastructure, and agent operations.
- Applied AI Engineering Observatory knowledge layer
  (`docs/applied-ai-engineering-observatory.md`): taxonomy of domains,
  oracles, implementation primitives, evidence objects, and agent
  operations capabilities; evidence standards with confidence labels;
  evaluation design pattern; diligence frameworks.
- Seeded domain maps with primary-source evidence:
  - Electrical CAD / PCB engineering (`dom-electrical-cad`)
  - Quantum computing software and experiment engineering
    (`dom-quantum-computing`)
  - Robotics simulation and embodied agent engineering
    (`dom-robotics-simulation`)
- Machine-readable records: `data/domains.json` (3 seeded domains, 8
  explicitly sparse roadmap domains), `data/oracles.json` (8 oracle types,
  17 concrete oracles), `data/agent_operations_tools.json` (7 capabilities,
  13 representative tools), and the authoring contract `data/schema.md`.

[Unreleased]: https://github.com/signalgap9-del/awesome-applied-ai-agents/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/signalgap9-del/awesome-applied-ai-agents/releases/tag/v0.1.0
