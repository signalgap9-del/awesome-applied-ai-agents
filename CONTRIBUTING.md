# Contributing

This repository is an engineering knowledge layer, not a link list and not a
leaderboard. Contributions are welcome when they raise the quality of
evidence, analysis, or verification discipline. Before anything else, read
[`data/schema.md`](data/schema.md) (the normative authoring contract) and
[`docs/applied-ai-engineering-observatory.md`](docs/applied-ai-engineering-observatory.md)
(the taxonomy and evidence standards).

## The bar

The README states it compactly: you have run or closely read the thing you
are adding. In practice:

- **Primary sources or it did not happen.** Official documentation,
  specifications, papers, source repositories, and normative benchmark
  standards. Blog posts and marketing pages are not evidence of anything
  except marketing.
- **Every claim carries its confidence label.** `verified-public` for what a
  public primary source directly shows; `vendor-reported` for interested-party
  claims not independently replicated here; `inference` for reasoned
  synthesis; `unknown` when evidence is absent. Do not silently upgrade a
  label. A measurement you did not run is not `verified-public` just because
  the methodology is public — that distinction (methodology vs. results) is
  load-bearing in this repository.
- **Non-claims are first-class content.** If you add a benchmark or oracle
  without stating what it does not prove, the contribution is incomplete.
  The interesting part of a verification mechanism is usually its boundary.
- **Engineering judgment over numeric scores.** Numerical benchmark results
  are one evidence type. CAD, robotics, quantum, and other engineering
  domains cannot be ranked by a number: oracle strength, implementation
  fidelity, reproducibility, fixture provenance, contamination discipline,
  and failure cost decide what a result is worth. Contributions that ignore
  this — composite rankings, unexplained weights, leaderboard screenshots —
  will be rejected regardless of how impressive the numbers look.
- **No unverified hype.** No capability claims without artifact-level
  evidence, no "production-ready" without operational evidence, no
  vendor wording pasted as independent analysis, no trend extrapolation
  presented as measurement.

## What a strong contribution looks like

A strong contribution usually includes:

1. Primary-source links with retrieval dates.
2. Exact claim scope and confidence label per claim.
3. Tool/version/environment details wherever behavior is version-sensitive.
4. Non-claims and known reward-hacking modes for anything used as an oracle.
5. Machine-readable JSON updates when a new entity is introduced, following
   the identifier rules in `data/schema.md` (stable, lowercase,
   prefix-disciplined IDs — they are public API).
6. Concise prose explaining why the evidence matters and what it changes.
7. For new roadmap graduation (planned → seeded): primary sources, concrete
   oracle analysis, representative tools, evaluation non-claims, and a
   human-readable domain map at the quality level of the three seeded maps.

Trend reading and synthesis are valued here, but they must be labeled
`inference` and argued from cited evidence. Good taste in what *not* to
include is also a contribution: this repository curates.

## Mechanics

1. Branch from `main`; never commit to `main` directly. Open a pull request.
2. Use [Conventional Commits](https://www.conventionalcommits.org/)
   (e.g. `docs: add energy systems domain map`, `feat: add oracle type`,
   `fix: correct retrieval date`).
3. Before opening the PR, run the full local gate:

   ```bash
   python scripts/validate_data.py     # schema + integrity validation
   python scripts/check_links.py       # offline link/reference check
   python scripts/build_exports.py     # regenerate exports/
   python scripts/build_exports.py --check   # must pass afterwards
   git diff --check                    # whitespace hygiene
   ```

   CI runs all of the above plus citation and schema meta-validation; a PR
   is not ready until CI is green.
4. If you edit anything under `data/`, regenerate `exports/` in the same
   commit. Exports are deterministic; a stale export is a CI failure, not a
   warning.
5. Keep JSON valid UTF-8 with no comments; prefer arrays over prose packed
   into one field.
6. Do not weaken a gate to get green: no skipping checks, no dropping
   required fields because they are inconvenient, no lowering confidence
   discipline. If validation fails, the data or the schema is wrong — fix
   the cause. If you believe a rule itself is wrong, argue it in the PR and
   change the rule explicitly in `data/schema.md`, the schemas, and the
   validator together.

## What does not belong here

- Benchmark scores without methodology, fixture provenance, or non-claims.
- Composite maturity or capability scores. This repository does not emit
  them, by design.
- Copy-pasted tool descriptions or vendor comparison tables.
- Coverage theater: broad shallow domain entries without oracle analysis.
  Roadmap entries exist precisely so that planned work does not masquerade
  as coverage.
- Generated prose that has not been verified against the sources it cites.

## License

Contributions are licensed under the Apache License 2.0 (see `LICENSE`).
