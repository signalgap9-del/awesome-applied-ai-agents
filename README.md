# Awesome Applied AI Agents

A working map of the applied AI agent engineering stack: harnesses, tool use, post-training, RL/RLVR, evaluation, inference serving, retrieval, and the Python/Rust infrastructure underneath.

This is not a dump of every paper in the field. Each entry is here because it is either **foundational** (the ideas everything else inherits from), **operationally essential** (the tools you actually build production agents with), or **recent and load-bearing** (2024+ work that changes how the stack is built). Maintained as I read, run, and break things.

## Contents

- [Agent Harnesses & Architectures](#agent-harnesses--architectures)
- [Tool Use & Model Context Protocol (MCP)](#tool-use--model-context-protocol-mcp)
- [Post-Training: SFT & Parameter-Efficient Fine-Tuning](#post-training-sft--parameter-efficient-fine-tuning)
- [RL & RLVR for Agents](#rl--rlvr-for-agents)
- [Evaluation & Benchmarks](#evaluation--benchmarks)
- [Inference & Serving](#inference--serving)
- [Retrieval, Memory & Context](#retrieval-memory--context)
- [Training Strategy: Data, Scaling & Hyperparameters](#training-strategy-data-scaling--hyperparameters)
- [Python for Scientific & Engineering AI](#python-for-scientific--engineering-ai)
- [Rust for AI Infrastructure](#rust-for-ai-infrastructure)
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
- [unslothai/unsloth](https://github.com/unslothai/unsloth) — the fast path for LoRA/QLoRA on consumer and single-GPU hardware.
- [pytorch/torchtune](https://github.com/pytorch/torchtune) — native-PyTorch fine-tuning with minimal abstraction; good when you want to own the training loop.
- [hiyouga/LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) — the most complete fine-tuning zoo; broad model coverage, good defaults.
- [axolotl-ai-cloud/axolotl](https://github.com/axolotl-ai-cloud/axolotl) — config-driven fine-tuning; common in production training pipelines.
- [thinking-machines-lab/tinker-cookbook](https://github.com/thinking-machines-lab/tinker-cookbook) — recipes for Tinker, Thinking Machines' fine-tuning API for open-weight models (incl. large MoE like Inkling 2); note that LoRA compute scales with active parameters, not total, so adapting large MoE is cheaper than it looks.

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
- [laude-institute/terminal-bench](https://github.com/laude-institute/terminal-bench) — terminal-use agent benchmark; the one harness papers compete on now.
- [sierra-research/tau-bench](https://github.com/sierra-research/tau-bench) and [tau2-bench](https://github.com/sierra-research/tau2-bench) — tool-agent-user benchmark implementations.
- [xlang-ai/OSWorld](https://github.com/xlang-ai/OSWorld) — runnable OSWorld environments.
- [openai/mle-bench](https://github.com/openai/mle-bench) — ML engineering benchmark harness.
- [openai/evals](https://github.com/openai/evals) — the original registry-style eval framework.
- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) — practical LLM regression testing in CI.
- [confident-ai/deepeval](https://github.com/confident-ai/deepeval) — pytest-style LLM evaluation.

## Inference & Serving

**Papers**

- [PagedAttention (vLLM)](https://arxiv.org/abs/2309.06180) — the memory-management trick behind modern serving throughput.
- [SGLang: Efficient Execution of Structured LM Programs](https://arxiv.org/abs/2312.07104) — RadixAttention and structured generation co-design.
- [GPTQ](https://arxiv.org/abs/2210.17323) and [AWQ](https://arxiv.org/abs/2306.00978) — the two quantization methods you will actually meet in production.

**Systems**

- [vllm-project/vllm](https://github.com/vllm-project/vllm) — the default open serving engine; continuous batching, PagedAttention, broad hardware support.
- [sgl-project/sglang](https://github.com/sgl-project/sglang) — serving with first-class structured output and radix caching; strong on MoE and agentic workloads.
- [NVIDIA/TensorRT-LLM](https://github.com/NVIDIA/TensorRT-LLM) — maximum-performance NVIDIA inference, incl. Blackwell-specific kernels.
- [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) — CPU/edge inference; also the quantization format ecosystem everyone uses.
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

## Production & Observability

- [langfuse/langfuse](https://github.com/langfuse/langfuse) — LLM observability: traces, cost, eval scoring in production.
- [Arize-ai/phoenix](https://github.com/Arize-ai/phoenix) — tracing + eval analysis, strong on retrieval debugging.
- [comet-ml/opik](https://github.com/comet-ml/opik) — agent/LLM evaluation and tracing platform.
- [open-telemetry/opentelemetry-python-contrib](https://github.com/open-telemetry/opentelemetry-python-contrib) — incl. GenAI semantic conventions; the vendor-neutral instrumentation path.
- [guardrails-ai/guardrails](https://github.com/guardrails-ai/guardrails) — output validation/repair at the boundary.

---

## How to read this map

The stack compounds in order: you cannot evaluate what you cannot serve, cannot post-train what you cannot evaluate, cannot trust an agent whose outputs are not machine-checked. Most teams invert this and start with fine-tuning. Start with evals and verifiers; training is the last step, not the first.

## Contributing

Suggestions welcome via issue or PR — but the bar is that you have run or read the thing you are adding, not just seen it mentioned.
