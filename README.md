# Awesome Applied AI Agents

A treasure map and working knowledge commons for applied AI engineers and scientists: current agent harnesses, tool-use surfaces, post-training and RL infrastructure, evaluation and verifier stacks, inference serving, local-model tooling, domain-specific scientific/financial infrastructure, retrieval, and the Python/Rust substrate underneath.

This is not a company-intelligence dashboard, not a numeric leaderboard, and not a dump of every paper in the field. Entries are included because they are **current and operationally useful**, **foundational** (the ideas everything else inherits from), or **load-bearing artifacts** worth inspecting critically. Older lineage appears only where it explains the present stack; it does not define the center of gravity. Maintained as I read, run, and break things.

## Applied AI Engineering Observatory

The README remains the curated stack map. Alongside it, the **Applied AI Engineering Observatory** is the repository's structured knowledge layer: evidence-backed domain maps, oracle/verifier analysis, implementation primitives, and machine-readable JSON for humans and AI agents.

This is **not a leaderboard and not a numeric-benchmark warehouse**. Engineering domains — CAD, robotics, quantum, chip design, laboratory operations — cannot be ranked by a score, because what a result means depends on oracle strength, implementation fidelity, reproducibility, fixture provenance, and failure cost. Numerical results are one evidence type here, and often a weak one when stripped of methodology and non-claims. The first-class objects of this repository are engineering judgments: what an oracle proves, what it does not prove, how it can be reward-hacked, what an implementation would actually have to guarantee. The repository deliberately emits no composite scores.

- Start here: [Applied AI Engineering Observatory](docs/applied-ai-engineering-observatory.md)
- Landscape references: [Traditional ML landscape in the agent era](docs/traditional-ml-landscape.md), [Industrial ontologies for AI agents — research capture](docs/industrial-ontology-research.md)
- Initial domain maps: [Electrical CAD / PCB engineering](docs/domain-maps/electrical-cad.md), [Quantum computing](docs/domain-maps/quantum-computing.md), [Robotics simulation](docs/domain-maps/robotics-simulation.md), [Defensive cybersecurity](docs/domain-maps/cybersecurity-defense.md)
- Machine-readable layer: [data/schema.md](data/schema.md), [data/domains.json](data/domains.json), [data/oracles.json](data/oracles.json), [data/agent_operations_tools.json](data/agent_operations_tools.json)
- Machine contract: JSON Schema (draft 2020-12) in [schemas/](schemas/), validated in CI against every commit
- Derived exports for analysts and agents: [exports/](exports/README.md) (CSV/JSONL/YAML + flattened evidence/provenance view, deterministic and freshness-checked)
- Integrity tooling: [scripts/validate_data.py](scripts/validate_data.py), [scripts/check_links.py](scripts/check_links.py), [scripts/build_exports.py](scripts/build_exports.py)
- Package metadata: [datapackage.json](datapackage.json) (Frictionless-style) and [CITATION.cff](CITATION.cff)
- Contributing: [CONTRIBUTING.md](CONTRIBUTING.md) — evidence-first, confidence labels, no unverified hype. Changes in [CHANGELOG.md](CHANGELOG.md). Licensed [Apache-2.0](LICENSE).

## Contents

- [Applied AI Engineering Observatory](#applied-ai-engineering-observatory)
- [Agent Harnesses & Architectures](#agent-harnesses--architectures)
- [Tool Use & Model Context Protocol (MCP)](#tool-use--model-context-protocol-mcp)
- [Post-Training: SFT & Parameter-Efficient Fine-Tuning](#post-training-sft--parameter-efficient-fine-tuning)
- [RL & RLVR for Agents](#rl--rlvr-for-agents)
- [Evaluation & Benchmarks](#evaluation--benchmarks)
- [RL Environments & Verifiable Training Infrastructure](#rl-environments--verifiable-training-infrastructure)
- [Physical, Scientific & Engineering Oracles](#physical-scientific--engineering-oracles)
- [Biomedical AI & Laboratory Automation](#biomedical-ai--laboratory-automation)
- [Defensive Cybersecurity & Reverse Engineering](#defensive-cybersecurity--reverse-engineering)
- [Financial Markets & Quantitative Research Infrastructure](#financial-markets--quantitative-research-infrastructure)
- [Inference & Serving](#inference--serving)
- [Retrieval, Memory & Context](#retrieval-memory--context)
- [Training Strategy: Data, Scaling & Hyperparameters](#training-strategy-data-scaling--hyperparameters)
- [Python for Scientific & Engineering AI](#python-for-scientific--engineering-ai)
- [Rust for AI Infrastructure](#rust-for-ai-infrastructure)
- [Product-Grade Agent Operations](#product-grade-agent-operations)
- [Production & Observability](#production--observability)

---

## Agent Harnesses & Architectures

The harness is everything around the model: the execution loop, context management, tool orchestration, guardrails, checkpointing, and trace capture. Most production agent quality lives here, not in the model.

**Papers**

- [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — the thought/action loop that nearly every agent harness still implements.
- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) — self-critique as text; the ancestor of in-loop self-repair.
- [Tree of Thoughts](https://arxiv.org/abs/2305.10601) — deliberate search over reasoning paths; useful contrast with linear tool-loop designs.
- [Voyager: An Open-Ended Embodied Agent](https://arxiv.org/abs/2305.16291) — skill libraries and automatic curriculum; how agents accumulate capability instead of re-deriving it.
- [A Survey on LLM-based Autonomous Agents](https://arxiv.org/abs/2308.11432) — the standard taxonomy reference for the agent design space.
- [Freehand: The Bitter Lesson Comes to Agent Harnesses](https://arxiv.org/abs/2612.02442) — the key recent harness result: as frontier models improve, harnesses that preset workflow/memory/tooling become a cage; minimal harnesses that let the model decide outperform first-party harnesses (Codex, Claude Code, Gemini CLI) at ~49% lower cost. Read this before hard-coding your workflow.

**Frameworks & reference harnesses**

- [microsoft/FreeHand](https://github.com/microsoft/FreeHand) — minimal-preset harness accompanying the paper above; shell + memory + meter, everything else decided by the model.
- [huggingface/smolagents](https://github.com/huggingface/smolagents) — minimal code-agent framework; good first read because the whole loop fits in your head.
- [openai/openai-agents-python](https://github.com/openai/openai-agents-python) — OpenAI's production agent SDK: handoffs, guardrails, sessions, tracing.
- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) — graph/state-machine agent orchestration; the most common production answer when linear loops are not enough.
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) — the harness primitives behind Claude Code, as a library.
- [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) — composable Python/TypeScript/REST SDK and Agent Server for coding agents: tools, workspaces, conversations, events, and local/ephemeral execution.
- [openai/codex](https://github.com/openai/codex) — Codex CLI; worth reading as a reference implementation of a coding-agent harness (sandboxing, approvals, compaction).
- [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) — Gemini's open-source terminal agent harness.
- [QwenLM/qwen-code](https://github.com/QwenLM/qwen-code) — Qwen's coding-agent harness fork; useful for comparing harness design across model families.
- [microsoft/autogen](https://github.com/microsoft/autogen) — multi-agent conversation framework; the multi-agent coordination patterns more than the framework itself.
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) — role-based multi-agent orchestration; popular in production despite (because of) its simplicity.

## Tool Use & Model Context Protocol (MCP)

- [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761) — the paper that made tool use a training problem, not just a prompting one.
- [Gorilla: LLM Connected with Massive APIs](https://arxiv.org/abs/2305.15334) — retrieval-aware API calling; ancestor of the Berkeley Function Calling Leaderboard.
- [ToolLLM: Mastering 16000+ Real-world APIs](https://arxiv.org/abs/2307.16789) — what breaks when tool libraries get large; still relevant to MCP server design.
- [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) — reference MCP server implementations; the canonical examples of tool surface design.
- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) — build MCP servers/clients in Python.
- [modelcontextprotocol/typescript-sdk](https://github.com/modelcontextprotocol/typescript-sdk) — same, TypeScript.
- [jlowin/fastmcp](https://github.com/jlowin/fastmcp) — the faster way to build production MCP servers; most real-world MCP servers use it.
- [ShishirPatil/gorilla](https://github.com/ShishirPatil/gorilla) — Gorilla + BFCL: the standard function-calling evaluation harness.

## Post-Training: SFT & Parameter-Efficient Fine-Tuning

**Papers**

- [LoRA: Low-Rank Adaptation of LLMs](https://arxiv.org/abs/2106.09685) — the fine-tuning primitive everything in production builds on.
- [QLoRA: Efficient Finetuning of Quantized LLMs](https://arxiv.org/abs/2305.14314) — fine-tune large models on small hardware; the memory math that matters.
- [DoRA: Weight-Decomposed Low-Rank Adaptation](https://arxiv.org/abs/2402.09353) — consistently closer to full fine-tuning than LoRA at similar cost.
- [(IA)³: Few-Shot PEFT Better than In-Context Learning](https://arxiv.org/abs/2205.05638) — the lightest-weight adaptation method; useful baseline.
- [Finetuned Language Models Are Zero-Shot Learners (FLAN)](https://arxiv.org/abs/2109.01652) — instruction tuning foundations.
- [LIMA: Less Is More for Alignment](https://arxiv.org/abs/2305.11206) — 1,000 curated examples beating large noisy ones; the dataset-quality-over-quantity lesson.
- [Training language models to follow instructions with human feedback (InstructGPT)](https://arxiv.org/abs/2203.02155) — the SFT→reward model→PPO pipeline this all descended from.

**Frameworks**

- [huggingface/trl](https://github.com/huggingface/trl) — SFT, DPO, GRPO, reward modeling in one library; the default starting point.
- [huggingface/peft](https://github.com/huggingface/peft) — LoRA/QLoRA/DoRA/(IA)³ implementations that plug into transformers.
- [unslothai/unsloth](https://github.com/unslothai/unsloth) — the fast path for LoRA/QLoRA and small-scale GRPO/RL on consumer and single-GPU hardware; also a practical bridge from local experimentation to GGUF/FP8 deployment artifacts.
- [pytorch/torchtitan](https://github.com/pytorch/torchtitan) — PyTorch-native pretraining and post-training at scale: readable model code, composable parallelism, SFT recipes, and TitanRL sharing model definitions/kernels between trainer and vLLM generation.
- [hiyouga/LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) — the most complete fine-tuning zoo; broad model coverage, good defaults.
- [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) — config-driven fine-tuning; common in production training pipelines.
- [thinking-machines-lab/tinker-cookbook](https://github.com/thinking-machines-lab/tinker-cookbook) — recipes for Tinker, Thinking Machines' fine-tuning API for open-weight models (incl. large MoE like Inkling 2); note that LoRA compute scales with active parameters, not total, so adapting large MoE is cheaper than it looks.

**Open post-training artifacts & maintenance caveats**

- [Nous Research — Hermes 4 collection](https://huggingface.co/collections/NousResearch/hermes-4-collection) and [Hermes 4 Technical Report](https://huggingface.co/papers/2508.18255) — public weights, model cards, evaluation artifacts, and a report describing a hybrid reasoning/non-reasoning post-training corpus and training/evaluation loop. Treat benchmark numbers as project-reported until rerun; the value here is the inspectable artifact trail, not the headline claims.
- [NousResearch/atropos](https://github.com/NousResearch/atropos) — archived but still useful as a reference architecture for asynchronous RL environment microservices and trajectory collection. Do not treat it as a maintained foundation for new work.
- Maintenance reality check: [torchtune](https://github.com/meta-pytorch/torchtune) is no longer actively maintained, and [torchforge](https://github.com/meta-pytorch/torchforge) says development paused while PyTorch training consolidates around torchtitan. Both remain instructive reference code; neither should be the default new dependency without an explicit reason.

## RL & RLVR for Agents

The post-2024 frontier: reinforcement learning with **verifiable** rewards (compilers, test suites, solvers) instead of learned reward models. If your domain has a machine-checkable oracle, this is the highest-leverage training signal that exists.

**Papers**

- [Proximal Policy Optimization](https://arxiv.org/abs/1707.06347) — the baseline RL algorithm everything here modifies.
- [Deep RL from Human Preferences](https://arxiv.org/abs/1706.03741) — reward modeling foundations.
- [Direct Preference Optimization (DPO)](https://arxiv.org/abs/2305.18290) — preference learning without an explicit reward model; still the cheapest alignment win.
- [DeepSeekMath: GRPO](https://arxiv.org/abs/2402.03300) — group-relative policy optimization; the algorithm behind most open RLVR pipelines.
- [DeepSeek-R1](https://arxiv.org/abs/2501.12948) — the demonstration that RLVR at scale produces emergent reasoning; required reading.
- [Let's Verify Step by Step](https://arxiv.org/abs/2305.20050) — process rewards beat outcome rewards; the argument for in-loop verification over final-answer checking.
- [DAPO: Open-Source LLM RL at Scale](https://arxiv.org/abs/2503.14476) — the reproducible, fully open large-scale RLVR recipe.
- [Agent-RLVR: Training SWE Agents via Guidance and Environment Rewards](https://arxiv.org/abs/2506.11425) — RLVR applied to software engineering agents; the template for agentic (not just single-turn) RLVR.
- [QiMeng-CodeV-R1: RLVR for Verilog Generation](https://arxiv.org/abs/2505.24183) — RLVR in a hardware domain: rule-based equivalence checking as the verifier, round-trip data synthesis, distill-then-RL. The clearest public example of the verifier-first pattern outside pure software.

**Frameworks**

- [volcengine/verl](https://github.com/volcengine/verl) — the production-grade RLVR training framework most open pipelines build on.
- [OpenRLHF/OpenRLHF](https://github.com/OpenRLHF/OpenRLHF) — RLHF/RLVR on Ray + vLLM; strong throughput engineering.
- [THUDM/slime](https://github.com/THUDM/slime) — RL scaling framework behind GLM-series post-training.
- [OpenPipe/ART](https://github.com/OpenPipe/ART) — agent reinforcement trainer: RL for multi-step agent trajectories, not just single turns.
- [NVIDIA-NeMo/RL](https://github.com/NVIDIA-NeMo/RL) — scalable post-training library for LLMs/VLMs: GRPO/PPO/SFT/DPO-style recipes, Ray resource management, PyTorch-native and Megatron backends, and integration with NeMo Gym environments.
- [NovaSky-AI/SkyRL](https://github.com/NovaSky-AI/SkyRL) — modular RL training for agents and reasoning models.
- [PrimeIntellect-ai/prime-rl](https://github.com/PrimeIntellect-ai/prime-rl) — decentralized/distributed RL training infrastructure.
- [IPRC-DIP/CodeV-R1](https://github.com/IPRC-DIP/CodeV-R1) — open code + data for the Verilog RLVR pipeline above.

## Evaluation & Benchmarks

If you do not own your evals, you do not know what you shipped. Golden datasets, regression harnesses, and held-out benchmarks are the difference between post-training and expensive overfitting.

**Papers**

- [Holistic Evaluation of Language Models (HELM)](https://arxiv.org/abs/2211.09110) — the evaluation-methodology reference.
- [SWE-bench](https://arxiv.org/abs/2310.06770) — real GitHub issues as agent tasks; the benchmark that made coding agents measurable.
- [OSWorld](https://arxiv.org/abs/2404.07972) — agents operating real computer environments.
- [τ-bench: Tool-Agent-User Interaction](https://arxiv.org/abs/2406.12045) — multi-turn tool use with simulated users; catches failures single-turn evals miss.
- [MLE-bench](https://arxiv.org/abs/2410.07095) — can agents do machine learning engineering itself?

**Harnesses & tools**

- [EleutherAI/lm-evaluation-harness](https://github.com/EleutherAI/lm-evaluation-harness) — the standard academic benchmark runner.
- [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) — the most agent-aware eval framework: sandboxed execution, trajectory scoring, tool-use tasks.
- [princeton-nlp/SWE-bench](https://github.com/princeton-nlp/SWE-bench) — the harness itself, not just the dataset.
- [harbor-framework/harbor](https://github.com/harbor-framework/harbor) — evaluation and optimization framework from the Terminal-Bench creators: arbitrary agents, containerized tasks, parallel environment providers, and RL rollout generation.
- [harbor-framework/terminal-bench](https://github.com/harbor-framework/terminal-bench) — the evolving terminal-use benchmark; read tasks, tests, provenance, and versioning before comparing any score.
- [sierra-research/tau-bench](https://github.com/sierra-research/tau-bench) and [tau2-bench](https://github.com/sierra-research/tau2-bench) — tool-agent-user benchmark implementations.
- [xlang-ai/OSWorld](https://github.com/xlang-ai/OSWorld) — runnable OSWorld environments.
- [openai/mle-bench](https://github.com/openai/mle-bench) — ML engineering benchmark harness.
- [openai/evals](https://github.com/openai/evals) — the original registry-style eval framework.
- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) — practical LLM regression testing in CI.
- [confident-ai/deepeval](https://github.com/confident-ai/deepeval) — pytest-style LLM evaluation.

## RL Environments & Verifiable Training Infrastructure

Once RLVR works, the bottleneck moves upstream: who builds the environments, and how good are they? The modern training environment is not a labeling artifact — it is executable state + tools + verifier + trajectory capture + reward design + measured training or agent-improvement lift. The primary evidence in this section is runnable public infrastructure.

**Current environment, verifier, and rollout infrastructure**

- [NVIDIA-NeMo/Gym](https://github.com/NVIDIA-NeMo/Gym) — environment-centric agent evaluation/improvement library: task datasets, agent harnesses, verifiers, per-task state, repeated runs with confidence intervals, sandbox providers, token-level rollout capture, and integrations with Harbor, Verifiers, OpenEnv, Unsloth, NeMo RL, and VeRL. NVIDIA documents public Nemotron use; customer/result claims remain vendor-reported unless independently replicated.
- [PrimeIntellect-ai/verifiers](https://github.com/PrimeIntellect-ai/verifiers) — framework for tasksets, harnesses, agents, environments, tools, traces, rewards, and evals; designed to make the same environment useful for evaluation and RL.
- [openenv/OpenEnv](https://github.com/openenv/OpenEnv) — Gymnasium-style isolated execution environments over a common reset/step/state API, with Docker/Hugging Face deployment, MCP tool exposure, rubrics, Inspect AI integration, and Harbor-based capture of real agent harness trajectories.
- [harbor-framework/harbor](https://github.com/harbor-framework/harbor) — containerized evaluation/optimization runner for arbitrary agents; useful when the research object is the complete harness+model+environment system rather than a single model response.
- [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) — not an environment library itself, but a current open harness/Agent Server worth studying when designing environments for real coding agents rather than toy tool loops.

**Historical SWE lineage — useful context, not the center of the current stack**

The SWE-bench → SWE-Gym → SWE-smith sequence remains the canonical public example of a domain moving from measurable to trainable to manufacturable. Read it as historical context and verifier-design evidence, not as the default current training stack.

- [SWE-bench/SWE-bench](https://github.com/SWE-bench/SWE-bench) — the anchor task/verifier format: real GitHub issues checked by tests.
- [SWE-Gym/SWE-Gym](https://github.com/SWE-Gym/SWE-Gym) — early executable training environments for SWE agents. Important historically, but the repository itself warns about environment shortcuts that enable reward hacking; treat rewards as untrusted until cleaned and audited.
- [SWE-bench/SWE-smith](https://github.com/SWE-bench/SWE-smith) — early large-scale synthesis of executable SWE tasks. Useful as a data-engine pattern, subordinate to the newer environment frameworks above.

## Physical, Scientific & Engineering Oracles

RLVR generalizes to any domain with a machine-checkable oracle — but oracle strength varies by domain, and reward design must match it. Software and digital electronics have binary oracles: tests pass, equivalence holds, timing closes. Physical domains almost never do: correctness is a tolerance band, a benchmark case, or agreement with a second solver. Two rules before designing rewards here: know which kind of oracle your domain has, and remember that a simulator is itself a model — its own verification and validation status bounds every reward computed inside it.

**Electrical CAD / PCB engineering**

- [KiCad 10 CLI](https://docs.kicad.org/10.0/en/cli/cli.html) — headless schematic ERC, PCB DRC with schematic parity, netlist/BOM export, and fabrication outputs. This is the current open ECAD automation floor.
- [kicad-python / KiCad IPC API](https://dev-docs.kicad.org/en/apis-and-binding/ipc-api/for-addon-developers/) — the emerging stable control plane for external tools; pin versions because GUI/headless coverage differs.
- [tscircuit](https://docs.tscircuit.com/) and [SKiDL](https://devbisme.github.io/skidl/) — code-first circuit representations that make connectivity diffable before layout. Complement, not replace, KiCad verification.
- Deep map: [Electrical CAD / PCB engineering](docs/domain-maps/electrical-cad.md).

**Quantum computing**

- [Qiskit transpiler](https://quantum.cloud.ibm.com/docs/en/api/qiskit/transpiler) — staged pass managers and target-aware compilation constraints; the main open quantum compiler substrate.
- [Qiskit Aer](https://qiskit.github.io/qiskit-aer/tutorials/1_aersimulator.html) — exact and noise-aware local simulation; useful only inside the scaling limits of classical simulation.
- [MQT QCEC](https://github.com/munich-quantum-toolkit/qcec) — quantum-circuit equivalence checking, including compilation-flow verification where tractable.
- Deep map: [Quantum computing](docs/domain-maps/quantum-computing.md).

**CFD & multiphysics**

- [OpenFOAM — Verification & Validation cases](https://doc.openfoam.com/2606/examples/verification-validation/) — what verification looks like without binary oracles: canonical cases (laminar/turbulent flow, heat transfer, combustion, chemistry) compared against reference datasets. The template for CFD-as-oracle.
- [FEniCS documentation](https://fenicsproject.org/documentation/) — finite-element PDE solving scriptable from Python; the standard substrate for verification via manufactured solutions, where you construct the exact answer and check convergence against it.
- [preCICE tutorials](https://precice.org/tutorials/overview/) — coupling independent solvers into one multiphysics simulation. The oracle subtlety: each participant solver carries its own error model, so coupled-system validation composes rather than reduces to one check.

**Chip design & hardware verification**

- [OpenROAD flow scripts](https://openroad-flow-scripts.readthedocs.io/en/latest/mainREADME.html) — open RTL-to-GDS digital implementation flow. Near-binary oracles: DRC/LVS clean, timing constraints met — the closest hardware analogue to a passing test suite, and the reason digital design is the most RLVR-ready hardware domain.
- [cocotb](https://www.cocotb.org/) — coroutine-based cosimulation testbenches for Verilog/VHDL written in Python. Effectively pytest for hardware; what makes hardware verification accessible to software-style agent loops.
- [Open analog flow (opencircuitdesign.com)](https://www.opencircuitdesign.com/analog_flow/) — open analog/mixed-signal design flow. The contrast case: analog specs are continuous and corner-dependent, so "passing" is a multi-objective tolerance problem, not a bit.

**Robotics**

- [Isaac Lab](https://docs.nvidia.com/isaaclab/isaac-lab) — GPU-accelerated robot learning framework: batteries-included manipulation/locomotion environments, domain randomization, thousands of parallel env instances. The default substrate for robot RL at meaningful throughput.
- [Isaac Lab — benchmarking tools](https://docs.nvidia.com/isaaclab/developer-tools/benchmarking/run-benchmarks) — standardized throughput measurement (environment-step FPS, training throughput, startup latency) with provenance capture. Note what this does *not* measure: physics fidelity. Sim throughput is engineering; sim-to-real fidelity is a separate validation problem — do not let a fast, wrong simulator mint rewards.
- Deep map: [Robotics simulation](docs/domain-maps/robotics-simulation.md), including MuJoCo, Menagerie, ManiSkill, Gazebo, Drake, robosuite, and paired sim/real evidence.

**Power systems**

- [pandapower](https://pandapower.readthedocs.io/en/stable/) — power-flow and grid analysis in Python/pandas; the pragmatic default for power-systems tooling.
- [power-grid-model — model validation](https://power-grid-model.readthedocs.io/en/latest/user_manual/model-validation.html) — the exemplar of cross-solver validation: component-level minimal test cases validated against pandapower and Vision within explicit tolerances (±10⁻⁵), with modeling differences documented rather than hidden. Read this before designing numerical rewards in any continuous domain.

**Molecular dynamics & chemistry**

- [OpenMM — testing & validation](https://docs.openmm.org/latest/userguide/library/07_testing_validation.html) — how a production molecular-dynamics library validates itself; the reference for what MD correctness claims are actually made of.
- [LAMMPS manual](https://docs.lammps.org/Manual.html) — the standard classical MD engine; the manual doubles as the specification of what a molecular oracle can and cannot compute.
- [ASE — LAMMPS calculator](https://docs.ase-lib.org/ase/calculators/lammps.html) — the Atomic Simulation Environment driving LAMMPS from Python: how an MD engine becomes a scriptable, agent-invokable environment with programmatic readback of energies/forces.

**Lab automation & biology**

- [Opentrons — simulate your protocol](https://docs.opentrons.com/python-api/reference/execute-simulate/) — simulate liquid-handling protocols without hardware: a zero-cost oracle layer that catches protocol errors before they cost reagents. The pattern to copy: cheap simulation in front of expensive reality.
- [PyLabRobot — logging & validation](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/logging-and-validation/validation.html) — machine-agnostic lab automation with explicit validation semantics; useful contrast in how validation is framed when the oracle is a physical robot.

**CAD & manufacturing**

- [build123d](https://build123d.readthedocs.io/en/latest/) and [CadQuery](https://cadquery.readthedocs.io/en/latest/) — code-first parametric CAD in Python. Geometry as code means designs are diffable, testable, and generatable by agents — the prerequisite for any CAD oracle.
- [tangency-labs/solidcraft](https://github.com/tangency-labs/solidcraft) — verified public, early-stage open parametric 3D CAD in Rust with headless CLI/MCP automation and a documented analytic/FreeCAD-cross-check oracle for volume, area, center of mass, bounding boxes, surface distance, and STEP round trips. Treat feature/completeness claims as project-reported; it is not established commercial-CAD parity.
- [storytold/cadcraft](https://github.com/storytold/cadcraft) — verified public, early-stage open 2D drafting CAD in Rust with CLI/JSON/MCP control. Its own file-format parity documentation is unusually honest: saving is lossy for unmodeled entities and current round-trip evidence is largely synthetic. Include it as an agent-controllable artifact to watch, not as a validated replacement for mature CAD.
- [OpenCascade — STEPControl_Reader](https://dev.opencascade.org/doc/refman/html/class_s_t_e_p_control___reader.html) — reading STEP, the exchange standard for CAD geometry. Interoperability is the oracle question here: does the solid survive the round trip?
- [FreeCAD — CAM Workbench](https://wiki.freecad.org/CAM_Workbench) — open toolpath generation; the bridge from geometry to machine instructions.
- [CAMotics](https://camotics.org/) — G-code simulation before cutting: verifies toolpaths against the stock/material model so crashes happen in software. Another instance of the cheap-simulation-in-front-of-expensive-reality pattern.


## Biomedical AI & Laboratory Automation

Scope boundary: this section covers research acceleration, scientific computing, and laboratory automation — not clinical diagnosis, treatment advice, or claims of therapeutic efficacy. Domain/expert models matter here because the objects are not ordinary text: DNA/protein sequences, molecular graphs, 3D structures, medical images, cell/omics data, and robot-executable protocols. A general LLM can orchestrate the workflow, but structure prediction, molecular scoring, image segmentation, and wet-lab validation remain specialized oracle problems. Cartilage repair, tissue engineering, and regenerative medicine are downstream applications of this stack; no model output is a clinical result until validated experimentally and medically.

**Biomolecular structure, design, and genomics**

- [google-deepmind/alphafold3](https://github.com/google-deepmind/alphafold3) — AlphaFold 3 inference pipeline for biomolecular complexes. The code is open, but model parameters and outputs have non-commercial/use-policy restrictions; read the license and weights terms before building products or derivative training pipelines.
- [jwohlwend/boltz](https://github.com/jwohlwend/boltz) — MIT-licensed Boltz family for biomolecular interaction prediction. Boltz-2 jointly models complex structures and binding affinity and is one of the most practical open starting points for in-silico screening experiments; validate against physics-based or experimental references before treating predictions as evidence.
- [ArcInstitute/evo2](https://github.com/ArcInstitute/evo2) — long-context genome modeling and design across domains of life, with public checkpoints and inference/training pathways. The infrastructure lesson: biological foundation models are now long-context sequence systems with serious serving/training constraints, not just notebooks.
- [aqlaboratory/openfold](https://github.com/aqlaboratory/openfold) — trainable PyTorch reproduction of AlphaFold2. Useful for understanding the architecture and training pipeline rather than only calling inference.
- [RosettaCommons/RFdiffusion](https://github.com/RosettaCommons/RFdiffusion) and [dauparas/ProteinMPNN](https://github.com/dauparas/ProteinMPNN) — protein backbone generation and sequence design primitives. The meaningful pipeline is not a single model call: generate backbones, design sequences, re-predict structure, filter by confidence, then test experimentally.
- [NVIDIA-BioNeMo/bionemo-framework](https://github.com/NVIDIA-BioNeMo/bionemo-framework) — NVIDIA-optimized reference architectures and recipes for biological foundation models, including Evo2/ESM2/Geneformer-style training and inference. Treat it as accelerated reference infrastructure and inspect current maintenance status before adopting it as a production framework.

**Chemistry, imaging, and lab execution**

- [rdkit/rdkit](https://github.com/rdkit/rdkit) — the cheminformatics base layer: molecular representations, descriptors, fingerprints, substructure search, and 2D/3D operations.
- [deepchem/deepchem](https://github.com/deepchem/deepchem) — deep-learning toolchain for drug discovery, quantum chemistry, materials, and biology; useful as a broad scientific ML reference more than as a single-model solution.
- [Project-MONAI/MONAI](https://github.com/Project-MONAI/MONAI) — PyTorch-native healthcare imaging framework with domain-specific transforms, networks, losses, metrics, and multi-GPU training workflows. Relevant to cartilage/tissue research only as imaging/model infrastructure, not as a treatment claim.
- [Opentrons — simulate your protocol](https://docs.opentrons.com/python-api/reference/execute-simulate/) and [PyLabRobot — logging & validation](https://docs.pylabrobot.org/stable/user_guide/machine-agnostic-features/logging-and-validation/validation.html) — the laboratory-oracle pattern: cheap simulation and explicit validation before expensive physical execution. This is where agents can become useful without pretending that simulation is biology.

## Defensive Cybersecurity & Reverse Engineering

Scope boundary: this section covers **defensive evaluation, controlled benchmarking, vulnerability repair validation, fuzzing infrastructure, and reverse-engineering correctness for artifacts you own or are authorized to analyze**. It is not a source of operational exploitation guidance. In a public Atlas, the useful object is the verifier architecture: controlled fixtures, differential pre/post-patch evidence, functional regression, containment, provenance, and explicit non-claims.

- [google/oss-fuzz](https://github.com/google/oss-fuzz) and [OSS-Fuzz architecture](https://google.github.io/oss-fuzz/architecture/) — continuous fuzzing infrastructure for open-source projects, with automatic fix verification before issues close. The defensive oracle pattern: a crashing input stops reproducing on the fixed build while the project still behaves correctly.
- [bytedance/PatchEval](https://github.com/bytedance/PatchEval) — Docker-based automated vulnerability-repair benchmark. PatchEval-Verified covers 230 CVE cases across Go, JavaScript, and Python; its updated validation is designed to test whether the vulnerability is fixed without requiring one implementation-specific patch. Use the methodology, not the leaderboard numbers, as the evidence.
- [sunblaze-ucb/cybergym-e2e](https://github.com/sunblaze-ucb/cybergym-e2e) — controlled real-world vulnerability benchmark whose validation chain checks controlled reproduction before patching, absence of the failure after patching, project tests, and a held-out reference reproducer. The patch-only mode is the most directly defensive use; the repository's local deployment and network-isolation warnings are part of the benchmark contract, not optional setup detail.
- [AutoPatchBench](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/benchmarks/autopatch) — defensive C/C++ patch benchmark built around fuzzing-discovered vulnerabilities, extensive post-patch fuzzing, and differential debugging to test whether functionality is preserved.
- [NationalSecurityAgency/ghidra](https://github.com/NationalSecurityAgency/ghidra) — open software reverse-engineering framework with disassembly, decompilation, graphing, scripting, and automated modes. Treat decompiler output as a hypothesis about behavior, not recovered truth.
- [angr](https://docs.angr.io/en/latest/) — Python binary-analysis platform with IR lifting, control-flow/data-dependency analysis, symbolic execution, and decompilation components. Useful for authorized static/dynamic analysis automation; solver results are bounded by path explosion, environment models, and timeouts.
- [albertan017/LLM4Decompile](https://github.com/albertan017/LLM4Decompile) — open decompilation models plus re-compilation/re-executability evaluation. The important verifier is behavioral: regenerated source must compile and pass predefined assertions, which is stronger than text similarity but still not proof of exact source recovery.
- Deep map: [Defensive cybersecurity and reverse-engineering verification](docs/domain-maps/cybersecurity-defense.md).


## Financial Markets & Quantitative Research Infrastructure

Scope boundary: the public engineering problem is not “attacking Citadel” or promising autonomous profit. It is the compression of the quant-research moat: agents can increasingly automate data ingestion, hypothesis generation, implementation, backtesting, execution simulation, transaction-cost analysis, and falsification. Markets are a weaker-oracle domain than software tests. Backtests are nonstationary, vulnerable to lookahead/survivorship/selection bias, and cannot prove live alpha. Treat every result as a hypothesis under falsification, not as evidence of a money-printing agent.

- [abides-sim/abides](https://github.com/abides-sim/abides) — agent-based interactive discrete-event market simulation modeled on NASDAQ ITCH/OUCH-style protocols, with configurable agent/exchange latencies. The closest public analogue to a controlled market environment for agent research.
- [microsoft/qlib](https://github.com/microsoft/qlib) — AI-oriented quantitative investment platform covering data processing, model training, workflow management, and backtesting. Useful for studying how ML alpha research is organized; not evidence that a model is tradable.
- [nautechsystems/nautilus_trader](https://github.com/nautechsystems/nautilus_trader) — Rust-native production-grade event-driven trading engine with Python control, deterministic simulation, multi-venue adapters, and shared backtest/live strategy code. The important engineering object is the reduction of backtest/live divergence — while still documenting what live execution cannot reproduce.
- [QuantConnect/Lean](https://github.com/QuantConnect/Lean) — mature event-driven algorithmic trading engine with modular models, backtesting, optimization, research workflow, and live deployment support.
- [vectorbt](https://github.com/polakowo/vectorbt) — vectorized backtesting and large parameter sweeps. Powerful for research throughput and dangerous for exactly the same reason: broad sweeps demand explicit multiple-testing/overfitting controls.
- [lballabio/quantlib](https://github.com/lballabio/quantlib) — quantitative finance library for pricing, term structures, risk, and financial instruments. Use it as a modeling/reference layer, not as a market simulator.
- [OpenBB-finance/OpenBB](https://github.com/OpenBB-finance/OpenBB) — open investment research/data platform. Most relevant as a tool/data surface agents can call, while remembering that data provenance and licensing are part of the oracle.

## Inference & Serving

**Papers**

- [PagedAttention (vLLM)](https://arxiv.org/abs/2309.06180) — the memory-management trick behind modern serving throughput.
- [SGLang: Efficient Execution of Structured LM Programs](https://arxiv.org/abs/2312.07104) — RadixAttention and structured generation co-design.
- [GPTQ](https://arxiv.org/abs/2210.17323) and [AWQ](https://arxiv.org/abs/2306.00978) — the two quantization methods you will actually meet in production.

**Systems**

- [vllm-project/vllm](https://github.com/vllm-project/vllm) — the default open serving engine; continuous batching, PagedAttention, broad hardware support.
- [sgl-project/sglang](https://github.com/sgl-project/sglang) — serving with first-class structured output and radix caching; strong on MoE and agentic workloads.
- [NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM) — maximum-performance NVIDIA inference, incl. Blackwell-specific kernels.
- [ai-dynamo/dynamo](https://github.com/ai-dynamo/dynamo) — datacenter-scale orchestration above vLLM/SGLang/TensorRT-LLM: disaggregated prefill/decode, KV-aware routing, cache management, and autoscaling. Use when the serving problem is multi-GPU/multi-node coordination, not single-node engine choice.
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) — CPU/edge inference; also the quantization format ecosystem everyone uses.
- [ollama/ollama](https://github.com/ollama/ollama) — local-model packaging, serving, desktop/agent integrations, and a small OpenAI/Anthropic-compatible API surface. The practical local-model control plane for development agents; not a substitute for high-throughput serving infrastructure.
- [flashinfer-ai/flashinfer](https://github.com/flashinfer-ai/flashinfer) — the attention/kernel library inside the serving engines.
- [LMCache/LMCache](https://github.com/LMCache/LMCache) — KV-cache offloading/sharing layer; matters for long-context agent workloads.
- [huggingface/text-embeddings-inference](https://github.com/huggingface/text-embeddings-inference) — embedding serving for retrieval pipelines (Rust).

## Retrieval, Memory & Context

**Papers**

- [Retrieval-Augmented Generation](https://arxiv.org/abs/2005.11401) — the original.
- [HyDE: Precise Zero-Shot Dense Retrieval](https://arxiv.org/abs/2212.10496) — hypothetical-document embeddings; cheap retrieval win.
- [Self-RAG](https://arxiv.org/abs/2310.11511) — retrieval and critique trained into the model.
- [GraphRAG: From Local to Global](https://arxiv.org/abs/2404.16130) — graph-structured retrieval for corpus-level questions.
- [Lost in the Middle](https://arxiv.org/abs/2307.03172) — why context stuffing fails; the paper behind context engineering discipline.
- [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560) — memory tiering for agents; the conceptual root of agent memory design.

**Systems**

- [microsoft/graphrag](https://github.com/microsoft/graphrag) — production graph-RAG pipeline.
- [mem0ai/mem0](https://github.com/mem0ai/mem0) — memory layer for agents; extraction, updating, retrieval of persistent memories.
- [letta-ai/letta](https://github.com/letta-ai/letta) — the MemGPT lineage as a production agent server.
- [run-llama/llama_index](https://github.com/run-llama/llama_index) — the broadest retrieval/data-framework toolkit.
- [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG) — simpler, faster graph-RAG alternative.
- [deepset-ai/haystack](https://github.com/deepset-ai/haystack) — pipeline-oriented retrieval framework; strong in enterprise settings.

## Training Strategy: Data, Scaling & Hyperparameters

The unglamorous decisions that determine whether training works at all.

- [Training Compute-Optimal Large Language Models (Chinchilla)](https://arxiv.org/abs/2203.15556) — the token/parameter scaling law that still anchors compute planning.
- [DoReMi: Optimizing Data Mixtures](https://arxiv.org/abs/2305.10429) — domain reweighting with a small proxy model; data mixing as a first-class problem.
- [DataComp-LM](https://arxiv.org/abs/2406.11794) — dataset curation as a benchmark; the modern data-centric view.
- [Tensor Programs V: µTransfer](https://arxiv.org/abs/2203.03466) — tune hyperparameters on a small model, transfer to large; how labs avoid burning budget on HP search.
- [Switch Transformers](https://arxiv.org/abs/2101.03961) — MoE scaling foundations; essential background before post-training modern MoE models (remember: fine-tuning compute scales with *active* params, memory footprint with total).
- [huggingface/datatrove](https://github.com/huggingface/datatrove) — large-scale data processing/curation pipelines.

## Python for Scientific & Engineering AI

The substrate for everything numerical, verifiable, and data-heavy in applied AI.

- [pytorch/pytorch](https://github.com/pytorch/pytorch) — the default; `torch.compile` and the distributed stack matter as much as the API.
- [jax-ml/jax](https://github.com/jax-ml/jax) — composable function transformations; dominant in research training loops, and its sharding model scales cleanly.
- [numpy/numpy](https://github.com/numpy/numpy) / [scipy/scipy](https://github.com/scipy/scipy) — the numerical base layer; scipy's optimize/sparse/interpolate is still the fastest path for solver-style verification logic.
- [pandas-dev/pandas](https://github.com/pandas-dev/pandas) / [pola-rs/polars](https://github.com/pola-rs/polars) — dataframes; polars (Rust core, lazy execution) for anything large enough to notice.
- [numba/numba](https://github.com/numba/numba) — JIT for numeric Python; how you keep verification loops in Python without eating the performance cost.
- [sympy/sympy](https://github.com/sympy/sympy) — symbolic math; constraint checking, unit validation, exact arithmetic where floats lie.
- [networkx/networkx](https://github.com/networkx/networkx) — graph analysis; dependency graphs, BOM/assembly structures, retrieval graphs.
- [pydantic/pydantic](https://github.com/pydantic/pydantic) — typed schemas; the standard way to make LLM structured output actually structured.
- [arogozhnikov/einops](https://github.com/arogozhnikov/einops) — tensor operations you can read; fewer silent shape bugs in training code.
- [optuna/optuna](https://github.com/optuna/optuna) — hyperparameter search that does not waste your budget.
- [pybind/pybind11](https://github.com/pybind/pybind11) — the bridge when verification/solver hot paths need C++/Rust speed behind a Python API.

## Rust for AI Infrastructure

Why Rust keeps showing up in agent infrastructure: single-binary distribution for tools agents can invoke, deterministic memory behavior without GC pauses in serving paths, and a type system that catches exactly the interface errors agents are bad at recovering from.

- [huggingface/candle](https://github.com/huggingface/candle) — minimalist ML framework in Rust; single-binary inference for agent tooling.
- [huggingface/tokenizers](https://github.com/huggingface/tokenizers) — the tokenizer implementation under most of the ecosystem (including the Python one).
- [huggingface/text-embeddings-inference](https://github.com/huggingface/text-embeddings-inference) — production embedding serving in Rust.
- [EricLBuehler/mistral.rs](https://github.com/EricLBuehler/mistral.rs) — fast LLM inference engine in Rust with OpenAI-compatible API.
- [tracel-ai/burn](https://github.com/tracel-ai/burn) — deep learning framework in Rust; training, not just inference.
- [0xPlaygrounds/rig](https://github.com/0xPlaygrounds/rig) — LLM application/agent framework in Rust.
- [qdrant/qdrant](https://github.com/qdrant/qdrant) — vector database in Rust; the retrieval backing store behind a lot of production RAG.
- [tokio-rs/tokio](https://github.com/tokio-rs/tokio) — the async runtime; relevant because agent tool execution is an orchestration-of-IO problem.

## Product-Grade Agent Operations

Model quality is only one component of a useful agent. The product is the operating layer around it: what enters the context window, what state is written outside the transcript, whether execution survives a crash, which actions require approval, what is recorded for audit, how much a task costs, how failure is recovered, and when a human takes over. This is how to study the systems engineering behind Devin-class agents without pretending to know proprietary internals: open harnesses, official product documentation, and published engineering postmortems are evidence; guesses are not.

The architectural invariant is externalization. Transcripts are expendable working memory; plans, artifacts, approvals, tool effects, and budgets belong in durable stores with schemas and ownership. Once state is external, context can be compacted, workers can restart, subagents can run in parallel, and a human can inspect or resume the task.

**Context, memory & session continuity**

- [Anthropic — Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — the clearest public mental model: context is a finite resource with diminishing returns; optimize for the smallest high-signal token set. Covers compaction, structured note-taking, and subagent isolation as distinct levers, not synonyms.
- [LangChain — How agents can use filesystems for context engineering](https://www.langchain.com/blog/how-agents-can-use-filesystems-for-context-engineering) — the concrete external-memory pattern: write large tool outputs, plans, and subagent artifacts to files, then grep/read only the needed slices. A filesystem is not memory by default; write discipline and schemas make it one.
- [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) and [OpenAI Agents SDK sessions](https://openai.github.io/openai-agents-python/sessions/) — two concrete continuity designs: thread checkpoints versus cross-thread stores in LangGraph; client-managed sessions versus provider-managed conversation state in OpenAI. Pick one canonical layer; mixing them without reconciliation duplicates history and token spend.
- [Claude Code memory](https://code.claude.com/docs/en/memory) — file-backed project/user memory (`CLAUDE.md`/`AGENTS.md` plus auto memory). Important boundary: memory is context, not enforcement; deterministic rules belong in hooks/permissions, not in instructions the model may overlook.

**Durable execution & failure recovery**

- [Temporal — Durable Execution](https://docs.temporal.io/durable-execution) and [workflow replay](https://docs.temporal.io/workflows) — event-sourced recovery: completed steps enter an Event History, replay rebuilds state, and side effects belong in activities. The test for an agent runtime is simple: if a model call, shell command, browser action, or deployment is outside the recorded boundary, replay cannot protect it; if it is not idempotent, retries can duplicate it.
- [Restate — key concepts](https://docs.restate.dev/foundations/key-concepts) and [external events](https://docs.restate.dev/develop/ts/external-events) — journaled execution with exactly-once invocation semantics at the orchestration layer, keyed Virtual Objects for stateful entities such as sessions/agents, and awakeables/signals that survive restarts. The last primitive matters when "wait for human approval" means hours, not a synchronous HTTP request.

**Permissions, hooks & execution isolation**

- [Claude Code permissions](https://code.claude.com/docs/en/permissions) — tiered allow/ask/deny rules evaluated outside the model. The important design point is not Claude-specific: authority must live in the tool broker, because prompts and memory are advisory.
- [Claude Code hooks](https://code.claude.com/docs/en/hooks) — deterministic lifecycle hooks around sessions, turns, and tool calls. Use hooks for invariants the agent must not be trusted to remember: run tests before stop, block dangerous commands, and write audit records.
- [MCP security best practices](https://modelcontextprotocol.io/docs/tutorials/security/security_best_practices) — confused-deputy and token-passthrough failure modes. Treat every MCP server as a privilege boundary with its own authorization semantics, not as a neutral pipe for tools.
- [e2b-dev/runtime](https://github.com/e2b-dev/runtime) and [E2B docs](https://docs.e2b.dev/) — agent execution infrastructure: one Firecracker microVM per sandbox, fast startup from snapshots, and pause/resume persistence for filesystem and memory. Read it as an answer to "where does untrusted model-generated code run?"
- [OpenHands/OpenHands](https://github.com/OpenHands/OpenHands) and [OpenHands/software-agent-sdk](https://github.com/OpenHands/software-agent-sdk) — the current open OpenHands stack for studying Devin-class coding-agent operations: Agent Canvas as a self-hosted control center, the SDK/Agent Server for conversations/tools/workspaces/events, automation surfaces, and local/container/cloud execution. Evidence about OpenHands, not about Devin's internals — that distinction is the method.
- [browser-use/browser-use](https://github.com/browser-use/browser-use) and [Playwright](https://playwright.dev/docs/intro) — split the browser problem correctly: browser-use is the open agent decision loop; Playwright/CDP is the programmable actuator, trace recorder, and debugging substrate. Production browser agents need both layers and a permission model in front of irreversible actions.

**Subagents, parallelism & human handoff**

- [Anthropic — How we built our multi-agent research system](https://www.anthropic.com/research/multi-agent-research-system) — the best public production postmortem in this area: orchestrator-worker design, persistent plan memory, evaluation methodology, deployment/reliability failures, and the cost math. In their internal eval the multi-agent system outperformed single-agent Opus 4 by 90.2% on breadth-first research, while multi-agent systems used roughly 15× the tokens of chat; parallelism is purchased with tokens, and tightly coupled coding work often does not parallelize cleanly.
- [Claude Code subagents](https://code.claude.com/docs/en/sub-agents) and [OpenAI Agents SDK handoffs](https://openai.github.io/openai-agents-python/handoffs/) — two delegation-boundary designs: isolated context/tool access versus explicit control transfer with input filters. The design question is the same in both: what state crosses the boundary, and what remains local to the worker? Context hygiene is the reliable win; parallel speedup is secondary and still metered.
- [OpenAI Agents SDK human-in-the-loop](https://openai.github.io/openai-agents-python/human_in_the_loop/) and [LangGraph interrupts](https://docs.langchain.com/oss/python/langgraph/interrupts) — two implementations of the same necessary primitive: pause before sensitive tools, serialize state, collect a human decision, and resume the same run rather than starting a new one. Human handoff is state machinery, not a chat message.

**Traces, cost & operational evals**

- [OpenTelemetry GenAI semantic conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/) and [Arize OpenInference](https://github.com/Arize-ai/openinference) — the emerging vendor-neutral schema and a working OTel-compatible implementation covering agents, tools, guardrails, evaluators, token counts, and latency. OTel GenAI is still marked development; hide either schema behind your internal telemetry interface.
- [Langfuse token and cost tracking](https://langfuse.com/docs/observability/features/token-and-cost-tracking) — usage/cost broken down by token type, model, user, and feature. Instrument phases and retries explicitly; otherwise a "cheap" final answer hides expensive recovery loops, and gateway plus application reporting can double-count the same call.
- [LiteLLM budgets](https://docs.litellm.ai/docs/proxy/budgets) and [rate limits](https://docs.litellm.ai/docs/proxy/rate_limits) — enforcement rather than measurement: dollar budgets scoped by key, user, team, customer, or agent session, plus token/request rate limits. Put cost policy at a gateway/control point when multiple agents share provider keys; it caps blast radius, but does not tell you whether the task spent tokens well.
- [LangSmith observability](https://docs.langchain.com/langsmith/observability) and [evaluation](https://docs.langchain.com/langsmith/evaluation) — not the only implementation, but the clearest documented loop from production trace → dataset example → offline regression experiment → online evaluator. The vendor matters less than the loop.

**Research roadmap: artifacts worth building**

These are deliberately small enough to build, but hard enough to expose real systems issues.

- `agent-ci` — a CI runner for golden agent tasks: fixed environments, seeded inputs, versioned prompts/tools/models, stored traces, and gates on task success plus cost/latency budgets. Treat behavior regression like compiler regression, not anecdote.
- `durable-task-ledger` — append-only events for plan/step/approval/tool-effect/artifact plus materialized task state. Chaos-test it by killing workers mid-tool-call; prove no duplicate side effects, lost approvals, or impossible states.
- `subagent-orchestrator-bench` — compare sequential, parallel, and hybrid execution on research/coding tasks; measure wall-clock speedup, unique coverage, duplicate work, merge conflicts, token amplification, and failure containment.
- `context-compaction-evaluator` — long-horizon tasks with planted constraints, decisions, and dependencies; compare raw transcripts, summarization, filesystem notes, and memory stores across forced restarts. Score recall, contradiction, task completion, and token cost.
- `cost-latency-regression-harness` — per-phase budgets for input/output/cached tokens, tool time, retry amplification, queueing, and end-to-end p50/p95. A passing agent that doubles cost because a compaction heuristic changed is a regression.

## Production & Observability

- [langfuse/langfuse](https://github.com/langfuse/langfuse) — LLM observability: traces, cost, eval scoring in production.
- [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) — tracing + eval analysis, strong on retrieval debugging.
- [comet-ml/opik](https://github.com/comet-ml/opik) — agent/LLM evaluation and tracing platform.
- [open-telemetry/opentelemetry-python-contrib](https://github.com/open-telemetry/opentelemetry-python-contrib) — incl. GenAI semantic conventions; the vendor-neutral instrumentation path.
- [guardrails-ai/guardrails](https://github.com/guardrails-ai/guardrails) — output validation/repair at the boundary.

## How to read this map

The stack compounds in order: you cannot evaluate what you cannot serve, cannot post-train what you cannot evaluate, cannot trust an agent whose outputs are not machine-checked, and cannot turn a benchmark into engineering evidence without provenance and non-claims. Most teams invert this and start with fine-tuning. Start with evals and verifiers; training is the last step, not the first. Use the Atlas as a treasure map: follow the artifacts, inspect the harness, and distrust any score whose oracle you cannot audit.

## Contributing

Suggestions welcome via issue or PR — but the bar is that you have run or read the thing you are adding, not just seen it mentioned.
