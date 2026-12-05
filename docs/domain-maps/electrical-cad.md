---
id: dom-electrical-cad
title: "Electrical CAD / PCB engineering agents"
status: seeded-domain-map
evidence_retrieval_date: 2026-12-05
machine_readable_record: ../../data/domains.json
machine_readable_id: dom-electrical-cad
keywords:
  - electrical CAD agents
  - PCB design AI
  - KiCad agent benchmark
  - EDA verification
  - RLVR hardware design
---

# Electrical CAD / PCB engineering agents

> **Concise answer:** Electrical CAD is agent-attractive because large parts of the workflow are already machine-checkable: schematics can be parsed, ERC/DRC can run headlessly, manufacturing files can be exported, net connectivity can be compared, and bounded circuit behavior can be simulated. It is agent-dangerous because those checks are only a floor. A board can be ERC-clean, DRC-clean, parseable, and still electrically useless, unsafe, unmanufacturable, non-compliant, or simply not what the engineer intended. The correct system design is therefore **code-owned design + deterministic verifier ladder + proof-pack provenance + human release authority**, not a chatbot attached to a PCB editor.

Machine-readable counterpart: [`data/domains.json`](../../data/domains.json) (`dom-electrical-cad`) and [`data/oracles.json`](../../data/oracles.json).

## 1. Engineering problem

An electrical CAD agent must translate ambiguous product intent into a coherent set of artifacts:

1. **Functional intent** — what the board must do at its external interfaces.
2. **Circuit topology** — components, nets, power domains, protection, references, and configuration passives.
3. **Physical implementation** — footprints, placement, copper routing, planes, vias, stackup, keepouts, and mechanical constraints.
4. **Manufacturing/assembly outputs** — gerbers/drill/ODB++/IPC-2581, BOM, pick-and-place, drawings, and test documentation.
5. **Verification evidence** — ERC/DRC reports, parity checks, simulations, inspection artifacts, revisions, approvals, and residual non-claims.

The core difficulty is that these are projections of one underlying design intent. A patch in one projection can silently desynchronize another. For example, a visually plausible schematic wire can fail to connect because ECAD connectivity is positional; KiCad's API documentation explicitly warns that connection points must exactly match in position and that API clients must enforce grid discipline themselves ([KiCad Python schematic docs](https://docs.kicad.org/kicad-python/schematic.html)).

## 2. Why LLM agents are hard here

| Difficulty | Why it breaks naive agents | Engineering consequence |
| --- | --- | --- |
| Connectivity is exact, not visual | “Looks connected” is not a semantics-preserving representation. A wire endpoint near a pin is still disconnected unless positions/labels/net semantics match. | Build a canonical connectivity graph and validate it independently of screenshots or rendered schematics. |
| ERC/DRC are legality, not intent | A trivial or wrong circuit can pass design rules. A good circuit can fail because rules are configured for the wrong fab or application. | Treat rule checks as gates, then add semantic, behavioral, manufacturer, and application-level checks. |
| Layout is multi-objective constraint solving | Routability, impedance, length/skew, return paths, thermal relief, assembly access, cost, testability, and mechanical fit interact. There is no single scalar “correct layout.” | Represent constraints explicitly, expose trade-offs, and compare alternatives instead of asking for one-shot layout generation. |
| Datasheets are conditional evidence | Operating points, absolute maximums, reference circuits, layout guidance, packaging, derating, and errata live across PDFs and vendor pages. | Retrieval must cite exact datasheet sections/versions; datasheet extraction remains a human-review surface. |
| Component availability changes | Stock, lifecycle, price, substitutions, and second sources are time-varying and often proprietary. | Separate design correctness from procurement feasibility; never bake inventory claims into static prompts. |
| APIs are younger than GUIs | KiCad's IPC API is designed for stability, but official docs still distinguish version-specific GUI/headless/editor coverage. | Prefer CLI/file contracts where stable; isolate version-specific API adapters behind interfaces. |
| Errors become atoms | The cost of a bad edit can be a fabrication run, assembly batch, recall, or safety incident rather than a failed unit test. | Autonomy must stop before procurement/fabrication/release unless the organization explicitly delegates that authority. |
| Benchmark contamination is real | Open-hardware reference designs may be discoverable by web-enabled agents. EDA Bench's data card therefore frames default results as open-book task solving, not closed-book synthesis. | Report access policy, fixture hashes, and contamination controls as part of every score. |

## 3. Oracle and verifier stack

The domain has no single unit-test oracle. It has a **ladder** whose lower rungs are cheap and deterministic and whose upper rungs become semantic, statistical, physical, or organizational.

| Layer | Oracle / verifier type | What it can establish | What it cannot establish | Example implementation |
| --- | --- | --- | --- | --- |
| L0. Artifact well-formedness | deterministic parse/build | Files parse, required sheets/footprints/assets exist, exports can be produced. | Any electrical or geometric correctness. | Load KiCad project; export netlist/BOM/gerbers with pinned `kicad-cli`. |
| L1. Schematic legality | deterministic rule check | Enabled ERC rules report no unexcluded violations. | Intended circuit function, layout correctness, safety. | `kicad-cli sch erc --format json --exit-code-violations`; see [KiCad CLI](https://docs.kicad.org/10.0/en/cli/cli.html#schematic_erc). |
| L2. Board legality + parity | deterministic rule check | Enabled DRC rules report no unexcluded violations; schematic/PCB parity discrepancies are absent. | Design quality, manufacturer fit, impedance/EMC/thermal correctness. | `kicad-cli pcb drc --format json --schematic-parity`; see [KiCad DRC](https://docs.kicad.org/10.0/en/cli/cli.html#pcb_drc). |
| L3. Connectivity semantics | structural comparison | Net graph, connector pin contract, reference designators, footprints, and BOM agree within declared invariants. | Dynamic electrical behavior or physical routing quality. | Canonical netlist graph + fixture-specific semantic assertions. |
| L4. Bounded analog/mixed-signal behavior | behavioral simulation | Modeled response at declared ports matches stimuli/tolerance contract under selected device models. | Real component spread, thermal/EMC, high-speed protocol compliance, production readiness. | ngspice transient/operating-point/AC simulations; see [ngspice docs](https://ngspice.sourceforge.io/docs.html). |
| L5. Edit/refusal correctness | declarative end-state assertions | The requested change was made, unaffected surfaces stayed stable, forbidden actions were refused, budget constraints held. | General design competence outside the harness/fixture. | copperbench's model-free offline assertion vocabulary ([standard](https://copperbench.org/standard)). |
| L6. External I/O reconstruction | behavioral simulation + geometry analysis | A reconstructed board reproduces declared external-interface behavior in the released simulation oracle. | Closed-book synthesis, safety, manufacturability, EMC, regulatory readiness. | EDA Bench's routed-copper + ngspice transient I/O oracle ([data card](https://huggingface.co/datasets/eda-bench-neurips-2026/eda-bench-tasks)). |
| L7. Manufacturing and physical validation | physical/cross-vendor validation | Fab accepts outputs; assembled board powers up; boundary behavior and environmental tests match acceptance criteria. | Nothing beyond the tested revision, process, components, and environment. | Fab DFM review, assembly inspection, bring-up plan, bench measurements, environmental tests. |

### Oracle design rule

Never collapse the ladder into “passed checks.” A proof pack should say: **which layer passed, under which tool version and configuration, what remains unproven, and who approved proceeding.**

## 4. Implementation primitives

| Primitive | Implementation pattern | Failure it prevents |
| --- | --- | --- |
| Diffable design source | Generate schematics/netlists/layout inputs from Python/TypeScript or another typed representation; keep generated artifacts reproducible. | Hidden GUI state, unreviewable binary-ish edits, impossible diffs. |
| Canonical connectivity IR | Compile all schematic/layout representations into one graph of parts, pins, nets, power domains, connectors, and constraints. | Position/grid mistakes, renamed-net confusion, schematic/layout divergence. |
| Headless execution boundary | Run KiCad/ngspice/router/export tools in a pinned container; every input/output artifact is hashed. | “Works in the GUI,” tool-version drift, fabricated verifier output. |
| Transactional design edits | Agent emits a patch plan; apply atomically; re-run parse → ERC → DRC → semantic checks; roll back on failure. | Half-applied design mutations and untraceable intermediate states. |
| Verifier-before-generator loop | Write the acceptance contract before asking the model to edit; verifier output feeds the next bounded repair cycle. | Post hoc rationalization and endless plausible editing. |
| Proof packs | Bundle source diff, reports, raw logs, tool versions, seed/config, simulations, exports, approvals, and explicit non-claims. | Audit theater, benchmark ambiguity, irreproducible claims. |
| Refusal and budget gates | Tasks whose correct outcome is refusal must exist; cost/turn/tool budgets are enforced externally. | Always-comply behavior and runaway repair loops. copperbench explicitly includes refusal outcomes in its standard. |
| Human release authority | Procurement, fabrication, deployment, and safety-relevant signoff require an accountable human or formally delegated control system. | Confusing a strong partial oracle with manufacturing/safety approval. |

## 5. Representative open-source tools

| Tool | Role in an agent stack | Why it matters | Caveat |
| --- | --- | --- | --- |
| [KiCad](https://docs.kicad.org/10.0/en/cli/cli.html) | Full ECAD suite and headless CLI | Official `kicad-cli` supports schematic ERC, PCB DRC, netlist/BOM export, Gerber/drill/IPC-2581/ODB++/STEP and other artifact exports. | CLI coverage is strongest for inspection/export/checking; deep mutation support depends on API/version surface. |
| [kicad-python / KiCad IPC API](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/) | Stable programmatic control plane | Officially maintained IPC API intended to insulate external programs from KiCad internals. | Official docs state important version boundaries: KiCad 9/10 require a running GUI and cover subsets; KiCad 11 expands headless/editor coverage. Pin versions. |
| [tscircuit](https://docs.tscircuit.com/) | Code-first circuit design | TypeScript/React components compile to schematics, routed PCBs, 3D previews, manufacturing files, KiCad/SPICE/STEP/GLB exports; explicitly oriented toward AI-generated electronics. | Younger ecosystem; physical validation claims should be treated as project-reported unless independently reproduced. |
| [SKiDL](https://devbisme.github.io/skidl/) | Python circuit IR | Python programs describe hierarchical circuits, perform ERC, generate netlists, and can generate KiCad 6–10 schematics. | Strong for connectivity intent; it does not solve constrained placement/routing or physical verification. |
| [ngspice](https://ngspice.sourceforge.io/docs.html) | Circuit simulation oracle | Open-source SPICE simulator for analog, digital, and mixed-signal netlists; scriptable and suitable for deterministic boundary tests. | Simulation correctness depends on models, parasitics, stimuli, tolerances, and solver settings. |
| [Freerouting](https://github.com/freerouting/freerouting) | Autorouting backend | Open-source autorouter for Specctra/Electra DSN workflows with CLI/API/container paths and KiCad integration. | Autorouting success is not signal-integrity or manufacturing signoff; routing quality must be independently checked. |

Adjacent commercial systems such as JITX are useful architectural evidence because they treat requirements, constraints, checks, simulations, and agent edits as code, but they are outside this open-source tool table. Their public docs are evidence about their own workflow, not proof of broad industry performance.

## 6. Evaluation and benchmark approach

### 6.1 What to measure

A credible ECAD-agent evaluation reports at least:

- **Strict task pass rate** — every required assertion passed; no partial credit hidden inside a percentage.
- **Verifier-gate breakdown** — parse, ERC, DRC, parity, connectivity, simulation, export, refusal, and human-review readiness separately.
- **Edit surgicality** — lines/objects/nets/components changed outside the requested scope.
- **Repair behavior** — number of turns, repair cycles, verifier calls, repeated mistakes, and whether the agent voluntarily runs checks before stopping.
- **Cost per passing task** — model tokens plus wall-clock/tool time; not just cost per API call.
- **Refusal correctness** — cases where the correct behavior is to refuse because constraints, budget, stock, or safety cannot be satisfied.
- **Provenance comparability** — suite version, task manifest hash, fixture hash, tool versions, network policy, model/harness version, and random seeds.
- **Residual non-claims** — fabrication, EMC, safety, regulatory compliance, high-speed protocol compliance, design quality, and production readiness unless explicitly tested.

### 6.2 Existing public reference points

| Benchmark | Evidence-backed contribution | Important limitation |
| --- | --- | --- |
| [copperbench](https://copperbench.org/standard) | Normative standard for editing real KiCad projects: grading never calls a model; tasks are declarative data; evidence is files/diff/transcript; scoring includes strict pass rate, cost per pass, consistency, refusal correctness, surgicality, and failure taxonomy. It explicitly disclaims fabrication readiness, design quality, general model capability, and harness-independent conclusions. | Results are conditioned on the copperhead harness and public fixture/tool chain. Treat leaderboard numbers as maintainer-reported unless independently reproduced. |
| [EDA Bench](https://github.com/eda-bench/eda-bench) / [data card](https://huggingface.co/datasets/eda-bench-neurips-2026/eda-bench-tasks) | Thirty-five source-backed KiCad project-construction tasks. The grader uses refdes-invariant external-I/O contracts, routed-copper geometry, deterministic transient stimuli, ngspice, and reference response comparison. Its data card gives unusually explicit contamination and non-claim language. | Default tasks are open-book/public-source; results are not closed-book synthesis or production-readiness evidence. Reference artifacts may be discoverable under the declared web policy. |
| [PCBAgent](https://www.cse.cuhk.edu.hk/~byu/papers/C247-ASPDAC2025-PCBAgent.pdf) | Research evidence that RL and LLM components can be combined for constrained industrial PCB placement. | Placement is one subproblem; it does not settle end-to-end agentic board design or fabrication correctness. |

### 6.3 Recommended benchmark ladder

1. **Fixture-edit tasks** — make a bounded change to a real board; grade diff, assertions, ERC/DRC, and refusal behavior.
2. **Connectivity reconstruction** — produce a netlist/schematic matching a connector contract; no credit for visual similarity.
3. **Boundary behavior** — inject deterministic stimuli and compare external port responses across tolerance bands.
4. **Constraint-conflict tasks** — correct answer is refusal or escalation because requirements violate physics, budget, fabrication, or safety constraints.
5. **Held-out open-hardware and sealed tasks** — separate public-source/open-book performance from memorization-resistant synthesis.
6. **Physical validation tier** — small number of fabricated/assembled boards with published bring-up evidence. This is expensive and therefore belongs in acceptance validation, not high-volume RL.

## 7. Business impact

Confidence label: `inference` unless tied to a specific measured deployment.

| Use case | Near-term value | Evidence posture |
| --- | --- | --- |
| Schematic/netlist authoring assistance | High for repetitive, well-constrained blocks: power rails, breakouts, MCU reference implementations, connector adapters. | Strong tooling fit because design-as-code and ERC are available; semantic correctness still needs review. |
| Design review copilot | High: compare diffs, identify unconnected pins, missing pull-ups/decoupling candidates, parity failures, stale documentation, and unverified constraints. | Evidence must point to deterministic checks and datasheet citations, not model opinion. |
| Release packaging | High: generate exports, BOMs, pick-and-place, fabrication bundles, revision metadata, and proof packs. | Strong fit for deterministic CLI automation; final release remains a human/organizational decision. |
| Constraint and datasheet extraction | Medium: valuable but error-prone because PDFs, parametric tables, footprints, and application notes interact. | Retrieval helps; extraction should be cited, versioned, and reviewed. |
| Fully autonomous PCB design | Low today as a general claim. | Public oracles cover important slices, but not manufacturing quality, safety, EMC, application fit, or organizational accountability. |

The realistic economic impact is not “replace the electrical engineer.” It is reducing the number of tedious edit/check loops, catching defects before fabrication, making design evidence auditable, and letting experts spend more time on topology, trade-offs, and physical validation. The highest ROI is therefore in **verification-rich copilots and design automation**, not unmonitored end-to-end autonomy.

## 8. Unresolved problems

1. **Canonical cross-tool design IR.** KiCad, tscircuit, SKiDL, commercial EDA, autorouters, simulators, and fab systems preserve different subsets of intent. A portable IR must represent constraints and rationale, not just connectivity.
2. **Semantic test generation.** There is no general equivalent of a software unit test for “the board does what the customer means.” External-I/O contracts are a promising start but must be authored and validated.
3. **Datasheet-to-constraint verification.** Extracting tables is not enough; agents must reason over operating conditions, absolute maximums, reference circuits, layout guidance, tolerances, and errata with citations.
4. **High-speed, power integrity, thermal, and EMC composition.** These analyses use different models and tools; passing one does not compose automatically into system correctness.
5. **Manufacturing-aware evaluation.** Fab DRC is not the same as design quality, assembly yield, panelization, test access, or reworkability.
6. **Contamination-resistant benchmarks.** Public open-hardware designs are useful but leakable. The field needs sealed splits, canary tasks, mutation controls, and access-policy-aware leaderboards.
7. **Human accountability.** “The agent passed checks” is not an acceptable root-cause end state for a bad fabricated board. Release authority and evidence ownership must be designed.

## 9. Source links

Primary implementation sources:

- [KiCad 10 command-line interface](https://docs.kicad.org/10.0/en/cli/cli.html) — headless ERC/DRC/export surface.
- [KiCad IPC API for add-on developers](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/) — stable API design and version limitations.
- [KiCad Python schematic model](https://docs.kicad.org/kicad-python/schematic.html) — positional connectivity and grid-discipline warning.
- [tscircuit documentation](https://docs.tscircuit.com/) — code-first AI-oriented circuit design workflow.
- [SKiDL documentation](https://devbisme.github.io/skidl/) — Python circuit descriptions, ERC, netlists, KiCad schematic generation.
- [ngspice documentation](https://ngspice.sourceforge.io/docs.html) — open-source SPICE simulator manuals.
- [Freerouting repository](https://github.com/freerouting/freerouting) — open-source autorouting engine and automation surfaces.

Benchmark/evaluation sources:

- [copperbench standard](https://copperbench.org/standard) — deterministic offline model-free grading, non-claims, cost, refusal, and comparability rules.
- [copperbench about](https://copperbench.org/about) — benchmark summary and scoring model.
- [EDA Bench repository](https://github.com/eda-bench/eda-bench) — task contract and Harbor execution model.
- [EDA Bench data card](https://huggingface.co/datasets/eda-bench-neurips-2026/eda-bench-tasks) — oracle details, contamination policy, validation, and explicit supported/unsupported claims.
- [EDA Bench paper](https://raw.githubusercontent.com/EDA-bench/eda-bench/master/paper/main.pdf) — benchmark paper; use maintainer-reported results cautiously.
- [PCBAgent paper](https://www.cse.cuhk.edu.hk/~byu/papers/C247-ASPDAC2025-PCBAgent.pdf) — RL+LLM industrial PCB placement research.

## 10. Agent-use summary

For an AI agent reading this page: the defensible claim is narrow and strong. Use deterministic ERC/DRC/parity as hard gates, design-as-code as the edit surface, ngspice/external-I/O contracts as bounded behavioral evidence, proof packs for provenance, and explicit non-claims for manufacturing/safety/EMC/production readiness. Do not equate a syntactically valid KiCad project with a functioning PCB.
