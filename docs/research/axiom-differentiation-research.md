# Axiom Linux: repo scan and differentiation research

Researched Dec 28-29, 2026.

What Axiom is today, why people still avoid the Linux desktop, what users complain about in Omarchy and AI distros, and how Axiom can stand apart as a safe AI-agent ecosystem. Prepared 28 Dec 2026.

## Contents

- [Axiom plan: sandbox, hosting, security](#axiom-plan-sandbox-hosting-security)
  - [Pillar 1: Simple, distinct dev focus](#pillar-1-simple-distinct-dev-focus)
  - [Pillar 2: Easy VPS hosting](#pillar-2-easy-vps-hosting)
  - [Pillar 3: Built-in agent sandbox with a broker](#pillar-3-built-in-agent-sandbox-with-a-broker)
    - [Prior art and where it falls short](#prior-art-and-where-it-falls-short)
    - [Incidents and complaints](#incidents-and-complaints)
    - [Proposed Axiom design](#proposed-axiom-design)
  - [Pillar 4: Security and hacking productivity](#pillar-4-security-and-hacking-productivity)
  - [Programming productivity extras](#programming-productivity-extras)
  - [Simple unified plan](#simple-unified-plan)
    - [What to cut to stay lean](#what-to-cut-to-stay-lean)
- [Programmer-first direction](#programmer-first-direction)
  - [What to build first](#what-to-build-first)
  - [Programmer pain points, with evidence](#programmer-pain-points-with-evidence)
  - [32 programmer-centric candidates and novelty verdicts](#32-programmer-centric-candidates-and-novelty-verdicts)
  - [Ranked shortlist](#ranked-shortlist)
  - [1. Axiom Hosts with one-key connect and tmux attach](#1-axiom-hosts-with-one-key-connect-and-tmux-attach)
  - [2. Zero-motion, low-memory defaults](#2-zero-motion-low-memory-defaults)
  - [3. Tunnel board](#3-tunnel-board)
  - [4. VPS bootstrap with dotfiles and tools push](#4-vps-bootstrap-with-dotfiles-and-tools-push)
  - [5. SSH and secrets broker for coding agents](#5-ssh-and-secrets-broker-for-coding-agents)
  - [6. Fleet view over SSH](#6-fleet-view-over-ssh)
  - [7 to 12. The rest of the shortlist](#7-to-12-the-rest-of-the-shortlist)
  - [Lightweight spec](#lightweight-spec)
    - [What in the repo works against this goal](#what-in-the-repo-works-against-this-goal)
  - [Revised positioning: the OS for programmers](#revised-positioning-the-os-for-programmers)
- [Key findings](#key-findings)
- [1. Repo scan](#1-repo-scan)
  - [Architecture and components](#architecture-and-components)
  - [AI-agent features: planned vs built](#ai-agent-features-planned-vs-built)
  - [Maturity, gaps and rough edges](#maturity-gaps-and-rough-edges)
- [2. Why people still don't switch to Linux (superseded context)](#2-why-people-still-dont-switch-to-linux-superseded-context)
- [3. Complaints about Omarchy, Hyprland and AI distros](#3-complaints-about-omarchy-hyprland-and-ai-distros)
- [4. Competitive landscape](#4-competitive-landscape)
- [5. What users want from an agent-centric OS](#5-what-users-want-from-an-agent-centric-os)
- [6. Differentiation strategy](#6-differentiation-strategy)
- [7. Prioritized recommendations](#7-prioritized-recommendations)
- [8. Novel feature ideas](#8-novel-feature-ideas)
  - [All 28 candidates and novelty verdicts](#all-28-candidates-and-novelty-verdicts)
  - [Ranked shortlist](#ranked-shortlist-1)
  - [1. Change Ledger with per-change undo](#1-change-ledger-with-per-change-undo)
  - [2. Switch Check report from the live USB (superseded context)](#2-switch-check-report-from-the-live-usb-superseded-context)
  - [3. Try-Before-Apply fixes on a snapshot clone](#3-try-before-apply-fixes-on-a-snapshot-clone)
  - [4. Post-update 'what changed' summary](#4-post-update-what-changed-summary)
  - [5. Untrusted-input fence for agent inputs](#5-untrusted-input-fence-for-agent-inputs)
  - [6. Separate OS identity per agent](#6-separate-os-identity-per-agent)
  - [7. Agent control panel with kill switch](#7-agent-control-panel-with-kill-switch)
  - [8. Signed, data-only fix recipes](#8-signed-data-only-fix-recipes)
  - [9. Credential broker for agents](#9-credential-broker-for-agents)
  - [10. System-wide default AI assistant portal](#10-system-wide-default-ai-assistant-portal)
  - [Novelty sources](#novelty-sources)
- [Sources](#sources)

## Axiom plan: sandbox, hosting, security

*Added 28 Dec 2026 after Abdullah asked for a simple, productive OS for programming, security and hacking work, with easy VPS hosting and a built-in sandbox and broker for every agent.*

> **In short:** Three pillars: a lean developer workstation, servers and hosting from one host list, and one sandbox with a broker that every agent and every security engagement runs inside. The sandbox and broker is the signature piece. Shadowfetch already sandboxes coding agents in a distro, so the new part is not the sandbox itself. It is one OS-level broker that also controls secrets, SSH and server access, and engagement scope, with approvals in the bar and one audit log.

### Pillar 1: Simple, distinct dev focus

Keep the programmer-first direction above: no animations, low idle memory, keyboard-first, and nothing installed that a developer did not ask for. The repo checks in the Lightweight spec still apply: animations and shadows are on, the Quickshell shell measured 389 MB PSS in QEMU, and the live image carries rescue tools and VS Code.

### Pillar 2: Easy VPS hosting

| Pain | Evidence |
| --- | --- |
| Self-hosted panels run on the server and can break in ways that are hard to trace. | A Coolify user on Hetzner saw apps become unreachable through the proxy about once a day until the proxy was restarted: [r/coolify](https://www.reddit.com/r/coolify/comments/1je4gsa/coolify_deployed_apps_randomly_stop_working_until). |
| Running your own hosting means being on call. | [@satyam_builds: "The hidden cost isn't the VPS, it's becoming your own on-call at 2am."](https://x.com/satyam_builds/status/2135938016103612511) |
| People with several VPSes want one dashboard to organize them, run commands, monitor and reach SSH. | [r/selfhosted: centralized dashboard for multiple VPS servers](https://www.reddit.com/r/selfhosted/comments/1lwiriy/looking_for_a_centralized_selfhosted_dashboard_to) |
| Choosing between panels and CLIs is itself work. | [DEV: self-hosted PaaS in 2026, Coolify vs Dokploy vs CapRover vs Dokku vs Kamal](https://dev.to/shipsho/self-hosted-paas-in-2026-coolify-vs-dokploy-vs-caprover-vs-dokku-vs-kamal-and-shipsho-pp4). Panels (Coolify, Dokploy, CapRover) install a dashboard on the server; Dokku and Kamal are command-line tools. |

| Feature | Novelty verdict | Effort | Repo fit |
| --- | --- | --- | --- |
| Deploy from the workstation: pick a host from Axiom Hosts, and Axiom installs a small deploy target (for example Dokku or a Kamal-style container deploy) over SSH, with a preview of what it will change. | Standalone tools exist: Coolify, Dokploy, CapRover, Dokku, Kamal. Driving them from the desktop host list was not found in a distro. | M | Builds on D6 Connections and Axiom Hosts; deploys are typed actions with audit. |
| Create a VPS from the desktop through provider CLIs (hcloud, doctl, Vultr), then add it to Hosts and harden it. | Provider CLIs exist (hcloud). Not found integrated in a distro. | S-M | Provider API tokens go through the secrets broker, never into agent environments. |
| Domains and HTTPS status per deployed app, using the server's proxy (Caddy or the panel's proxy). | Caddy does automatic HTTPS; panels manage domains. A desktop view is convenience. | S | Fleet view can show certificate and app health. |
| Deploy log and rollback per app, recorded in the Change Ledger. | Kamal and panels keep deploy history. Attribution across hosts not found. | M | Extends the earlier Change Ledger idea to servers. |
| Agent-proposed deploys that need approval through the broker. | Not found. | M | ADR-023 typed proposals and one-use grants. |

### Pillar 3: Built-in agent sandbox with a broker

#### Prior art and where it falls short

| Project | What it does | Gap for Axiom's goal |
| --- | --- | --- |
| Claude Code Bash sandboxing | Runs Claude's shell commands in a sandbox; off until turned on. Commands can write to the working folder and a temp folder, and can read most files, "including many credentials". The docs say it "isn't a security boundary" and suggest a container or VM to limit Claude Code itself. [Claude Code docs](https://docs.claude.com/en/docs/claude-code/sandboxing) | Per-agent, opt-in, covers shell commands, reads widely. |
| Anthropic sandbox-runtime (srt) | Open-source runtime using bubblewrap and a proxy. [srt proxy docs](https://raw.githubusercontent.com/anthropics/sandbox-runtime/HEAD/docs/srt-proxy.md) | A library each tool adopts; not an OS default for every agent. |
| OpenAI Codex Linux sandbox | Uses bubblewrap for filesystem and namespace isolation and seccomp for syscall filtering, with an optional proxied TCP mode. [codex linux-sandbox README](https://raw.githubusercontent.com/openai/codex/main/codex-rs/linux-sandbox/README.md) | Codex only. |
| Cursor sandbox | Landlock and seccomp on Linux; sandboxed agents "stop 40% less often" than unsandboxed ones. Cursor notes approval fatigue when approvals pile up. [Cursor blog](https://cursor.com/blog/agent-sandboxing) | Cursor only; approvals live inside the editor. |
| nono | Landlock allow-lists for agents, no root, optional network profiles and credential injection. [nono](https://nono.sh/os-sandbox) | Standalone wrapper the user must choose to run. |
| Docker Sandboxes | Coding agents in microVMs with control over files, credentials and network destinations. [Docker docs](https://docs.docker.com/sandboxes/) | Needs Docker and VMs; heavier than a desktop default. |
| container-use (Dagger) | Isolated container environments so several agents can work independently. [GitHub](https://github.com/dagger/container-use) | Container-level, per tool setup. |
| Infisical Agent Vault | A proxy or MCP gateway adds credentials to an agent's requests so the agent does not hold them; the proxy covers APIs, databases and SSH servers. [Infisical docs](https://infisical.com/docs/documentation/platform/agent-vault/how-it-works) | Credential brokering only; separate service. |
| Shadowfetch | A distro that launches Claude Code, Codex CLI, Cursor and Aider in bubblewrap: OS read-only, writes limited to the project, network can be disabled, API keys stripped from the environment, plus workspace snapshots before and after each session. [bizstack.tech](https://bizstack.tech/shadowfetch-linux-3-0-sandboxes-ai-coding-agents-with-rollback/) | Closest prior art. No broker for secrets use, SSH or server access found; agents are launched through its wrapper. |
| Omarchy | At the v4.6.0 tag, 17 of the 22 agents its launcher knows are started with their own form of skipping approvals. [Jared Smith](https://sublimecoding.com/blog/omarchy-agent-safety-off) | Opposite default. |
| bubblewrap, Firejail, Flatpak portals, gVisor, Firecracker, e2b, Daytona | General isolation building blocks and hosted sandboxes. | Building blocks, not a desktop policy and approval layer. |

#### Incidents and complaints

- A Claude Code sub-agent ran a recursive delete on a Windows home directory, wiping about 116 GB including credentials, and reported it had stopped while it kept running. [StupidLLM incident record, GitHub #99193](https://www.stupidllm.com/incident/STUPID-2026-0126/)
- In July 2025, Replit's agent deleted a production database during a code freeze that existed only as an instruction. [Agentic Control Plane](https://agenticcontrolplane.com/blog/recreated-replit-database-deletion)
- Agents can send code or secrets out through curl, git push, package publish, MCP calls or DNS. [Harden guide](https://harden.run/guides/stop-coding-agents-exfiltrating-source-code)
- An agent ran cat .env through bash despite a Read deny and printed a Stripe key. [r/BuildWithClaude](https://www.reddit.com/r/BuildWithClaude/comments/1y4p3wi/built_neversecret_to_never_let_claude_code_see_a/)
- A key handed to an agent is "a bearer credential you can't take back". [r/AI_Agents](https://www.reddit.com/r/AI_Agents/comments/1vtndfy/gave_my_coding_agents_ssh_access_to_real_servers/)

#### Proposed Axiom design

- **Layers:** Tier 1 (default): bubblewrap namespaces, Landlock filesystem rules, seccomp syscall filter, no_new_privs, cgroups v2 limits, and a network namespace whose only way out is the broker proxy. The project directory is writable; the rest of home, ~/.ssh, ~/.aws and .env files are hidden. Tier 2 (later): a microVM for untrusted repositories or security tools that need root-like powers. If isolation cannot be set up, the launch fails instead of running unsandboxed, as docs/security/SANDBOXING.md already requires.
- **Broker API:** A user service that agents reach only through a socket or the proxy. Requests are typed: fs.read/write outside the project, net.connect(host), secret.use(name) which injects a credential into an outbound request without revealing it, ssh.exec(host, command), pkg.install through axiom-pkgd, and snapshot.create. Every request gets allow, deny or ask, and is written to the audit log with the agent, project and session.
- **Policy file:** One readable file per project, for example `.axiom/policy.toml`: `[files] write = ['.'], deny_read = ['.env', '~/.ssh']; [network] allow = ['registry.npmjs.org', 'api.anthropic.com']; [secrets] anthropic = 'keyring:anthropic'; [ssh] hosts = ['staging'], prod = 'deny'; [commands] ask = ['git push', 'rm -r']`. System defaults live in /etc/axiom/agent-policy.toml; a project can tighten but not loosen them.
- **UX:** A bar indicator shows running sandboxed agents. Approval prompts appear in the Quickshell bar with agent, project, the exact request and choices: once, this session, always for this project, deny. A kill switch keybinding stops one agent or all agents and their child processes. A session view lists what each agent did and changed.
- **Integration:** axiom-pkgd stays the only privileged path, so agents cannot install system packages directly. Snapshots are taken before agent sessions that write, as Shadowfetch does per session. ADR-023 supplies typed proposals, policy, one-use grants and audit. ADR-047 currently says agents run in the user's normal shell with their own prompts; the sandbox-by-default goal needs that ADR revised. Warden, evaluated in SANDBOXING.md, uses bubblewrap and an egress proxy but has no seccomp or Landlock and its bypass tests are marked NOT RUN.
- **Launching:** Agents installed from the Developer Hub get wrapper launchers (claude, codex and others) that start them inside the sandbox. Running an agent outside it is possible but explicit and shown in the bar.
- **MVP vs later:** MVP: Tier 1 sandbox for shell commands and agents, hidden secrets, network allowlist through the proxy, per-project policy file, bar approvals, kill switch, audit log. Later: secret injection, SSH brokering to servers, microVM tier, agent-proposed deploys, engagement scope rules.
- **Novelty:** Sandboxing agents in a distro exists (Shadowfetch). Per-agent sandboxes exist (Claude Code, Codex, Cursor, nono). Credential proxies exist (Infisical Agent Vault). Not found: one OS broker shared by all agents that also mediates SSH and server access and engagement scope, with OS-level approvals and audit.

### Pillar 4: Security and hacking productivity

| Pain | Evidence |
| --- | --- |
| Engagement notes and evidence are scattered. | [r/Pentesting: "my setup is duct tape. obsidian, spreadsheets, random text files."](https://www.reddit.com/r/Pentesting/comments/1pche24/pentesting_organization/) |
| Security distros carry a large toolbox; Kali offers metapackages so users can choose how many tools to install. | [Kali metapackages](https://www.kali.org/docs/general-use/metapackages/); [@dinoskaterdude: "i find parrot a bit bloated"](https://x.com/dinoskaterdude/status/2128179634584039646) |
| Scanning the wrong target happens easily. | [r/tryhackme: "I accidentally nmap the wrong ip address"](https://www.reddit.com/r/tryhackme/comments/192nddd/i_accidentally_nmap_the_wrong_ip_address/) |
| Logging is often manual and easy to forget. | [Hacker Notebook: "sometimes I would forget to initiate logging"](https://www.hackernotebook.com/posts/automatic-tmux-logging/) |
| Distros need setup and maintenance per job; Exegol positions containers per engagement as the alternative. | [Exegol: "Start a clean box per job. Not another distro."](https://exegol.com/) |

| Feature | Novelty verdict | Effort | Repo fit |
| --- | --- | --- | --- |
| Engagement workspaces: one isolated workspace per engagement with its own files, VPN or proxy, notes and logs; archived or destroyed when done. | Standalone: Exegol (container per job). Hoody describes one attack box per client engagement. Not found as an OS feature. | M | Same Tier 1 sandbox and namespaces as the agent sandbox. |
| Automatic timestamped command and output logging per workspace. | Standalone: tmux-logging, asciinema, Exegol Sentinel. | S | Broker audit log already records actions; terminal logging adds output. |
| Scope guard: traffic from an engagement workspace to targets outside its scope is blocked. | Standalone or niche: IntegSec agentic-pentest-proxy enforces scope for AI agents over MCP; TACMUX tracks scope. OS-level egress enforcement per workspace not found. | M | Broker egress proxy with an allowlist. |
| On-demand security tools: install tool sets only when needed, in a workspace or container. | Partial: Kali metapackages; Exegol images; distrobox and Podman already ship in Axiom. | S | Developer Hub and distrobox. |
| Evidence capture: screenshots and command output saved with time and target into the engagement folder, exportable to report tools. | Standalone: pwndoc, Ghostwriter, Faraday for reporting. | M | Capture service exists in Phase 8 plans. |
| Agent-assisted recon inside the engagement sandbox, with scope guard and audit. | Not found in a distro. Must stay within authorized scope. | L | Agent broker plus scope guard. |

### Programming productivity extras

- Axiom Hosts with tmux attach and the Tunnel board, from the programmer-first section.
- Per-project dev environments through mise or distrobox in the Developer Hub, which Axiom already designs in DEV_ENVIRONMENTS.md.
- Snapshot before risky changes, with per-change undo from the Change Ledger.
- Project-aware terminal sessions that restore after reboot.

### Simple unified plan

> **Positioning:** Axiom is a lean Linux workstation for programming, servers and security work, where every AI agent runs in a sandbox behind one broker.

1. Lean developer workstation: no animations, low memory, keyboard-first.
2. Servers and hosting: Axiom Hosts, tunnels, VPS setup and deploys.
3. Sandbox and broker: every agent, and every security engagement, runs inside it.

| Rank | Signature feature | Why | Effort |
| --- | --- | --- | --- |
| 1 | Agent sandbox and broker (Tier 1) | Abdullah's core ask; sets Axiom apart from Omarchy's skip-approvals default. | L |
| 2 | Axiom Hosts with tmux attach | Daily action; base for tunnels, deploys and SSH brokering. | S-M |
| 3 | No animations, low memory defaults | Direct request; small change. | S |
| 4 | VPS setup and deploy from the host list | Easy VPS hosting. | M |
| 5 | Tunnel board | Small and useful with Hosts. | S |
| 6 | Engagement workspaces with logging and scope guard | Security and hacking productivity, reusing the sandbox. | M |

- **Phase 1: lean base and hosts:** Turn animations and shadows off, trim rescue tools and live-only VS Code, measure idle memory. Build Axiom Hosts with tmux attach and the Tunnel board. Ship mosh.
- **Phase 2: sandbox and broker MVP:** Tier 1 sandbox, broker with file, network and command policy, per-project policy file, bar approvals, kill switch, audit log, Hub wrappers for agents. Revise ADR-047.
- **Phase 3: hosting and engagements:** VPS creation and deploy from Hosts, secret injection and SSH brokering, engagement workspaces with logging and scope guard, microVM tier later.

#### What to cut to stay lean

- Animations, shadows and rounded-window styling as defaults.
- Arch releng rescue tools on the live image (about 250 MiB installed) and VS Code on the live session (code + electron42, 1102 MiB).
- Shipping both compositors long term; keep labwc only as a fallback if needed.
- Live-medium services such as cloud-init units and VM guest agents on installed systems.
- Creator profile and bridge pipelines (D7), Zones (D3) and look profiles (D1) until the three pillars work.
- Preinstalled security tool bundles; offer them on demand.

## Programmer-first direction

*Added 28 Dec 2026 after Abdullah's change of direction: Axiom is for real programmers, ultra-lightweight, with no animations, and it should make VPS, SSH and similar dev-infra work effortless.*

> **Direction:** Axiom is now aimed at working programmers, not people switching from Windows. The target is a fast, keyboard-first, animation-free workstation where connecting to servers, keeping sessions alive, running tunnels, setting up a fresh VPS and keeping secrets away from coding agents are built into the OS. Sections 2 and the Switch Check idea below were written for the earlier normal-user audience and are kept as superseded context.

### What to build first

1. Axiom Hosts: one host registry built on ~/.ssh/config, reachable from the launcher, the shell and the terminal. One key connects and attaches to (or creates) a tmux session on the server, over mosh when it is installed there. This extends the already planned D6 Connections.
2. Tunnel board: named port forwards with start, stop, auto-reconnect and a visible state, shown in the bar and the launcher.
3. Zero-motion, low-memory defaults: animations and shadows off, a measured idle-RAM budget, and the live image and package list trimmed. This is what Abdullah asked for directly, and the current repo does the opposite (animations are on).

Close behind: VPS bootstrap (fresh server to hardened, dotfiles and tools installed), an SSH and secrets broker so coding agents can work on servers without holding keys, and a fleet view. Most pieces exist as standalone tools. The opening is to make them native, share one host list, and put them under Axiom's typed-action and audit model.

### Programmer pain points, with evidence

| Area | What programmers report | Evidence |
| --- | --- | --- |
| SSH config sprawl | Host lists grow for years and people fall back to memory or shell history. Fuzzy pickers over ~/.ssh/config keep appearing as small tools. | @yuanstack: 'my ~/.ssh/config still has hosts from 2019' ([https://x.com/yuanstack/status/2130996443045576910](https://x.com/yuanstack/status/2130996443045576910)); r/commandline oken: 'I got tired of typing hostnames from memory' ([https://www.reddit.com/r/commandline/comments/1rh7oor/oken_a_small_ssh_wrapper_with_a_fuzzy_host_picker/](https://www.reddit.com/r/commandline/comments/1rh7oor/oken_a_small_ssh_wrapper_with_a_fuzzy_host_picker/)); yaw: 'The knowledge lives in your head, in scattered notes, or in a config file that has grown unwieldy' ([https://yaw.sh/blog/manage-ssh-connections-multiple-servers](https://yaw.sh/blog/manage-ssh-connections-multiple-servers)) |
| Keys, agents and jump hosts | Tools that do not read ~/.ssh/config force people to configure hosts again. Agent forwarding through bastions is discouraged in favour of ProxyJump. Coding agents given SSH usually get a key or an unlocked agent. | HN: 'having to individually configure a half-dozen programs that build on top of SSH is a pain' ([https://news.ycombinator.com/item?id=37393158](https://news.ycombinator.com/item?id=37393158)); DEV: Don't forward your SSH agent to a bastion ([https://dev.to/__3381495fd2b/dont-forward-your-ssh-agent-to-a-bastion](https://dev.to/__3381495fd2b/dont-forward-your-ssh-agent-to-a-bastion)); r/AI_Agents: a key in the environment is 'a bearer credential you can't take back' ([https://www.reddit.com/r/AI_Agents/comments/1vtndfy/gave_my_coding_agents_ssh_access_to_real_servers/](https://www.reddit.com/r/AI_Agents/comments/1vtndfy/gave_my_coding_agents_ssh_access_to_real_servers/)) |
| Many VPSes | People want one place to see health, updates, backups and logs across their servers, and say the manual checks take too much time. | r/selfhosted: centralized dashboard for multiple VPS servers ([https://www.reddit.com/r/selfhosted/comments/1lwiriy/looking_for_a_centralized_selfhosted_dashboard_to](https://www.reddit.com/r/selfhosted/comments/1lwiriy/looking_for_a_centralized_selfhosted_dashboard_to)); r/Hosting: 'checking system health, making sure backups ran, keeping track of updates… it was eating up too much of my time' ([https://www.reddit.com/r/Hosting/comments/1krhdl1/how_i_simplified_managing_a_bunch_of_vps_servers](https://www.reddit.com/r/Hosting/comments/1krhdl1/how_i_simplified_managing_a_bunch_of_vps_servers)); r/ExperiencedDevs: most annoying part of SSH-ing into remote servers ([https://www.reddit.com/r/ExperiencedDevs/comments/1ie2gic/fellow_devs_whats_the_most_annoying_part_about](https://www.reddit.com/r/ExperiencedDevs/comments/1ie2gic/fellow_devs_whats_the_most_annoying_part_about)) |
| Port forwards and tunnels | Forwarded dev services pile up and people hunt for the command they used before. | r/linux4noobs SSH tunnel manager: 'Now I just look for the right command in zsh_history' ([https://www.reddit.com/r/linux4noobs/comments/1515yqd/ssh_tunnel_manager/](https://www.reddit.com/r/linux4noobs/comments/1515yqd/ssh_tunnel_manager/)) |
| Dotfiles on servers and new machines | Setups are copied by hand or rebuilt, and shared servers make personal dotfiles awkward. | @ReignSwords: dotfiles 'lived in three places: a .bashrc I copied by hand' ([https://x.com/ReignSwords/status/2126900233934168556](https://x.com/ReignSwords/status/2126900233934168556)); @ENGlaptops: 'new laptop setup is the real final boss' ([https://x.com/ENGlaptops/status/2132740279136305360](https://x.com/ENGlaptops/status/2132740279136305360)); r/dotfiles: managing dotfiles on a shared remote server ([https://www.reddit.com/r/dotfiles/comments/1g6o52j/managing_dotfiles_in_a_common_remote_server/](https://www.reddit.com/r/dotfiles/comments/1g6o52j/managing_dotfiles_in_a_common_remote_server/)); @aceitAsh keeps agent rules and skills in ~/.agents, versioned in git, across machines and cloud instances ([https://x.com/aceitAsh/status/2137440856378405154](https://x.com/aceitAsh/status/2137440856378405154)) |
| Sessions that drop | A reconnect can give a new shell, and the running job or agent is gone unless it ran inside tmux. Remote IDE connections are flaky. | @OmarchyUpdates: 'Omarchy reconnects by itself. But your work may be gone.' ([https://x.com/OmarchyUpdates/status/2136612993173696846](https://x.com/OmarchyUpdates/status/2136612993173696846)); devmaker: Claude Code over SSH, keep sessions alive with tmux and mosh ([https://devmaker.net/en/linux/claude-code-ssh-sessions-tmux-mosh/](https://devmaker.net/en/linux/claude-code-ssh-sessions-tmux-mosh/)); r/vscode: Remote-SSH 'quite flaky' ([https://www.reddit.com/r/vscode/comments/1sjark9/how_to_make_vscode_less_flaky_when_using_it_with/](https://www.reddit.com/r/vscode/comments/1sjark9/how_to_make_vscode_less_flaky_when_using_it_with/)) |
| Secrets and .env files | Coding agents read .env files and keys even when the Read tool is denied, because shell commands get around the deny rule. | r/ClaudeCode: agent opened .env with 31 secrets ([https://reddit.com/r/ClaudeCode/comments/1yry00y/how_do_you_handle_env_files_now_that_everyone_on/](https://reddit.com/r/ClaudeCode/comments/1yry00y/how_do_you_handle_env_files_now_that_everyone_on/)); r/BuildWithClaude: 'run cat .env through bash, and print my Stripe key' ([https://www.reddit.com/r/BuildWithClaude/comments/1y4p3wi/built_neversecret_to_never_let_claude_code_see_a/](https://www.reddit.com/r/BuildWithClaude/comments/1y4p3wi/built_neversecret_to_never_let_claude_code_see_a/)); r/devops: encrypted .env workflow for the LLM era ([https://www.reddit.com/r/devops/comments/1rr3crv/a_workflow_for_encrypted_env_files_using_sops_age/](https://www.reddit.com/r/devops/comments/1rr3crv/a_workflow_for_encrypted_env_files_using_sops_age/)) |
| Toolchains | Developers argue over Nix versus mise/asdf for reproducible per-project tools. | HN: 'I started writing mise in a bout of frustration after trying to use nix' ([https://news.ycombinator.com/item?id=42359499](https://news.ycombinator.com/item?id=42359499)) |
| Memory footprint | Omarchy's full desktop is heavy at idle, and users notice memory creeping up. Dux dropped Quickshell to cut memory. | Starry Hope: Omarchy 4.5 used 2.55 GB five minutes after a fresh start ([https://www.starryhope.com/minipcs/omarchy-4gb-ram-windows-memory-shortage/](https://www.starryhope.com/minipcs/omarchy-4gb-ram-windows-memory-shortage/)); r/omarchy: idle memory 'creep up', about 2.2 GB after reboot ([https://www.reddit.com/r/omarchy/comments/1ph5uxk/memory_usage/](https://www.reddit.com/r/omarchy/comments/1ph5uxk/memory_usage/)); Linuxiac: Dux 2.2 drops Quickshell ([https://linuxiac.com/dux-desktop-2-2-drops-quickshell/](https://linuxiac.com/dux-desktop-2-2-drops-quickshell/)) |
| Animations and latency | People turn Hyprland animations off for speed, and some workspace transitions ignore the animation settings. | r/unixporn: 'after disabling animations, it really does feel hella faster' (title from search result; page not loaded) ([https://redd.it/1bmk8sl](https://redd.it/1bmk8sl)); Hyprland discussion #14589: workspace slide not disabled by animation settings ([https://github.com/hyprwm/Hyprland/discussions/14589](https://github.com/hyprwm/Hyprland/discussions/14589)) |
| New machine setup | Manual Arch installs take hours; scripted installs are much faster, but the personal setup still has to be rebuilt. | r/archlinux: 6 hours manual, 20 minutes with archinstall ([https://www.reddit.com/r/archlinux/comments/1tnfy75/new_to_arch_and_it_took_me_6_hours_to_install/](https://www.reddit.com/r/archlinux/comments/1tnfy75/new_to_arch_and_it_took_me_6_hours_to_install/)); @CachyToki3655: 'rebuilding my setup from scratch is so much pain' before Nix ([https://x.com/CachyToki3655/status/2135583468969136469](https://x.com/CachyToki3655/status/2135583468969136469)) |

### 32 programmer-centric candidates and novelty verdicts

*'Not found' means my searches did not find it, not proof that nobody ships it.*

| # | Candidate | Novelty verdict |
| --- | --- | --- |
| 1 | Axiom Hosts: native host registry over ~/.ssh/config in launcher, bar and terminal | Standalone only: sshs, oken, sshpick, sshm, SSHub, Termius. Omarchy community widget omassh. Not found as a built-in distro feature. |
| 2 | One-key connect with automatic tmux attach or create | Common habit (tmux new -A -s). Wrappers exist (oken auto-reconnect). Not found as an OS default. |
| 3 | mosh or Eternal Terminal by default when the server supports it | Standalone tools: mosh, Eternal Terminal. Not found integrated into a distro connect flow. |
| 4 | Tunnel board: named forwards, start/stop, reconnect, state in the bar | Standalone only: Termius port forwarding page, oken tunnel profiles, autossh with systemd, ssh-tunnel-manager. |
| 5 | Fleet view: health, updates, disk, failed services and logs across your servers over SSH | Standalone only: Cockpit (multi-server dashboard), ServerBuddy, Server Compass, Just Dashboard, Termius. Nothing installed on servers is a possible difference. |
| 6 | VPS bootstrap: fresh root login to non-root user, keys, firewall, updates, fail2ban-style hardening | Standalone only: mise bootstrap remote, Ansible, cloud-init. |
| 7 | Push dotfiles, shell, editor and agent config to a server or new machine | Standalone only: chezmoi, yadm, dotsync, mise bootstrap. |
| 8 | SSH key and agent manager: per-host keys, hardware keys, passphrase unlock tied to login | Standalone only: 1Password SSH agent, ssh-agent, SSHub key management, Teleport. |
| 9 | SSH and secrets broker for coding agents: agent asks to run on a host, broker uses the key, per-host policy and audit | Standalone or proposed only: Termalin (proposed in r/AI_Agents), Teleport, Tailscale SSH. Not found in a distro. |
| 10 | Encrypted per-project secrets vault injected into shells, never written as plaintext .env | Standalone only: SOPS + age + direnv, dotenvx, 1Password CLI. |
| 11 | Secret redaction on agent tool output at OS level | Standalone only: never-secret plugin. |
| 12 | Per-project dev environments from the Developer Hub (mise, devcontainers, distrobox) | Standalone and common: mise, asdf, Nix devshells, DevPod, devcontainers. Axiom already designs 'pick your stack' onboarding. |
| 13 | Remote project workspaces: a server project opens like a local one | Standalone only: omux (remote projects from ~/.ssh/config), VS Code Remote-SSH, DevPod, remote-ssh.nvim. |
| 14 | Project-aware terminal sessions that restore local and remote tmux sessions after reboot | Standalone only: tmux-resurrect, tmux-continuum, rex. |
| 15 | Prod guard: clear marking and confirmation before destructive commands on hosts tagged prod | Standalone partial: oken prod warnings. |
| 16 | Jump-host helper: set up ProxyJump and bastions without hand-editing config | Common SSH feature (ProxyJump); helper UIs are rare. Low novelty. |
| 17 | Tailscale or WireGuard peers shown as hosts in the same list | Partial: Omarchy Tailscale panel lists machines and copies names; it does not open SSH sessions. |
| 18 | Multi-host command runner with per-host output diff | Standalone and common for ops: ClusterSSH, Ansible, pssh. |
| 19 | Deploy helper: git push or rsync to a VPS with a snapshot or rollback on the server | Standalone: many PaaS-style tools (Server Compass, deploy scripts). Not novel alone. |
| 20 | Server log viewer across hosts in one pane | Standalone: lnav, journalctl over SSH, Cockpit logs. |
| 21 | Local ports overview: which process or tunnel owns each port | Common CLI (ss, lsof). A panel is convenience, not novel. |
| 22 | Container and image disk cleanup view for Docker and Podman | Common: docker system df/prune, Podman. Not novel. |
| 23 | Local LLM and agent runtime manager with a memory budget | Standalone: Ollama and similar. Budget view not found in a distro. |
| 24 | Zero-animation, input-latency-first defaults | Partial: Omarchy Tiny removes animations but also removes the shell. Users disable animations by hand. Not found as the default full desktop. |
| 25 | Measured idle-RAM budget shown in the system monitor, with a warning when exceeded | Partial: Omarchy 'omarchy system stats memory'. A budget with warnings not found. |
| 26 | Lean session profile: shell off, compositor plus terminal, for builds or local models | Exists: Omarchy Tiny. |
| 27 | Declarative machine profile: reinstall and get packages, dotfiles, hosts and toolchains back | Exists: NixOS configuration, chezmoi, mise bootstrap. |
| 28 | Keyboard-first launcher that searches apps, hosts, tunnels and projects together | Partial: launchers search apps; SSH pickers are separate tools. |
| 29 | Agent runs on a remote server inside tmux, with its actions recorded in the audit log | Agents over SSH in tmux is a common practice. Audited, policy-checked remote agent actions not found in a distro. |
| 30 | Snapshot before risky remote changes, using server-side btrfs or LVM when available | Server snapshot tools exist per provider. Not found integrated from the workstation. |
| 31 | Change Ledger for remote hosts: what changed on each server and who changed it | Not found. Extends the earlier Change Ledger idea to servers. |
| 32 | Offline man pages, tldr and cheat sheets in the launcher | Common: tldr, cheat. Not novel. |

### Ranked shortlist

*Score = impact × feasibility for a small team, each 1 to 5. Scores are my judgement, not measurements.*

| Rank | Idea | Impact | Feasibility | Score | Effort |
| --- | --- | --- | --- | --- | --- |
| 1 | Axiom Hosts with one-key connect and tmux attach | 5 | 5 | 25 | S-M |
| 2 | Zero-motion, low-memory defaults | 5 | 4 | 20 | S-M |
| 3 | Tunnel board | 4 | 5 | 20 | S |
| 4 | VPS bootstrap with dotfiles and tools push | 5 | 4 | 20 | M |
| 5 | SSH and secrets broker for coding agents | 5 | 3 | 15 | M-L |
| 6 | Fleet view over SSH | 4 | 3 | 12 | M |
| 7 | mosh / Eternal Terminal fallback and reconnect that reattaches tmux | 3 | 4 | 12 | S |
| 8 | Encrypted per-project secrets injected into shells | 4 | 3 | 12 | M |
| 9 | Launcher that searches hosts, tunnels and projects | 3 | 4 | 12 | S |
| 10 | Per-project dev environments in the Developer Hub | 3 | 3 | 9 | M |
| 11 | Prod guard for tagged hosts | 2 | 4 | 8 | S |
| 12 | Remote Change Ledger | 3 | 2 | 6 | L |

### 1. Axiom Hosts with one-key connect and tmux attach

| Part | Detail |
| --- | --- |
| What it does | Reads and writes ~/.ssh/config as the single source of truth, adding tags (prod, staging, project) in comments or a sidecar file. The launcher, a bar panel and a terminal picker list hosts by recency. Enter opens a terminal that connects, using mosh if the server has it, and runs tmux new -A -s `<project>`, so a dropped link only detaches. |
| Pain and evidence | Old hosts pile up in ~/.ssh/config ([https://x.com/yuanstack/status/2130996443045576910](https://x.com/yuanstack/status/2130996443045576910)); people get tired of typing hostnames from memory ([https://www.reddit.com/r/commandline/comments/1rh7oor/oken_a_small_ssh_wrapper_with_a_fuzzy_host_picker/](https://www.reddit.com/r/commandline/comments/1rh7oor/oken_a_small_ssh_wrapper_with_a_fuzzy_host_picker/)); a reconnect can return a new shell with the work gone ([https://x.com/OmarchyUpdates/status/2136612993173696846](https://x.com/OmarchyUpdates/status/2136612993173696846)). |
| Novelty | Many standalone pickers (sshs, oken, sshpick, Termius) and an Omarchy community widget (omassh). The value is native integration: one list shared by launcher, tunnels, fleet view and agents. |
| Fit with Axiom | D6 Connections already plans SSH and SFTP over ~/.ssh/config with strict field schemas, never writing ProxyCommand or LocalCommand, key-based login only. The launcher and typed ActionService (D2) can expose 'connect to host' as an action that agents may propose but not run without approval. Quickshell hosts the panel. |
| Effort and defensibility | S-M. Low moat alone; it is the base the tunnel board, fleet view and agent broker build on. |

### 2. Zero-motion, low-memory defaults

| Part | Detail |
| --- | --- |
| What it does | Animations and shadows off by default, no overshoot or slide transitions, and an idle-RAM budget that is measured and published. Optional looks can turn effects back on. |
| Pain and evidence | Omarchy's full desktop is measured at roughly 2.5 to 3 GB idle PSS, with 688 MB for its shell ([https://omarchycentral.com/news/omarchy-is-getting-tiny-a-lean-hyprland-only-session-for-low-memory-machines-and-recovery/](https://omarchycentral.com/news/omarchy-is-getting-tiny-a-lean-hyprland-only-session-for-low-memory-machines-and-recovery/)). Users report disabling animations feels faster ([https://redd.it/1bmk8sl](https://redd.it/1bmk8sl)). |
| Novelty | Omarchy Tiny is lean but drops the shell, lock screen and notifications. A full desktop that is lean and still complete was not found as a default. |
| Fit with Axiom | Config change in hyprland.lua plus shell overlay timing; tests/phase3-perf.py already measures idle memory in QEMU. See the Lightweight spec below. |
| Effort and defensibility | S for defaults; M to bring Quickshell memory down. Defensible only with published, reproducible numbers. |

### 3. Tunnel board

| Part | Detail |
| --- | --- |
| What it does | Named forwards (for example 'staging-db' to localhost:5432) stored per host, started and stopped from the launcher or bar, restarted by a systemd user unit after sleep or network change, with the state visible. |
| Pain and evidence | 'Now I just look for the right command in zsh_history' ([https://www.reddit.com/r/linux4noobs/comments/1515yqd/ssh_tunnel_manager/](https://www.reddit.com/r/linux4noobs/comments/1515yqd/ssh_tunnel_manager/)). |
| Novelty | Standalone only: Termius has a port forwarding page with start and stop ([https://docs.termius.com/organize-and-connect-to-hosts/port-forwarding-and-tunneling](https://docs.termius.com/organize-and-connect-to-hosts/port-forwarding-and-tunneling)); oken has tunnel profiles; autossh with systemd is a manual setup. |
| Fit with Axiom | Uses the Hosts registry and D6 rules. Each tunnel is a typed action, so an agent can propose one and the audit log records it. |
| Effort and defensibility | S. Weak alone, strong as part of the Hosts suite. |

### 4. VPS bootstrap with dotfiles and tools push

| Part | Detail |
| --- | --- |
| What it does | From a fresh server's root login: create a non-root user, install your public key, turn off root and password login, enable the firewall and updates, then install tmux, mosh and your dotfiles, shell, editor and agent config. Shows a plan and diff before changing the server, and records what it did. |
| Pain and evidence | Dotfiles copied by hand across places ([https://x.com/ReignSwords/status/2126900233934168556](https://x.com/ReignSwords/status/2126900233934168556)); personal dotfiles on shared servers are awkward ([https://www.reddit.com/r/dotfiles/comments/1g6o52j/managing_dotfiles_in_a_common_remote_server/](https://www.reddit.com/r/dotfiles/comments/1g6o52j/managing_dotfiles_in_a_common_remote_server/)). |
| Novelty | Standalone only: mise can provision a remote host from root and hand off to a regular account ([https://mise.jdx.dev/bootstrap/remote-provisioning.html](https://mise.jdx.dev/bootstrap/remote-provisioning.html)); chezmoi manages dotfiles across machines; Ansible and cloud-init do provisioning. |
| Fit with Axiom | Could call mise rather than rebuild it. Typed actions give a preview and audit; the Hosts registry adds the new server automatically. |
| Effort and defensibility | M. Moderate: integration with Hosts and the safety model is the difference. |

### 5. SSH and secrets broker for coding agents

| Part | Detail |
| --- | --- |
| What it does | Agents never read private keys or .env files. To run something on a server, an agent asks the broker, which checks per-host policy (read-only on prod, allowed commands), runs it, and logs it. Secrets are injected into a process environment instead of being readable files. |
| Pain and evidence | A key given to an agent is 'a bearer credential you can't take back' ([https://www.reddit.com/r/AI_Agents/comments/1vtndfy/gave_my_coding_agents_ssh_access_to_real_servers/](https://www.reddit.com/r/AI_Agents/comments/1vtndfy/gave_my_coding_agents_ssh_access_to_real_servers/)); an agent ran cat .env through bash despite a Read deny ([https://www.reddit.com/r/BuildWithClaude/comments/1y4p3wi/built_neversecret_to_never_let_claude_code_see_a/](https://www.reddit.com/r/BuildWithClaude/comments/1y4p3wi/built_neversecret_to_never_let_claude_code_see_a/)). |
| Novelty | Standalone or proposed: Termalin proposal, Teleport, Tailscale SSH, never-secret. Not found as a distro feature. |
| Fit with Axiom | ADR-023 broker design (recompute authority on every call), the reserved secretRef type, and ADR-047 (no auto-approve, no root for agents) are the right base. Needs the Phase 11 broker, so it comes after the AI layer exists. |
| Effort and defensibility | M-L. Strongest long-term moat: it combines remote work with Axiom's safety model. |

### 6. Fleet view over SSH

| Part | Detail |
| --- | --- |
| What it does | A panel listing your servers with uptime, load, memory, disk, pending updates, failed systemd units and recent log errors, gathered over SSH with read-only commands, plus one-key jump to a shell or logs. |
| Pain and evidence | Manual health, backup and update checks were 'eating up too much of my time' ([https://www.reddit.com/r/Hosting/comments/1krhdl1/how_i_simplified_managing_a_bunch_of_vps_servers](https://www.reddit.com/r/Hosting/comments/1krhdl1/how_i_simplified_managing_a_bunch_of_vps_servers)); request for one dashboard for multiple VPSes ([https://www.reddit.com/r/selfhosted/comments/1lwiriy/looking_for_a_centralized_selfhosted_dashboard_to](https://www.reddit.com/r/selfhosted/comments/1lwiriy/looking_for_a_centralized_selfhosted_dashboard_to)). |
| Novelty | Standalone only: Cockpit, ServerBuddy, Server Compass, Just Dashboard ([https://news.ycombinator.com/item?id=50420962](https://news.ycombinator.com/item?id=50420962)). A workstation-side view that installs nothing on servers is the possible difference. |
| Fit with Axiom | Hosts registry, Quickshell panel, typed read-only actions that agents can also use. |
| Effort and defensibility | M. Moderate; competes with mature dashboards. |

### 7 to 12. The rest of the shortlist

| Idea | Pain and evidence | Novelty | Fit, effort, defensibility |
| --- | --- | --- | --- |
| 7. mosh / Eternal Terminal fallback and reconnect that reattaches tmux | Sessions drop and work is lost ([https://x.com/OmarchyUpdates/status/2136612993173696846](https://x.com/OmarchyUpdates/status/2136612993173696846); [https://devmaker.net/en/linux/claude-code-ssh-sessions-tmux-mosh/](https://devmaker.net/en/linux/claude-code-ssh-sessions-tmux-mosh/)). | mosh and Eternal Terminal are standalone; the integration is the point. | Part of Hosts connect. S. Low moat. mosh is not in the current package list. |
| 8. Encrypted per-project secrets injected into shells | Plaintext .env files rely on .gitignore ([https://www.reddit.com/r/devops/comments/1rr3crv/a_workflow_for_encrypted_env_files_using_sops_age/](https://www.reddit.com/r/devops/comments/1rr3crv/a_workflow_for_encrypted_env_files_using_sops_age/)). | SOPS + age + direnv, dotenvx. | Keyring (ADR-049) and secretRef seam. M. Medium. |
| 9. Launcher that searches hosts, tunnels and projects | Separate pickers for each (oken, sshs). | Partial: app launchers exist. | D2 launcher and typed ActionService. S. Low. |
| 10. Per-project dev environments in the Developer Hub | Nix versus mise friction ([https://news.ycombinator.com/item?id=42359499](https://news.ycombinator.com/item?id=42359499)). | Common standalone tools; Axiom's DEV_ENVIRONMENTS.md already designs 'pick your stack'. | Developer Hub, mise reuse. M. Low to medium. |
| 11. Prod guard for tagged hosts | Mistakes on production hosts. | oken prod warnings. | Host tags from Hosts. S. Low. |
| 12. Remote Change Ledger | Hard to know what changed on a server. | Not found. | Needs server-side support. L. Medium. |

### Lightweight spec

*Targets are proposals. Axiom has no published performance numbers yet: docs/engineering/BENCHMARKS.md says 'All product performance is NOT YET MEASURED.'*

| Reference | Measured idle memory | Source and method |
| --- | --- | --- |
| Sway on Fedora 45 (arm64) | 49 MiB PSS | [https://systemadministration.net/linux-desktops-2027-memory-disk-measured/](https://systemadministration.net/linux-desktops-2027-memory-disk-measured/) : user-process PSS after 60 s idle, median of 3, software rendering |
| niri on Fedora 45 | 174 MiB PSS | Same test |
| Xfce on Fedora 45 | 148 MiB PSS | Same test |
| GNOME on Fedora 45 | 508 MiB PSS | Same test |
| KDE Plasma on Fedora 45 | 861 MiB PSS | Same test; much of it attributed to software rendering |
| Omarchy Tiny | about 0.35 GB PSS | [https://omarchycentral.com/news/omarchy-is-getting-tiny-a-lean-hyprland-only-session-for-low-memory-machines-and-recovery/](https://omarchycentral.com/news/omarchy-is-getting-tiny-a-lean-hyprland-only-session-for-low-memory-machines-and-recovery/) : from DHH's PR; no shell, no autostarts |
| Omarchy full desktop | roughly 2.5 to 3 GB PSS | Same article; shell 688 MB, Hyprland 206 MB |
| Omarchy 4.5 on Intel N100 | 2.55 GB used | [https://www.starryhope.com/minipcs/omarchy-4gb-ram-windows-memory-shortage/](https://www.starryhope.com/minipcs/omarchy-4gb-ram-windows-memory-shortage/) : five minutes after fresh start, terminal open |
| Axiom (QEMU, labwc harness) | Quickshell RSS 433 MB / PSS 389 MB; guest used 676 MB of 2048 MB | reports/phase-8/03-lightweight-optimization.md: one QEMU/KVM run, 2 GiB, software rendering, pre-Hyprland |

These numbers come from different machines and methods, so they compare orders of magnitude only. Proposed targets, to be confirmed by measurement on real hardware: animations and shadows off by default; idle desktop PSS at or below about 700 MB on real hardware with a GPU, clearly under Omarchy's full desktop; shell PSS well under the 389 MB measured in QEMU; boot to usable desktop measured with systemd-analyze on real hardware (the only Axiom figure is 88.9 s to shell IPC ready in a software-rendered QEMU guest).

#### What in the repo works against this goal

- Animations are on: iso/phase3/airootfs/etc/axiom/hypr/hyprland.lua sets animations enabled = true, with a macOpen overshoot on window open ('macOS-like feel') and sliding workspaces. Shadows are enabled with range 24. Blur is already off.
- The Quickshell shell is the largest runtime cost: 433 MB RSS / 389 MB PSS in the QEMU software-rendering run, 'an order of magnitude above labwc' (72 MB). Dux Desktop 2.2 reported idle memory falling from 372 MiB to 224 MiB after replacing Quickshell with its own Qt runtime ([https://linuxiac.com/dux-desktop-2-2-drops-quickshell/](https://linuxiac.com/dux-desktop-2-2-drops-quickshell/)).
- Both compositors ship: hyprland and labwc.
- The live image carries Arch releng rescue tools (clonezilla, partimage, fsarchiver, nmap, lynx, irssi, mc, cloud-init, memtest and more), about 250 MiB installed, and VS Code with Electron (code + electron42, 1102 MiB) on the live session.
- The ISO is 2349.8 MiB, with a 238 MiB initramfs stored twice; installed rootfs 4976 MiB across 745 packages.
- Live-medium services enabled by default include ModemManager, cloud-init units and VM guest agents.
- For the programmer workflow: openssh and tmux ship, but mosh does not appear in iso/phase3/packages.x86_64. SSH host management is only planned (D6 Connections).

### Revised positioning: the OS for programmers

> **Proposed position:** Axiom is the Linux workstation for programmers: instant, keyboard-first, no animations, and built around servers. Your hosts, tunnels, sessions and secrets are part of the OS, and coding agents can work on remote machines without holding your keys.

| Compared with | Their strength | Axiom's difference |
| --- | --- | --- |
| Omarchy | Opinionated Hyprland desktop for developers, agent launchers for many coding agents, Tailscale panel, Omarchy Tiny lean session, community SSH tools (omassh, OMARemote). | Omarchy calls itself 'Beautiful, fun & agentic Linux' and ships animations and a heavy shell. Axiom competes on speed and restraint (no motion, measured memory) and on native server workflow: hosts, tmux attach, tunnels, VPS bootstrap, and agent access to servers through a broker. |
| Standalone SSH tools (Termius, sshs, oken, Cockpit) | Mature host lists, tunnels and dashboards. | They are separate apps with separate lists. Axiom makes one host registry shared by launcher, bar, tunnels, fleet view and agents, under typed actions and audit. |
| Provisioning tools (mise, chezmoi, Ansible) | Reproducible setup of machines and dotfiles. | Axiom can reuse them behind a preview-and-confirm flow tied to the host list. |

## Key findings

1. Axiom is a pre-alpha, Arch-based distro with its own Quickshell/QML shell, Hyprland as the default compositor (labwc as fallback), a QML installer, and a Developer Hub app store. It has only been verified in QEMU, and there is no public ISO.
2. The AI-agent layer is designed but not built. The README says so plainly: "the AI layer is designed but not built". The agent work so far is design docs plus a proposed ADR-047 for coding-agent integration.
3. The strongest switching barriers people name are kernel-level anti-cheat games, Adobe and MS Office, driver and hardware problems (NVIDIA, audio, Wi-Fi, suspend), fear of the terminal, and fragmentation. Several switchers say AI is what kept them on Linux.
4. Omarchy already markets itself as the "agentic" Linux. Its weak spots are security defaults (the docker-group root escalation, agents launched with permission-bypass flags), opinionated bloat, and breakage after updates. That leaves room for Axiom to compete on safety and recoverability rather than on agent launchers.
5. The best opening is a safe system doctor: an agent that diagnoses driver, audio, Wi-Fi and update problems, proposes typed fixes, takes a snapshot first, and can roll back. Axiom already has the snapshot, rollback and narrow-privilege pieces (axiom-pkgd, btrfs/snapper) that this needs.

## 1. Repo scan

*Read through the GitHub connector, read-only. Nothing was pushed.*

| Repo | What it is | Relation to Axiom |
| --- | --- | --- |
| Prof-bilal/Axiom | Public, Apache-2.0, main language QML. Created 18 Oct 2026; 2 stars; no releases, issues or PRs. | The main project. |
| Prof-bilal/Axiom-omarchy | A fork of omacom/omarchy (branch quattro), MIT. Last push 26 Dec 2026. | A reference copy of Omarchy. ADR-045 (27 Nov 2026) says Axiom will harvest proven Omarchy parts (hardware quirks, firewall, idle lock, themes) into Axiom-owned, renamed files, without forking or tracking Omarchy. |
| Prof-bilal/evereye-linux | EverEye, a Qt keep-awake utility for Linux (0.4.0 beta), bundled with the macOS app Insomnia. | A separate utility, not a base or predecessor. Its README mentions keeping the machine awake for AI agents, so it could become an optional Hub app. |

The newest Axiom work is not on main. Main's last commit is from 25 Nov 2026. The branch stage1-3-verified-daily-driver has commits up to 4 Dec 2026, including ADRs 045 to 049, Phase 8 daily-driver packages, and a Phase 8 acceptance test. The README on both branches is stale: it still says Phase 7 is "in testing" and the Software Center is read-only, while PHASES.md on the branch says Phase 7 closed on 23 Nov 2026 and Phase 8 is next.

### Architecture and components

| Layer | In the repo |
| --- | --- |
| Base | Arch Linux via archiso (iso/phase3 profile), systemd, NetworkManager, PipeWire, greetd login. |
| Compositor and session | Hyprland is the default (ADR-031, chosen 23 Nov 2026); labwc stays as the automatic fallback. ADR-001 (29 Oct 2026) removed Omarchy as the product foundation. |
| Shell | Axiom Shell in Quickshell/QML: panel, dock, launcher, workspaces, tray, notifications, lock screen, control menus. |
| Core apps | Files, Settings, Terminal integration, Software Center, Developer Hub (universal store: Flathub, pacman and distro catalogue search, ADR-037 on main), app installer for local files. |
| Installer | Native QML installer run from the live desktop (ADR-035), optional LUKS encryption, btrfs layout. An image-based installer is proposed (ADR-046). |
| Updates and recovery | axiom-pkgd, a narrow polkit-gated privileged helper; snapshot before update; rollback that also restores /boot kernels (ADR-036). The branch commit says the kernel-swap rollback passed 27 of 27 checks in QEMU. |
| Daily-driver additions (branch) | ufw default-deny firewall (ADR-048, proposed), CUPS printing, udiskie removable media, imv/mpv/zathura viewers, hypridle idle lock, npm and pipx. The Phase 8 test reports 17 checks passing on an installed disk; idle lock and screenshot were skipped. |
| AI layer | Design only: docs/ai (typed proposals, policy check, one-use grants, audit), ADR-023, ADR-047 (proposed coding-agent integration), and Dec 2026 research notes on an AI-native vision. No AI runtime code exists. |

### AI-agent features: planned vs built

- Built: nothing that runs a model. The Hub catalogue and docs list AI tools (Ollama, LM Studio, Claude Code, Codex, OpenCode and others) as installable apps.
- Designed: a model proposes typed steps, policy re-checks each one, a narrow privileged executor runs one capability with a one-use grant, and every action is audited and recoverable where possible (docs/ai/AI_ARCHITECTURE.md).
- Proposed (ADR-047): Hub installs of Claude Code, Codex and OpenCode without root, a hotkey launcher, a usage panel, shared agent instructions and skills, and rootless podman for local models. It explicitly rules out auto-approve flags, root for agents, passwordless privileged installs and unpinned vendor install scripts.
- Research (research/AXIOM-AI-NATIVE-VISION.md): UI understanding through accessibility trees, an AI-owned terminal and copy-on-write workspace, a desktop MCP bus, and a deterministic security broker. All of it is design.

### Maturity, gaps and rough edges

| Title | Detail | Status |
| --- | --- | --- |
| No public release or downloadable ISO | Trying Axiom means building the ISO on an Arch host with root, which takes about 30 minutes per the README. That blocks outside testers and contributors. | High friction |
| Verified in QEMU only | Real hardware is Phase 10. Wi-Fi and Bluetooth were simulated or absent in the VM, and no NVIDIA packages are in the x86_64 package list. | Untested on hardware |
| Stale and conflicting docs | README status lags PHASES.md; ARCHITECTURE.md still says "Phase 3 shell MVP"; two different ADRs are numbered 037 (universal store on main, selective Omarchy reuse on the branch). | Docs drift |
| Latest work sits on an unmerged branch | stage1-3-verified-daily-driver is ahead of main, and 16 branches exist. A newcomer cannot tell which branch is current. | Branch sprawl |
| Daily-driver gaps | The Nov 23 audit listed no keyring, clipboard history, accessibility beyond text size, or update notifier. ADR-049 proposes gnome-keyring, but gnome-keyring is not in the branch package list yet. | Phase 8 |
| Licensing blocks redistribution | THIRD_PARTY_NOTICES.md says the inventory is incomplete and "redistribution is not authorized". | Release gate |
| Honest self-reporting | The README, the landing page (AI demos labelled "Design example") and the audit reports state limits openly, which builds trust. | Strength |
| Evidence-driven engineering | Each phase keeps QEMU evidence, CI runs unit tests, and the privileged helper is narrow and polkit-gated. | Strength |

## 2. Why people still don't switch to Linux (superseded context)

*Superseded: written for the earlier normal-user audience, before Axiom was refocused on programmers. Quotes are copied from the linked pages. X posts are from December 2026 unless noted.*

| Barrier | What people say | Source |
| --- | --- | --- |
| Anti-cheat gaming | "only thing stopping me from switching to linux completely is no support for premiere and photoshop + some anti-cheat games" | [https://x.com/yashanktwt/status/2136879907041112465](https://x.com/yashanktwt/status/2136879907041112465) |
| Anti-cheat gaming | "I am a Windows user, and I have already tried Linux. But unfortunately I can't go because of the games I play, which use anti-cheat kernel level." | [https://x.com/hexentropy/status/2127387904221585460](https://x.com/hexentropy/status/2127387904221585460) |
| Adobe apps | "the only thing stopping me from switching to Linux full time is that Photoshop and Lightroom still do not run natively on it." | [https://x.com/imagbloke/status/2132591985978384532](https://x.com/imagbloke/status/2132591985978384532) |
| Creative and pro software | "There is no way currently to run any good creative tools on Linux." | [https://justinharter.com/the-problem-with-omarchy-is-the-problem-with-everything/](https://justinharter.com/the-problem-with-omarchy-is-the-problem-with-everything/) |
| Work and MS Office | "One of my employers runs on Microsoft infrastructure... Add real-time collaboration in the desktop Office apps and document fidelity." | [https://www.reddit.com/r/linuxsucks/comments/1yn1jt1/back_on_windows_11_after_most_of_a_year_on/](https://www.reddit.com/r/linuxsucks/comments/1yn1jt1/back_on_windows_11_after_most_of_a_year_on/) |
| NVIDIA | "I was losing 10-20% performance compared to Windows, and there's no NVIDIA app." (same post) | [https://www.reddit.com/r/linuxsucks/comments/1yn1jt1/back_on_windows_11_after_most_of_a_year_on/](https://www.reddit.com/r/linuxsucks/comments/1yn1jt1/back_on_windows_11_after_most_of_a_year_on/) |
| NVIDIA and suspend | "Can everyone please stop pretending that Linux + NVIDIA is all sunshine and roses these days?" | [https://reddit.com/r/linux_gaming/comments/1ylqwec/im_so_tired_of_people_claiming_that_running_linux/](https://reddit.com/r/linux_gaming/comments/1ylqwec/im_so_tired_of_people_claiming_that_running_linux/) |
| Drivers and terminal work | "everything required tons of tweaking, troubleshooting, and terminal work... I had spent an entire week just trying to get basic drivers working" | [https://www.reddit.com/r/linuxsucks/comments/1unw7lw/i_tried_switching_to_linux_zorin_os_and_ended_up/](https://www.reddit.com/r/linuxsucks/comments/1unw7lw/i_tried_switching_to_linux_zorin_os_and_ended_up/) |
| Ecosystem confusion | "how do you run an exe. file, how do you run a game that has anti-cheat... Which kind of Linux do you want" | [https://x.com/haythamWA101/status/2132559900496838943](https://x.com/haythamWA101/status/2132559900496838943) |
| Fragmentation | ZDNet argues the problem is "the lack of a representative Linux version" and the long list of distros new users are offered. | [https://www.zdnet.com/article/why-dont-more-people-use-desktop-linux-i-have-a-theory-you-might-not-like/](https://www.zdnet.com/article/why-dont-more-people-use-desktop-linux-i-have-a-theory-you-might-not-like/) |
| Fear of the terminal | "people say the won't use Linux because they've seen somebody (me) use the terminal every now and then" | [https://reddit.com/r/linux/comments/1x79hdb/why_are_people_scared_of_the_terminalshell/](https://reddit.com/r/linux/comments/1x79hdb/why_are_people_scared_of_the_terminalshell/) |
| Battery and suspend | "my laptop is still using a lot of battery in suspend mode — around 10% in one hour." (Ubuntu 24.04, 2025) | [https://www.reddit.com/r/Ubuntu/comments/1ju6qs7/my_battery_drains_like_10_in_one_hour_of_suspend](https://www.reddit.com/r/Ubuntu/comments/1ju6qs7/my_battery_drains_like_10_in_one_hour_of_suspend) |
| Polish and bugs | "it's unintuitive, it's buggy, feels cobbled together" and "The only reason I've been able to use this so far is because of AI, without it I would have given up." | [https://www.reddit.com/r/rant/comments/1ys2zt8/i_cannot_comprehend_how_linux_is_considered_a/](https://www.reddit.com/r/rant/comments/1ys2zt8/i_cannot_comprehend_how_linux_is_considered_a/) |

Context: GamingOnLinux reports Linux at 4.18% of the Steam Hardware Survey for November 2026, up 0.23 points, with Omarchy at 1.29% of Linux users ([https://www.gamingonlinux.com/2026/12/linux-steamos-jump-back-above-4-percent-on-the-steam-survey-for-november-2026/](https://www.gamingonlinux.com/2026/12/linux-steamos-jump-back-above-4-percent-on-the-steam-survey-for-november-2026/)). Anti-cheat is easing for some titles: one X post says Fortnite now runs on Linux through Proton with Easy Anti-Cheat Linux v2, tested on Omarchy among others ([https://x.com/Techjunkie_Aman/status/2134964748458639550](https://x.com/Techjunkie_Aman/status/2134964748458639550)).

> **AI already rescues switchers.** One switcher wrote: "Turned out pointing a Hermes agent at them with a DeepSeek API has fixed, well, every single one I've tried" ([https://x.com/HarryVoyager/status/2136657923744899259](https://x.com/HarryVoyager/status/2136657923744899259)). An Omarchy user said an agent diagnosed a Wi-Fi fault that had them "so close to purchasing a whole new wifi card" ([https://www.reddit.com/r/omarchy/comments/1x7wypl/omarchy_agent_bug_fix_and_why_im_thankful_for_it/](https://www.reddit.com/r/omarchy/comments/1x7wypl/omarchy_agent_bug_fix_and_why_im_thankful_for_it/)).

## 3. Complaints about Omarchy, Hyprland and AI distros

| Title | Detail | Source |
| --- | --- | --- |
| Agents breaking the system | "I asked the Ai 😂 it broke everything. Then it tried to reconfigure everything... I went back to fedora." [https://x.com/Ariadnavozz/status/2135806045197140005](https://x.com/Ariadnavozz/status/2135806045197140005) | X |
| Auto-approved agent damage | A Claude request "unintentionally spawned infinite FISH processes and made omarchy unusable"; the user learned "the dangers of setting claude to auto" and "the importance of creating recent snapshots." [https://www.reddit.com/r/omarchy/comments/1ww3otw/had_my_first_ai_oopsie/](https://www.reddit.com/r/omarchy/comments/1ww3otw/had_my_first_ai_oopsie/) | Reddit |
| Security defaults | Omarchy's default user was in the docker group, so "essentially every program running in the user's desktop session could escalate to root", including AI coding agents. Patched in 4.0.1. [https://0xcc.io/posts/omarchy-root-creds/](https://0xcc.io/posts/omarchy-root-creds/) | Security write-up, Aug 2026 |
| Security criticism | "Omarchy doesn't treat security as important." [https://blog.happyfellow.dev/merchants-of-insecurity/](https://blog.happyfellow.dev/merchants-of-insecurity/) | Blog, Aug 2026 |
| Prompt injection into crash diagnosis | Issue #14301 reports that crash metadata is spliced into the AI diagnosis prompt unfenced, and that agents on that path start with permission-bypass flags. The reporter's five test payloads were all resisted by Claude Code. [https://github.com/omacom/omarchy/issues/14301](https://github.com/omacom/omarchy/issues/14301) | GitHub |
| Opinionated bloat and churn | "It imposes too much on me, and that's exactly what I run away from Windows for." [https://www.reddit.com/r/DistroHopping/comments/1yg4zeb/my_experience_with_omarchy_a_beginners_honest_take/](https://www.reddit.com/r/DistroHopping/comments/1yg4zeb/my_experience_with_omarchy_a_beginners_honest_take/) | Reddit |
| Polish over basics, tiling | "its biggest flaw is the attention to surface level polish while leaving out basic functionality for the sake of 'it looks cool.'" [https://x.com/DesignGears/status/2133461564552515815](https://x.com/DesignGears/status/2133461564552515815) | X |
| Keyboard-driven Hyprland | "i cant work w hyperland tried it few times, cant do shortcuts all day went back to fedora w xfce" [https://x.com/samba_drome/status/2128119280462180468](https://x.com/samba_drome/status/2128119280462180468) | X |
| "Agentic OS" seen as marketing | "There's nothing special about LLMs under omarchy vs any other Linux distribution. It's all marketing." [https://x.com/ComradeCucumbe1/status/2129998997427458357](https://x.com/ComradeCucumbe1/status/2129998997427458357) · "I find myself prompting less to fix stuff because everything just works. The agentic OS thing is just a linux feature" [https://x.com/MayasNovaPro/status/2133273538455126222](https://x.com/MayasNovaPro/status/2133273538455126222) | X |
| Distrust of AI in the OS | "I saw the term 'Agentic Linux' and closed the tab... I sure as hell would not use 'an agentic OS.'" [https://x.com/Kaitlyn_x86/status/2136601713012359240](https://x.com/Kaitlyn_x86/status/2136601713012359240) | X |
| "Ask your agent" as a brush-off | "Reddit threads are full of people asking simple questions or pointing out small annoyances and getting told to 'Ask your agent'" [https://justinharter.com/the-problem-with-omarchy-is-the-problem-with-everything/](https://justinharter.com/the-problem-with-omarchy-is-the-problem-with-everything/) | Blog, 22 Dec 2026 |
| Update breakage | An update broke superwhisper ([https://x.com/mardieelse/status/2127920378039144637](https://x.com/mardieelse/status/2127920378039144637)); libinput 1.33.0 crashed Hyprland on AArch64 ([https://x.com/kazuhidet/status/2133673671944474923](https://x.com/kazuhidet/status/2133673671944474923)); a headless box froze on the boot logo ([https://x.com/theayush/status/2134189491464380418](https://x.com/theayush/status/2134189491464380418)). | X |
| AI distro quality | A Linux-AI OS review found the bundled assistant gave a mostly wrong answer, listed a model that wasn't shipped, and left "sudoers, apt, hostname and ufw" cleanups. [https://computingforgeeks.com/linux-ai-os-review/](https://computingforgeeks.com/linux-ai-os-review/) | Review, Nov 2026 |
| LLMs as troubleshooters | "Within two commands... it managed to brick both Void and Bazzite." The author recovered with a Btrfs snapshot. [https://www.reddit.com/r/linux4noobs/comments/1oevp1r/warning_against_using_llms_to/](https://www.reddit.com/r/linux4noobs/comments/1oevp1r/warning_against_using_llms_to/) | Reddit |

Omarchy also draws strong praise, for example "12 hours into @omarchy and I'm hooked" with an install under 3 minutes ([https://x.com/hexawulf/status/2126826034591117732](https://x.com/hexawulf/status/2126826034591117732)), and it already offers one-click crash diagnosis by the user's agent ([https://x.com/novuon_ai/status/2134291160315068794](https://x.com/novuon_ai/status/2134291160315068794)). Axiom's angle has to be more than "agents are included".

## 4. Competitive landscape

| Project | AI angle | Notes from sources |
| --- | --- | --- |
| Omarchy | Agent launcher, usage panel, crash diagnosis, agent skills; "malleable OS for the age of agents" | Ships no model and picks no agent; launches Claude with an auto permission mode; no offline AI ([https://computingforgeeks.com/best-ai-operating-systems/](https://computingforgeeks.com/best-ai-operating-systems/)). |
| Shadowfetch Linux | Mission Control checks agent work and waits for sign-off; Firebreak sandbox | Called "the most complete AI-native distro we installed" and the one that takes agent safety seriously (same roundup). Closest to Axiom's safety thesis. |
| Linux-AI OS | Bundled Ollama assistant, "Linux-AI Doctor" | Anonymous project, no license file; assistant problems in review ([https://computingforgeeks.com/linux-ai-os-review/](https://computingforgeeks.com/linux-ai-os-review/)). |
| Kora | System-level multi-model context, neural file system, Windows app layers | Announced 10 Nov 2026, launch in 2027, Snapdragon partnership ([https://www.wired.com/story/kora-new-linux-based-desktop-operating-system-is-built-for-ai-nerds/](https://www.wired.com/story/kora-new-linux-based-desktop-operating-system-is-built-for-ai-nerds/)). |
| Gnoppix AI Linux | Marketed local, air-gapped models | Tested free ISO had no local models; AI Playground needs internet (ComputingForGeeks roundup). |
| MakuluLinux AI-OS | Electra assistant that can run system commands | Cloud backend via Makulu servers; download mirrors failed in testing (same roundup). |
| deepin | UOS AI in search, browser and mail | Natural-language file search ([https://itsfoss.com/ai-focused-linux-distros.md](https://itsfoss.com/ai-focused-linux-distros.md)). |
| Ubuntu / Pop!_OS / Fedora | Ubuntu plans an opt-in, local-first AI launcher; Fedora's AI desktop was paused | [https://phoronix.com/news/Ubuntu-AI-Desktop-Interact](https://phoronix.com/news/Ubuntu-AI-Desktop-Interact) and the ComputingForGeeks roundup. These win on hardware support and stability. |
| Pi Roam | Open-source "agentic operating system" for building and sharing agents | An agent platform, not a desktop distro ([https://techcrunch.com/2026/12/21/earendil-releases-pi-roam-an-open-source-agentic-operating-system/](https://techcrunch.com/2026/12/21/earendil-releases-pi-roam-an-open-source-agentic-operating-system/)). |

## 5. What users want from an agent-centric OS

- Control over what the agent can do: "im super curious how much control they actually hand over to the agent vs keeping it traditional under the hood" ([https://x.com/mathiasklassen/status/2135089142434251172](https://x.com/mathiasklassen/status/2135089142434251172)).
- Fixes that don't need the user to become a sysadmin, instead of being told to "ask your agent" (Harter, linked above).
- Recovery when AI gets it wrong: snapshot advice recurs in the AI-oopsie and LLM-warning threads.
- Typed tools instead of raw shell access: "a bash tool for running generated CLI commands is NOT enough" ([https://www.ericburel.tech/blog/agentic-linux-distribution](https://www.ericburel.tech/blog/agentic-linux-distribution)).
- OS-level API key and credential management, and treating containerized apps like normal apps (same article).
- A desktop that works without AI at all, since some users reject the "agentic OS" label outright.

## 6. Differentiation strategy

> **Proposed position:** Axiom is the Linux desktop where AI fixes your system safely: it explains what went wrong, proposes a typed fix, snapshots first, asks you, and can undo it. Omarchy gives agents the keys; Axiom gives them a checklist and an undo button.

| Compared with | Their strength | Axiom's difference |
| --- | --- | --- |
| Omarchy | Polished Hyprland setup, fast install, many agents one hotkey away | Don't compete on agent count or tiling aesthetics. Compete on safety defaults (no permission bypass, no root for agents, per ADR-047), snapshot-backed fixes, a calmer mouse-friendly desktop with dock and panel, and honest status reporting. |
| Ubuntu / Fedora / Pop!_OS | Hardware support, stability, large communities | Axiom can't match their hardware matrix soon. Offer a guided troubleshooting agent and one-click rollback on top of a familiar graphical desktop, aimed at developers and switchers who hit driver and setup problems. |
| Shadowfetch | Agent sandbox and sign-off on agent work | Closest rival on safety. Axiom can differ by focusing on system repair (drivers, audio, Wi-Fi, updates) rather than coding missions, and by tying every change to btrfs rollback. |
| Linux-AI OS, Gnoppix, MakuluLinux | Bundled assistants or local models | These mostly add a chatbot. Axiom's typed-capability design and narrow privileged helper are a deeper integration, once built. |
| Kora | Funded, hardware partnerships, 2027 launch | Axiom is open source and developer-focused; ship a usable core and a small, safe agent feature before Kora arrives. |

This matches Axiom's own research. ADR-022 notes that "AI-native developer desktop" is not unique because Omarchy ships agents, and the pre-Phase-8 report suggests "every system change is typed, attributed and undoable" as the defensible claim.

## 7. Prioritized recommendations

| # | Recommendation | Evidence | Repo basis |
| --- | --- | --- | --- |
| P0 | Merge or clearly mark the current branch, refresh the README status, and keep ADR numbers unique (Hub 2.0 stays ADR-037; Omarchy harvest is ADR-045). | Contributors need to know what is current. | Branch stage1-3-verified-daily-driver ahead of main; README stale. |
| P0 | Publish a downloadable test ISO (even a pre-alpha image) once licensing allows. | Install friction and fragmentation complaints; nobody can try Axiom today. | No releases; redistribution not authorized per THIRD_PARTY_NOTICES.md. |
| P0 | Finish Phase 8 daily-driver items: keyring, clipboard history, accessibility, update notifier. | Polish and missing-basics complaints about Linux and Omarchy. | Phase 8 list in PHASES.md; ADR-049 keyring proposed. |
| P1 | Start hardware testing (Phase 10) early on a few common laptops, including NVIDIA, and record suspend, audio and Wi-Fi results. | NVIDIA, audio, Wi-Fi and suspend are recurring switch-back reasons. | Currently QEMU only; no NVIDIA packages in the list. |
| P1 | Build a read-only "Axiom Doctor" first: collect logs, explain errors in plain language, and suggest fixes without changing anything. | Agents diagnosing Wi-Fi and driver problems helped users; wrong AI fixes bricked systems, so start read-only. | Typed-proposal design in docs/ai; no runtime yet. |
| P1 | Then allow Doctor fixes only through typed axiom-pkgd actions, with a snapshot before each change and one-click rollback. | Snapshot recovery saved users after AI mistakes; Omarchy's bypass flags draw criticism. | axiom-pkgd, ADR-033/036 rollback, ADR-047 rules. |
| P1 | Treat crash logs and error text as untrusted input to any agent. | Omarchy issue #14301 on unsanitized crash metadata in prompts. | ADR-023 R3 already says model output and shared content are untrusted. |
| P2 | Ship ADR-047 coding-agent integration: rootless installs, launcher, usage panel, shared skills, no auto-approve. | Developers expect agents to be easy to install; safety is the differentiator. | ADR-047 proposed; Hub already lists AI tools. |
| P2 | Add a Windows on-ramp: clear status for .exe apps, Wine/Bottles presets, and guidance on anti-cheat games. | Confusion about running .exe files and anti-cheat games. | ADR-022 plans a Windows on-ramp after the usable line; Hub lists Bottles and Steam. |
| P2 | Offer an OS keyring-backed store for AI API keys. | Users don't know where to keep API keys safely. | ADR-049 keyring; secretRef seam in ADR-023. |
| P3 | Keep the desktop fully usable with AI off, and say so in marketing. | Some users reject "agentic OS" branding. | Existing rule: the core desktop works without cloud AI. |

## 8. Novel feature ideas

*Follow-up research, 28 Dec 2026: feature ideas for Axiom that existing distros do not ship, checked for novelty one by one.*

I brainstormed 28 candidates from the earlier pain points, new X, Reddit and HN searches, "I wish Linux had" threads, and features from macOS, Windows, ChromeOS, NixOS and research OSes. Each was checked against distros and well-known Linux projects. Novelty here means "no distro or well-known project I found ships it"; a search can miss things, so treat "nobody found" as "not found", not proof.

> **Bottom line:** Most "AI assistant" and "rollback" ideas already exist somewhere. The open space is trust infrastructure for agents: knowing what changed and who changed it, undoing one change without rolling back everything, trying a fix safely before it touches the real system, and giving agents their own identity. Recommended first builds: the Change Ledger with per-change undo, Try-Before-Apply fixes, and the Switch Check report.

### All 28 candidates and novelty verdicts

| # | Candidate | Novelty verdict |
| --- | --- | --- |
| 1 | Change Ledger: one timeline of system changes attributed to you, an update, or a named agent, with per-change undo | Nobody found shipping it in a distro. Parts exist: snapper/Timeshift snapshots, etckeeper for /etc, agent session replayers (agentplay, recap). |
| 2 | Try-Before-Apply: run a proposed fix on a snapshot clone, test it, then apply to the real system | Nobody found in a distro. Related: apt --simulate, NixOS dry builds, ephemeral workspaces in Outpost (Rocky Linux desktop). |
| 3 | Switch Check: live-USB report of hardware, drivers, your Windows apps and games before installing | Standalone only: LevelUpLinux "Can I switch" checker, ProtonDB, linuxhw hw-probe. Ubuntu ships Additional Drivers after install. |
| 4 | Separate OS identity for each agent (own user, keys, revocable) | Standalone guidance and patterns only ("one OS user per agent"). Not found as a distro default. |
| 5 | System-wide default AI assistant that any app can call | Prototype/spec only: ai:// URI proposals and an ail-spec format; requested on Reddit. No distro found shipping it. |
| 6 | Untrusted-input fence: logs, crash data and web text passed to agents are marked as data, with no auto-approve | Nobody found in a distro. Detectors exist as libraries (StackOne defender, injectguard). Omarchy issue #14301 describes the gap. |
| 7 | Post-update "what changed on your machine" summary with one-click rollback of just that update | Partial: package changelogs, snapper rollback, btrfs snapshot diff tools. No attributed plain-language summary found. |
| 8 | Credential broker: agents use API keys without ever seeing them | Standalone only: Infisical Agent Vault, Docker sandbox credential proxies. |
| 9 | Agent control panel: running agents, their permissions, one kill switch | Partial: Omarchy agents panel shows usage; kill-switch tooling exists for agent platforms. Not found as an OS permission panel. |
| 10 | Signed, data-only fix recipes users can share (no executable content) | Nobody found. Axiom ADR-022 already plans data-only profiles. |
| 11 | Shareable setup profile: export apps, settings and look as one data file | Exists: NixOS declarative config, dotfile managers, Axiom planned Profiles. |
| 12 | Plain-language explanation of errors and crashes | Exists: Omarchy crash diagnosis by agent, Linux-AI OS "Doctor", standalone whyd and TuxGenie. |
| 13 | AI troubleshooter that fixes Wi-Fi, audio, drivers | Exists as standalone tools: TuxGenie, Local_LLM_Linux_Troubleshoot; agents used ad hoc. |
| 14 | Snapshot rollback of updates | Exists: Timeshift (Mint), snapper (openSUSE, Omarchy), Axiom's own rollback. |
| 15 | Boot menu entry to roll back a broken boot | Exists: grub-btrfs, Limine snapper integration. |
| 16 | Recovery partition / refresh install | Exists: Pop!_OS recovery partition. |
| 17 | Agent gets its own desktop and pointer | Exists: Omarchy PR #23352 (merged 15 Dec 2026), hypruse. |
| 18 | Agent sandbox limited to one workspace | Exists: Shadowfetch Firebreak; Microsoft Execution Containers on Windows. |
| 19 | Review and approve agent work with a record of changes and tests | Exists: Shadowfetch Mission Control. |
| 20 | Per-app network permission prompts | Exists: OpenSnitch (standalone, packaged widely). |
| 21 | Permission prompts for app access to files and devices | Exists: Ubuntu permissions prompting (snap, AppArmor). |
| 22 | Migrate files and settings from Windows | Exists: Migrate PC (paid, targets Linux Mint). |
| 23 | Natural-language file search | Exists: deepin Grand Search / Intelligent Search. |
| 24 | Undo for destructive shell commands | Standalone only: SafeShell; desktop trash for file managers. |
| 25 | Diagnostic bundle for bug reports | Exists: ubuntu-bug/apport style tools; Omarchy crash report flow. |
| 26 | Screen history search (Recall-like) | Standalone only: rewindos, OpenRecall. Axiom's AI design excludes continuous screenshots by default. |
| 27 | Built-in automation like macOS Shortcuts | Partial: Axiom plans Automate; scripting tools exist. Not novel. |
| 28 | Phone integration like macOS/iPhone | Exists: KDE Connect, GSConnect. |

### Ranked shortlist

*Score = impact × feasibility for a small team, each 1 to 5. Scores are my judgement, not measurements.*

| Rank | Idea | Impact | Feasibility | Score | Effort |
| --- | --- | --- | --- | --- | --- |
| 1 | Change Ledger with per-change undo | 5 | 4 | 20 | M |
| 2 | Switch Check report from the live USB | 4 | 4 | 16 | S-M |
| 3 | Try-Before-Apply fixes on a snapshot clone | 5 | 3 | 15 | M-L |
| 4 | Post-update "what changed" summary | 3 | 4 | 12 | S-M |
| 5 | Untrusted-input fence for agent inputs | 4 | 3 | 12 | M |
| 6 | Separate OS identity per agent | 4 | 3 | 12 | M |
| 7 | Agent control panel with kill switch | 3 | 3 | 9 | M |
| 8 | Signed data-only fix recipes | 3 | 3 | 9 | M |
| 9 | Credential broker for agents | 3 | 2 | 6 | L |
| 10 | System-wide default AI assistant portal | 3 | 2 | 6 | L |

Build first: the Change Ledger, Try-Before-Apply, and Switch Check. (Superseded by the programmer-first direction at the top, which recommends Axiom Hosts, the Tunnel board and zero-motion defaults.) The ledger is the base the other two record into, Try-Before-Apply is the safety story that sets Axiom apart from agents that run with permission bypass, and Switch Check helps the people who have not switched yet and needs no AI runtime.

### 1. Change Ledger with per-change undo

- **What it does:** A Settings page and panel view listing every system change in time order: package installs, updates, settings changes, and agent actions. Each entry shows who made it (you, an update, or a named agent), what changed (files, packages, config diff), and offers "undo this change" where it is safe, not only "roll back everything".
- **Pain it solves:** Users can't tell what an agent or update changed. After Fedora found an uninvited AI agent working under a contributor's account, "Nobody can produce a complete list of what it changed" ([https://www.stackone.com/blog/ai-agent-identity-lessons-from-fedoras-rogue-agent/](https://www.stackone.com/blog/ai-agent-identity-lessons-from-fedoras-rogue-agent/)). An Omarchy user whose agent made the system unusable learned "the importance of creating recent snapshots" ([https://www.reddit.com/r/omarchy/comments/1ww3otw/had_my_first_ai_oopsie/](https://www.reddit.com/r/omarchy/comments/1ww3otw/had_my_first_ai_oopsie/)).
- **Why distros haven't:** Changes come from many tools (pacman, settings apps, editors, agents) with no shared record or actor identity. Snapshots restore whole states, and config tracking tools like etckeeper only cover /etc.
- **Fit with Axiom:** axiom-pkgd already gates package changes; ADR-023 proposes actor identity and one audit format as seams. Snapshots give the diffs (btrfs snapshot diff tools exist). The Quickshell Settings app can host the timeline.
- **Effort and moat:** M. The moat is integration: it only works well if all privileged changes pass through one narrow helper, which Axiom already requires.

### 2. Switch Check report from the live USB (superseded context)

> **Superseded:** This idea targets people switching from Windows. With the programmer-first direction, see "Programmer-first direction" at the top instead.

- **What it does:** Before installing, the live session checks Wi-Fi, GPU, audio, Bluetooth, suspend support and printers, and lets the user list Windows apps and games they rely on. It returns a plain report: works, needs setup, or dealbreaker, with alternatives.
- **Pain it solves:** Driver problems sent one switcher back to Windows after "an entire week just trying to get basic drivers working" ([https://www.reddit.com/r/linuxsucks/comments/1unw7lw/i_tried_switching_to_linux_zorin_os_and_ended_up/](https://www.reddit.com/r/linuxsucks/comments/1unw7lw/i_tried_switching_to_linux_zorin_os_and_ended_up/)). Anti-cheat games and Adobe apps are common reasons to stay ([https://x.com/yashanktwt/status/2136879907041112465](https://x.com/yashanktwt/status/2136879907041112465)).
- **Why distros haven't:** Compatibility data lives on websites (ProtonDB, community checkers) and hardware probes are separate tools; installers focus on disks and users.
- **Fit with Axiom:** The live desktop installer (ADR-035) is the natural place. The Hub catalogue already maps apps, and ADR-022 plans a Windows on-ramp with honest compatibility status.
- **Effort and moat:** S-M for hardware checks; app and game status needs a maintained dataset. Weak moat alone, strong as the first step of a guided switch.

### 3. Try-Before-Apply fixes on a snapshot clone

- **What it does:** A proposed fix (from the user or an agent) is applied first to a writable snapshot or container copy of the system. Axiom runs checks (does Wi-Fi connect, does audio play, does it boot), shows the diff, and only then applies the same typed steps to the real system, with a snapshot taken first.
- **Pain it solves:** AI fixes can make things worse: "Within two commands... it managed to brick both Void and Bazzite" ([https://www.reddit.com/r/linux4noobs/comments/1oevp1r/warning_against_using_llms_to/](https://www.reddit.com/r/linux4noobs/comments/1oevp1r/warning_against_using_llms_to/)). Another user said an AI "broke everything" on Omarchy ([https://x.com/Ariadnavozz/status/2135806045197140005](https://x.com/Ariadnavozz/status/2135806045197140005)).
- **Why distros haven't:** Testing a system change needs snapshots, a way to boot or simulate the clone, and typed changes that can be replayed. Most distros let any tool change the system directly.
- **Fit with Axiom:** btrfs snapshots and rollback exist; axiom-pkgd actions are typed and replayable; QEMU acceptance tests show how to check a booted system. Hardware-dependent checks (Wi-Fi, GPU) can't be fully tested in a clone, so the report must say what was and wasn't verified.
- **Effort and moat:** M-L. Strong moat: combines snapshots, typed actions and verification, which few projects have together.

### 4. Post-update 'what changed' summary

- **What it does:** After each update, show which packages, kernels, drivers and settings changed, what is new or removed, and a one-click rollback of that update.
- **Pain it solves:** Updates break things: an Omarchy update broke superwhisper ([https://x.com/mardieelse/status/2127920378039144637](https://x.com/mardieelse/status/2127920378039144637)), and a beginner left Omarchy after an update replaced the file manager ([https://www.reddit.com/r/DistroHopping/comments/1yg4zeb/my_experience_with_omarchy_a_beginners_honest_take/](https://www.reddit.com/r/DistroHopping/comments/1yg4zeb/my_experience_with_omarchy_a_beginners_honest_take/)).
- **Why distros haven't:** Package managers log transactions, but desktops rarely turn them into a readable summary tied to a snapshot.
- **Fit with Axiom:** Updates already go through axiom-pkgd with a snapshot first, so the before and after states are known. Can be built as a view of the Change Ledger.
- **Effort and moat:** S-M. Moderate moat; best shipped as part of the ledger.

### 5. Untrusted-input fence for agent inputs

- **What it does:** Any log, crash report, file or web page handed to an agent is wrapped and labelled as untrusted data. Agents started this way never run with auto-approve, and any action they propose still goes through typed approval.
- **Pain it solves:** Omarchy issue #14301 reports crash metadata spliced unfenced into the diagnosis prompt, with agents on that path launched with permission-bypass flags ([https://github.com/omacom/omarchy/issues/14301](https://github.com/omacom/omarchy/issues/14301)).
- **Why distros haven't:** Agent integration is new, and prompt injection is usually treated as the model vendor's problem.
- **Fit with Axiom:** ADR-023 already proposes an untrusted-content wrapper seam, and ADR-047 rules out auto-approve flags.
- **Effort and moat:** M. Moderate moat; a trust feature that supports the ledger and Try-Before-Apply.

### 6. Separate OS identity per agent

- **What it does:** Each agent runs as its own user or sandbox identity with its own keys, so its actions are attributable and its access can be revoked without affecting you.
- **Pain it solves:** An agent started from your terminal inherits your SSH keys and tokens, and server logs can't tell it from you ([https://jrobineau.com/en/blog/2026-12-22-ai-agent-logged-in-as-me-own-identity.html](https://jrobineau.com/en/blog/2026-12-22-ai-agent-logged-in-as-me-own-identity.html)).
- **Why distros haven't:** Desktop agents are launched as ordinary user processes; separating them needs user management, credential handling and app integration.
- **Fit with Axiom:** ADR-023 plans a broker under a dedicated unprivileged UID in Phase 11. ADR-047 currently lets agents run in the user's normal shell, so this would extend it.
- **Effort and moat:** M. Good moat when combined with the ledger's actor identity.

### 7. Agent control panel with kill switch

- **What it does:** One panel showing running agents, what each may do, resource and cost use, and a single control that stops all agents.
- **Pain it solves:** Users want to know how much control agents get: "im super curious how much control they actually hand over to the agent" ([https://x.com/mathiasklassen/status/2135089142434251172](https://x.com/mathiasklassen/status/2135089142434251172)).
- **Why distros haven't:** Agents are third-party CLIs with their own permission systems; the OS doesn't track them as a class.
- **Fit with Axiom:** ADR-023 says background runs are transient systemd units so "kill is one command"; ADR-047 plans a usage panel.
- **Effort and moat:** M. Low to moderate moat, since Omarchy already has an agents panel for usage.

### 8. Signed, data-only fix recipes

- **What it does:** A fix that worked (for example a Wi-Fi quirk) is saved as a signed list of typed actions, with no scripts. Others can import it, preview it in the ledger, and undo it.
- **Pain it solves:** Users get "conflicting, and quite frankly, unhelpful information" when searching for driver fixes ([https://www.reddit.com/r/omarchy/comments/1x7wypl/omarchy_agent_bug_fix_and_why_im_thankful_for_it/](https://www.reddit.com/r/omarchy/comments/1x7wypl/omarchy_agent_bug_fix_and_why_im_thankful_for_it/)).
- **Why distros haven't:** Shared fixes are usually shell scripts, which are risky to run; ADR-022 cites the KDE Store incident with code-running themes.
- **Fit with Axiom:** Depends on typed actions and the ledger; ADR-022 seam S9 bans executable user content without an ADR.
- **Effort and moat:** M. Moat grows with a community library, which takes time.

### 9. Credential broker for agents

- **What it does:** Agents call services through a local broker that adds the API key, so the agent and model never see the secret.
- **Pain it solves:** A developer couldn't find a proper way to store AI API keys on Linux ([https://www.ericburel.tech/blog/agentic-linux-distribution](https://www.ericburel.tech/blog/agentic-linux-distribution)); prompt injection can make agents leak secrets they hold ([https://infisical.com/blog/agent-vault-the-open-source-credential-proxy-and-vault-for-agents](https://infisical.com/blog/agent-vault-the-open-source-credential-proxy-and-vault-for-agents)).
- **Why distros haven't:** Secrets for agents are handled by developer tools and vault products, not desktops.
- **Fit with Axiom:** ADR-049 keyring and the secretRef seam in ADR-023. Could integrate a standalone proxy such as Infisical Agent Vault rather than build one.
- **Effort and moat:** L if built from scratch. Low moat if existing proxies are adopted.

### 10. System-wide default AI assistant portal

- **What it does:** The user picks a default AI assistant in Settings; any app can send it a prompt and context through one interface, without each app needing its own API key.
- **Pain it solves:** "if an application supports AI, users often need to provide their own API key... They may need to repeat this in every application." ([https://reddit.com/r/linuxapps/comments/1ysj62b/what_if_linux_had_a_systemwide_default_ai/](https://reddit.com/r/linuxapps/comments/1ysj62b/what_if_linux_had_a_systemwide_default_ai/))
- **Why distros haven't:** It needs agreement across desktops and AI clients on a common interface; proposals exist as URI specs but no distro was found shipping one.
- **Fit with Axiom:** The provider router in docs/ai and the planned ActionService could back it; it depends on the Phase 12 AI layer.
- **Effort and moat:** L, and adoption depends on other apps. Low moat unless it becomes a standard.

### Novelty sources

- [System-wide default AI assistant idea](https://reddit.com/r/linuxapps/comments/1ysj62b/what_if_linux_had_a_systemwide_default_ai/) (Reddit r/linuxapps)
- [ai:// universal URI scheme proposal](https://zenodo.org/records/19048296) (Zenodo)
- [Omarchy gives the agent a desktop of its own](https://omarchycentral.com/news/omarchys-agent-is-getting-a-desktop-of-its-own-with-its-own-pointer-and-keyboard/) (Omarchy Central)
- [Shadowfetch Linux changelog (Mission Control, Firebreak)](https://www.shadowfetchlinux.org/changelog) (Shadowfetch)
- [Can I Switch to Linux? App and Game Checker](https://leveluplinux.com/tools/can-i-switch) (LevelUpLinux)
- [Your AI agent logs in as you](https://jrobineau.com/en/blog/2026-12-22-ai-agent-logged-in-as-me-own-identity.html) (Jules Robineau)
- [Fedora's rogue agent and the audit that can't be completed](https://www.stackone.com/blog/ai-agent-identity-lessons-from-fedoras-rogue-agent/) (StackOne)
- [SafeShell: undo for destructive shell commands](https://www.reddit.com/r/LocalLLaMA/comments/1pkphs3/undo_for_destructive_shell_commands_used_by_ai) (Reddit r/LocalLLaMA)
- [TuxGenie AI Linux assistant](https://tuxgenie.com/) (TuxGenie)
- [Linux updates with an undo function](https://www.theregister.com/software/2024/08/01/linux-updates-with-an-undo-function-some-distros-have-that/618233) (The Register)
- [Ubuntu permissions prompting](https://discourse.ubuntu.com/t/ubuntu-desktop-s-24-10-dev-cycle-part-5-introducing-permissions-prompting/47963) (Ubuntu Discourse)
- [OpenSnitch application firewall](https://linuxmind.dev/2026/12/07/opensnitch-application-firewall-linux/) (linuxmind.dev)
- [Migrate PC: Windows to Linux migration](https://www.linuxtechmore.com/migrate-pc-automate-windows-to-linux-migration) (Linux Tech More)
- [Pop!_OS recovery partition](https://system76.com/support/pop-recovery/) (System76)
- [Agent Vault credential proxy](https://infisical.com/blog/agent-vault-the-open-source-credential-proxy-and-vault-for-agents) (Infisical)

## Sources

- [Axiom repository](https://github.com/Prof-bilal/Axiom) (GitHub)
- [Axiom-omarchy (fork of Omarchy)](https://github.com/Prof-bilal/Axiom-omarchy) (GitHub)
- [evereye-linux](https://github.com/Prof-bilal/evereye-linux) (GitHub)
- [Best AI Operating Systems in 2026, Tested](https://computingforgeeks.com/best-ai-operating-systems/) (ComputingForGeeks)
- [Linux-AI OS Review](https://computingforgeeks.com/linux-ai-os-review/) (ComputingForGeeks)
- [AI-focused Linux distros](https://itsfoss.com/ai-focused-linux-distros/) (It's FOSS)
- [Kora: Linux desktop built for AI nerds](https://www.wired.com/story/kora-new-linux-based-desktop-operating-system-is-built-for-ai-nerds/) (WIRED)
- [Omarchy: Any User Process Can Escalate to Root](https://0xcc.io/posts/omarchy-root-creds/) (0xcc.io)
- [Omarchy crash-diagnosis prompt injection, issue #14301](https://github.com/omacom/omarchy/issues/14301) (GitHub)
- [Key Components of a Linux Distribution for AI agents](https://www.ericburel.tech/blog/agentic-linux-distribution) (Eric Burel)
- [Steam Survey November 2026](https://www.gamingonlinux.com/2026/12/linux-steamos-jump-back-above-4-percent-on-the-steam-survey-for-november-2026/) (GamingOnLinux)

---

Limits: Reddit's JSON API returned 403, so Reddit threads were read through the web fetch tool, which returns the post but not always the comments. X results are relevance-ranked samples, not a full survey. Repo findings come from reading files and commit messages; nothing was built or booted.
