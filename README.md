# InfraCortex Community: the open-source Terraform Expert for Claude Code and GitHub Copilot

[![ci](https://github.com/nandkishor986/infracortex/actions/workflows/ci.yml/badge.svg)](https://github.com/nandkishor986/infracortex/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) [![Contributions welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg)](CONTRIBUTING.md)

The **Terraform Expert** reviews and writes Terraform for Azure and AWS. It covers style, security, modules, `.tftest.hcl` tests and policy. It provisions infrastructure end to end: you review the plan, say **"apply"**, and it applies and verifies. It also imports existing resources, refactors code into modules with `moved` blocks, and draws **architecture diagrams** with official Azure icons. It returns **typed reports**, and it refuses destructive commands unless you approve them.

Built by Nandu · upinclouds · MIT licensed · contributions welcome.

## Editions

| | **Community** (this repo, MIT) | **Pro** ([VS Code Marketplace](https://marketplace.visualstudio.com/items?itemName=upinclouds.infracortex)) |
|---|:---:|:---:|
| Terraform Expert: review, write, plan → apply, import, refactor, diagrams | ✔ | ✔ |
| Terraform scanner, command guard, typed report contract | ✔ | ✔ |
| Kubernetes Expert: manifests, Helm, Argo CD, cluster troubleshooting | | ✔ |
| Docker Expert: studies the app, secure Dockerfiles, container troubleshooting | | ✔ |
| FinOps Expert: cost estimates, waste, rightsizing, budgets | | ✔ |
| DevOps Expert: all experts combined, end-to-end deploys | | ✔ |
| Team mode, CortexWeave skill memory, overseer, live HUD | | ✔ |

The Pro extension includes a free 14-day trial. Its Terraform Expert stays free forever.

## Quick start

**Claude Code**
```bash
git clone https://github.com/nandkishor986/infracortex.git
claude plugin marketplace add ./infracortex
claude plugin install infracortex@upinclouds
```
Then try `/infracortex:terraform-expert review ./infra` or `/infracortex:terraform-expert create a private storage account in eastus2`.

**VS Code + GitHub Copilot:** build the extension with `bash extensions/build.sh --edition community` and install it with `code --install-extension dist/infracortex-community-<version>.vsix`. Then pick **terraform-expert** in the Copilot agent picker.

## Prerequisites
Terraform ≥ 1.6, Python ≥ 3.10, Git Bash on Windows. Optional: Docker (for the HashiCorp Terraform MCP server), Azure CLI / AWS CLI for live lookups, Graphviz + `pip install diagrams` for PNG diagrams.

## What it does

| Task | How |
|---|---|
| **Review** | runs `tf-scan.sh` (fmt, validate, tflint, checkov when installed), then a style and security checklist. Findings come with rule IDs (`contracts/RULES.md`). |
| **Write** | standard module layout. On Azure it prefers Azure Verified Modules, and it adds `.tftest.hcl` tests. |
| **Provision** | write → verify gate → `plan -out` → your **apply** → apply the saved plan → verify. |
| **Import / refactor** | `import` blocks + `-generate-config-out`, `moved` blocks instead of `state mv`. |
| **Diagram** | `scripts/azdiagram.py from-tf <dir>` → `.drawio` (+ PNG/SVG). |

## Safety
`scripts/guard.py` runs before every shell command. It **denies** `terraform destroy`, `-auto-approve`, state pushes and resource-group deletes. It **asks** before `apply`. Approval covers one action only.

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md). Tests: `python -m unittest discover -s tests`.

## License
MIT. See [LICENSE](LICENSE).
