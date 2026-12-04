# AXIOM NEXT-GENERATION AI-NATIVE ECOSYSTEM VISION

**Document Type:** Strategic Technical Architecture & Cross-Track Synthesis  
**Status:** Approved Research Synthesis (Derived from Tracks 1, 2, and 3; Revised for Current Axiom UI & AI-First Runtimes)  
**Deliverable Path:** `research/AXIOM-AI-NATIVE-VISION.md`  
**Dependencies:** [ai-native-ecosystem.md](ai-native-ecosystem.md), [selective-ai-runtime.md](selective-ai-runtime.md), [open-source-foundation.md](open-source-foundation.md), [ADR-023](../docs/decisions/023-ai-system-direction.md), [ARCHITECTURE.md](../docs/ARCHITECTURE.md), [PHASES.md](../docs/PHASES.md), [DESKTOP_DESIGN.md](../docs/DESKTOP_DESIGN.md), [DESIGN.md](../docs/DESIGN.md)

---

## Executive Summary & Architectural Thesis

The goal of Axiom is not to become "another Linux distribution with AI applications pre-installed." Wrapping web-based AI chats in Electron windows or bundling third-party LLM daemons produces fragmented, resource-hungry, and insecure systems that provide no fundamental desktop advantage.

Axiom's mission is to build an **original, AI-native Linux operating system** where:
1. **AI Auto-Scans and Reads the Native UI:** Axiom rejects ornamental glassmorphism and decorative blur in favor of its canonical desktop identity—calm dark graphite surfaces, restrained warm orange accents (`#E06C38`), and minimal chrome ([DESKTOP_DESIGN.md](../docs/DESKTOP_DESIGN.md)). The AI dynamically auto-scans and interprets the current UI through Wayland compositor metadata, AT-SPI2 accessibility trees, and QML component reflection without invasive continuous pixel surveillance.
2. **AI-First / AI-Owned Terminal & Filesystem Runtimes:** While human developers already have their dedicated interactive desktop terminal (`axiom-terminal` on Foot) and human file manager (`axiom-files`), the terminal and filesystem runtimes researched here are **AI-first and AI-owned**. Agents operate in their own headless pseudo-terminal (PTY) controller and isolated Copy-on-Write (CoW) scratchpad workspace, never hijacking the user's interactive shell or polluting their working tree.
3. **Applications Share a Uniform Semantic Action Bus:** The [Axiom Uniform Application Interface (AUAI)](#the-axiom-uniform-application-interface-auai--desktop-mcp-bus) enables native applications to export structured actions via D-Bus (`org.axiom.Actionable1`), which a desktop bridge translates dynamically into Model Context Protocol (MCP) tools.
4. **AI Execution is an OS Scheduling Primitive:** Rather than running heavy permanent background daemons, models are dynamically scheduled, memory-mapped, and frozen using Linux kernel primitives (`cgroups v2`, Pressure Stall Information, `cgroup.freeze`, and `mmap` zero-copy memory reclamation) to achieve near-zero idle resource utilization on modest hardware.
5. **Security is Deterministic and Capability-Bounded:** Under [ADR-023](../docs/decisions/023-ai-system-direction.md), AI agents propose typed requests through a non-bypassable broker enforcing Landlock filesystem containment, Bubblewrap namespace isolation, network taint narrowing, and atomic Btrfs snapshot rollbacks.

---

## 1. Axiom Native Application Ecosystem: Ownership vs. Integration

A critical failure mode of ambitious OS projects is attempting to build every application from scratch. Axiom maintains strict engineering discipline: **Axiom builds native presentation shells, system integration seams, and AI-owned runtimes, adapts high-leverage open-source cores downstream, and exposes standard interfaces for everything else.**

```
+-------------------------------------------------------------------------------------------------+
|                                    AXIOM SHELL & DESKTOP (QML)                                  |
|     Current Axiom UI: Dark Graphite Surfaces · Restrained Warm Orange (#E06C38) · Minimal Chrome|
|     Panel · Dock · Launcher · Workspaces · Notifications · Control Center · System Monitor       |
+-------------------------------------------------------------------------------------------------+
|                                 AI REAL-TIME UI AUTO-SCAN ENGINE                                |
|         Wayland toplevel protocol (zwlr) · AT-SPI2 Accessibility Trees · QML State Reflection   |
+-------------------------------------------------------------------------------------------------+
|                   HUMAN APPLICATIONS                     |           AI-OWNED RUNTIMES          |
|  - Axiom IDE (Zed downstream + ACP/MCP)                  |  - AI-Owned Terminal (Headless PTY   |
|  - Axiom Browser (QML + QtWebEngine Core)                |    controller, ANSI parser, sandbox)|
|  - Human Terminal (Foot server/client - ALREADY BUILT)   |  - AI-Owned Filesystem (CoW Btrfs /  |
|  - Human Files (QML File Manager - ALREADY BUILT)        |    Jujutsu scratchpad & AST patcher) |
+-------------------------------------------------------------------------------------------------+
|                       AXIOM UNIFORM APPLICATION INTERFACE (AUAI) & BUS                          |
|         D-Bus Session Interface: org.axiom.Actionable1 (GetActions, GetSemanticState, Execute) |
|         axiom-desktop-mcp Bridge: Dynamic Model Context Protocol Tool Generation                |
+-------------------------------------------------------------------------------------------------+
|                                 AXIOM DETERMINISTIC SECURITY BROKER                             |
|               ADR-023 Broker (Dedicated UID) · Capability Grants · Taint Tracking Engine        |
|               Landlock LSM (Filesystem Paths) · Bubblewrap Jails · Polkit Privileged Gate       |
+-------------------------------------------------------------------------------------------------+
|                               AXIOM SELECTIVE LOCAL AI RUNTIME                                  |
|                 assistantd Daemon · libllama.so C++20 Runtime (zero PyTorch bloat)              |
|                 Asymmetric Model Hierarchy (0.5B Router <-> 3B Specialist <-> 8B Reasoner)      |
|                 Linux Memory Manager: cgroups v2 · PSI epoll · cgroup.freeze · mmap Zero-Copy   |
+-------------------------------------------------------------------------------------------------+
```

---

### Core UI Architecture: Current Axiom UI & AI Auto-Scanning

#### Rejection of Glassmorphism
Axiom's canonical design contract ([DESIGN.md](../docs/DESIGN.md)) explicitly rules out decorative fads:
> *"Avoid oversized rounded cards, neon gradients, ornamental blur, fake app icons, hidden state and animation that delays work. Axiom is a mature, minimal, developer-focused desktop—not a macOS clone, a KDE theme or a toy UI."*

Axiom UI uses:
- **Calm Dark Graphite Surfaces:** High-contrast, dark-mode-first aesthetic with tokens defined in `shell/src/shared/Theme.qml` and `branding/theme/axiom/colors.toml`.
- **Restrained Warm Orange Accent:** Color is functional, not decorative. Orange (`#E06C38` / `#FF7A45`) denotes focus, active workspace, and selection. Red denotes urgency or destruction.
- **Minimal Chrome:** Maximizes code and content area; zero GPU blur overhead, ensuring smooth 120 FPS Wayland compositing even on low-end integrated GPUs.

#### How the AI Auto-Scans and Reads the Live UI
Instead of running continuous screen capture and OCR (which burns battery, wastes 20–30% CPU, and leaks private credentials), Axiom equips the local AI runtime to auto-scan and interpret the live UI through deterministic, structured system channels:

1. **Wayland Compositor State (`zwlr_foreign_toplevel_management_v1`):**
   - The AI continuously tracks window topologies: active `app_id`, window title, workspace placement, minimized/fullscreen state, and geometry.
2. **Accessibility Tree (AT-SPI2 / `org.a11y.Bus`):**
   - Every native Qt6/QML surface and GTK/Wayland application exports an accessibility node graph.
   - The AI parses UI components directly as semantic objects: button labels, input field values, error banners, tree views, tab bars, and toggle states without rendering or reading pixels.
3. **AUAI Semantic State Reflection (`org.axiom.Actionable1.GetSemanticState()`):**
   - Applications expose their internal domain models (e.g., active document path in IDE, current URL in browser, selected files in file manager) directly over D-Bus as structured JSON.
4. **On-Demand Ephemeral Visual Verification (Phase D4 Capture):**
   - Only when explicit visual verification is necessary (e.g., rendering a chart or verifying UI layout), the user or agent triggers an ephemeral frame capture that is processed once and immediately discarded.

---

### AI-Owned Runtimes: Terminal & Filesystem (Separate from Human Apps)

Human interactive desktop applications are already implemented in Axiom (`axiom-terminal` using Foot, `axiom-files` in QML). In this research architecture, the Terminal and Filesystem components are **AI-First and AI-Owned**:

#### 1. The AI-Owned Terminal (Agent PTY & Execution Workspace)
The AI does not hijack, type into, or disrupt the human user's open terminal windows. Instead, the AI owns its own dedicated headless terminal execution environment:
- **Headless Pseudo-Terminal (PTY) Controller:** `assistantd` spawns a managed PTY master/slave pair (`/dev/pts/*`) dedicated exclusively to agent command execution.
- **Stream Multiplexing & Normalization:**
  - Separates and timestamps `stdout` and `stderr` streams at microsecond granularity.
  - Automatically strips ANSI escape sequences, terminal control characters, and color codes for clean LLM ingestion.
  - Normalizes output formats: structured parser detects exit codes, compiler error patterns, stack traces, and test summary blocks.
- **Execution Watchdog & Safety Gates:**
  - Enforces strict execution timeouts (e.g., aborting commands hanging on input).
  - Intercepts interactive prompts (`[y/N]`, password requests) and routes them through the deterministic security broker rather than stalling.
- **Unprivileged Sandbox Jail:** The AI terminal executes inside a Bubblewrap container with its own PID, IPC, and network namespaces. It cannot inspect the human user's environment variables (`HISTFILE`, `.zsh_history`) or active shell processes.
- **Human Live Inspection:** The human user can view the AI's terminal live through an unprivileged "Agent Inspector" drawer in the Axiom Shell, allowing transparent auditing without interfering with the AI's PTY.

#### 2. The AI-Owned Filesystem (Agent Scratchpad & CoW Workspace)
The human user's home directory and project files belong to the human. The AI operates within an isolated, virtualized filesystem environment:
- **Dedicated Ephemeral Scratchpad:** A dedicated tmpfs/Btrfs subvolume mounted at `/run/user/$UID/axiom-agent/workspace/` where the AI can stage temporary scripts, test fixtures, intermediate logs, and downloaded packages without littering the human's file trees.
- **Copy-on-Write (CoW) Project Branching:**
  - When assigned a coding task, the AI does not edit the human's active git working tree.
  - Using **Jujutsu (`jj`)** or Btrfs lightweight snapshots, Axiom creates an isolated CoW copy of the target repository.
  - The AI modifies files, runs compilation passes, and executes test suites inside its own isolated filesystem.
- **Atomic Promotion & Preview:**
  - Once tests pass in the AI-owned workspace, the AI generates a structured AST patch or unified diff.
  - The security broker presents the diff preview to the human user in the Axiom Shell.
  - Only upon explicit human approval is the patch atomically merged into the human's working tree.
- **Kernel-Enforced Landlock Containment:** Landlock LSM rules restrict the AI's filesystem read/write privileges strictly to its own scratchpad and the designated project directory. The AI is kernel-level blocked from reading `~/.ssh`, `~/.gnupg`, browser cookies, or system credentials.

---

### Core Applications: Downstream & Native Implementations

#### 1. Axiom IDE: Downstream Zed Distribution
- **Strategy:** Downstream packaging of **Zed** (`zed-industries/zed`, GPL-3.0 / Apache-2.0 GPUI) as `axiom-ide`.
- **Rationale:** Zed is written in Rust, renders on Vulkan/Wayland with sub-10ms keystroke latency, uses lock-free Rope buffers, and natively supports the **Agent Client Protocol (ACP)** and **Model Context Protocol (MCP)**.
- **Integration:** Integrated with **RepoSpine** (AST indexer) and **Jujutsu** (isolated agent branches). Styled cleanly using Axiom's dark graphite palette tokens. Sandboxed inside Bubblewrap with Landlock path restrictions.

#### 2. Axiom Browser: Native QML UI over QtWebEngine
- **Strategy:** Native **Quickshell / Qt 6 QML** browser shell wrapping **QtWebEngine** (`qt6-webengine`, LGPL-3.0 / Chromium BSD core).
- **Rationale:** Recompiling full Chromium or building a browser engine from scratch is unmaintainable. QtWebEngine provides upstream security patches via Arch Linux.
- **Features:** QML chrome matching the Axiom desktop identity, a local Unix domain socket running Chrome DevTools Protocol (CDP) for Playwright/MCP agents, a **Semantic DOM Extractor** (providing structured accessibility trees to LLMs, reducing context tokens by 90%), and ephemeral agent browsing profiles in `/dev/shm`.

#### 3. System Management Applications
- **Axiom Settings (`axiom-settings`):** Native QML app exporting `org.axiom.Actionable1` D-Bus interfaces, allowing the AI to propose system setting adjustments with human click-to-confirm.
- **Axiom System Monitor (`axiom-monitor`):** Native QML monitor displaying real-time cgroup v2 resource allocations for AI workloads (`ai-runtime.slice`), GPU VRAM usage, agent tokens-per-second, and model memory states.
- **Axiom Hub (`axiom-hub`):** Developer hub managing system packages, Distrobox containers, verified GGUF models, and MCP tool catalogs.

---

### The Axiom Uniform Application Interface (AUAI) & Desktop MCP Bus

Axiom eliminates bespoke per-application plugins by standardizing application actions at the D-Bus session layer:

1. **Standard D-Bus Contract:** Every native Axiom application exports `org.axiom.Actionable1`:
   ```xml
   <interface name="org.axiom.Actionable1">
     <method name="GetActions">
       <arg type="s" name="actions_json" direction="out"/>
     </method>
     <method name="GetSemanticState">
       <arg type="s" name="context_json" direction="out"/>
     </method>
     <method name="ExecuteAction">
       <arg type="s" name="action_id" direction="in"/>
       <arg type="s" name="parameters_json" direction="in"/>
       <arg type="s" name="execution_token" direction="in"/>
       <arg type="s" name="result_json" direction="out"/>
     </method>
     <signal name="StateChanged"/>
   </interface>
   ```
2. **The Desktop MCP Bridge (`axiom-desktop-mcp`):** A lightweight unprivileged daemon monitors D-Bus for `org.axiom.Actionable1` services and dynamically synthesizes Model Context Protocol (MCP) tools:
   - `axiom_ai_terminal_exec(cmd, timeout)`
   - `axiom_ai_workspace_patch(filepath, diff)`
   - `axiom_browser_open_and_summarize(url)`
   - `axiom_ide_inspect_ast(file, line)`
   - `axiom_settings_set_power_profile(profile)`
3. **Cross-Application Autonomous Workflow:** An AI agent queries the MCP bridge, automatically discovering all desktop capabilities. The agent executes a build in its **AI-owned terminal**, reads error traces, searches documentation via **Axiom Browser**, tests a patch in its **AI-owned workspace**, and presents a verified diff to the human user for approval.

---

## 2. Axiom AI Runtime Architecture

```
+-------------------------------------------------------------------------------------------------+
|                                    USER SESSION / OVERLAY UI                                    |
|              Command Palette (Super+Alt+Space) · Assistant Panel · Live Agent Inspector         |
+-------------------------------------------------------------------------------------------------+
                                              | (Session D-Bus: org.axiom.Assistant1)
                                              v
+-------------------------------------------------------------------------------------------------+
|                                 assistantd (UNPRIVILEGED USER DAEMON)                            |
|                                                                                                 |
|   +-----------------------------------------------------------------------------------------+   |
|   |                       ASYMMETRIC INTENT & WORKLOAD ROUTER                               |   |
|   |  L0 Router Model: Qwen2.5-0.5B (Warm, ~380MB RAM) · Low Latency Intent Classification   |   |
|   +-----------------------------------------------------------------------------------------+   |
|         |                                 |                                    |                |
|         | Palette / Shell Task            | Deep Code / Agent Task             | Cloud Opt-in   |
|         v                                 v                                    v                |
|   +-------------------------+      +---------------------------+      +---------------------+   |
|   | 1.5B - 3B Specialist    |      | 7B - 8B Specialist        |      | External API Router |   |
|   | (Qwen2.5-Coder-1.5B/3B) |      | (Qwen2.5-Coder-7B Q4)     |      | (Anthropic / OpenAI |   |
|   | ~1.1GB - 2.1GB RAM      |      | ~4.8GB RAM / dGPU VRAM    |      | via systemd-creds)  |   |
|   +-------------------------+      +---------------------------+      +---------------------+   |
|                                                                                                 |
|   +-----------------------------------------------------------------------------------------+   |
|   |                               libllama.so ENGINE RUNTIME                                |   |
|   |  mmap Zero-Copy File Mappings · PagedAttention · Prompt Prefix Cache · KIVI 2-bit KV    |   |
|   |  Speculative Decoding (EAGLE-2/3 & LayerSkip: 2.2x - 2.8x speedup on CPU/iGPU)          |   |
|   +-----------------------------------------------------------------------------------------+   |
+-------------------------------------------------------------------------------------------------+
                                              | (Model Proposals: Untrusted JSON)
                                              v
+-------------------------------------------------------------------------------------------------+
|                               AXIOM SECURITY BROKER (ADR-023)                                   |
|      Dedicated Unprivileged UID · Validates Action Schema · Evaluates Taint State               |
|      Enforces Single-Use User Consent · Dispatches to Landlocked AI PTY & CoW Workspace        |
+-------------------------------------------------------------------------------------------------+
```

### 1. Engine Selection: Embedded `libllama.so`
- Pure C++20 `llama.cpp` shared library (`libllama.so`) embedded directly into `assistantd`.
- **Zero Python/PyTorch Overhead:** Binary footprint under 15 MB; zero idle Python runtime overhead (saving 1.2–1.8 GB RAM compared to vLLM/TGI).
- **Native Hardware Acceleration:** AVX2, AVX-512, ARM NEON, Vulkan, ROCm, and CUDA backends.
- **Native Memory-Mapped File I/O (`mmap`):** Direct zero-copy mapping of GGUF model files.

### 2. Asymmetric Model Hierarchy
- **Tier L0 — Intent Router (0.5B parameters, Q4_K_M, ~380 MB RAM):** Kept warm in memory. Classifies user input into intent categories, provides instant command palette autocompletions, and routes domain queries.
- **Tier L1 — Task Specialists (1.5B–3B parameters, Q4_K_M, ~1.1–2.1 GB RAM):** Fast models fine-tuned for code diffing, shell syntax generation, and semantic classification (e.g. Qwen2.5-Coder-1.5B, SmolLM2-1.7B).
- **Tier L2 — Deep Reasoners (7B–8B parameters, Q4_K_M, ~4.8–5.2 GB RAM):** Loaded on-demand for multi-step agent planning, architectural refactoring, and complex debugging.
- **Tier L3 — Opt-In Cloud Providers (API Gateways):** Accessed only with explicit user consent for extreme reasoning tasks. Secrets are sealed via `systemd-creds` using the hardware TPM2 chip.

### 3. Lossless Speculative Decoding & KV Optimization
- **EAGLE-2/3 & LayerSkip Speculative Decoding:** Drafts 3–5 tokens per forward pass using a lightweight draft head; verified in parallel by the target model. Delivers **2.2× to 2.8× speedups** on CPU and integrated GPUs without altering output token distributions.
- **PagedAttention & Prefix Caching:** Dynamic KV cache page allocation prevents VRAM fragmentation. System prompts are cached permanently in memory; standard prefixes achieve **0 ms prefill latency**.
- **KIVI 2-Bit Asymmetric KV Cache Quantization:** Compresses key/value cache tensors down to 2 bits, reducing long-context memory overhead by **75%** with negligible perplexity impact ($<0.1$ points).

---

## 3. Intelligent Resource Management & OS Scheduling Integration

### Feasibility Assessment: The Limits of Model Splitting

| Concept | Feasibility | Technical Reality & Scientific Evaluation |
|---|---|---|
| **Layer-by-Layer NVMe Streaming (AirLLM-style)** | **UNFEASIBLE** | Autoregressive token generation ($B=1$) requires streaming the entire parameter set across the bus for *every single token*. At PCIe Gen4 sustained NVMe speeds of 5 GB/s, reading a 4.5 GB model takes 0.9 s/token ($1.1\text{ TPS}$); a 14B model yields $0.55\text{ TPS}$. This saturates the system bus, starves desktop applications of I/O, burns SSD flash endurance, and destroys battery life. **Permanently Rejected.** |
| **Continuous Screen Capture (Recall-style)** | **UNFEASIBLE** | Continuously grabbing 60 FPS display frames, running OCR, and encoding frames consumes 15–30% CPU, saturates memory bandwidth, and creates a catastrophic security honeypot containing passwords and 2FA tokens. **Permanently Rejected.** |
| **OS-Scheduled Model Lifecycle Management** | **FEASIBLE** | Managing model processes via `cgroups v2`, Pressure Stall Information (`PSI`), `cgroup.freeze`, and `mmap` zero-copy memory reclamation provides instant wake/sleep transitions with zero CPU waste. **Adopted.** |
| **Asymmetric Model Routing** | **FEASIBLE** | Routing queries between warm 0.5B routers and on-demand 3B/8B specialist models achieves low latency and minimal baseline memory. **Adopted.** |

```
                       [ MODEL LIFECYCLE STATE MACHINE ]

  +-----------------------+                    Task Complete / Idle >60s
  |                       | -------------------------------------------------> +-----------------------+
  |    ACTIVE_RESIDENT    |                                                    |      WARM_MAPPED      |
  |  Weights in VRAM/RAM  | <------------------------------------------------- |  Weights in PageCache |
  |  CPU/GPU Cores Active |                     Task Re-triggered (<20ms)      |  Zero CPU / Frozen    |
  +-----------------------+                                                    +-----------------------+
              |                                                                            |
              | System Under Severe Memory Pressure (PSI >40%)                             | System Memory
              v                                                                            | Pressure (PSI >25%)
  +-----------------------+                                                                v
  |      HIBERNATED       | <--------------------------------------------------------------+
  |  Weights Unmapped     |
  |  KV Cache in zram     | -----------------+
  +-----------------------+                  |
              |                              | Explicit Eviction / Idle >15min
              | Cold Termination             v
              v                        +-----------------------+
  +-----------------------+            |     COLD_UNLOADED     |
  |      TERMINATED       | <--------- |   Process Killed      |
  +-----------------------+            |   VRAM/RAM Cleared    |
                                       +-----------------------+
```

### Lifecycle States & Linux Kernel Primitives
1. **`ACTIVE_RESIDENT`:** Model scheduled in `ai-runtime.slice`. Weights mapped in memory/VRAM, full CPU/GPU execution enabled.
2. **`WARM_MAPPED`:** When idle:
   - The scheduler issues `cgroup.freeze` to the unit's cgroup directory. The kernel atomically halts all execution threads in place.
   - Zero CPU cycles are consumed; zero GPU scheduling occurs.
   - Model weights remain in the Linux Page Cache. If a new prompt arrives within 60 seconds, unfreezing takes **$<20$ ms**.
3. **`HIBERNATED`:** Under system memory pressure:
   - Active KV cache states are serialized and compressed into `zram` (3:1 compression ratio).
   - The scheduler issues `posix_madvise(POSIX_MADV_DONTNEED)` on the weight memory region.
   - The kernel instantly drops the clean weight pages from RAM without writing to disk or swap.
4. **`COLD_UNLOADED`:** If idle persists beyond 15 minutes or high memory pressure continues, the process exits cleanly.

- **`cgroups v2` Isolation:** AI workloads run under `/sys/fs/cgroup/user.slice/user-1000.slice/ai-runtime.slice` with `memory.high` soft throttling, `memory.max` hard OOM barriers, and `cpu.weight = 80`.
- **Pressure Stall Information (PSI):** `epoll()` monitors `/proc/pressure/memory` to demote models before desktop responsiveness suffers.
- **Atomic Freezing via `cgroup.freeze`:** Replaces `SIGSTOP`/`SIGCONT` to prevent thread deadlocks in Vulkan/CUDA driver user-space runtimes.

---

## 4. Hardware Adaptation Strategy

| Hardware Tier | Memory Profile | Primary Architecture | Quantization | Max Context | Expected Speed | Desktop Feasibility |
|---|---|---|---|---|---|---|
| **Tier 1: Minimal** | **4 GB RAM**<br>CPU-only | Single-model swap: L0 Router (0.5B, ~380MB) $\leftrightarrow$ Specialist (1.5B, ~850MB) | Q4_K_M / IQ3_M | 2,048 tokens | 25–55 TPS (CPU) | **Strictly Constrained:** Instant command palette completion, shell command explanation, simple git summaries. Deep reasoning disabled. |
| **Tier 2: Baseline** | **8 GB RAM**<br>iGPU (Axiom Dev Target) | Dual-slot: L0 Router (0.5B, warm) + Specialist (3B, warm-mapped, ~2.05GB) | Q4_K_M | 4,096 tokens (KIVI 2-bit KV) | 15–30 TPS (CPU/iGPU) | **Fully Functional:** Code diff generation, terminal error repair, browser document summarization. Multitasking smoothly alongside IDE and browser. |
| **Tier 3: Recommended** | **16 GB RAM**<br>iGPU or 4–6GB dGPU | Asymmetric: L0 Router + Specialist (7B/8B, ~4.85GB) + EAGLE-2 Speculative Draft | Q4_K_M | 16,384 tokens (PagedAttn) | 8–18 TPS (CPU)<br>50–80 TPS (dGPU) | **High Performance:** Full-file refactoring, autonomous multi-step agent debugging, AST code search, local whisper transcription. |
| **Tier 4: Workstation** | **32+ GB RAM**<br>8GB+ dGPU | Multi-model pool: 8B General + 14B Code Specialist + optional MoE (Mixtral 8x7B) | Q5_K_M / Q4_K_M | 32,768+ tokens | 18–25 TPS (CPU)<br>70–120 TPS (dGPU) | **Full Autonomous Ecosystem:** Concurrent multi-agent teams, background indexing, local vision models, complete offline autonomy. |

---

## 5. Open-Source Foundation & Verified Tech Stack

Axiom relies on 20 premier open-source components with verified licenses, active maintenance, and clear architectural boundaries:

```
+-------------------------------------------------------------------------------------------------------------+
|                                    TOP 20 VERIFIED FOUNDATIONAL PROJECTS                                    |
+----+----------------------+-------------------------+-------------------+-----------------------------------+
| #  | Project              | Repository / Upstream   | Verified License  | Architectural Role in Axiom       |
+----+----------------------+-------------------------+-------------------+-----------------------------------+
| 1  | llama.cpp            | ggerganov/llama.cpp     | MIT               | Core local inference (libllama.so)|
| 2  | Zed                  | zed-industries/zed      | GPL-3.0 / Apache2 | Downstream native Axiom IDE       |
| 3  | QtWebEngine          | qt/qtwebengine (Chromium| LGPL-3.0 / BSD    | Web rendering core for Browser    |
| 4  | Bubblewrap           | containers/bubblewrap   | LGPL-2.1-or-later | Unprivileged sandbox jail runtime |
| 5  | Landlock LSM         | jackcmay/rust-landlock  | MIT / Apache-2.0  | In-process filesystem containment |
| 6  | Goose                | block/goose             | Apache-2.0        | Lane 1 developer agent engine     |
| 7  | Jujutsu (jj)         | jj-vcs/jj               | Apache-2.0        | Multi-session agent git worktrees |
| 8  | Foot                 | dnkl/foot               | MIT               | Human Wayland terminal client/srv |
| 9  | Quickshell           | outfoxxed/quickshell    | LGPL-3.0-only     | Active desktop shell runtime      |
| 10 | sqlite-vec           | asg017/sqlite-vec       | MIT / Apache-2.0  | In-process vector search & RAG    |
| 11 | Tree-sitter          | tree-sitter/tree-sitter | MIT               | Incremental AST code parsing      |
| 12 | Difftastic           | Wilfred/difftastic      | MIT               | Semantic structural AST diffing   |
| 13 | systemd-creds        | systemd/systemd         | LGPL-2.1-or-later | TPM2-sealed secret encryption     |
| 14 | pasta / passt        | passt.top               | GPL-2.0+ / BSD-3C | Unprivileged user-mode networking |
| 15 | zram-generator       | systemd/zram-generator  | MIT               | Compressed RAM swap by default    |
| 16 | Smithay              | Smithay/smithay         | MIT               | Target foundation for compositor  |
| 17 | Whisper.cpp          | ggerganov/whisper.cpp   | MIT               | Offline local speech-to-text      |
| 18 | Piper TTS            | rhasspy/piper           | MIT               | Fast local neural voice synthesis |
| 19 | Distrobox            | 89luca89/distrobox      | GPL-3.0-only      | Rootless dev container isolation  |
| 20 | GameMode             | FeralInteractive/gamemod| BSD-3-Clause      | CPU/GPU governor performance boost|
+----+----------------------+-------------------------+-------------------+-----------------------------------+
```

---

## 6. Differentiation: What Axiom Realistically Offers

```
+---------------------------+-----------------------+-------------------------+------------------------+
| Feature                   | Traditional Linux     | Windows / ChromeOS      | Axiom AI-Native Linux  |
+---------------------------+-----------------------+-------------------------+------------------------+
| Cross-App AI Automation   | None (Manual copy/paste| Proprietary cloud hooks | Native D-Bus MCP Bus   |
| Desktop UI Understanding  | None                  | Continuous Screen OCR   | AT-SPI2 & QML Auto-Scan|
| AI Execution Environment  | User's active shell   | Remote cloud container  | Dedicated AI-Owned PTY |
| Agent Workspace Isolation | Modifies user worktree| Remote dev boxes        | CoW Scratchpad (Btrfs) |
| Model Scheduling          | None (User kills CLI) | Cloud VMs / Background  | Kernel cgroups v2/PSI  |
| Memory Reclamation        | OOM Killer triggers   | Reserved static VRAM    | Zero-copy mmap eviction|
| Security & Authority      | Root / User sudo      | Cloud-managed telemetry | Deterministic Broker   |
| Desktop Aesthetic         | Varied themes         | Consumer glass/blur     | Minimal Dark Graphite  |
| Privacy & Offline Use     | Manual local models   | Internet-dependent      | Fully Local & Offline  |
+---------------------------+-----------------------+-------------------------+------------------------+
```

### The 5 Axiom Differentiators:
1. **AI Real-Time UI Auto-Scanning:** Instead of battery-draining continuous pixel OCR, the AI reads live application states, window topologies, and widget semantics directly from Wayland and AT-SPI2 accessibility trees.
2. **AI-First / AI-Owned Runtimes:** The AI has its own dedicated headless PTY controller and isolated CoW scratchpad. It never interrupts the human user's interactive terminal or litters their repository working tree.
3. **The Desktop MCP Bus:** Any application exporting `org.axiom.Actionable1` automatically grants capabilities to all authorized AI agents. No separate plugin development required.
4. **Zero-Idle-Cost AI Runtime:** Through `cgroup.freeze` and `posix_madvise(DONTNEED)`, models sit in memory with zero CPU utilization and are reclaimed by the kernel page cache instantaneously when memory pressure rises.
5. **Deterministic Security Brokerage:** Language models never execute shell commands or file operations directly. All operations are emitted as typed JSON action proposals evaluated by a dedicated-UID broker enforcing Landlock boundaries, taint tracking, and user consent.

---

## 7. Technical Architecture: Communication & Workflow

### End-to-End Autonomous Workflow: Terminal Build Failure to Verified Fix

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant Term as Human Terminal (Foot)
    participant Bus as D-Bus (ActionService)
    participant Asst as assistantd (L0 Router)
    participant Broker as Security Broker (ADR-023)
    participant Agent as Lane 1 Agent (Goose / Pair)
    participant AIPTY as AI-Owned Terminal (Headless PTY)
    participant AICoW as AI-Owned Workspace (CoW Scratchpad)
    participant IDE as Axiom IDE (Zed)

    User->>Term: cargo build (exits with error 101)
    Term->>Bus: Emit CommandFailed(cmd, exit_code, stderr, CWD)
    Bus->>Asst: Notify failure event
    Asst->>Asst: Auto-scans active UI & classifies error via L0 Router
    Asst-->>User: Notification: "Build failed: undefined struct member. Investigate with Pair?"
    User->>Asst: Clicks "Investigate"
    Asst->>Broker: Request Agent Session Grant (Scope: Project Root)
    Broker-->>Asst: Issue Ephemeral Execution Token
    Asst->>Agent: Launch sandboxed agent in Bubblewrap + Landlock jail
    Agent->>AICoW: Create isolated CoW workspace snapshot (jj new / Btrfs)
    Agent->>IDE: Read AST syntax tree via MCP (axiom_ide_get_ast)
    IDE-->>Agent: Return AST node definitions
    Agent->>AICoW: Apply test patch in isolated scratchpad
    Agent->>AIPTY: Execute cargo test inside AI-Owned PTY
    AIPTY-->>Agent: Streams parsed stdout/stderr (Tests Pass)
    Agent->>Broker: Propose Action: ApplyVerifiedPatch(file, diff)
    Broker->>Broker: Check Landlock boundaries & taint state (Valid)
    Broker-->>User: Present Diff Preview Card in Shell
    User->>Broker: Approve
    Broker->>IDE: Execute Actionable1: ApplyPatch to human project
    IDE-->>Broker: Patch applied successfully
    Asst-->>User: "Fix verified in AI sandbox and merged into your project."
```

---

## 8. Build vs. Integrate vs. Fork Matrix

| Subsystem | Component | Strategy | Implementation Plan |
|---|---|---|---|
| **Shell & Session** | Axiom Shell | **BUILD** | Dark graphite desktop, semantic tokens (`Theme.qml`), minimal chrome in Qt6/QML. |
| **UI Auto-Scanning**| Semantic UI Scanner | **BUILD** | Ingests Wayland toplevel metadata and AT-SPI2 accessibility trees into structured context. |
| **AI Terminal** | AI-Owned Terminal | **BUILD PTY CONTROLLER** | Headless PTY manager with ANSI normalization, stream multiplexing, and watchdog. |
| **AI Filesystem** | AI-Owned Workspace | **BUILD COW STAGING** | Ephemeral scratchpad manager backed by Btrfs subvolumes / Jujutsu branches. |
| **Compositor (Now)**| Labwc / Hyprland | **INTEGRATE** | Temporary harnesses for bring-up without delaying the release (ADR-016). |
| **Compositor (Future)**| Axiom Compositor | **BUILD ON SMITHAY** | Long-term compositor ownership (Phase 8/14) in pure Rust using Smithay. |
| **IDE** | Axiom IDE | **DISTRIBUTE ZED** | Downstream packaging of Zed with an Axiom ACP/MCP desktop crate. |
| **Browser** | Axiom Browser | **BUILD SHELL / EMBED CORE** | Build QML browser window with Axiom theme; embed upstream `qt6-webengine`. Expose CDP. |
| **Human Terminal** | Axiom Terminal | **INTEGRATE FOOT** | Foot in client-server mode (`foot --server`) — ALREADY IMPLEMENTED. |
| **Human Files** | Axiom Files | **BUILD QML APP** | Native Qt6/QML desktop file manager — ALREADY IMPLEMENTED. |
| **AI Inference** | Local Runtime | **INTEGRATE LIBLLAMA** | Embed `libllama.so` into C++20 `assistantd` daemon. Native mmap, Vulkan, and AVX-512. |
| **AI Orchestration** | Lane 1 Agent Engine | **FORK GOOSE-CORE** | Fork Block’s `goose-core` (Rust/Apache-2.0). Strip cloud telemetry; wire to `assistantd`. |
| **Vector Search** | SQLite Vector Engine | **INTEGRATE SQLITE-VEC**| Load `sqlite-vec` extension directly into local SQLite `index.db`. Zero external DB servers. |
| **VCS Tooling** | Agent Version Control | **INTEGRATE JUJUTSU** | Integrate `jj` CLI for isolated CoW working copies during multi-agent sessions. |
| **Sandboxing** | Container Jail | **INTEGRATE BUBBLEWRAP**| Use `bwrap` for unprivileged user namespaces and mount isolation (ADR-032). |
| **Filesystem Safety** | Path Containment | **INTEGRATE LANDLOCK** | Use `rust-landlock` in all Axiom daemons for in-process semantic path restrictions. |
| **Secret Management** | Key Storage | **INTEGRATE SYSTEMD-CREDS**| Use `systemd-creds` to seal API tokens with TPM2 hardware encryption. |
| **Network Isolation** | User Networking | **INTEGRATE PASTA** | Use `pasta` for rootless, unprivileged network namespaces. |

---

## 9. The Kill List

1. **KILL: Glassmorphism & Ornamental Blur:**
   - *Reason:* Violates Axiom's core design philosophy ([DESIGN.md](../docs/DESIGN.md)). Consumes GPU shading resources and causes compositor frame drops on integrated GPUs without adding developer utility.
2. **KILL: Hijacking the Human Terminal or Human File Manager:**
   - *Reason:* Agents must never type into the user's interactive shell or lock human working trees. The AI must own its own headless PTY and isolated CoW workspace.
3. **KILL: Continuous Screen Capture & OCR Surveillance (Recall / Rewind clone):**
   - *Reason:* 20–30% constant CPU usage, rapid battery drain, memory thrashing, and an unacceptable security vulnerability storing cleartext credentials. Replaced by AT-SPI2 and Wayland semantic auto-scanning.
4. **KILL: Layer-by-Layer NVMe Model Offloading (AirLLM-style for desktop):**
   - *Reason:* Autoregressive token generation requires reading all weights for every token. At 5 GB/s PCIe speeds, generating tokens at 0.5–1.1 TPS saturates the bus and destroys SSD write endurance.
5. **KILL: Building a Web Browser Engine from Scratch (or forking Chromium):**
   - *Reason:* 35M+ lines of code and hundreds of engineers required to keep up with web standards and weekly CVE patches.
6. **KILL: Building a Code Editor from Scratch in Qt/C++:**
   - *Reason:* 15–25 person-years of effort to duplicate what Zed and Tree-sitter already provide with lower performance.
7. **KILL: Heavy Python-based Inference Servers (vLLM, TGI, LocalAI):**
   - *Reason:* Excessive idle memory (>1.2 GB RAM), multi-gigabyte dependency trees, and slow startup times unsuited for personal computers.
8. **KILL: SUID-Root Sandboxing Utilities (Firejail):**
   - *Reason:* Long, severe history of privilege escalation CVEs. Axiom strictly enforces unprivileged Bubblewrap and kernel Landlock boundaries.
9. **KILL: External Standalone Database Daemons (PostgreSQL, Milvus, Qdrant):**
   - *Reason:* Violates Axiom’s architectural principle against running permanent server daemons. Vector search belongs inside SQLite via `sqlite-vec`.

---

## 10. Phased Implementation Roadmap

Aligned with Axiom's master roadmap in [PHASES.md](../docs/PHASES.md):

```
                                  [ IMPLEMENTATION TIMELINE ]

   Track 1: Release Distro (CURRENT)
   +---------------------------------------------------------------------------------+
   | Phase 7: Packages & Rollback  ->  Phase UI-M0 to M6: Dark Graphite Shell & Apps |
   | Phase 8: Daily-Driver Polish  ->  Phase 9: Dev Edition  ->  Phase 10: Hardware  |
   | Phase 13: Signed Release ISO (NO AI DEPENDENCIES BLOCKING RELEASE)              |
   +---------------------------------------------------------------------------------+
                                           |
                                           v
   Track 2: Phase D - Differentiators & Seams (Q1 2027)
   +---------------------------------------------------------------------------------+
   | Implement Seams S10 - S17 in ActionService (D-Bus Actionable1 interface)        |
   | Build AI UI Auto-Scanner (Wayland toplevel + AT-SPI2 accessibility reader)       |
   | Command Palette (Super+Alt+Space) & Ephemeral Capture Tool (Phase D4)           |
   | Integrate sqlite-vec extension into local SQLite index.db                       |
   +---------------------------------------------------------------------------------+
                                           |
                                           v
   Track 2: Phase 11 - Advanced Security Layer (Q2 2027)
   +---------------------------------------------------------------------------------+
   | Dedicated-UID Security Broker implementation (ADR-023)                          |
   | Landlock LSM in-process containment + Bubblewrap sandbox jail runner            |
   | Deterministic Taint Tracking Engine & TPM2 systemd-creds secret management      |
   +---------------------------------------------------------------------------------+
                                           |
                                           v
   Track 2: Phase 12a - AI-Native Layer MVP: "The Developer Pair" (Q3 2027)
   +---------------------------------------------------------------------------------+
   | assistantd daemon with 4-tier lifecycle scheduler & libllama.so C++20 engine   |
   | AI-Owned Terminal (headless PTY controller, ANSI parser, watchdog)             |
   | AI-Owned Workspace (ephemeral scratchpad & CoW Jujutsu/Btrfs staging)         |
   | Downstream Zed IDE packaging with Axiom ACP/MCP crate                          |
   | Axiom Browser shell (QML + QtWebEngine + CDP socket)                           |
   | axiom-desktop-mcp D-Bus bridge                                                 |
   +---------------------------------------------------------------------------------+
                                           |
                                           v
   Track 2: Phase 12b - Team Mode & Runtime Optimization (Q4 2027)
   +---------------------------------------------------------------------------------+
   | Speculative Decoding (EAGLE-2/3 & LayerSkip integration)                        |
   | KIVI 2-bit asymmetric KV cache quantization                                     |
   | Multi-session agent workspaces with Jujutsu (jj)                                |
   | Curated lesson promotion & sandbox-verified routine learning                    |
   +---------------------------------------------------------------------------------+
                                           |
                                           v
   Future / Long-Term: Phase 14+ (2028+)
   +---------------------------------------------------------------------------------+
   | Long-term Smithay-based Axiom native Wayland compositor                         |
   | Hardware NPU offloading (Intel NPU / AMD XDNA via ONNX Runtime / OpenVINO)      |
   | Full local multi-modal vision and speech interaction                            |
   +---------------------------------------------------------------------------------+
```

---

## 11. Final Success & Verification Checklist

- [x] **Desktop Identity Alignment:** Glassmorphism and decorative blur completely eliminated; aligned with Axiom's canonical dark graphite and warm orange design tokens ([DESKTOP_DESIGN.md](../docs/DESKTOP_DESIGN.md)).
- [x] **AI Real-Time UI Auto-Scanning:** Defined non-invasive, structural UI scanning via Wayland protocols and AT-SPI2 accessibility trees.
- [x] **AI-Owned Terminal & Filesystem:** Explicitly differentiated from human-facing desktop apps. The AI operates in its own headless PTY controller and isolated CoW scratchpad.
- [x] **Technical Feasibility:** Model splitting and NVMe layer streaming mathematically evaluated and debunked; OS-level scheduling validated.
- [x] **Hardware Realism:** Explicit model configurations defined for 4 GB, 8 GB, 16 GB, and 32 GB tiers.
- [x] **Verified Open-Source Foundation:** 20 core open-source projects profiled with verified licenses.
- [x] **Actionable Phasing:** Mapped cleanly into Axiom’s roadmap without blocking the active Track 1 distribution release.
