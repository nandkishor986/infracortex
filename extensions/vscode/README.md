# InfraCortex — DevOps AI agents for GitHub Copilot & Claude Code

**One click** gives you expert DevOps agents for **Terraform (Azure/AWS)**, **Kubernetes/AKS**, **Docker** and **FinOps** — in **GitHub Copilot** and **Claude Code** — backed by real scanners on your machine, a destructive-command guard, and a self-learning skill memory.

## Free and Pro

| | Free | Pro (14-day free trial) |
|---|:---:|:---:|
| **Terraform Expert**: review, write, plan → apply, import, refactor, Azure-icon diagrams | ✔ | ✔ |
| Terraform scanner, destructive-command guard, typed reports | ✔ | ✔ |
| **Kubernetes Expert**: manifests, Helm, Argo CD, cluster troubleshooting | | ✔ |
| **Docker Expert**: studies your app, secure Dockerfiles, container troubleshooting | | ✔ |
| **FinOps Expert**: cost estimates, waste, rightsizing, budgets | | ✔ |
| **DevOps Expert**: everything combined, end-to-end deploys | | ✔ |
| Kubernetes/Docker/FinOps scanners, price lookups, CortexWeave memory, live HUD | | ✔ |

Run **InfraCortex: Start 14-day Pro Trial** (no card needed), or **InfraCortex: Buy Pro**, then **Enter Pro License Key**. Pay once in INR with Razorpay (UPI, cards, netbanking, wallets) for a monthly or yearly pass; nothing renews automatically. Pro keeps working offline for 7 days between license checks. **Enable in Claude Code** installs the open-source Community plugin (Terraform Expert).

## What you get after installing (Pro)

| | GitHub Copilot | Claude Code |
|---|---|---|
| Agents | **terraform-expert · kubernetes-expert · docker-expert · finops-expert · devops-expert** in the agent picker — ready immediately | same agents + **overseer**, after one click on **Enable in Claude Code** |
| Skills | `terraform-playbook`, `kubernetes-playbook`, `docker-playbook`, `finops-playbook`, `azure-diagrams` | the same, as `/infracortex:terraform-playbook …` |
| Tools | built-in **InfraCortex MCP server** (no `mcp.json`, no Node install): `tf_scan`, `k8s_triage`, `docker_audit`, `docker_verify`, `finops_scan`, `az_price`, `azure_diagram`, `check_command`, `search_skills`, `pull_skill`, `agent_activity` | the plugin's scripts + official Terraform / Azure / Kubernetes MCP servers |
| Safety & learning | Copilot asks before running commands | **guard hook** (blocks destroy / auto-approve / RG deletes), typed reports, **self-learning**, **CortexWeave** skill memory with human review, live on-screen **HUD** |

## Get started (3 clicks)
1. **Install** this extension. The *Get started with InfraCortex* walkthrough opens.
2. **Install missing tools** — checks Git (+ Git Bash on Windows), Python, jq and the scanners (terraform, tflint, trivy, hadolint, kubectl, Azure CLI, Docker) and installs what's missing with winget / Homebrew / apt in a visible terminal. Restart VS Code afterwards.
3. **Enable in Claude Code** (optional) — adds the InfraCortex plugin to Claude Code.

Then:
- **Copilot:** open Copilot Chat → **Agent** mode → pick **terraform-expert** → *"review infra/ for security"*.
- **Claude Code:** `/infracortex:terraform-playbook review the KV module in infra/` · `/infracortex:team . review` · `/infracortex:devops-expert <task>`.

The status bar shows **InfraCortex ready** or what's missing; click it to re-check.

## Also included: one-click scans (no AI, no tokens)
Right-click a folder → *Terraform: Scan Folder*, *Kubernetes: Review Manifests*, *Terraform: Cost*, *Diagram: Spec from Terraform*; right-click a Dockerfile → *Docker: Audit*, *Build → Run → Diagnose*. Findings land in the **Problems** panel with rule IDs and severities.

## Settings
`devopsAgents.currency` (INR) · `devopsAgents.defaultRegion` · `devopsAgents.bashPath` / `pythonPath` (auto-detected) · `devopsAgents.terraformInit` · `devopsAgents.installOptionalTools`.

## Privacy & security
Everything runs locally with your own credentials. Your code, plans and prompts never leave your machine through InfraCortex. The one network call the extension makes is the **Pro license check**: it sends your license key and a random installation ID about once a day. Free users make no calls. Tools are only installed after you confirm, in a terminal you can see. Community source, issues and security policy: **https://github.com/nandkishor986/infracortex** (MIT).
