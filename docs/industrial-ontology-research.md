# Industrial ontologies for AI agents — research capture

> What thirty years of manufacturing ontology work means for agent systems:
> the standards that matter, the validation stack that actually runs in
> production, how agents access knowledge graphs over MCP, the Palantir
> operational-ontology pattern, NVIDIA's auto-ontology approach, and where
> Z3/GNNs actually fit. Captured 2026-12; evidence level marked per claim.

Status: research capture, not yet a full Observatory domain entry.

---

## 1. The standards map (what exists, who owns it)

| Standard / artifact | What it is | Why it matters for agents |
|---|---|---|
| **ISA-95 / IEC 62264** | Object models for equipment, material (lot/sublot), personnel, process segments; the ERP↔MES boundary vocabulary | The entity vocabulary most manufacturing ontologies inherit. Equipment/material/process classes with property-based extension |
| **ISA-88** | Batch control: recipes as versioned first-class objects | Recipe/procedure semantics — process industries and semiconductor both |
| **IOF Core (Industrial Ontologies Foundry)** | BFO-based mid-level ontology: product, process, operation, resource, equipment, material, order, location as minimal core | The serious open reference implementation. Real OWL files, downloadable, with governance. Domain extensions exist (e.g. biopharma BMIC with SHACL + ISA-88/95 + OPC UA/MQTT mapping guidance) |
| **BFO (Basic Formal Ontology)** | Top-level philosophical ontology (Barry Smith lineage) | The philosophical backbone under IOF — the "what exists" discipline |
| **OPC UA companion specs (incl. OPC 10030)** | ISA-95 rendered as OPC UA object model on the wire | Where the ontology meets live equipment data |
| **ISO 23247** | Digital twin framework for manufacturing | Twin synchronization semantics |
| **NISTIR 8035** | Product data sheet ontology — pumps/valves/sensors engineering + procurement data in OWL | Proof that procurement-grade equipment data can be machine-readable |
| **AAS (Asset Administration Shell)** | German/Industry-4.0 asset representation standard | EU deployment reality; Fraunhofer-driven |
| **MIMOSA / ISO 10303 STEP** | Asset management / product data exchange veterans | Deep lineage; STEP is how CAD data has moved for decades |

## 2. The validation stack — what actually runs in production

The layered reality (verified across industrial KG literature):

| Layer | Technology | What it decides | Limit |
|---|---|---|---|
| Schema | OWL 2 (choose profile: EL/QL/RL) | class/relation definitions, property domains/ranges | expressiveness vs. reasoning cost trade-off |
| Ontology consistency | DL reasoners (HermiT, Pellet, ELK) | logical contradiction: is this class unsatisfiable | **open-world assumption: cannot check completeness** |
| Instance data validation | **SHACL shapes** | does this graph satisfy structural/completeness constraints — "every Chamber has ≥1 Sensor", "every Lot has exactly one current equipment" | the closed-world checker production systems actually rely on |
| Query | SPARQL | relational questions across entities | agents hallucinate predicates without schema context |

**The single most important fact for an agent engineer:** OWL reasoners
alone cannot enforce completeness because of the open-world assumption —
which is why SHACL exists and why every serious industrial KG deployment
(PMDco, Intel's NGSI-LD manufacturing twin work) pairs OWL modeling with
SHACL validation.

**The architectural echo:** SHACL is to knowledge graphs what solver
verification is to agent-generated artifacts — an independent, machine-
checkable constraint layer that does not share the generator's failure
modes. Generation (LLM) and validation (SHACL/solvers) are separate
subsystems by design. This is the neuro-symbolic pattern appearing twice
in the same stack.

## 3. How agents actually access ontologies in 2026 — MCP, with one critical lesson

The converged pattern: **MCP servers exposing SPARQL endpoints**, with real
implementations to study:

- **Comunica MCP SPARQL** — exposes arbitrary public/private KGs through a
  SPARQL-over-MCP interface, including decentralized/link-traversal querying.
  Its authors explicitly frame it as a path toward neuro-symbolic AI.
- **mcp-proto-okn** — NSF proto-Open Knowledge Network access: graph routing,
  schema inspection, SPARQL execution, ontology-driven query expansion.
- **TogoMCP** (Oxford Database journal) — the most instructive design study:
  - Agents fail at SPARQL primarily because they **don't know the schema** —
    they fabricate nonexistent predicates.
  - The fix that dominated every ablation: **concise, dynamically delivered
    schema context** (their "MIE" YAML files) injected at query time — worth
    more than any orchestration logic (Δ+0.50 mean score).
  - **Two-stage workflow**: entity resolution first (external APIs),
    schema-guided SPARQL generation second.
  - Engineering translation: tool descriptions and injected schema context
    are half the accuracy budget. Orchestration is the other half at most.

## 4. The Palantir pattern — operational ontology with actions inside

Verified against Palantir's public Foundry/OSDK documentation:

- **Object types, link types, action types, functions, interfaces** are all
  first-class ontology citizens. The ontology is not just a data schema — it
  is the model of what can happen.
- **Action types** carry their own governance: `actionLevelValidation`
  conditions that must all pass before submission, submission criteria
  controlling *who can apply an action with which parameters*, and
  permissions scoped per object/link/datasource.
- **OSDK** generates typed clients (TypeScript/npm packages) directly from
  the ontology — objects, links, actions, functions all autocomplete. The
  type system *is* the ontology projection.
- Security: row/column-level read enforcement, restricted views, marking
  and classification-based propagation.

**Why this matters more than any single feature:** the action space an agent
may use is declared inside the same governed artifact as the data it reads.
An AIP agent can only execute actions the ontology permits, with validation
logic attached at the schema level. Tool registry, guardrails, and
permissions stop being application plumbing and become *ontology content*.

For a small team, the distilled version of this pattern:

```
ontology slice  = entity types + relations + ACTION types + validation rules
tool exposure   = actions exported as MCP tools, generated from the ontology
guardrails      = actionLevelValidation-equivalent checks at the tool boundary
audit           = every action application logged against the ontology version
```

That is a small Palantir. The interesting part is not scale — it is that
governance lives in the schema rather than in scattered application code.

## 5. NVIDIA auto-ontology — the LLM-generates-the-draft approach

Verified against the public repository (`NVIDIA/auto-ontology`):

- **What it is**: an open library that drafts an ontology from existing
  context — database schemas, metadata, query history — reconciles
  definitions across systems, and serves it to agent harnesses through
  MCP, CLI, and API. First use case: text-to-SQL analytics.
- **Pipeline**: catalog ingest (tables/keys/views/query history) → optional
  PII detection (rules first, reasoning LLM for undecided columns) →
  pgvector embeddings → per-table semantic compilation with a reasoning LLM
  instructed to stay factual ("no speculation") → human certification.
- **The honest design stance**: the *auto* covers only the first draft.
  Expert edits and certification remain essential — business logic like
  revenue recognition or "active customer" definitions is not in any schema.
- **The evaluation stance**: judge an ontology by the *lift* it gives agent
  answers over the same agent without it — accuracy, tool calls, tokens —
  measured with evals built from real user questions.

This is the correct mental model for LLM-assisted ontology work in general:
**generation is cheap, certification is the product.** The same
verifier-centric economics as everything else in this repository.

## 6. People and institutions — who owns this field

| Who | Where | What |
|---|---|---|
| Barry Smith | University at Buffalo (US) | BFO; NCOR; the philosophical spine under IOF |
| Ian Horrocks | Oxford (UK) | OWL/description-logic foundations |
| Franz Baader school | TU Dresden (DE) | Description logic theory — Germany's KR stronghold |
| Diego Calvanese | U. Bozen-Bolzano (IT) | OBDA — ontologies over real databases, theory↔industry bridge |
| Fraunhofer IOSB/IPA | Germany | OPC UA companions, AAS, applied industrial semantics |
| NIST | US | Smart manufacturing standards, IOF collaboration, NISTIR 8035 |
| SIRIUS / Oslo | Norway | industrial KGs in energy — deepest production war stories |
| Protégé team | Stanford (US) | the editor everyone uses |

Classic reading order: Gruber 1993 (what an ontology *is*) → Uschold &
Gruninger 1996 (methodology) → OntoClean (Guarino/Welty) → BFO/IOF Core
(hands-on) → SHACL spec (validation) → TogoMCP/Comunica (agent access).

## 7. Where Z3 and GNNs actually fit

- **Z3 / SMT solvers**: not ontology infrastructure. They belong to the
  solver-verification layer — geometric constraints, scheduling, assembly
  precedence, configuration validity. Complementary to SHACL: SHACL checks
  graph shape, Z3 checks constraint satisfaction over variables. A system
  can need both.
- **GNNs**: a research option for knowledge-graph completion and link
  prediction. Not the production standard for ontology management or
  validation. Treat vendor claims accordingly.
- **Fuzzy logic**: historical but real — fuzzy control was deployed at scale
  in semiconductor process control through the 1990s–2000s. Relevant today
  mostly as lineage for FDC-style reasoning under imprecise sensor data,
  not as an ontology technology.

## 8. Choosing a domain to build/test against

Selection criteria for a testbed domain: rich relational structure, crisp
verifiable invariants, trivially synthesizable data (zero confidentiality),
no employer entanglement, personal domain knowledge for certification.

Strong candidates:

- **Freight/logistics networks** — shipments, carriers, routes, facilities,
  hazards, delivery windows. Invariants are crisp (no shipment in two
  places, capacity non-negative, route closure). Data synthesizes trivially.
  Deep prior domain knowledge is a certification advantage.
- **Semiconductor equipment telemetry** — ISA-95 native, real standards to
  align with, direct career relevance; slightly more domain coupling.
- **Energy/grid** — mature public ontologies (CIM), strong standards culture.

The testing artifacts to build, in order: minimal IOF-aligned schema slice →
synthetic instance generator → SHACL shapes as executable invariants →
SPARQL endpoint → MCP server with schema-context injection → natural-language
query benchmark measuring agent accuracy with/without the ontology layer
(NVIDIA's lift metric).

## 9. Honest non-claims

- OWL reasoning does not validate your data — SHACL does.
- An auto-generated ontology is a draft, not a semantic layer — certification
  is the cost center.
- MCP access does not make agents correct — schema context injection is what
  moves accuracy; transport is plumbing.
- GNN embeddings are not ontology management.
- None of the standards above are agent-era inventions — the agent era is
  the first time they have a consumer that reads at machine speed.
