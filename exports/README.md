# Exports

This directory is a **derived, machine-generated view** of the canonical
records in [`../data/`](../data/). It exists so that analysts, tools, and AI
agents can ingest the observatory without writing a JSON-structure parser for
each file. Nothing here is new evidence; if anything in this directory
disagrees with `data/`, `data/` is correct and this directory is stale.

Regenerate after editing `data/`:

```bash
python scripts/build_exports.py
```

Verify that committed exports match the canonical data (this is what CI runs):

```bash
python scripts/build_exports.py --check
```

## What this layer deliberately does not contain

No aggregate scores, no composite maturity indices, no rankings. Numerical
benchmark results are one evidence type among several in this repository, and
they are weak evidence whenever they lack methodology, fixture provenance,
and explicit non-claims. Oracle strength, engineering validity,
implementation fidelity, reproducibility, and design judgment are first-class
properties of these records; they are precisely the properties that resist
flattening into a number. If you need a ranking, you are holding the wrong
tool — read the non-claims columns first and decide whether the question you
are asking is even measurable.

## Files

| File | Contents |
| --- | --- |
| `domains.csv` / `domains.jsonl` | Seeded domain records. CSV flattens nested collections; JSONL is full fidelity. |
| `roadmap_domains.csv` / `roadmap_domains.jsonl` | Explicitly planned domains. Sparse by design — not coverage claims. |
| `oracles.csv` / `oracles.jsonl` | Concrete oracle/verifier implementations with `proves` / `does_not_prove` / `reward_hacking_modes`. |
| `oracle_types.csv` / `oracle_types.jsonl` | Reusable oracle classes and their structural failure modes. |
| `capabilities.csv` / `capabilities.jsonl` | Cross-cutting agent-operations capabilities with design invariants. |
| `operations_tools.csv` / `operations_tools.jsonl` | Representative operations tools keyed to capabilities. |
| `domain_tools.csv` | Representative domain tools, one row per tool with `domain_id` foreign key. |
| `benchmarks.csv` | Domain evaluation benchmarks, one row per benchmark with `domain_id` foreign key. |
| `evidence.csv` / `evidence.jsonl` | Every evidence object in the repository, flattened with `source_file`, `entity_kind`, and `entity_id` for provenance auditing. |
| `domains.yaml`, `oracles.yaml`, `agent_operations_tools.yaml` | Full-fidelity YAML mirrors of the canonical JSON, for diff review and YAML-native tooling. |
| `manifest.json` | Deterministic index of the generated files: format version, record counts, SHA-256 digests, byte sizes. |

## CSV conventions

- Encoding is UTF-8 with LF line endings on every platform. LF termination
  keeps the committed exports byte-identical across operating systems under
  git line-ending normalization; Excel, pandas, and the python `csv` module
  all accept it.
- Multi-value cells are compact JSON arrays (e.g.
  `["dom-electrical-cad"]`), not delimiter-joined strings. Parse them with a
  JSON decoder; do not split on punctuation, because item text may contain
  any character.
- Long-form text columns (`engineering_problem`, `proves`,
  `does_not_prove`, ...) are complete, not truncated.
- Count columns (`n_tools`, `n_benchmarks`, `n_evidence`) exist for scanning
  and sanity checking; they carry no scoring semantics.
- Column order is part of the export contract. New columns are appended at
  the end rather than inserted, so diffs stay readable.

## Determinism

Exports contain no timestamps and no environment-dependent formatting. A
fresh build over unchanged `data/` is byte-for-byte identical to the
committed files, which is what `scripts/build_exports.py --check` enforces
in CI.
