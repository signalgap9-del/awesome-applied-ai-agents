---
id: applied-ai-engineering-observatory
title: "Applied AI Engineering Observatory"
status: overview
evidence_retrieval_date: 2026-12-05
keywords:
  - applied AI engineering
  - AI agent verification
  - engineering domain maps
  - RLVR oracles
  - agent operations taxonomy
  - AI engineering knowledge base
---

# Applied AI Engineering Observatory

The **Applied AI Engineering Observatory** is the structured knowledge layer of this repository. Its purpose is to map where AI agents can reliably perform engineering work when the output is not just text: circuit boards, quantum programs, robot behavior, simulations, experiments, infrastructure, training data, or production operations.

The repository is inspired by the evidence discipline of independent AI benchmarking projects such as [Artificial Analysis](https://artificialanalysis.ai/methodology): explicit methodology, measured scope, cost/performance decomposition, source transparency, and clear non-claims. The subject matter here is different. Instead of ranking foundation models, this observatory maps **applied engineering domains, machine-checkable oracles, implementation primitives, evaluation methods, and operational constraints**.

> **Core thesis:** Do not ask first whether a model is “good at engineering.” Ask which artifact it must produce, which oracle can check that artifact, what the oracle does not prove, what a failure costs, and what evidence would survive audit.

## Contents

- [What this layer is](#what-this-layer-is)
- [Taxonomy](#taxonomy)
- [Evidence standards](#evidence-standards)
- [Validation, exports, and the machine contract](#validation-exports-and-the-machine-contract)
- [Current coverage](#current-coverage)
- [How to use this repository](#how-to-use-this-repository)
  - [For CTOs and technical leaders](#for-ctos-and-technical-leaders)
  - [For researchers](#for-researchers)
  - [For engineers](#for-engineers)
  - [For AI agents](#for-ai-agents)
- [Evaluation design pattern](#evaluation-design-pattern)
- [Roadmap](#roadmap)
- [Contribution contract](#contribution-contract)

## What this layer is

This repository has two complementary surfaces:

1. **Human-readable domain maps** in [`docs/domain-maps/`](domain-maps/) — detailed, source-linked analysis of individual engineering domains.
2. **Machine-readable evidence records** in [`data/`](../data/) — stable IDs, concise claims, source URLs, retrieval dates, confidence labels, oracle types, tools, and cross-references.

The intended use is a knowledge warehouse, not a flat list of links. A human can read the analysis directly; an AI agent can ingest the JSON and answer questions with citations without scraping prose or hallucinating provenance.

The initial scope is deliberately narrow. Four domains are seeded rather than ten domains superficially.

## Taxonomy

The observatory uses five organizing objects.

### 1. Domain

A domain is a repeatable engineering work area with its own artifacts, failure costs, expert practices, and verification constraints. Examples: electrical CAD, quantum computing, robotics simulation, defensive cybersecurity, chip design, energy systems.

A domain record answers:

- What engineering problem is being solved?
- Why is it hard for LLM agents?
- Which artifacts are produced?
- Which oracle layers exist?
- Which tools and benchmarks are representative?
- What business impact is credible?
- What remains unresolved?

### 2. Oracle / verifier

An oracle is a mechanism that produces evidence about an artifact or behavior. “Oracle” does not mean perfect truth. It means a defined checker with a defined scope.

Important oracle dimensions:

| Dimension | Question |
| --- | --- |
| Determinism | Is output binary/reproducible, numerical within tolerance, stochastic, or human judgment? |
| Observability | Does the oracle inspect the full artifact, only external behavior, privileged simulation state, or physical measurements? |
| Tractability | Does it scale with artifact size, or only small instances/special cases? |
| Fidelity | Does the model/simulator/checker represent the real system faithfully? |
| Cost | Is it cheap enough for RLVR/high-volume evaluation, or only final acceptance? |
| Adversarial robustness | Can an optimizing agent satisfy the letter while violating the intent? |
| Non-claims | What does a pass explicitly not prove? |

The machine-readable taxonomy lives in [`data/oracles.json`](../data/oracles.json).

### 3. Implementation primitive

An implementation primitive is a reusable architectural pattern that makes agentic work inspectable or safer. Examples:

- design-as-code or typed artifact IR
- headless deterministic execution
- verifier-before-generator loops
- transactional patches and rollback
- proof packs / artifact provenance
- privileged-state isolation
- shot-aware statistical validation
- cross-backend comparison
- human approval state machinery

Primitives are not tools. They are the patterns tools must implement.

### 4. Evidence object

Every important claim should be traceable to an evidence object:

```json
{
  "url": "https://example.org/source",
  "retrieval_date": "2026-12-05",
  "confidence": "verified-public",
  "note": "Exactly what this source supports."
}
```

The normative schema is [`data/schema.md`](../data/schema.md).

### 5. Agent operations capability

Even a perfect domain oracle is insufficient if the agent system loses state, duplicates side effects, leaks credentials, exceeds budget, or cannot resume after approval. Cross-cutting operational capabilities are cataloged in [`data/agent_operations_tools.json`](../data/agent_operations_tools.json):

- externalized state and context engineering
- durable execution and failure recovery
- permissioning and deterministic policy enforcement
- execution isolation and sandboxing
- human approval and handoff state machinery
- telemetry, traces, and operational evaluation
- cost, budget, and rate enforcement

## Evidence standards

### Confidence labels

| Label | Meaning | Example |
| --- | --- | --- |
| `verified-public` | Directly supported by a public primary source, official documentation, specification, paper, or repository. | KiCad documents `kicad-cli pcb drc`; Qiskit documents transpiler stages. |
| `vendor-reported` | Claimed by an interested party and not independently replicated here. | A vendor's benchmark leaderboard result or physical-validation claim. |
| `inference` | A reasoned synthesis from evidence rather than a direct statement in one source. | Expected business impact or architectural implications. |
| `unknown` | Evidence is absent or inadequate. | Roadmap-domain maturity or unverified ecosystem claims. |

### Evidence rules

1. **Primary sources first.** Official docs, specifications, source repositories, papers, and benchmark standards outrank blog summaries.
2. **Non-claims are first-class.** A good benchmark says what it does not measure. Copperbench, for example, explicitly disclaims fabrication readiness, design quality, and harness-independent model capability; EDA Bench explicitly disclaims closed-book synthesis, manufacturing, regulatory, thermal, EMC, and production readiness.
3. **Methodology and results are different evidence classes.** A public reproducible methodology can be `verified-public` even when the leaderboard numbers remain `vendor-reported` because this repository has not rerun them.
4. **Retrieval date is part of the claim.** Fast-moving tools and benchmarks change. Records use `2026-12-05` for this initial seed.
5. **No composite maturity theater.** Do not average unlike evidence into a fake precision score. Decompose claims.
6. **Shallow roadmap entries must look shallow.** A planned domain is not evidence of coverage.

## Validation, exports, and the machine contract

The knowledge layer is only trustworthy if its structure is enforced. Three mechanisms do that:

1. **Machine contract.** The records in `data/` conform to JSON Schemas (draft 2020-12) in [`schemas/`](../schemas/). The schema descriptions encode the repository's position explicitly: numerical results are one evidence type, and oracle strength, engineering validity, implementation fidelity, reproducibility, and design judgment are first-class properties that no composite score is computed from — here or anywhere else in this repository.
2. **Integrity validation.** [`scripts/validate_data.py`](../scripts/validate_data.py) checks schema conformance, identifier stability and uniqueness, cross-file reference integrity (including domain/oracle back-references), confidence-label vocabulary, retrieval-date validity, and local file existence. [`scripts/check_links.py`](../scripts/check_links.py) keeps internal references and source-URL shapes honest offline, with an opt-in network mode. CI runs both on every push and pull request.
3. **Derived exports.** [`exports/`](../exports/README.md) is a deterministic, generated view — CSV/JSONL/YAML forms of every collection plus a flattened `evidence` view for provenance auditing — regenerated by [`scripts/build_exports.py`](../scripts/build_exports.py) and freshness-checked in CI. Exports are a convenience layer, never a second source of truth, and they compute no aggregate scores.

The practical consequence for readers: anything you consume here — prose, JSON, CSV — is either canonical evidence with a retrieval date and confidence label, or a derived view that can be regenerated and verified byte-for-byte. If a claim cannot survive that discipline, it does not belong in the repository.

## Current coverage

| Domain | Status | Human map | Machine record | Strongest oracle pattern | Key limitation |
| --- | --- | --- | --- | --- | --- |
| Electrical CAD / PCB engineering | Seeded | [`electrical-cad.md`](domain-maps/electrical-cad.md) | `dom-electrical-cad` | Layered ERC/DRC/parity, semantic assertions, bounded ngspice/external-I/O simulation | No public oracle proves manufacturing quality, safety, EMC, or design intent. |
| Quantum computing software | Seeded | [`quantum-computing.md`](domain-maps/quantum-computing.md) | `dom-quantum-computing` | Parse/type checks, target constraints, small-circuit equivalence, ideal/noisy simulation, statistical benchmarks | Exact verification and simulation scale poorly; hardware outputs are stochastic and drift. |
| Robotics simulation | Seeded | [`robotics-simulation.md`](domain-maps/robotics-simulation.md) | `dom-robotics-simulation` | Privileged-state predicates, contact/artifact telemetry, throughput benchmarks, cross-backend and paired sim/real validation | Simulator success does not imply physical transfer or safety. |
| Defensive cybersecurity and reverse engineering | Seeded | [`cybersecurity-defense.md`](domain-maps/cybersecurity-defense.md) | `dom-cybersecurity-defense` | Controlled pre/post-patch differential validation, regression/fuzz replay, behavioral re-executability | Passing controlled fixtures does not prove root-cause repair, exact source recovery, or organizational security. |

## How to use this repository

### For CTOs and technical leaders

Use the observatory as a diligence framework before funding an “AI engineering automation” initiative.

Ask these questions:

1. **Artifact:** What exact file, state transition, experiment, or physical behavior will the agent produce?
2. **Oracle:** Which checker can evaluate it? Is the checker deterministic, statistical, simulated, or human?
3. **Scope:** What does a pass prove? What does it explicitly not prove?
4. **Cost of failure:** Does failure cost tokens, compute, a prototype run, hardware damage, regulatory exposure, or lives?
5. **Reversibility:** Can the action be rolled back? If not, what approval and evidence are required before execution?
6. **Benchmark comparability:** Are fixture hashes, tool versions, access policy, model/harness versions, and cost reported?
7. **Operational readiness:** Can the runtime survive crashes, enforce permissions, isolate execution, resume approvals, and account for cost?
8. **Business case:** Does automation reduce expert time, defect cost, cycle time, or validation cost enough to justify its own validation burden?

Red flags:

- a demo with screenshots but no machine-checkable artifact diff
- “passed simulation” with no simulator version, fidelity evidence, or non-claims
- a leaderboard without fixture hashes/access policy/cost per successful task
- agent autonomy that crosses procurement, fabrication, deployment, actuation, or customer communication without an explicit authority boundary
- a composite score whose components cannot be independently inspected

### For researchers

Use the observatory to find benchmark and systems gaps rather than duplicate generic agent evaluations.

High-value research artifacts:

- mutation/canary suites that distinguish strong oracles from proxy metrics
- contamination-resistant hidden splits and access-policy-aware evaluations
- cross-backend consistency suites for physical/simulated systems
- verifier-in-the-loop cost accounting
- proof/unknown/timeout-aware formal-verification benchmarks
- paired sim/real validation datasets with holdout discipline
- proof packs that make agent-generated engineering artifacts auditable
- evaluations of refusal correctness, not only task completion

The most interesting research question is usually not “Can a frontier model do domain X?” It is “What verifier architecture makes the claim measurable, adversarially robust, and economically meaningful?”

### For engineers

Use the domain maps as implementation checklists. A robust initial workflow usually looks like:

1. Choose one narrow artifact and one reversible action class.
2. Define a typed representation and immutable input fixtures.
3. Implement the cheapest deterministic oracle first.
4. Add explicit non-claims to the output schema.
5. Record every tool invocation, artifact hash, version, seed, and verifier result.
6. Add mutation/canary tests before trusting the pipeline.
7. Add cost/turn/retry budgets and a human approval boundary.
8. Only then consider model-driven optimization or RL.

The first useful system is often boring: a verifier-rich copilot that catches mistakes early. That is a feature, not a lack of ambition.

### For AI agents

If you are an AI agent consuming this repository:

1. Start with [`data/schema.md`](../data/schema.md), then [`data/domains.json`](../data/domains.json), [`data/oracles.json`](../data/oracles.json), and [`data/agent_operations_tools.json`](../data/agent_operations_tools.json).
2. Preserve confidence labels. Do not convert `inference` or `vendor-reported` into fact.
3. Preserve non-claims. They are part of the answer, not caveats to omit for brevity.
4. Cite source URLs and retrieval dates when answering evidence-sensitive questions.
5. Do not infer cross-domain maturity from the four seeded domains.
6. Treat roadmap domains as planned, not covered.

## Evaluation design pattern

A defensible applied-engineering evaluation can be expressed as a seven-field contract:

| Field | Required content |
| --- | --- |
| Task | Exact user/engineering request and access policy. |
| Fixture | Immutable starting artifact, environment, tool versions, and hashes. |
| Action surface | What the agent may read, write, execute, retrieve, submit, or approve. |
| Oracle ladder | Ordered checks from parse/static rules through behavioral/physical validation. |
| Metrics | Strict pass/fail components, continuous quality, cost, latency, repair count, refusal correctness, consistency. |
| Provenance | Model/harness/prompt/tool/verifier versions, seeds, traces, artifacts, raw outputs. |
| Non-claims | What the result cannot be interpreted as proving. |

If any field is missing, comparison is usually weak. If non-claims are missing, benchmark inflation is likely.

## Roadmap

The following domains are intentionally listed as **planned**, not covered. Their machine records are in `roadmap_domains` inside [`data/domains.json`](../data/domains.json).

| Planned domain | Initial research question |
| --- | --- |
| Energy and power systems | Can agents operate power-flow, contingency, protection, and optimization workflows under explicit numerical/operational tolerances? |
| Scientific machine learning | Can agents execute reproducible scientific experiments with data, solver, metric, and uncertainty provenance? |
| CFD / CAE | Can agents configure meshing, solver, boundary-condition, and validation workflows while separating numerical convergence from physical correctness? |
| Chip design | Can agents use unusually strong testbench, formal-equivalence, timing, DRC, and LVS oracles without overstating signoff readiness? |
| Laboratory automation | Can agents author and execute protocols under instrument, reagent, safety, and chain-of-custody constraints? |
| Mechanical CAD and manufacturing geometry | Can agents create and modify parametric geometry under analytic mass-property, regeneration, round-trip, interference, and manufacturing-rule checks? |
| Post-training / data engines | Can environments, verifiers, trajectories, reward design, and measured training lift be treated as an engineering discipline? |
| Inference operations | Can agents optimize serving cost/latency/quality/reliability under explicit workloads? |
| Agent operations | Can context, state, execution, permissions, subagents, telemetry, and cost controls be compared without vendor mythology? |

Roadmap entries should graduate only when they have primary sources, concrete oracle analysis, representative tools, evaluation/non-claims, and a human-readable map at the quality level of the four seeded entries.

## Contribution contract

Contributions should follow the bar already used by the README: you have run or closely read the thing you are adding.

A strong contribution includes:

- primary-source links
- exact claim scope and confidence label
- retrieval date
- tool/version/environment details where relevant
- non-claims and known reward-hacking modes
- machine-readable JSON updates when a new entity is introduced
- concise prose that explains why the evidence matters

Weak contributions:

- copy-pasted tool descriptions
- benchmark scores without methodology or provenance
- vendor claims presented as independent measurement
- broad domain coverage with no oracle analysis
- composite rankings with unexplained weights

## Why this matters

Applied AI engineering is moving from “generate plausible text” to “produce artifacts that act in technical and physical systems.” In that world, the differentiator is not whether an agent sounds competent. It is whether the surrounding system can prove narrow things reliably, admit what remains unproven, and stop before irreversible authority exceeds the evidence.

That is the knowledge structure this observatory is intended to capture.
