# Traditional ML landscape in the agent era

> What machine learning actually looks like outside the LLM/agent bubble: the
> model families, where each one wins, what foundation models ate and what they
> didn't touch, and what production systems actually run in 2026. Written from
> the applied-AI side — the question is never "what is the best model" but
> "what is the cheapest thing that is verifiably good enough for this decision."

Status: landscape reference, not a domain map entry yet. Evidence level:
engineering consensus unless a claim is individually marked.

---

## 1. The map in one table

| Area | Incumbent (still winning) | Deep-learning challenger | Foundation-model era | Where it's used |
|---|---|---|---|---|
| Tabular / structured | **Gradient boosting** (XGBoost, LightGBM, CatBoost) | MLPs — rarely worth it | TabPFN-style tabular foundation models (promising, small data) | fraud, pricing, churn, quality prediction, almost all enterprise ML |
| Time series | Statistical (ARIMA/ETS) + **GBDT on features** | PatchTST, TFT, N-BEATS | TimesFM, Chronos, Moirai (zero-shot) | demand, capacity, sensor drift, predictive maintenance |
| Anomaly detection | **Isolation Forest**, LOF, statistical process control | Autoencoders, deep SVDD | LLM-assisted triage of alerts (not detection itself) | FDC in semiconductor, fraud ops, infra monitoring |
| Vision | CNNs (ResNet family) — still everywhere | **ViTs**, YOLO detection line, SAM segmentation | VLMs for zero-shot inspection | defect inspection, OCR, robotics perception |
| NLP pre-LLM survivors | **Embeddings + small classifiers**, BM25, cross-encoder rerankers | (absorbed) | LLMs ate generation; retrieval stack survived | search, RAG, routing, PII detection, moderation |
| Recommenders | **Two-tower + GBDT ranking** | sequence models (SASRec) | LLM reranking (expensive, niche) | feeds, ads, matching |
| Graph ML | Knowledge graph embeddings (TransE/RotatE) | GNNs (GraphSAGE, GAT) | LLM+graph hybrid retrieval | KG completion, fraud rings, molecular |
| Bayesian methods | **Gaussian processes, Bayesian optimization** | deep ensembles | — | hyperparameter search, experiment design, small-data UQ |
| RL | contextual bandits (production workhorse) | offline RL | RLVR/RLHF (the LLM branch) | recommendations, control, dosing, pricing |

## 2. What foundation models actually ate — and what they didn't

**Eaten:** open-domain text generation, summarization, translation, most
classification that used to need labeled-data training (zero/few-shot prompting
won), entity extraction, much of traditional question answering.

**Untouched or barely dented:**

- **Tabular prediction.** Gradient boosting still beats deep learning on most
  medium-sized structured datasets, trains in minutes, and debugs honestly.
  Nobody serious replaces a working LightGBM fraud model with an LLM.
- **High-frequency time series.** A vibration stream at 20kHz is not going
  through a transformer context window economically. Statistical and
  convolutional methods own this; foundation time-series models are useful for
  cold-start, not for beating a tuned domain model.
- **Detection/counting in vision.** YOLO-class detectors run at the edge at
  60fps for pennies. VLMs are for zero-shot triage and hard cases, not bulk
  inference.
- **Anything with a hard latency or cost budget.** The entire small-model world
  exists because the unit economics of big models don't close for bulk
  decisions.

**The correct mental model for 2026 production:** LLMs added a new layer
(language interface, reasoning, generation) on top of the existing ML stack —
they did not replace the predictive machinery underneath. A mature system
routes: cheap deterministic rules first, small ML models for bulk decisions,
LLM agents for the long-tail reasoning and orchestration.

## 3. The five areas an applied AI engineer must actually know

Ordered by how often they show up in real industrial/enterprise work:

1. **Gradient boosting on tabular data.** LightGBM/XGBoost with proper
   time-aware validation (no random splits on temporal data — the single most
   common production bug), calibration, and drift monitoring. This is still
   the highest ROI skill in all of ML.
2. **Anomaly detection as a decision system, not an algorithm.** Isolation
   Forest / robust statistics find candidates; the engineering is in threshold
   policy, alert budget, feedback loops, and not waking humans for noise. In
   manufacturing this is the FDC tradition — fifty years of statistical
   process control that modern ML augments rather than replaces.
3. **Embeddings + retrieval.** Dense/sparse hybrid, cross-encoder reranking,
   evaluation with real query sets. This is the substrate under every RAG and
   ontology-grounded agent system.
4. **Time-series forecasting with honest backtesting.** Expanding-window
   evaluation, leakage control, prediction intervals over point forecasts.
5. **Bayesian optimization for experiment efficiency.** When each experiment
   costs GPU-hours or machine-time, GP-guided search beats grid/random by a
   wide margin — and it's the same math behind research-automation agents.

## 4. Where classical ML meets the agent stack

The intersection is the interesting part, and it's where the jobs are:

- **Agents call ML models as tools.** The forecasting model, the anomaly
  detector, the optimizer — these become MCP tools an agent orchestrates.
  The agent doesn't replace the forecaster; it decides when to retrain it,
  interprets its failures, and explains its outputs to humans.
- **ML models verify or route agent behavior.** Classifiers as guardrails
  (PII, toxicity, out-of-scope), anomaly detectors watching agent outputs,
  bandits allocating traffic between agent variants.
- **Verified ML outputs become training signal.** Anomaly events confirmed by
  process engineers become labels; agent trajectories confirmed by oracles
  become SFT data. The data engine underneath both is the same discipline.
- **Distillation is the bridge.** Frontier-model behavior on a narrow
  distribution gets compressed into small students — often just a GBDT or a
  small transformer — that run at edge cost. Services like Together AI or
  strong open teachers (the Kimi/Qwen-class open-weight models) made this a
  commodity workflow rather than a research project.

## 5. Honest non-claims

- "Deep learning beats GBDT on tabular" — still mostly false in 2026 outside
  very large or very multimodal datasets.
- "Time-series foundation models beat tuned models" — vendor-reported at best;
  they win on cold-start convenience, not on tuned-domain accuracy.
- "GNNs are the standard for knowledge graphs" — they are a research option
  for completion tasks; production graph validation is SHACL and queries,
  not learned embeddings.
- "You need RL for agents" — SFT/DPO on verified data covers most applied
  needs; RL is the last 10% after oracles are solid.
