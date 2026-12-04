# Selective AI Runtime: Intelligent Execution and Resource Management for Constrained Linux Desktops

**Author:** AI Systems Research Scientist + Linux Performance Architect  
**Target Milestone:** Axiom Phase 12 (AI-Native Layer) / Post-Release Research  
**Document Status:** Complete Research Specification  
**File Location:** `research/selective-ai-runtime.md`  
**Date:** November 2026  

---

## Table of Contents

1. [Technical Feasibility Assessment](#1-technical-feasibility-assessment)
2. [Existing Technologies](#2-existing-technologies)
   - [2.1 Model Optimization Techniques](#21-model-optimization-techniques)
   - [2.2 Model Execution Paradigms](#22-model-execution-paradigms)
   - [2.3 Inference Engines Comparative Analysis](#23-inference-engines-comparative-analysis)
3. [Proposed Axiom AI Runtime Architecture](#3-proposed-axiom-ai-runtime-architecture)
   - [3.1 Structural Topology & Separation of Concerns](#31-structural-topology--separation-of-concerns)
   - [3.2 Runtime Subsystems](#32-runtime-subsystems)
4. [Intelligent Resource Scheduler Architecture](#4-intelligent-resource-scheduler-architecture)
   - [4.1 OS-Inspired Multi-Tier Lifecycle States](#41-os-inspired-multi-tier-lifecycle-states)
   - [4.2 Linux Kernel Primitive Integration](#42-linux-kernel-primitive-integration)
   - [4.3 Pressure Stall Information (PSI) Feedback Loop](#43-pressure-stall-information-psi-feedback-loop)
5. [Model Activation and Sleeping Strategy](#5-model-activation-and-sleeping-strategy)
   - [5.1 State Transition Dynamics](#51-state-transition-dynamics)
   - [5.2 Latency Budgets & Transition Costs](#52-latency-budgets--transition-costs)
   - [5.3 Memory Eviction & Page Cache Management](#53-memory-eviction--page-cache-management)
6. [Model Routing and Context Management](#6-model-routing-and-context-management)
   - [6.1 Architectural Trade-Off Analysis](#61-architectural-trade-off-analysis)
   - [6.2 Deterministic Intent Router + Fast Classifier](#62-deterministic-intent-router--fast-classifier)
   - [6.3 KV Cache Optimization & Prompt Caching](#63-kv-cache-optimization--prompt-caching)
7. [Hardware-Specific Execution Strategies (Hardware Adaptation Matrix)](#7-hardware-specific-execution-strategies-hardware-adaptation-matrix)
   - [7.1 Mathematical Foundations of Bandwidth & Decoding](#71-mathematical-foundations-of-bandwidth--decoding)
   - [7.2 Hardware Adaptation Matrix (4 GB to 32 GB RAM)](#72-hardware-adaptation-matrix-4-gb-to-32-gb-ram)
   - [7.3 Detailed Tier Breakdown](#73-detailed-tier-breakdown)
8. [Memory and Performance Considerations](#8-memory-and-performance-considerations)
   - [8.1 The Memory Bandwidth Bottleneck](#81-the-memory-bandwidth-bottleneck)
   - [8.2 Disk I/O vs. Memory Streaming](#82-disk-io-vs-memory-streaming)
   - [8.3 Linux Page Cache Mechanics & zram/zswap Strategy](#83-linux-page-cache-mechanics--zramzswap-strategy)
9. [Security and Privacy Architecture](#9-security-and-privacy-architecture)
   - [9.1 Compliance with Axiom Non-Negotiables](#91-compliance-with-axiom-non-negotiables)
   - [9.2 Privacy-Preserving Screen & Context Awareness](#92-privacy-preserving-screen--context-awareness)
   - [9.3 Rejection of Continuous Screen Capture](#93-rejection-of-continuous-screen-capture)
   - [9.4 Deterministic Taint Tracking & Sandboxing](#94-deterministic-taint-tracking--sandboxing)
10. [Existing Projects to Reuse](#10-existing-projects-to-reuse)
    - [10.1 Projects to Adopt or Wrap](#101-projects-to-adopt-or-wrap)
    - [10.2 Projects and Anti-Patterns to Reject](#102-projects-and-anti-patterns-to-reject)
11. [Experimental Prototype Recommendation](#11-experimental-prototype-recommendation)
    - [11.1 Prototype Specification: `axiom-ai-sched-proto`](#111-prototype-specification-axiom-ai-sched-proto)
    - [11.2 Evaluation & Measurement Harness](#112-evaluation--measurement-harness)
12. [Risks and Limitations](#12-risks-and-limitations)
13. [A Realistic Implementation Roadmap](#13-a-realistic-implementation-roadmap)

---

## 1. Technical Feasibility Assessment

### Verdict: **Partially Achievable with Strict Architectural Refactoring; Mathematically Unfeasible in Naive Form**

The premise of executing large AI capabilities on constrained consumer hardware (e.g., 4 GB to 16 GB of unified system RAM without dedicated accelerator VRAM) via "selective execution" requires a rigorous separation of scientific reality from speculative marketing claims.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       FEASIBILITY LANDSCAPE MATRIX                          │
├───────────────────────────────┬─────────────────────────────────────────────┤
│ TECHNICALLY FEASIBLE          │ TECHNICALLY UNFEASIBLE / FLAWED             │
│ (Axiom Architecture Baseline) │ (Rejected Architectural Anti-Patterns)      │
├───────────────────────────────┼─────────────────────────────────────────────┤
│ 1. Asymmetric Model Hierarchy │ 1. Arbitrary Layer-wise Disk Offloading     │
│    (0.5B router + 3B worker)  │    for Dense LLMs (AirLLM-style on SSD)     │
│ 2. Unified mmap Page Sharing  │ 2. Arbitrary Partitioning of Dense Weights  │
│    with POSIX_MADV_DONTNEED   │    across uncoordinated background tasks    │
│ 3. cgroups v2 + PSI-driven    │ 3. Continuous Screen Video Capture &        │
│    cgroup.freeze Lifecycle    │    Vision-Language OCR Monitoring           │
│ 4. Prompt Caching & KIVI      │ 4. Running 70B+ Dense Models on 8GB RAM     │
│    2-bit KV Cache Compression │    at Interactive Desktop Latencies         │
│ 5. Lossless Speculative       │ 5. Unconstrained Multi-Agent Concurrent     │
│    Decoding (EAGLE-2/3)       │    LLM Inference on Low-Tier Machines       │
└───────────────────────────────┴─────────────────────────────────────────────┘
```

#### Why Naive Layer-Wise Streaming Fails for Interactive Execution
A common theoretical proposal is "layer-wise offloading," where a large model (e.g., 70B parameters) is stored on an NVMe SSD and streamed into RAM or GPU memory one layer at a time (exemplified by libraries such as AirLLM). 

In autoregressive token generation, generating **one single token** requires passing the activation state sequentially through **every single layer** of the network:
$$\text{Latency per token} \ge \sum_{l=1}^{L} \frac{\text{Bytes}(\text{Layer}_l)}{\text{Bandwidth}_{\text{storage}\to\text{memory}}}$$

For a 70B parameter model quantized to 4 bits ($\approx 38\text{ GB}$):
- On a high-end PCIe Gen4 NVMe SSD with a peak sustained sequential read throughput of $5.0\text{ GB/s}$, transferring 38 GB of weights from storage to RAM takes:
  $$\frac{38\text{ GB}}{5.0\text{ GB/s}} = 7.6\text{ seconds per token}$$
- Generation speed is $\approx 0.13\text{ tokens/sec}$ (one token every 7.6 seconds).
- For a typical desktop response of 150 tokens, the user would wait over **19 minutes**.
- Furthermore, continuous streaming at 5 GB/s saturates the PCIe bus, starves desktop storage I/O, causes UI stuttering, drains battery, and rapidly degrades flash endurance.

**Conclusion:** Dynamic layer-by-layer offloading from persistent storage during active token generation is **unusable for interactive desktop AI**. It is suitable only for non-interactive overnight batch jobs.

#### What Axiom Can Realistically Achieve
Axiom can achieve a responsive, large-model-equivalent experience on resource-constrained Linux systems by refactoring the problem around four foundational pillars:
1. **Dynamic Process & Memory Lifecycle Scheduling:** Treating model runtimes as managed OS processes. Utilizing Linux `cgroups v2`, Pressure Stall Information (`PSI`), and `cgroup.freeze` to transition models between active execution, zero-CPU suspended states, memory-mapped page-cache eviction, and cold disk storage.
2. **Asymmetric Multi-Model Routing:** Rather than running one monolithic 70B model, Axiom deploys an ultralightweight, permanently warm router (0.5B parameters, $\approx 350\text{ MB}$ RAM) that classifies user intent and selectively activates a specialized compact model (1.5B to 3B parameters) or escalates to a user-consented cloud/remote provider.
3. **Lossless Speculative Acceleration:** On systems with sufficient RAM to hold an 8B model, utilizing draft-model speculative decoding (EAGLE-2/3 or LayerSkip) to generate 2 to 3 tokens per forward pass of the target model, overcoming memory bandwidth limitations without modifying model output.
4. **Context & KV Cache Optimization:** Applying `PagedAttention`, prompt prefix caching, and 2-bit Key-Value quantization (KIVI) to prevent long context windows from exhausting available physical RAM.

---

## 2. Existing Technologies

### 2.1 Model Optimization Techniques

#### 2.1.1 Weight Quantization
Quantization maps high-precision floating-point weights (FP16/BF16, 2 bytes/weight) to lower bit-width integers or floating-point representations:

| Format / Scheme | Bit Width | Memory for 7B Model | Perplexity Impact (WikiText-2) | Hardware Requirements | Suitability for Axiom Desktop |
|---|---|---|---|---|---|
| **FP16 / BF16** | 16-bit | 14.0 GB | Baseline (0.00) | High VRAM / RAM | Baseline only; unviable on $\le 16\text{ GB}$ RAM |
| **GGUF Q8_0** | 8.5-bit | 7.7 GB | Negligible ($<+0.01$) | Standard CPU / GPU | Excellent for small 0.5B–1.5B router models |
| **GGUF Q4_K_M** | 4.5-bit | 4.37 GB | Minimal ($+0.05$ to $+0.09$) | AVX2 / NEON / Vulkan | **Recommended default** for 3B–8B models |
| **GGUF IQ3_M** | 3.3-bit | 3.30 GB | Moderate ($+0.18$ to $+0.25$) | Modern CPU / GPU | Best for fitting 7B/8B models into 8 GB RAM |
| **GGUF IQ2_XS** | 2.3-bit | 2.40 GB | High ($+0.60$ to $+1.10$) | Matrix-vector kernels | Emergency tier for 8B on ultra-low RAM |
| **AWQ / GPTQ** | 4-bit | 4.2 GB | Low | NVIDIA CUDA required | Poor; non-portable to Intel/AMD iGPUs |
| **EXL2** | 2.2–6.0-bit | Variable | Very Low | NVIDIA CUDA required | Poor; strictly NVIDIA dependent |
| **BitNet b1.58** | 1.58-bit | $\approx 1.4\text{ GB}$ (7B) | Low (when pre-trained) | Addition-only integer ALUs | **Future frontier:** eliminates matrix mults |

*Significance for Axiom:* GGUF k-quants (`Q4_K_M`, `Q5_K_M`) and importance-matrix quants (`IQ3_M`, `IQ2_XXS`) implemented in `llama.cpp` are the only production-grade, platform-agnostic formats that run efficiently across x86-64 CPU (AVX2/AVX-512), ARM NEON, Intel Xe iGPUs, AMD RDNA iGPUs, and NVIDIA dGPUs.

#### 2.1.2 Structured vs. Unstructured Pruning
- **Unstructured Pruning (e.g., SparseGPT, Wanda):** Zeros out individual weight values. While achieving $>50\%$ sparsity with low perplexity loss, modern CPUs and GPUs cannot accelerate irregular sparse matrices without specialized hardware (e.g., NVIDIA Ampere Sparse Tensor Cores, which require strict $2:4$ sparsity patterns). On general CPU/iGPU architectures, unstructured sparsity incurs an index-lookup overhead that makes it *slower* than dense quantized matrix-vector multiplication.
- **Structured Pruning (e.g., LLM-Pruner):** Removes entire attention heads, MLP intermediate dimensions, or layers. This reduces parameter count cleanly, but requires expensive post-training fine-tuning to recover reasoning capability.

#### 2.1.3 Knowledge Distillation
Distillation transfers the reasoning, instruction-following, and tool-use capabilities of massive frontier models (e.g., 70B–405B) into compact architectures (0.5B, 1.5B, 3B, 7B/8B). Recent open-weights models (such as `Qwen2.5-Coder-1.5B/7B`, `Llama-3.2-1B/3B`, and `DeepSeek-R1-Distill-Qwen-1.5B/7B`) prove that distilled small models can execute specialized desktop tasks (shell syntax generation, code diffing, JSON formatting, intent classification) with accuracy comparable to 30B+ models of prior generations.

#### 2.1.4 Activation Sparsity & PowerInfer
Research from Shanghai Jiao Tong University on **PowerInfer** (and PowerInfer-2 for mobile) demonstrates that in ReLU- and SwiGLU-based LLMs, neuron activations follow a power-law distribution:
- **Hot Neurons:** A small fraction ($\approx 10\text{--}20\%$) of neurons are activated across nearly all inputs.
- **Cold Neurons:** The remaining $80\text{--}90\%$ of neurons fire sparsely and conditionally based on specific tokens.
- **Mechanism:** Hot neurons and their weights are pinned permanently in fast memory (GPU VRAM or fast RAM), while cold neurons are kept in system memory or storage and computed on the host CPU only when an adaptive predictor forecasts their activation. PowerInfer achieves up to $11.69\times$ speedups over `llama.cpp` on hybrid CPU/GPU systems with limited VRAM.

---

### 2.2 Model Execution Paradigms

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       LLM EXECUTION PARADIGM SPECTRUM                       │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. Static Residency: Entire model pinned in RAM/VRAM. Low latency, high RAM. │
│ 2. mmap Zero-Copy: Virtual memory mapping. OS handles paging. Fast startup. │
│ 3. Speculative Decoding: Small draft model proposes, target model verifies. │
│ 4. Mixture of Experts: Gating network routes to top-k experts per token.   │
│ 5. Layer-wise Streaming: Disk-to-VRAM streaming per layer. Unusable latency.│
└─────────────────────────────────────────────────────────────────────────────┘
```

#### 2.2.1 Memory-Mapped I/O (`mmap`) & Zero-Copy Execution
When an inference engine loads a GGUF model via `mmap()`:
1. The kernel creates a virtual memory mapping backed by the file on persistent storage (`/usr/share/axiom/models/...` or `~/.local/share/axiom/models/...`).
2. Virtual address space is allocated immediately, but **zero physical RAM is allocated upfront**.
3. As the execution engine dereferences layer weight pointers, the CPU MMU raises **page faults**. The Linux kernel reads the required 4 KB (or huge page) blocks into the **OS Page Cache**.
4. If multiple local processes access the same model file, the physical memory pages are deduplicated and shared automatically across processes.
5. Under system memory pressure, the Linux kernel can **evict clean page-cache pages** immediately without writing anything to swap, because the pages can be re-faulted from the GGUF file on disk.

#### 2.2.2 Key-Value (KV) Cache Management
In autoregressive generation, past key-value states must be retained to compute attention for subsequent tokens. For a model with context length $S$, layers $L$, key-value heads $H_{kv}$, and head dimension $D$:
$$\text{Memory}_{\text{KV}} = 2 \times 2 \times L \times H_{kv} \times D \times S \times \text{BytesPerElement}$$

For Llama-3.1-8B ($L=32, H_{kv}=8, D=128$) at FP16 (2 bytes):
- At $4,096$ tokens: $\text{Memory}_{\text{KV}} \approx 512\text{ MB}$.
- At $32,768$ tokens: $\text{Memory}_{\text{KV}} \approx 4.0\text{ GB}$.
- At $131,072$ tokens: $\text{Memory}_{\text{KV}} \approx 16.0\text{ GB}$ (exceeding total system RAM on typical laptops).

**Optimization Solutions:**
- **PagedAttention (vLLM / SGLang):** Allocates KV cache memory in non-contiguous physical memory blocks (similar to OS virtual memory pages), eliminating internal and external fragmentation and enabling copy-on-write branching for parallel agent chains.
- **KIVI (2-Bit KV Cache Quantization):** ICML 2024 research demonstrating that Key caches exhibit per-channel outliers, while Value caches exhibit per-token outliers. By quantizing Keys per-channel and Values per-token to 2-bit representations, KIVI compresses KV cache memory by $2.6\times$ with zero model fine-tuning and negligible perplexity degradation.
- **Prompt Prefix Caching (llama.cpp slot caching):** If multiple requests share an identical system prompt (e.g., Axiom agent instructions, typed action schemas, user context), the prefill KV states for the prefix are computed once and retained in memory. Subsequent queries skip prompt prefill entirely, dropping time-to-first-token (TTFT) from seconds to milliseconds.

#### 2.2.3 Speculative Decoding & Early Exit
- **Draft-Model Speculative Decoding:** A tiny, fast draft model (e.g., 0.5B parameters) generates $K$ candidate tokens autoregressively. The larger target model (e.g., 8B parameters) evaluates all $K$ tokens in a single parallel forward pass. Because verification is parallelized across matrix-matrix multiplication kernels rather than memory-bandwidth-bound matrix-vector kernels, speedups of $2.0\times$ to $3.5\times$ are achieved losslessly.
- **EAGLE (EAGLE-1, EAGLE-2, EAGLE-3):** Accelerates generation by operating at the **feature level** rather than the token level. EAGLE extrapolates contextual feature vectors from intermediate transformer layers, achieving acceptance rates of $70\text{--}85\%$ and wall-clock speedups of $2.5\times\text{--}4.5\times$.
- **LayerSkip (Meta):** Employs self-speculative decoding. During drafting, the model exits early after a fraction of its layers (e.g., layer 8 of 32). During verification, the remaining layers process the sequence in parallel. This eliminates the need to hold a second draft model in memory, making it ideal for RAM-constrained environments.
- **CALM (Confident Adaptive Language Modeling, Google):** Implements dynamic per-token early exiting based on prediction entropy/confidence, allowing simple tokens (syntax, articles, common words) to exit after early layers, reserving full-depth compute for complex tokens.

---

### 2.3 Inference Engines Comparative Analysis

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 INFERENCE ENGINES COMPARISON                                     │
├──────────────┬────────────┬──────────────┬──────────────┬───────────────┬────────────────────────┤
│ Engine       │ Core Lang  │ Memory Floor │ Zero-Copy    │ Linux cgroups │ Desktop Suitability    │
│              │            │ (Idle)       │ mmap Support │ & IPC Fit     │ Assessment             │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ llama.cpp    │ C / C++    │ < 15 MB      │ Full Native  │ Perfect       │ HIGHEST: Lightweight,  │
│ (libllama)   │            │              │              │ (native fork) │ portable, pure C/C++   │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ Ollama       │ Go / C++   │ ~ 80 MB      │ Supported    │ Moderate      │ Medium: Good UX, but   │
│              │            │              │ (via ggml)   │ (rigid daemon)│ rigid keep_alive logic │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ vLLM         │ Python/C++ │ > 1.2 GB     │ Limited      │ Poor          │ Low: Server-focused,   │
│              │            │              │ (CUDA pinned)│ (heavy PyTorch│ high idle RAM overhead │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ MLX          │ C++ / Py   │ N/A (macOS)  │ Apple Metal  │ Non-existent  │ Unusable: Apple-only   │
│              │            │              │ Unified      │               │ (no Linux x86/ARM)     │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ MLC LLM      │ C++ / TVM  │ ~ 120 MB     │ Supported    │ Moderate      │ Medium: Fast Vulkan,   │
│              │            │              │              │               │ complex compilation    │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ ONNX Runtime │ C++ / Py   │ ~ 150 MB     │ Supported    │ Good          │ Good for embeddings/   │
│              │            │              │              │               │ vision; poor for LLMs  │
├──────────────┼────────────┼──────────────┼──────────────┼───────────────┼────────────────────────┤
│ SGLang       │ Python/C++ │ > 1.0 GB     │ Limited      │ Poor          │ Low: Heavy server      │
│              │            │              │              │               │ infrastructure stack   │
└──────────────┴────────────┴──────────────┴──────────────┴───────────────┴────────────────────────┘
```

#### Detailed Engine Evaluation:
1. **`llama.cpp` (Selected Foundation):**
   - *Strengths:* Implemented in pure C/C++ without PyTorch or heavy runtime dependencies. Minimal static memory footprint ($<15\text{ MB}$). Native `mmap` zero-copy loading with `posix_madvise`. Supports AVX, AVX2, AVX-512, ARM NEON, Vulkan (cross-platform iGPU/dGPU), OpenCL, SYCL, and CUDA. Provides fine-grained slot management, prompt cache persistence, and token-level streaming callbacks.
   - *Weaknesses:* Raw library requires an orchestration daemon to handle process lifecycle, cgroups isolation, and dynamic model swapping.
2. **`Ollama`:**
   - *Strengths:* Convenient single-binary distribution; wraps `llama.cpp` under the hood; simple HTTP REST API; automated model pulling.
   - *Weaknesses:* Daemon architecture is designed as a monolithic developer tool rather than a desktop OS component. Lacks integration with desktop compositor events, Linux cgroups v2 resource controllers, or Pressure Stall Information (PSI). The `keep_alive` parameter (default 5 minutes) is a naive idle timer that does not react dynamically to system memory pressure or window focus shifts.
3. **`vLLM`:**
   - *Strengths:* Pioneered PagedAttention; highest throughput for multi-user server batching; continuous batching and advanced chunked prefill.
   - *Weaknesses:* Heavy Python/PyTorch runtime environment ($>1.2\text{ GB}$ baseline memory usage before loading any model). Pinned CUDA memory allocations conflict directly with desktop compositing and user application memory. Completely unsuitable for $\le 16\text{ GB}$ RAM desktop environments.
4. **`MLX`:**
   - *Strengths:* Elegant unified memory architecture with zero-copy array sharing on Apple Silicon.
   - *Weaknesses:* Hard-locked to Apple Metal and Darwin kernel; zero Linux compatibility.

---

## 3. Proposed Axiom AI Runtime Architecture

### 3.1 Structural Topology & Separation of Concerns

The Axiom AI Runtime does not run as a monolithic daemon, nor does it run with elevated privileges. Following Axiom's core architecture contracts ([ARCHITECTURE.md](file:///home/abullah/Projects/Axiom/docs/ARCHITECTURE.md), [AI_ARCHITECTURE.md](file:///home/abullah/Projects/Axiom/docs/ai/AI_ARCHITECTURE.md), and [ADR-023](file:///home/abullah/Projects/Axiom/docs/decisions/023-ai-system-direction.md)), the runtime sits as an unprivileged user session service (`assistantd` module) interacting with systemd user slices, the Wayland compositor, and the narrow privileged broker.

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               AXIOM DESKTOP SESSION                                    │
│                                                                                        │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
│  │                    Axiom Shell / User Workspace (Quickshell)                     │  │
│  │  - Active Window Focus (zwlr_foreign_toplevel_management_v1)                     │  │
│  │  - Desktop Palette (Super+Space) · Axiom Terminal (OSC 7 CWD)                   │  │
│  └──────────────────────────────────────────┬───────────────────────────────────────┘  │
│                                             │ D-Bus Session Signal / Query             │
│                                             ▼                                          │
│  ┌──────────────────────────────────────────────────────────────────────────────────┐  │
│  │                     axiom-ai-runtime (assistantd AI Module)                      │  │
│  │                                                                                  │  │
│  │  ┌─────────────────────────────────┐      ┌───────────────────────────────────┐  │  │
│  │  │   Context Synthesizer (Zero-AI) │      │   Model Router & Intent Engine    │  │  │
│  │  │   - Window metadata / app_id    │      │   - Deterministic Regex / Prefix  │  │  │
│  │  │   - Git status / Project root   │─────▶│   - Ultra-fast 0.5B Classifier    │  │  │
│  │  │   - Bounded terminal scrollback │      │   - Task-to-Model Dispatcher      │  │  │
│  │  └─────────────────────────────────┘      └─────────────────┬─────────────────┘  │  │
│  │                                                             │                     │  │
│  │  ┌──────────────────────────────────────────────────────────┼──────────────────┐  │  │
│  │  │   Intelligent Resource Scheduler                         ▼                  │  │  │
│  │  │   - PSI Monitor (/proc/pressure/memory) ──▶ Model Slot & Lifecycle Manager  │  │  │
│  │  │   - cgroups v2 slice governance (memory.high, cgroup.freeze)                │  │  │
│  │  └──────────────────────────┬───────────────────────────────┬──────────────────┘  │  │
│  └─────────────────────────────┼───────────────────────────────┼─────────────────────┘  │
│                                │                               │                        │
│                 Worker Spawn / │               Shared Engine   │ D-Bus Proposals        │
│                 cgroup.freeze  │               Slot Dispatch   │ (Untrusted)            │
│                                ▼                               ▼                        │
│  ┌───────────────────────────────────────────────┐ ┌─────────────────────────────────┐  │
│  │     ai-worker.slice (cgroups v2)              │ │   Axiom Security Broker         │  │
│  │  ┌─────────────────────────────────────────┐  │ │   (Phase 11 Dedicated UID)      │  │
│  │  │ Slot 0: Router / Draft Model (0.5B GGUF)│  │ │   - Evaluates Manifest Grants   │  │
│  │  │ State: ACTIVE_RESIDENT (mmap warm)      │  │ │   - Taint Tracking Engine       │  │
│  │  ├─────────────────────────────────────────┤  │ │   - Budget & Revocation Checks  │  │
│  │  │ Slot 1: Specialist Model (1.5B/3B GGUF) │  │ └────────────────┬────────────────┘  │
│  │  │ State: WARM_MAPPED (cgroup.frozen)      │  │                  │                   │
│  │  ├─────────────────────────────────────────┤  │                  │ Typed Execution   │
│  │  │ Slot 2: Deep Reasoning / Vision Model   │  │                  ▼                   │
│  │  │ State: COLD_UNLOADED (On disk)          │  │ ┌─────────────────────────────────┐  │
│  │  └─────────────────────────────────────────┘  │ │   ActionService (Phase D2)      │  │
│  │     libllama.cpp Embedded Execution Core      │ │   - Landlock/seccomp Sandbox    │  │
│  │     mmap() Shared Page Cache + KIVI Cache     │ │   - Audit Journaling (JSONL)    │  │
│  └───────────────────────────────────────────────┘ └─────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────────────────────────┘
```

### 3.2 Runtime Subsystems

1. **Context Synthesizer (Deterministic / Zero-AI):**
   - Continuously maintains a lightweight metadata struct of the user's active context without running any neural networks.
   - Gathers window title and `app_id` via `zwlr_foreign_toplevel_management_v1` (already integrated into Axiom Shell's `WindowService.qml`).
   - Gathers terminal working directory via OSC 7 escape sequences.
   - Gathers git project root and branch via local read-only filesystem check.
2. **Model Router & Intent Engine:**
   - Multi-tier classification.
   - Tier 1: Deterministic rule match (e.g., shell command palette actions route directly to deterministic scripts without invoking an LLM).
   - Tier 2: Micro-model classification (a warm 0.5B parameter model classifying complex language into task domains: `CODE_EDIT`, `TERMINAL_DEBUG`, `SYSTEM_CONFIG`, `CREATIVE_TEXT`, `UNSUPPORTED`).
3. **Intelligent Resource Scheduler:**
   - Owns the worker process pool, systemd user slice configurations, and model memory slots.
   - Subscribes to Linux kernel PSI events via `epoll()`.
   - Modulates model execution states (`ACTIVE_RESIDENT`, `WARM_MAPPED`, `HIBERNATED`, `COLD_UNLOADED`) based on desktop interactivity and system memory pressure.
4. **Execution Engine (Embedded `libllama`):**
   - Directly links to optimized `llama.cpp` shared libraries.
   - Manages memory-mapped model weights and PagedAttention/KIVI KV cache buffers.
   - Emits streaming tokens and structured JSON tool proposals across local session D-Bus.

---

## 4. Intelligent Resource Scheduler Architecture

### 4.1 OS-Inspired Multi-Tier Lifecycle States

The Axiom AI Resource Scheduler models AI models analogously to operating system process scheduling. Rather than treating models as binary "loaded" or "unloaded" entities, models transition across four discrete lifecycle states:

```
                  User Activity / Predictive Focus
                 ──────────────────────────────────▶
      ┌────────────────────────────────────────────────────────┐
      │                                                        │
┌─────┴────────┐     freeze      ┌──────────────┐    unmap     ┌──────▼───────┐    evict     ┌──────────────┐
│    ACTIVE    │ ──────────────▶ │ WARM_MAPPED  │ ───────────▶ │  HIBERNATED  │ ───────────▶ │     COLD     │
│   RESIDENT   │ ◀────────────── │ (ZERO CPU)   │ ◀─────────── │  (KV SAVED)  │              │   UNLOADED   │
└──────────────┘      thaw       └──────────────┘  mmap + read └──────────────┘  cold spawn  └──────────────┘
      ▲                                                                │                            │
      │                     Direct Cold Load Path                      │                            │
      └────────────────────────────────────────────────────────────────┴────────────────────────────┘
```

#### Detailed State Definitions:

| Lifecycle State | Process State | Virtual Memory | Physical RAM Occupied | CPU Usage | Wakeup Latency | State Description |
|---|---|---|---|---|---|---|
| **`ACTIVE_RESIDENT`** | Running (`R`/`S`) | Mapped (`PROT_READ`) | Model Weights + Active KV Cache | Active when computing | **$0\text{ ms}$** (Immediate) | Fully loaded in RAM/VRAM; ready for sub-10ms first-token generation. Reserved for foreground task. |
| **`WARM_MAPPED`** | Frozen (`cgroup.freeze`) | Mapped (`PROT_READ`) | Page-cache backed (Evictable under pressure) | **$0.0\%\text{ CPU}$** | **$10\text{--}50\text{ ms}$** (Thaw) | Process frozen via cgroups v2; thread scheduling suspended; memory pages evictable by OS if needed. |
| **`HIBERNATED`** | Terminated | Unmapped (`munmap`) | **$0\text{ MB}$** (Weights) / KV Cache on zram | **$0.0\%\text{ CPU}$** | **$250\text{--}800\text{ ms}$** (mmap reload) | Model process exited; KV cache serialized to compressed zram/SSD buffer; GGUF mapped on demand. |
| **`COLD_UNLOADED`** | Terminated | None | **$0\text{ MB}$** | **$0.0\%\text{ CPU}$** | **$1.5\text{--}4.5\text{ s}$** (Cold init) | Model resides exclusively on disk filesystem. Requires full process init, mmap, and validation. |

---

### 4.2 Linux Kernel Primitive Integration

#### 4.2.1 cgroups v2 Hierarchy and Slice Isolation
Axiom organizes AI execution under dedicated systemd user slices:

```text
/sys/fs/cgroup/user.slice/user-1000.slice/user@1000.service/
  ├── app.slice/                              # Normal user applications (Firefox, Terminal)
  └── ai-runtime.slice/                       # Axiom AI Runtime Slice
        ├── memory.high = 4294967296          # Soft limit: aggressive reclaim starts
        ├── memory.max  = 5368709120          # Hard limit: OOM killer protection
        ├── cpu.weight  = 100                 # Foreground priority
        ├── ai-router.scope/                  # 0.5B Router Model (Persistent)
        └── ai-worker-specialist.scope/       # 3B Specialist Model (Dynamic)
              ├── cgroup.freeze               # 1 = Frozen, 0 = Active
              ├── memory.pressure             # PSI Metrics
              └── memory.events               # High / Max / OOM counters
```

#### 4.2.2 `cgroup.freeze` vs. `SIGSTOP` / `SIGCONT`
Traditional process suspension relies on sending POSIX signals (`SIGSTOP` and `SIGCONT`). For complex multi-threaded AI runtimes (e.g., `llama.cpp` using OpenMP, pthread worker pools, and Vulkan/GPU driver submission threads), `SIGSTOP` introduces severe race conditions:
- Thread-level signal delivery can leave mutexes held, causing deadlocks upon resumption.
- Graphics drivers (Mesa, Vulkan, NVIDIA) can timeout or crash if a client process fails to respond to GPU interrupt sync primitives while stopped via signal.

**The Solution:** Axiom utilizes **`cgroup.freeze`** in cgroups v2:
- Writing `1` to `/sys/fs/cgroup/.../ai-worker.scope/cgroup.freeze` atomically pauses all processes and threads in the cgroup at the kernel scheduling level.
- The processes remain in valid kernel states without receiving asynchronous signals.
- Resumption (writing `0`) restores thread scheduling instantly ($<5\text{ ms}$) without driver disconnects.

---

### 4.3 Pressure Stall Information (PSI) Feedback Loop

Rather than relying on naive memory percentage thresholds (`free -m`), Axiom's scheduler monitors Linux **Pressure Stall Information (`PSI`)**. PSI measures the percentage of wall-clock time that tasks are stalled waiting for CPU, Memory, or I/O resources.

#### Kernel Interface (`/proc/pressure/memory`):
```text
some avg10=2.45 avg60=0.82 avg300=0.15 total=3210450
full avg10=0.00 avg60=0.00 avg300=0.00 total=12400
```
- `some`: At least one task is stalled waiting for memory page reclaim or swap-in.
- `full`: All non-idle tasks are stalled simultaneously (system lockup imminent).

#### The Axiom PSI Event Loop:
```c
// Axiom Resource Scheduler PSI Polling Loop (Conceptual Implementation)
#include <fcntl.h>
#include <sys/epoll.h>
#include <unistd.h>
#include <stdio.h>

void monitor_psi_and_throttle() {
    int psi_fd = open("/proc/pressure/memory", O_RDWR | O_NONBLOCK);
    // Trigger when tasks stall on memory for > 150ms in a 1-second window
    const char *trigger = "some 150000 1000000";
    write(psi_fd, trigger, strlen(trigger) + 1);

    int epoll_fd = epoll_create1(0);
    struct epoll_event ev = { .events = EPOLLPRI, .data.fd = psi_fd };
    epoll_ctl(epoll_fd, EPOLL_CTL_ADD, psi_fd, &ev);

    struct epoll_event events[1];
    while (1) {
        int nfds = epoll_wait(epoll_fd, events, 1, -1);
        if (nfds > 0) {
            // Memory pressure exceeded threshold!
            // 1. Demote any active background AI model to WARM_MAPPED (cgroup.freeze)
            freeze_background_workers();
            // 2. Advise kernel that inactive weight pages can be released
            madvise_dormant_models(MADV_DONTNEED);
            // 3. Throttle batch agent token budgets
            clamp_agent_concurrency();
        }
    }
}
```

---

## 5. Model Activation and Sleeping Strategy

### 5.1 State Transition Dynamics

Models transition between lifecycle states based on explicit user actions, desktop focus signals, and timeout heuristics:

```
┌─────────────────────────────────┬──────────────────────┬──────────────────────────────────┐
│ Trigger Event                   │ Source               │ Lifecycle Transition             │
├─────────────────────────────────┼──────────────────────┼──────────────────────────────────┤
│ User opens Super+Space Palette  │ Axiom Shell          │ Router: COLD/WARM ──▶ ACTIVE     │
│ User switches to Terminal / IDE │ WindowService.qml    │ Code Specialist: WARM ──▶ ACTIVE │
│ Inactivity Timeout (30s)        │ Scheduler Timer      │ Worker: ACTIVE ──▶ WARM_MAPPED   │
│ Inactivity Timeout (300s)       │ Scheduler Timer      │ Worker: WARM_MAPPED ──▶ HIBERNATE│
│ Memory Pressure Spike (PSI>15%) │ Linux Kernel PSI     │ Worker: ACTIVE ──▶ WARM_MAPPED   │
│ Severe Memory Crunch (PSI>40%)  │ Linux Kernel PSI     │ Worker: WARM ──▶ COLD_UNLOADED   │
│ Explicit User Task Cancellation │ ActionService / UI   │ Worker: ACTIVE ──▶ HIBERNATE     │
└─────────────────────────────────┴──────────────────────┴──────────────────────────────────┘
```

### 5.2 Latency Budgets & Transition Costs

Understanding transition latency is critical to delivering an AI-native desktop that feels responsive rather than sluggish:

```
Latency (ms)
  5000 ┬─────────────────────────────────────────────────────────────
       │                                            [Cold Load: 3500ms]
  3000 ┼                                            (Disk read + init)
       │
  1000 ┼                      [Hibernate Wake: 450ms]
       │                      (mmap page-in + KV restore)
   100 ┼  [Thaw: 15ms]
       │  (cgroup unfreeze)
     0 ┴─────────────────────────────────────────────────────────────
          WARM_MAPPED ──▶ ACTIVE  HIBERNATED ──▶ ACTIVE  COLD ──▶ ACTIVE
```

- **Warm Thaw ($<15\text{ ms}$):** When a model is in `WARM_MAPPED`, unfreezing the cgroup takes less than 15 milliseconds. If the model weights remain cached in the Linux Page Cache, the first token is generated within $30\text{--}50\text{ ms}$, providing an instantaneous user experience.
- **Hibernate Wake ($250\text{--}800\text{ ms}$):** If the model weights were evicted from the page cache by another heavy application (e.g., compiling code in GCC or opening a large browser profile), the kernel must read the GGUF file from NVMe storage. On modern NVMe SSDs ($3\text{--}6\text{ GB/s}$), faulting a 2.5 GB model (`Q4_K_M` 3B) takes approximately $500\text{ ms}$.
- **Cold Load ($1.5\text{--}4.5\text{ s}$):** Spawning a new process, opening the file, allocating thread pools, initializing the backend compute context (Vulkan/BLAS), and initializing KV cache buffers takes multiple seconds. Cold loads must be avoided for foreground interactive tasks.

### 5.3 Memory Eviction & Page Cache Management

When transitioning a model from `ACTIVE_RESIDENT` to `WARM_MAPPED`, the runtime issues memory advice to the kernel:
- **`posix_madvise(addr, len, POSIX_MADV_DONTNEED)`:** Informs the Linux kernel that the application does not expect to access the specified memory range in the immediate future. 
  - *Critical Kernel Behavior:* For clean, file-backed `mmap` pages (which model weights are), `MADV_DONTNEED` causes the kernel to discard the physical page mappings immediately **without writing anything to disk or swap**. The virtual memory addresses remain valid. If the application later accesses that address, the kernel simply re-faults the page from the underlying GGUF file on persistent storage.
- **Saving Dirty Activation Pages:** Unlike model weights, the KV cache and scratch activation buffers are dirty anonymous pages. When entering `HIBERNATED`, the runtime serializes the active KV cache tokens into a compact binary struct in zram or temp storage and frees the dirty heap buffers, reducing the resident set size (RSS) of the model worker to essentially **0 MB**.

---

## 6. Model Routing and Context Management

### 6.1 Architectural Trade-Off Analysis

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                               ARCHITECTURAL PARADIGM COMPARISON                                  │
├────────────────────┬─────────────────┬─────────────────┬───────────────────┬─────────────────────┤
│ Architectural      │ Memory Footprint│ Latency Profile │ Capability Range  │ Feasibility on      │
│ Paradigm           │                 │                 │                   │ Low-Tier Hardware   │
├────────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────────┤
│ 1. Monolithic      │ VERY HIGH       │ Fast generation │ Broad generalist  │ IMPOSSIBLE          │
│    Large Model     │ (16 GB - 40 GB) │ if fits; dead   │ reasoning         │ (Exceeds RAM on     │
│    (30B - 70B)     │                 │ if swapped      │                   │ 4GB - 16GB machines)│
├────────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────────┤
│ 2. Mixture of      │ HIGH (Weights)  │ Medium-Slow on  │ Broad capabilities│ LOW on $\le 8$ GB;  │
│    Experts (MoE)   │ LOW (Active)    │ CPU/offload     │ with sparse       │ MEDIUM on 16GB-32GB │
│    (Mixtral 8x7B)  │ (26 GB total)   │ (2 - 8 TPS)     │ execution         │ (Needs fast NVMe)   │
├────────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────────┤
│ 3. Dynamic Model   │ VERY LOW (Idle) │ Variable        │ Domain-specific   │ HIGH                │
│    Loading         │ MEDIUM (Active) │ (Cold load lag: │ modularity        │ (Fits in available  │
│    (Ollama-style)  │ (1.5 GB - 5 GB) │ 2s - 5s)        │                   │ budget cleanly)     │
├────────────────────┼─────────────────┼─────────────────┼───────────────────┼─────────────────────┤
│ 4. Asymmetric      │ LOW             │ FAST            │ High on domain;   │ OPTIMAL             │
│    Specialist Pool │ (350MB Router + │ (<50ms warm,    │ graceful cloud    │ (Selected Axiom     │
│    (Axiom Pattern) │ 2GB Specialist) │ 20-40 TPS)      │ fallback          │ Architecture)       │
└────────────────────┴─────────────────┴─────────────────┴───────────────────┴─────────────────────┘
```

#### Why the Asymmetric Specialist Pool Wins:
- It eliminates the cold-start penalty for basic desktop interactions: the 0.5B router is permanently warm ($\approx 350\text{ MB}$ RAM) and handles immediate tasks (command completion, window switching, simple queries) in under $100\text{ ms}$.
- It activates the heavier specialist (1.5B or 3B model) only when deep coding, multi-turn reasoning, or complex text synthesis is requested.
- It protects system responsiveness by ensuring that at no point in time does local AI memory consumption exceed the declared hardware tier allowance.

### 6.2 Deterministic Intent Router + Fast Classifier

Routing occurs in a two-stage pipeline:

```
[User Request / Shell Action]
              │
              ▼
    [Stage 1: Deterministic Engine]
    - Shell Palette Commands (/launch, /kill, /calc) ────▶ [Execute Axiom ActionService] (0 ms, 0 AI)
    - File path regex, Git status queries            ────▶ [Local Linux Primitives]      (0 ms, 0 AI)
              │ (Unmatched natural language)
              ▼
    [Stage 2: 0.5B Micro-Router (Warm)]
    - Context: Active Window (app_id), CWD, Query
    - Output: Task Class + Parameter Extraction
              │
              ├────── Class: BASH_TERMINAL_TASK ─────────▶ Activate Qwen2.5-Coder-1.5B (GGUF Q4)
              ├────── Class: CODE_REFACTOR / DIFF ───────▶ Activate DeepSeek-R1-Distill-7B (IQ3)
              ├────── Class: GENERAL_CHAT / EXPLAIN ─────▶ Activate Llama-3.2-3B (GGUF Q4)
              └────── Class: COMPLEX_FRONTIER_REQUEST ───▶ Escalate to Cloud Provider (Opt-In)
```

### 6.3 KV Cache Optimization & Prompt Caching

#### 6.3.1 Prompt Prefix Sharing
Axiom agents share a common system prompt defined in `agent.json` and `SKILL.md` (instructions, tool call definitions, formatting constraints, security boundaries). In vanilla inference, processing this 1,500-token system prompt takes $150\text{--}400\text{ ms}$ on CPU/iGPU before generation can even start.

**Axiom Prompt Caching Strategy:**
- The KV cache states for the static system prompt are computed at runtime startup and saved to a persistent memory slot.
- All subsequent user requests fork from this pre-computed slot via copy-on-write pointer tracking.
- Pre-fill processing time drops to **$0\text{ ms}$**; the model begins emitting output tokens immediately.

#### 6.3.2 KIVI 2-Bit KV Cache Quantization
When an interactive session extends beyond 4,096 tokens (e.g., inspecting a long terminal log or large source code file), the KV cache threatens to exceed system memory limits.
- Axiom embeds KIVI quantization kernels in `libllama`.
- Keys are grouped in channel chunks and quantized to 2 bits asymmetric integer format.
- Values are quantized per-token to 2 bits.
- This drops KV cache memory from $\approx 512\text{ MB}$ per 4K tokens down to $\approx 140\text{ MB}$, allowing long-context analysis on 8 GB RAM systems without triggering Linux kernel memory reclaim.

---

## 7. Hardware-Specific Execution Strategies (Hardware Adaptation Matrix)

### 7.1 Mathematical Foundations of Bandwidth & Decoding

In autoregressive Large Language Model decoding (generating tokens one by one with a batch size of 1), compute operations (FLOPs) do not dictate generation speed. **Memory bandwidth is the hard physical ceiling.**

#### The Roofline Bound for Autoregressive Generation:
For batch size $B = 1$:
$$\text{Tokens Per Second (TPS)}_{\text{max}} = \frac{\text{Memory Bandwidth (GB/s)}}{\text{Model Size in Memory (GB)}}$$

#### Empirical Hardware Memory Bandwidths:
- **DDR4 Dual-Channel (3200 MT/s):**
  $$\text{Theoretical Peak} = 2 \times 8 \times 3.2 = 51.2\text{ GB/s} \quad (\text{Real-world effective: } \approx 35\text{--}40\text{ GB/s})$$
- **DDR5 Dual-Channel (4800–5600 MT/s):**
  $$\text{Theoretical Peak} = 76.8\text{--}89.6\text{ GB/s} \quad (\text{Real-world effective: } \approx 55\text{--}65\text{ GB/s})$$
- **PCIe Gen4 x4 NVMe SSD Sequential Read:**
  $$\text{Real-world effective: } \approx 3.5\text{--}5.5\text{ GB/s}$$
- **Consumer Discrete GPU VRAM (RTX 4060 8GB, 128-bit GDDR6):**
  $$\text{Real-world effective: } \approx 272\text{ GB/s}$$

#### Theoretical TPS Calculations (CPU / RAM Only):

| Model Size | Quantization | Size in Memory | DDR4 Effective ($38\text{ GB/s}$) | DDR5 Effective ($60\text{ GB/s}$) | NVMe Streaming ($4.5\text{ GB/s}$) |
|---|---|---|---|---|---|
| **0.5B** | GGUF Q4_K_M | $0.38\text{ GB}$ | **$100.0\text{ TPS}$** | **$157.9\text{ TPS}$** | $11.8\text{ TPS}$ |
| **1.5B** | GGUF Q4_K_M | $1.10\text{ GB}$ | **$34.5\text{ TPS}$** | **$54.5\text{ TPS}$** | $4.1\text{ TPS}$ |
| **3.0B** | GGUF Q4_K_M | $2.05\text{ GB}$ | **$18.5\text{ TPS}$** | **$29.3\text{ TPS}$** | $2.2\text{ TPS}$ |
| **8.0B** | GGUF Q4_K_M | $4.85\text{ GB}$ | **$7.8\text{ TPS}$** | **$12.4\text{ TPS}$** | **$0.9\text{ TPS}$** (Unusable) |
| **14.0B** | GGUF Q4_K_M | $9.10\text{ GB}$ | **$4.2\text{ TPS}$** | **$6.6\text{ TPS}$** | **$0.5\text{ TPS}$** (Unusable) |

*Deduction:* Autoregressive generation streaming from an NVMe SSD drops below 1 token per second for models $\ge 7\text{B}$. Models must reside in physical RAM (or VRAM) during active generation.

---

### 7.2 Hardware Adaptation Matrix (4 GB to 32 GB RAM)

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────┐
│                               AXIOM HARDWARE ADAPTATION MATRIX                                   │
├─────────────┬─────────────┬──────────────┬───────────────┬──────────────┬──────────┬─────────────┤
│ Hardware    │ Max AI RAM  │ Primary      │ Quantization  │ Context      │ Expected │ Supported   │
│ Profile     │ Allocation  │ Model Size   │ Target        │ Window Limit │ TPS      │ Workloads   │
├─────────────┼─────────────┼──────────────┼───────────────┼──────────────┼──────────┼─────────────┤
│ Tier 1      │ 1.2 GB      │ 0.5B Router  │ Q4_K_M        │ 2,048 tokens │ 25 - 60  │ Intent, CLI │
│ (4 GB RAM)  │             │ + 1.5B Task  │ (or IQ3_M)    │ (FP16 KV)    │          │ autocomplete│
│ CPU-Only    │             │ (Cold Swap)  │               │              │          │ basic tools │
├─────────────┼─────────────┼──────────────┼───────────────┼──────────────┼──────────┼─────────────┤
│ Tier 2      │ 3.5 GB      │ 0.5B Router  │ Q4_K_M        │ 4,096 tokens │ 15 - 30  │ Coding diff,│
│ (8 GB RAM)  │             │ + 3.0B Task  │               │ (KIVI 2-bit) │          │ Git summary,│
│ CPU / iGPU  │             │ (Warm Mapped)│               │              │          │ bash scripts│
├─────────────┼─────────────┼──────────────┼───────────────┼──────────────┼──────────┼─────────────┤
│ Tier 3      │ 8.0 GB      │ 0.5B Router  │ Q4_K_M        │ 16,384 tokens│ 8 - 18   │ Deep code   │
│ (16 GB RAM) │ (Sys) /     │ + 8.0B Task  │ (or IQ3_M     │ (PagedAttn + │ (CPU)    │ refactor,   │
│ iGPU / dGPU │ 4-6GB (VRAM)│ + EAGLE Draft│ for 8B)       │ KIVI 2-bit)  │ 45 - 80  │ multi-step  │
│             │             │              │               │              │ (dGPU)   │ reasoning   │
├─────────────┼─────────────┼──────────────┼───────────────┼──────────────┼──────────┼─────────────┤
│ Tier 4      │ 18.0 GB     │ Multi-Model  │ Q5_K_M (8B) / │ 32,768+      │ 12 - 25  │ Autonomous  │
│ (32 GB RAM) │ (Sys) /     │ Pool (8B +   │ Q4_K_M (14B) /│ tokens       │ (CPU)    │ multi-agent │
│ High dGPU   │ 12GB+ (VRAM)│ 14B + Vision)│ IQ3_XS (32B)  │              │ 70 - 120 │ pipelines,  │
│             │             │              │               │              │ (dGPU)   │ local vision│
└─────────────┴─────────────┴──────────────┴───────────────┴──────────────┴──────────┴─────────────┘
```

---

### 7.3 Detailed Tier Breakdown

#### Tier 1: 4 GB System RAM (Ultra-Constrained / Budget Laptop / Low VM)
- **Host State:** Axiom base OS, labwc/Hyprland session, and shell consume $\approx 1.8\text{--}2.2\text{ GB}$. Leaving at most $1.2\text{--}1.5\text{ GB}$ for AI workloads.
- **Model Allocation Strategy:**
  - Single active model strictly enforced. No concurrent model execution.
  - Default Model: `Qwen2.5-0.5B-Instruct` (`Q4_K_M`, $\approx 380\text{ MB}$). Resides in memory when palette is active.
  - Secondary Specialist: `Qwen2.5-Coder-1.5B` (`IQ3_M`, $\approx 850\text{ MB}$).
  - When the 1.5B specialist is requested, the 0.5B router is immediately unmapped (`munmap`), freeing memory before the 1.5B model is faulted in.
- **Context & Cache Constraints:** Context window clamped to $2,048$ tokens.
- **Honest Truth:** Cannot run 7B or 8B models locally under any circumstances. Attempting to run a 7B model pushes system into catastrophic OOM thrashing, freezing the desktop. Complex multi-step reasoning must be routed to an optional user-authenticated cloud provider or declined gracefully.

#### Tier 2: 8 GB System RAM (Axiom Dev Baseline / Budget Developer Laptop)
- **Host State:** Base desktop, browser, and terminal consume $\approx 3.5\text{--}4.0\text{ GB}$. Available AI budget: $3.5\text{ GB}$.
- **Model Allocation Strategy:**
  - Dual-slot asymmetric execution.
  - Slot 0 (Router): `Qwen2.5-0.5B` permanently warm in `WARM_MAPPED` ($\approx 380\text{ MB}$).
  - Slot 1 (Specialist): `Llama-3.2-3B-Instruct` or `Qwen2.5-Coder-3B` (`Q4_K_M`, $\approx 2.05\text{ GB}$).
  - Combined memory footprint $\approx 2.43\text{ GB}$, fitting comfortably within the $3.5\text{ GB}$ limit.
- **Context & Cache Constraints:** Context window clamped to $4,096$ tokens. Utilizing KIVI 2-bit quantization for KV cache to keep cache footprint $<150\text{ MB}$.
- **Expected Throughput:** $15\text{--}22\text{ tokens/sec}$ on DDR4; $25\text{--}30\text{ tokens/sec}$ on DDR5.

#### Tier 3: 16 GB System RAM (Mainstream Developer Workstation / Laptop)
- **Host State:** Base desktop, heavy IDE, and docker containers consume $\approx 7\text{--}8\text{ GB}$. Available AI budget: $8.0\text{ GB}$.
- **Model Allocation Strategy:**
  - Slot 0: `Qwen2.5-0.5B` Router / EAGLE Draft Model.
  - Slot 1: `Llama-3.1-8B-Instruct` or `DeepSeek-R1-Distill-Qwen-7B` (`Q4_K_M`, $\approx 4.85\text{ GB}$).
  - If dedicated GPU is present (e.g., 6GB VRAM RTX 3060/4050), entire 8B model is offloaded to VRAM via Vulkan/CUDA (`--n-gpu-layers 33`).
- **Acceleration:** Speculative decoding via EAGLE-2 enabled, boosting generation speed by $2.2\times\text{--}2.8\times$.
- **Context & Cache Constraints:** $16,384$ tokens supported via PagedAttention and FP8/2-bit KV cache.

#### Tier 4: 32 GB System RAM (High-End Developer / AI Workstation)
- **Host State:** Available AI budget: $18.0\text{ GB}$.
- **Model Allocation Strategy:**
  - Multi-model resident pool: 8B general model + 14B coding specialist (`Qwen2.5-Coder-14B` `Q4_K_M`, $\approx 9.1\text{ GB}$) kept warm concurrently.
  - Optional support for `Mixtral-8x7B-Instruct` (`Q3_K_M`, $\approx 22\text{ GB}$ total, running via MoE CPU/Vulkan offloading where only active experts are processed).
- **Context & Cache Constraints:** $32,768+$ tokens supported natively.

---

## 8. Memory and Performance Considerations

### 8.1 The Memory Bandwidth Bottleneck

A universal misconception in AI marketing is that computing speed (teraflops) dictates local LLM performance. For single-user interactive desktop inference, the mathematical reality is governed entirely by the **roofline memory bandwidth model**:

```
      Arithmetic Intensity (FLOPs/Byte)
      0.1          1.0          10.0         100.0
  100 ┌─────────────────────────────────────── Memory Bandwidth Bound
      │                                    ╱  (Autoregressive Decoding)
   10 │                                 ╱
      │                              ╱
    1 │                           ╱
      │                        ╱       Compute Bound
  0.1 │                     ╱          (Prefill / Prompt Ingestion)
      └─────────────────────────────────────────────────────────────
```

1. **Prompt Prefill Phase (Compute Bound):** Processing the input prompt computes matrix-matrix multiplications ($N$ tokens evaluated simultaneously against weights). Arithmetic intensity is high. GPU compute cores and CPU AVX-512 units are fully saturated.
2. **Token Generation Phase (Memory Bandwidth Bound):** Generating each new token evaluates matrix-vector multiplications ($1$ token evaluated against all model weights). Arithmetic intensity is low ($\approx 1\text{ FLOP per byte of weights fetched}$). The compute ALUs spend $>90\%$ of their cycles idling, waiting for weight bytes to travel across the memory bus from physical RAM into CPU/GPU cache registers.

### 8.2 Disk I/O vs. Memory Streaming

```text
Memory Hierarchy Throughput Comparison:
┌──────────────────────────┬──────────────────────┬───────────────────────┐
│ Memory Level             │ Bandwidth (GB/s)     │ Relative vs NVMe SSD  │
├──────────────────────────┼──────────────────────┼───────────────────────┤
│ GPU VRAM (HBM3 / GDDR6X) │ 500 - 1,000 GB/s     │ 100x - 200x Faster    │
│ System RAM (DDR5 Dual)   │ 55 - 80 GB/s         │ 12x - 16x Faster      │
│ System RAM (DDR4 Dual)   │ 35 - 45 GB/s         │ 8x - 10x Faster       │
│ PCIe Gen4 NVMe SSD       │ 3.5 - 5.5 GB/s       │ Baseline (1x)         │
│ SATA SSD                 │ 0.5 GB/s             │ 10x Slower            │
└──────────────────────────┴──────────────────────┴───────────────────────┘
```

Because reading model weights from an NVMe SSD is at least **one order of magnitude slower** than system RAM, streaming weights from disk during the autoregressive generation loop creates a massive, insurmountable performance barrier. Any system claiming to "run 70B models smoothly off an SSD on a 4GB laptop" violates the physical laws of memory bus bandwidth.

### 8.3 Linux Page Cache Mechanics & zram/zswap Strategy

#### Preventing Page Thrashing
When Linux encounters low physical memory:
1. The kernel attempts to reclaim memory by shrinking the page cache.
2. If clean file pages (e.g., GGUF model weights mapped via `mmap`) are in memory, the kernel drops them.
3. If the model is actively trying to generate tokens, the next token generation step immediately page-faults on the evicted weight page, forcing synchronous read stalls from disk. This results in **page thrashing**: the system becomes unresponsive, disk activity spikes to 100%, and token generation collapses from 20 TPS to 0.1 TPS.

#### Axiom Page Cache & Memory Protection Rules:
1. **Never Allocate AI Beyond `memory.high`:** The AI runtime cgroup slice has `memory.high` set to $80\%$ of available free RAM. The scheduler throttles itself before forcing the kernel into emergency page-cache eviction.
2. **Lock Weights on High-Tier Machines (`mlock`):** On Tier 3 and Tier 4 systems where RAM is abundant, the runtime invokes `mlock()` on the active model weight mapping to prevent the kernel from ever evicting model pages during background compile or indexing jobs.
3. **zram with zstd Compression:** Axiom configures a zram block device formatted with the `zstd` compression algorithm at priority 100.
   - Anonymous dirty pages (KV cache, agent scratchpads) compress at an empirical ratio of $2.8:1$ to $3.2:1$.
   - A $1\text{ GB}$ KV cache compresses down to $\approx 320\text{ MB}$ of physical RAM.
   - zram compression/decompression operations take microseconds, preventing costly disk swap writes.

---

## 9. Security and Privacy Architecture

### 9.1 Compliance with Axiom Non-Negotiables

The AI Runtime strictly adheres to Axiom's core security invariants ([AGENTS.md](file:///home/abullah/Projects/Axiom/AGENTS.md) and [SECURITY.md](file:///home/abullah/Projects/Axiom/docs/SECURITY.md)):

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       AXIOM CORE SECURITY INVARIANTS                        │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. AI Never Gets Root: AI runtimes, workers, and daemons run strictly as    │
│    an unprivileged user UID. Zero sudo or root capabilities.                │
│ 2. Model Output is Never Authority: Model emissions are untrusted proposals │
│    that must be validated by the deterministic broker before execution.     │
│ 3. UI Never Runs as Root: All Axiom Shell surfaces are unprivileged.        │
│ 4. Deterministic Brokering: Authority = Manifest ∩ User Grant ∩ Ceiling ∩   │
│    Policy ∩ Taint Narrowing ∩ Budget (ADR-023).                             │
│ 5. Secrets Stay Out of Prompts & Models: API keys and credentials are       │
│    handled as abstract opaque handles (secretRef) managed by Phase 11.      │
└─────────────────────────────────────────────────────────────────────────────┘
```

### 9.2 Privacy-Preserving Screen & Context Awareness

Axiom enables contextual AI assistance without compromising user privacy or security. The runtime collects metadata through sanctioned, structured operating system and compositor protocols:

```
┌──────────────────────────┬─────────────────────────────┬────────────────────────────┐
│ Context Dimension        │ Sanctioned Linux Protocol   │ Information Scope Captured │
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Active Application       │ Wayland Protocol:           │ Application ID             │
│ & Window Focus           │ zwlr_foreign_toplevel_      │ (e.g., "org.gnome.Terminal"│
│                          │ management_v1               │ or "code"), Window Title   │
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Active Workspace         │ Wayland Protocol:           │ Workspace ID, Name,        │
│ & Project Scope          │ ext-workspace-v1            │ Assigned Monitors          │
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Terminal Context         │ ANSI / xterm OSC 7 Escape   │ Current Working Directory  │
│                          │ Sequences (Axiom Terminal)  │ (file:///home/user/project)│
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Git Repository Context   │ Local read-only metadata    │ Git branch, dirty status,  │
│                          │ (.git/HEAD, .git/status)    │ recent commits (No diffs)  │
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Semantic Accessibility   │ Linux AT-SPI D-Bus          │ Focused UI element role    │
│ & UI Auto-Scanning       │ (org.a11y.Bus) & AUAI       │ & label; QML widget states │
│                          │ State Reflection            │ (active, checked, expanded)│
├──────────────────────────┼─────────────────────────────┼────────────────────────────┤
│ Native Desktop UI State  │ QML Component Introspection │ Window layout, theme state,│
│                          │ (Theme.qml / Actionable1)   │ form fields, open buffers  │
└──────────────────────────┴─────────────────────────────┴────────────────────────────┘

#### 9.2.1 Real-Time AI UI Auto-Scanning
Axiom completely avoids decorative glassmorphism or blur in its desktop shell, adhering to its canonical dark graphite and warm orange design tokens (`shell/src/shared/Theme.qml`). Because the UI is built entirely in Qt 6 / QML with native Wayland protocols, the AI can auto-scan and read the live interface directly:
- **Structural Tree Ingestion:** The AI reads the AT-SPI2 accessibility hierarchy and QML property models directly, understanding button labels, list entries, active tabs, and input states without invoking a vision model.
- **Zero-Latency Reflection:** When an application state changes, it emits `org.axiom.Actionable1.StateChanged`, notifying `assistantd` instantly with structured JSON representing the updated interface state.
```

### 9.3 Rejection of Continuous Screen Capture

Axiom explicitly rejects continuous background screen capture (the paradigm popularized by Windows Recall or macOS third-party screen loggers) on foundational engineering and security grounds:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                 WHY CONTINUOUS SCREEN CAPTURE IS REJECTED                   │
├────────────────────────┬────────────────────────────────────────────────────┤
│ Technical Invalidation │ - Continuous 60fps/1fps video encoding and OCR     │
│                        │   consumes 15% - 30% CPU / GPU power permanently.  │
│                        │ - Floods memory bus with frame buffers, thrashing  │
│                        │   page cache on 4GB - 8GB RAM devices.             │
│                        │ - Accelerates laptop battery drain by 2x - 3x.     │
├────────────────────────┼────────────────────────────────────────────────────┤
│ Security & Privacy     │ - Captures passwords, 2FA tokens, private chat     │
│ Invalidation           │   messages, medical records, and banking screens.  │
│                        │ - Creates a catastrophic high-value local attack   │
│                        │   honeypot for malware.                            │
│                        │ - Violates Axiom's core invariant: "Secrets must   │
│                        │   never enter the model context or logs."          │
└────────────────────────┴────────────────────────────────────────────────────┘
```

**Axiom Alternative:** Ephemeral, User-Initiated Capture (Phase D4 Capture App). The screen is inspected **only when the user explicitly triggers an action** (e.g., clicking "Explain This Error" or pressing `Super+Shift+S`). Captured pixels are processed in an ephemeral sandbox, OCR'd via a fast lightweight encoder, redacted, and destroyed immediately after query execution.

### 9.4 Deterministic Taint Tracking & Sandboxing

Following [ADR-023](file:///home/abullah/Projects/Axiom/docs/decisions/023-ai-system-direction.md):
- When an AI agent accesses untrusted external data (e.g., a web search result or downloaded repository file) alongside private user context, the session receives an immutable **`TAINT`** flag.
- Once tainted, any subsequent egress action (network POST, external file transmission, email dispatch) is automatically elevated to **`SENSITIVE`** or **`CRITICAL`**, requiring explicit user confirmation and showing an exact payload preview.
- All AI workers executing code or tools run inside isolated Linux sandboxes enforced by **Landlock** (restricting filesystem paths to the specific project directory) and **seccomp** (blocking unapproved system calls like `ptrace`, `bpf`, and `socket` creation).

### 9.5 AI-First / AI-Owned Execution Runtimes

Human interactive terminal sessions (`axiom-terminal` on Foot) and human file management (`axiom-files`) are already implemented as core desktop applications. For AI agent tasks, the runtime operates **AI-first, AI-owned execution environments**:
- **AI-Owned Terminal (Headless PTY Workspace):** Agents execute commands inside a dedicated headless pseudo-terminal controller. The controller manages unbuffered stdout/stderr streams, strips ANSI escape sequences, traps non-zero exit codes, enforces watchdog timeouts, and runs inside unprivileged Bubblewrap jails without touching the human user's interactive shell or shell history.
- **AI-Owned Filesystem (CoW Scratchpad):** Agents stage scratch files and test checkouts in an ephemeral tmpfs/Btrfs CoW workspace (`/run/user/$UID/axiom-agent/workspace/`). Edits occur in isolated Jujutsu branches, allowing full compilation and test validation before proposing an atomic diff preview for human user approval. Landlock LSM restricts the agent strictly to its assigned workspace, blocking access to private credentials (`~/.ssh`, `~/.gnupg`, browser cookies).

---

## 10. Existing Projects to Reuse

### 10.1 Projects to Adopt or Wrap

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                              REUSABLE PROJECTS PORTFOLIO                               │
├────────────────────┬───────────┬──────────────────────────────┬────────────────────────┤
│ Project            │ License   │ Role in Axiom AI Runtime     │ Integration Mechanism  │
├────────────────────┼───────────┼──────────────────────────────┼────────────────────────┤
│ **llama.cpp**      │ MIT       │ Core Inference Engine        │ C++ shared library link│
│ (libllama / ggml)  │           │ (GGUF, mmap, Vulkan, CPU)    │ (libllama.so)          │
├────────────────────┼───────────┼──────────────────────────────┼────────────────────────┤
│ **EAGLE-2 / 3**    │ Apache-2.0│ Speculative Decoding Engine  │ Ported feature-level   │
│                    │           │ (Lossless 2.5x speedup)      │ draft tree integration │
├────────────────────┼───────────┼──────────────────────────────┼────────────────────────┤
│ **KIVI**           │ Apache-2.0│ 2-bit Asymmetric KV Cache    │ Embedded C++/CUDA/     │
│                    │           │ Quantization Kernel          │ Vulkan kernel module   │
├────────────────────┼───────────┼──────────────────────────────┼────────────────────────┤
│ **PowerInfer**     │ Apache-2.0│ Activation Sparsity Concepts │ Neuron power-law cache │
│ (SJTU-IPADS)       │           │ (Hot/cold neuron separation) │ allocation algorithm   │
├────────────────────┼───────────┼──────────────────────────────┼────────────────────────┤
│ **Linux cgroups v2│ GPLv2     │ Process Isolation & Resource │ Direct sysfs & systemd │
│ & PSI Subsystem**  │ (Kernel)  │ Throttling / cgroup.freeze   │ user unit integration  │
└────────────────────┴───────────┴──────────────────────────────┴────────────────────────┘
```

1. **`llama.cpp` (libllama):** The uncontested gold standard for low-overhead, cross-platform local inference. Written in C/C++, zero garbage collection pauses, instant `mmap` zero-copy loading, native Vulkan and AVX-512 backends. Axiom should directly wrap `libllama` rather than maintaining a custom tensor library.
2. **`EAGLE-2 / EAGLE-3`:** The most advanced speculative decoding framework in published literature. By drafting continuous contextual feature vectors rather than discrete tokens, EAGLE achieves high acceptance lengths even on complex code-generation tasks.
3. **`KIVI`:** Solves the linear memory expansion of long context windows on small devices without needing retraining.

### 10.2 Projects and Anti-Patterns to Reject

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                          PROJECTS EXPLICITLY REJECTED                       │
├────────────────────────┬────────────────────────────────────────────────────┤
│ Rejected Project       │ Technical Justification for Rejection              │
├────────────────────────┼────────────────────────────────────────────────────┤
│ **Ollama Daemon**      │ Rigid Go daemon architecture; cannot be controlled │
│                        │ by cgroups v2 slices; naive 5-minute timeout;      │
│                        │ poor multi-tenant slot control on desktop.         │
├────────────────────────┼────────────────────────────────────────────────────┤
│ **vLLM / TGI**         │ Python/PyTorch runtime footprint (>1.2 GB static   │
│                        │ RAM); pinned GPU memory allocations crash desktop  │
│                        │ Wayland compositors; server-batching focus.        │
├────────────────────────┼────────────────────────────────────────────────────┤
│ **AirLLM**             │ Layer-wise disk streaming yields <1 TPS during     │
│                        │ generation; destroys SSD lifespan; unusable for UI.│
├────────────────────────┼────────────────────────────────────────────────────┤
│ **MLX**                │ Apple Metal hardware lock-in; zero Linux support.  │
├────────────────────────┼────────────────────────────────────────────────────┤
│ **Continuous Screen    │ Privacy disaster; battery killer; memory bus       │
│ Scrapers (Recall-like) │ saturation; violates zero-secret retention rules.  │
└────────────────────────┴────────────────────────────────────────────────────┘
```

---

## 11. Experimental Prototype Recommendation

### 11.1 Prototype Specification: `axiom-ai-sched-proto`

To validate the selective AI execution architecture empirically before committing to Phase 12 implementation, an experimental prototype should be built in the Axiom research workspace.

#### Prototype Blueprint:
- **Location:** `tests/research/axiom-ai-sched-proto/`
- **Language:** C++20 + Python 3 harness
- **Dependencies:** `libllama.so` (GGUF runner), `systemd` (sd-bus / systemd-run), `wayland-client`.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                       PROTOTYPE COMPONENT STRUCTURE                         │
├─────────────────────────────────────────────────────────────────────────────┤
│ 1. sched_controller:                                                        │
│    - Spawns worker process under systemd user scope:                        │
│      systemd-run --user --scope --slice=ai-proto.slice ./ai_worker          │
│    - Listens to /proc/pressure/memory via epoll().                          │
│    - Toggles cgroup.freeze between 0 and 1 on simulated idle/wake triggers. │
│ 2. ai_worker:                                                               │
│    - Loads Qwen2.5-0.5B (Router) and Llama-3.2-3B (Specialist) via mmap.   │
│    - Exposes a minimal D-Bus / UNIX domain socket interface.                │
│    - Executes prompt caching and measures TTFT and token generation speed.  │
│ 3. wayland_observer:                                                        │
│    - Connects to zwlr_foreign_toplevel_management_v1.                       │
│    - Emits wake signal when active window matches configured developer apps.│
└─────────────────────────────────────────────────────────────────────────────┘
```

### 11.2 Evaluation & Measurement Harness

The prototype must be evaluated against reproducible metrics on standard test hardware (including the Axiom development machine: 7 GB RAM, CPU-only):

```
┌─────────────────────────────────┬──────────────────────┬────────────────────┐
│ Measurement Target              │ Success Criteria     │ Failure Threshold  │
├─────────────────────────────────┼──────────────────────┼────────────────────┤
│ Cold Load to First Token (0.5B) │ $< 800\text{ ms}$    │ $> 2,000\text{ ms}$│
│ Warm Thaw Latency (cgroup unfreeze) $< 20\text{ ms}$   │ $> 50\text{ ms}$   │
│ Memory Reclaim under Stress     │ Zero OOM crashes;    │ Desktop compositor │
│ (Parallel GCC / memory pressure)│ AI drops to WARM     │ killed or freezes  │
│ Generation Speed (3B on CPU)    │ $> 15\text{ TPS}$    │ $< 8\text{ TPS}$   │
│ Inactive Idle CPU Consumption   │ $0.00\%\text{ CPU}$  │ $> 0.5\%\text{ CPU}$│
│ Idle RAM Footprint (HIBERNATED) │ $< 50\text{ MB}$ RSS │ $> 300\text{ MB}$  │
└─────────────────────────────────┴──────────────────────┴────────────────────┘
```

---

## 12. Risks and Limitations

1. **Kernel Memory Pressure Race Conditions:**
   If a heavy user application (e.g., Blender, Android Studio, or a large Rust compilation) suddenly allocates 4 GB of RAM within milliseconds, the Linux kernel OOM killer may fire before the user-space PSI monitoring loop can read `/proc/pressure/memory` and freeze or unmap the AI worker.
   - *Mitigation:* Configure `memory.high` on `ai-runtime.slice` aggressively below `memory.max`, ensuring the kernel throttles AI allocations and activates direct reclaim long before invoking the OOM killer.
2. **Quantization Perplexity Degradation on Small Models:**
   While 70B models maintain strong reasoning at 3-bit or 4-bit quantization, smaller models ($\le 1.5\text{B}$) suffer noticeable reasoning degradation when quantized below 4-bit (`Q4_K_M`).
   - *Mitigation:* Router models (0.5B) must strictly use `Q5_K_M` or `Q8_0` (memory footprint is small enough that extreme quantization is counterproductive). Ultra-low quants (`IQ2_XXS`) must be restricted to emergency fallback on Tier 1 hardware.
3. **Storage I/O Latency Spikes on Low-End SSDs / HDDs:**
   On systems equipped with slow SATA SSDs or budget QLC NVMe drives with depleted SLC caches, re-faulting evicted model weights from disk can stall the storage bus for $1\text{--}3\text{ seconds}$, causing perceived desktop hesitation.
   - *Mitigation:* The scheduler must detect underlying storage throughput via `/proc/diskstats` and adjust hibernation timeouts accordingly (favoring longer retention in `WARM_MAPPED` on slower storage).
4. **Wayland Compositor Protocol Standardization Gaps:**
   `zwlr_foreign_toplevel_management_v1` is widely supported by wlroots-based compositors (labwc, Sway, Wayfire, Hyprland), but is not natively supported by GNOME Mutter. As Axiom transitions from the temporary labwc/Hyprland harness to the owned Axiom Compositor (Phase 2 / Phase 10), compositor-side foreign toplevel events must remain first-class platform APIs.

---

## 13. A Realistic Implementation Roadmap

The implementation of the Selective AI Runtime is structured across Axiom's established delivery tracks, strictly respecting the Track 1 release gate (Track 1 daily-driver stability comes first; no AI work blocks the installer or base system release).

```
2026-Q4                       2027-Q1                       2027-Q2
Track 1: Distro Release       Track 2: Security (Phase 11)   Track 2: AI Layer (Phase 12)
─────────────────────────▶    ─────────────────────────▶    ─────────────────────────▶
- Ship Stable Distro (Ph 8-10) - Phase 11 Security Broker    - Phase 12a: Duet / Runtime
- Phase D2: ActionService      - Landlock / seccomp Sandbox   - libllama Worker Pool
  (Add Seams S10-S17)          - SecretRef Store             - cgroup.freeze Scheduler
                               - Taint Tracking Engine       - Wayland Context Integration
                                                             - Phase 12b: Team & Lessons
```

### Phase-by-Phase Execution Plan:

#### Stage 1: Architectural Seams Integration (Current Focus: Phase D2 / ActionService)
- *Objective:* Establish core data structures and interfaces before building the AI daemon.
- *Deliverables:*
  1. Add seams **S10–S17** to `ActionService` acceptance criteria (action metadata schemas, actor identities, unified JSONL audit logging, abstract `secretRef` handles).
  2. Implement unprivileged IPC endpoints in `WindowService.qml` exposing active window and workspace metadata for consumption by session daemons.
  3. Validate prototype test harness (`axiom-ai-sched-proto`) in QEMU.

#### Stage 2: Security & Isolation Prerequisites (Phase 11)
- *Objective:* Build the containment boundaries that prevent AI from exceeding user authority.
- *Deliverables:*
  1. Dedicated unprivileged-UID security broker daemon.
  2. Landlock and seccomp system-call filter profiles for AI workers.
  3. Dynamic taint tracking engine: raising egress permissions to `SENSITIVE` upon ingesting untrusted context.

#### Stage 3: AI Runtime Core & Duet Integration (Phase 12a)
- *Objective:* Implement the single-agent runtime (`Duet` / `Pair`) with intelligent sleep/wake scheduling.
- *Deliverables:*
  1. Build `axiom-ai-runtime` as an unprivileged systemd user service embedding `libllama.cpp`.
  2. Implement the 4-tier lifecycle manager (`ACTIVE_RESIDENT`, `WARM_MAPPED`, `HIBERNATED`, `COLD_UNLOADED`) driven by `cgroup.freeze` and `/proc/pressure/memory`.
  3. Deploy the asymmetric model pool: `Qwen2.5-0.5B` (Router) + `Llama-3.2-3B` (Specialist) on Tier 2 systems.
  4. Enable prompt prefix caching for `agent.json` tool schemas, achieving $<50\text{ ms}$ TTFT.

#### Stage 4: Multi-Model Scaling, Speculative Decoding & Optimization (Phase 12b)
- *Objective:* Expand to bounded background agent teams and high-efficiency decoding.
- *Deliverables:*
  1. Implement EAGLE-2 / LayerSkip speculative decoding in `libllama` execution loop for Tier 3 and Tier 4 systems.
  2. Integrate KIVI 2-bit KV cache quantization for extended context workflows ($>8\text{K}$ tokens).
  3. Add support for sparse activation and fine-grained MoE execution for high-end developer workstations.
  4. Implement structured offline lesson verification (ModelChecker baseline comparisons).

---

## 14. References & Academic Citations

1. **PowerInfer:** Song, Y., et al. (2024). *PowerInfer: Fast Large Language Model Serving with a Consumer-Grade GPU*. SJTU IPADS. arXiv:2312.12456.
2. **PowerInfer-2:** Xue, Z., et al. (2024). *PowerInfer-2: Fast Large Language Model Serving on Smartphones with Fine-grained Activation Sparsity*. SJTU IPADS. arXiv:2406.06282.
3. **EAGLE:** Li, Y., et al. (2024). *EAGLE: Speculative Sampling Requires Rethinking Feature Uncertainty*. arXiv:2401.15077.
4. **EAGLE-2:** Li, Y., et al. (2024). *EAGLE-2: Faster Sub-Tree Speculative Decoding for LLMs with Dynamic Trees*. arXiv:2406.16858.
5. **LayerSkip:** Elhoushi, M., et al. (2024). *LayerSkip: Enabling Early Exit Inference and Self-Speculative Decoding in LLMs*. Meta FAIR & GenAI. arXiv:2404.16710.
6. **CALM:** Schuster, T., et al. (2022). *Confident Adaptive Language Modeling*. Google Research & MIT. NeurIPS 2022. arXiv:2207.07061.
7. **KIVI:** Liu, Z., et al. (2024). *KIVI: A Tuning-Free Asymmetric 2-bit Quantization for KV Cache in LLMs*. ICML 2024. arXiv:2402.02750.
8. **PagedAttention:** Kwon, W., et al. (2023). *Efficient Memory Management for Large Language Model Serving with PagedAttention*. SOSP 2023.
9. **Linux Kernel PSI:** Corbet, J. (2018). *PSI: Pressure Stall Information*. Linux Weekly News (LWN.net).
10. **cgroups v2:** Heo, T. (2015). *Control Group v2*. Linux Kernel Documentation (`Documentation/admin-guide/cgroup-v2.rst`).
11. **Wayland Protocols:** wlroots Community. (2021). *wlr-foreign-toplevel-management-unstable-v1 Protocol Specification*.
12. **Axiom Architecture References:**
    - [Axiom Architecture Contract (`docs/ARCHITECTURE.md`)](file:///home/abullah/Projects/Axiom/docs/ARCHITECTURE.md)
    - [Axiom AI Architecture (`docs/ai/AI_ARCHITECTURE.md`)](file:///home/abullah/Projects/Axiom/docs/ai/AI_ARCHITECTURE.md)
    - [ADR-023: AI System Direction & Jarvis Principles (`docs/decisions/023-ai-system-direction.md`)](file:///home/abullah/Projects/Axiom/docs/decisions/023-ai-system-direction.md)
    - [Axiom Security Platform Contract (`docs/SECURITY.md`)](file:///home/abullah/Projects/Axiom/docs/SECURITY.md)
