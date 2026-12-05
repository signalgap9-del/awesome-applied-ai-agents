# Applied AI Observatory data schema

Schema version: `applied-ai-observatory/0.1`

Canonical evidence retrieval date for this seed: `2026-12-05`

The `data/` directory is the machine-readable index for the repository. It is designed for both human inspection and retrieval by AI agents: stable identifiers, explicit evidence, concise claims, and no hidden scoring logic. It is **not** a leaderboard and does not emit a composite maturity score unless the underlying measurements are public and reproducible.

The machine-enforceable parts of this contract are encoded as JSON Schema (draft 2020-12) in [`schemas/`](../schemas/) and enforced by `scripts/validate_data.py` in CI. Where this document and the schemas disagree, treat it as a bug and fix them together — the contract is one thing expressed in two forms, not two competing contracts.

## Files

| File | Role |
| --- | --- |
| [`data/domains.json`](domains.json) | Domain catalog: seeded domain maps plus explicit roadmap entries. |
| [`data/oracles.json`](oracles.json) | Oracle/verifier taxonomy and concrete oracle implementations. |
| [`data/agent_operations_tools.json`](agent_operations_tools.json) | Cross-cutting operational capabilities and representative tools for production agent systems. |
| [`data/schema.md`](schema.md) | This normative authoring contract. |

## Identifier rules

- IDs are lowercase ASCII slugs matching `^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$`.
- Prefixes: `dom-` for domains, `orc-` for concrete oracles, `otype-` for oracle types, `tool-` for tools, `bench-` for benchmarks, and `cap-` for agent-operation capabilities.
- IDs are stable public API. Never reuse an ID for a different concept. If a name changes, keep the ID and update display fields.
- References across files use the exact ID string, not a display name.

## Confidence labels

Every evidence object and every non-obvious synthetic claim carries one of these labels:

| Label | Meaning | Permitted use |
| --- | --- | --- |
| `verified-public` | The claim is directly visible in a public primary source, specification, paper, repository, or documentation page. | API behavior, benchmark methodology, open-source availability, published evaluation protocol. |
| `vendor-reported` | The claim comes from a vendor, benchmark maintainer, project author, or other interested party and has not been independently replicated here. | Performance numbers, leaderboard results, production-use claims, physical-validation claims. |
| `inference` | The claim is a reasoned synthesis from labeled evidence rather than a direct source statement. | Business impact, architectural implications, comparisons, risk assessments. |
| `unknown` | The repository does not yet have adequate evidence. | Placeholder for research gaps; do not use to imply either truth or falsehood. |

A source can support different claims at different confidence levels. Example: a public benchmark repository may make its methodology `verified-public`, while its headline leaderboard numbers remain `vendor-reported` until independently reproduced.

## Evidence objects

Evidence objects have this shape:

```json
{
  "url": "https://example.org/source",
  "retrieval_date": "2026-12-05",
  "confidence": "verified-public",
  "note": "One or two sentences stating exactly what the source supports."
}
```

Rules:

1. Use primary sources wherever possible: official documentation, source repositories, papers, standards, or benchmark specifications.
2. Notes must state what the source proves and, when useful, what it does not prove.
3. Retrieval dates are evidence-snapshot dates, not claims that the source is immutable.
4. Do not cite a source for a stronger claim than it makes. Prefer explicit non-claims when a benchmark defines them.

## `domains.json` schema

Top-level fields:

- `schema_version` — exact schema version string.
- `retrieval_date` — default evidence retrieval date for the file.
- `domains` — array of domain records.
- `roadmap_domains` — array of sparse, explicitly planned domain records. Roadmap entries are not coverage claims.

Each seeded domain record uses:

- `id`, `slug`, `name`, `status` — identity; current statuses are `seeded` and `planned`.
- `coverage` — `deep-initial` for a real domain map, or `planned-not-yet-covered`.
- `domain_map` — relative path to the human-readable map.
- `engineering_problem` — one-sentence problem statement.
- `why_agents_are_hard` — array of concise difficulty mechanisms.
- `oracle_profile` — object with `primary_oracle_ids`, `dominant_oracle_type`, `binary_components`, `continuous_components`, and `non_claims`.
- `implementation_primitives` — reusable implementation patterns, not a product inventory.
- `representative_open_source_tools` — array of `{id, name, url, role, confidence, evidence_note}`.
- `evaluation_benchmarks` — array of `{id, name, url, evaluation_type, confidence, evidence_note}`.
- `business_impact` — `{summary, confidence, evidence_note}`.
- `unresolved_problems` — array of research/engineering gaps.
- `evidence` — array of evidence objects.

Roadmap records intentionally contain only identity, status, coverage, seed questions, and candidate oracle types. They prevent silent scope drift without pretending that shallow coverage exists.

## `oracles.json` schema

Top-level fields:

- `schema_version`, `retrieval_date`
- `oracle_types` — reusable oracle classes.
- `oracles` — concrete oracle implementations or evaluation mechanisms.

Oracle type fields:

- `id`, `name`, `definition`
- `typical_strength` — `strong`, `partial`, or `weak`
- `reward_use` — how the type may be used in evaluation or RLVR
- `typical_failure_modes` — array

Concrete oracle fields:

- `id`, `domain_ids`, `name`, `oracle_type`
- `strength` — `strong`, `partial`, or `weak` for the claim it can actually support
- `input_artifacts`, `output`
- `proves`, `does_not_prove` — arrays; both are required for seeded entries
- `reward_hacking_modes` — ways an optimizing agent may satisfy the letter but not the intent
- `implementation_hint` — operational guidance for making the oracle deterministic and inspectable
- `evidence` — array of evidence objects

## `agent_operations_tools.json` schema

Top-level fields:

- `schema_version`, `retrieval_date`
- `capabilities` — cross-domain operational capabilities such as durable execution or cost enforcement.
- `tools` — representative implementations.

Capability fields:

- `id`, `name`, `problem`, `design_invariant`, `evaluation_questions`

Tool fields:

- `id`, `name`, `url`, `capability_ids`
- `open_source` — boolean when publicly known; use `null` if unknown
- `deployment_model` — short string such as `self-hosted service`, `library`, `cloud service`, or `hybrid`
- `role` — concise functional description
- `production_relevance` — why an applied-AI engineer should care
- `cautions` — operational boundaries or misuse modes
- `evidence` — array of evidence objects

## Authoring rules

1. **Evidence before synthesis.** A domain map may interpret evidence, but machine-readable claims must point back to evidence objects.
2. **Non-claims are first-class.** Record what an oracle or benchmark does not establish. This is the main defense against benchmark inflation.
3. **No silent generality.** Distinguish simulator validity, task success, production readiness, safety, and business value.
4. **Small strong entries beat broad shallow entries.** A roadmap entry must remain visibly sparse until it has sources and a real domain map.
5. **Machine readability is product surface.** Keep JSON valid UTF-8, use consistent key names, avoid comments inside JSON, and prefer arrays over prose packed into one field.
