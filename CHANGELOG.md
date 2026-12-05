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

- Defensive cybersecurity and reverse-engineering verification as a seeded
  domain (`dom-cybersecurity-defense`), including a strict defensive scope
  boundary, a human-readable domain map, four concrete oracle records, and
  evidence-backed tools/benchmarks covering OSS-Fuzz fix verification,
  PatchEval-Verified, CyberGym-E2E, AutoPatchBench, Ghidra, angr, and
  LLM4Decompile behavioral re-executability. Numerical benchmark outcomes
  remain project/author-reported unless independently replicated.
- Oracle types for executable test validation
  (`otype-executable-test-validation`) and differential security validation
  (`otype-differential-security-validation`).
- Mechanical CAD and manufacturing geometry as an explicitly sparse roadmap
  domain (`dom-mechanical-cad`); it is not yet represented as seeded coverage.
- Harbor and NVIDIA NeMo Gym as representative agent-operations tools for
  containerized evaluation, rollout generation, environment/verifier
  infrastructure, and execution isolation.

### Changed

- README repositioned as a treasure map/knowledge commons for applied AI
  engineers rather than a company- or career-intelligence dashboard.
- RL environment coverage now foregrounds current public infrastructure —
  NeMo Gym, Prime Intellect Verifiers, OpenEnv, Harbor, and the OpenHands
  SDK/Agent Server — while SWE-bench, SWE-Gym, and SWE-smith are retained only
  as concise historical lineage and verifier-design context.
- Post-training, inference, and local-model coverage now includes verified
  current artifacts such as torchtitan/TitanRL, Unsloth, Hermes 4, NeMo RL,
  NVIDIA Dynamo, and Ollama, with explicit maintenance caveats for torchtune,
  torchforge, and archived Atropos.
- OpenHands operations coverage updated to the current Agent Canvas +
  software-agent-sdk architecture.
- Machine-readable records now contain 4 seeded domains, 9 sparse roadmap
  domains, 10 oracle types, 21 concrete oracles, 7 agent-operations
  capabilities, and 15 representative operations tools.

### Removed

- The README careers/hiring-intelligence section and associated
  careers/expert-marketplace links for Scale AI, Outlier, Surge AI, Mercor,
  and Turing. Job posts and talent-market signals are no longer treated as
  primary evidence for the public Atlas.

### Added infrastructure (previous unreleased seed)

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
