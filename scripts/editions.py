#!/usr/bin/env python3
"""InfraCortex editions: one source (the private infracortex-pro repo), three builds.

  community  open source (MIT): Terraform Expert, scanners for Terraform, guard, report contract, diagrams. No licensing.
  pro        VS Code Marketplace: everything; Terraform free, the other experts need a Pro license or the 14-day trial.
  owner      the maintainer's personal build: everything unlocked, no license checks. Never published.

Usage:
  python scripts/editions.py vscode-package <edition> <package.json>   patch a staged extension manifest in place
  python scripts/editions.py copilot-excludes <edition>                agents make-copilot-agents.py should skip
  python scripts/editions.py copilot-skills <edition>                  skills to bundle as Copilot chatSkills
  python scripts/editions.py prune-bundle <staged-dir>                 drop Pro files from a staged community bundle
  python scripts/editions.py release-config <package.json> <license.js>  embed public key + URLs (env INFRACORTEX_*)
  python scripts/editions.py export-community <dest-dir>               write the open-source tree into <dest-dir>
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EDITIONS = ("community", "pro", "owner")
COPILOT_SKILLS = ("terraform-playbook", "kubernetes-playbook", "docker-playbook", "finops-playbook", "azure-diagrams")


def manifest() -> dict:
    return json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))


def is_pro(rel: str, m: dict | None = None) -> bool:
    m = m or manifest()
    rel = rel.replace("\\", "/").strip("/")
    parts = rel.split("/")
    if len(parts) >= 2 and parts[0] == "agents" and Path(parts[1]).stem in m["pro_agents"]:
        return True
    if len(parts) >= 2 and parts[0] == "skills" and parts[1] in m["pro_skills"]:
        return True
    # the Copilot build copies playbooks under extensions/vscode/skills — same rule
    if len(parts) >= 4 and parts[:3] == ["extensions", "vscode", "skills"] and parts[3] in m["pro_skills"]:
        return True
    return any(rel == p or rel.startswith(p.rstrip("/") + "/") for p in m["pro_paths"])


def _is_pro_skill_path(path: str, m: dict) -> bool:
    return any(f"/{s}/" in f"/{path.strip('./')}/" for s in m["pro_skills"])


def patch_vscode_package(pkg: dict, edition: str) -> dict:
    """Return the extension manifest for one edition (mutates and returns pkg)."""
    if edition not in EDITIONS:
        raise SystemExit(f"unknown edition {edition!r} (use {', '.join(EDITIONS)})")
    m = manifest()
    c = pkg["contributes"]
    pkg["infracortexEdition"] = edition
    if edition == "pro":
        pkg["pricing"] = "Trial"
        pkg["license"] = "SEE LICENSE IN LICENSE.md"   # LICENSE-PRO.md is shipped as LICENSE.md
        return pkg
    pkg["license"] = "MIT"

    drop_cmds = set(m["license_commands"])
    if edition == "community":
        drop_cmds |= set(m["pro_commands"])
        c["chatAgents"] = [a for a in c["chatAgents"] if a["name"] not in m["pro_agents"]]
        c["chatSkills"] = [s for s in c["chatSkills"] if not _is_pro_skill_path(s["path"], m)]
        pkg["pricing"] = "Free"
    else:  # owner
        pkg.pop("pricing", None)
        pkg["name"] = f"{pkg['name']}-owner"
        pkg["displayName"] = f"{pkg['displayName']} (Owner)"
        pkg["description"] = "PERSONAL BUILD, DO NOT PUBLISH. " + pkg["description"]
    for group in ("chatAgents", "chatSkills"):
        for item in c.get(group, []):
            item.pop("when", None)
            if "description" in item:
                item["description"] = item["description"].replace(" (Pro)", "")
    c["commands"] = [x for x in c["commands"] if x["command"] not in drop_cmds]
    for where, items in list(c.get("menus", {}).items()):
        c["menus"][where] = [x for x in items if x.get("command") not in drop_cmds]
    for w in c.get("walkthroughs", []):
        w["steps"] = [s for s in w["steps"] if s["id"] != "pro" and not any(f"command:{d}" in s["description"] for d in drop_cmds)]
    props = c.get("configuration", {}).get("properties", {})
    for k in ("devopsAgents.licenseServer", "devopsAgents.buyProUrl"):
        props.pop(k, None)
    return pkg


def community_hooks(hooks: dict) -> dict:
    """Claude Code hooks without the Pro scripts (HUD + CortexWeave live in agent_events.py)."""
    out = {}
    for event, groups in hooks.get("hooks", {}).items():
        kept = []
        for g in groups:
            hs = [h for h in g.get("hooks", []) if "agent_events.py" not in h.get("command", "")]
            if hs:
                g = {**g, "hooks": hs}
                if "matcher" in g and "terraform-expert" in g["matcher"]:
                    g["matcher"] = "^(infracortex:)?terraform-expert$"
                kept.append(g)
        if kept:
            out[event] = kept
    return {**hooks, "hooks": out}


def tracked_files() -> list[str]:
    r = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True)
    return [f for f in r.stdout.splitlines() if f and (ROOT / f).is_file()]


def export_community(dest: Path) -> list[str]:
    m = manifest()
    dest.mkdir(parents=True, exist_ok=True)
    # keep the destination's own .git; replace everything else
    for p in dest.iterdir():
        if p.name != ".git":
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    written = []
    for rel in tracked_files():
        if is_pro(rel, m):
            continue
        dst = dest / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / rel, dst)
        written.append(rel)
    # the open-source README is its own file (README.community.md → README.md)
    if (dest / "README.community.md").exists():
        (dest / "README.community.md").replace(dest / "README.md")
        written.remove("README.community.md")
    # rewrite the few files that mention Pro parts
    hp = dest / "hooks" / "hooks.json"
    hp.write_text(json.dumps(community_hooks(json.loads(hp.read_text(encoding="utf-8"))), indent=2) + "\n", encoding="utf-8")
    mp = dest / ".mcp.json"
    mcp = json.loads(mp.read_text(encoding="utf-8"))
    for s in m["pro_mcp_servers"]:
        mcp["mcpServers"].pop(s, None)
    mp.write_text(json.dumps(mcp, indent=2) + "\n", encoding="utf-8")
    vp = dest / "extensions" / "vscode" / "package.json"
    vp.write_text(json.dumps(patch_vscode_package(json.loads(vp.read_text(encoding="utf-8")), "community"), indent=2, ensure_ascii=False) + "\n",
                  encoding="utf-8")
    for meta in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        f = dest / meta
        f.write_text(f.read_text(encoding="utf-8").replace(
            "Kubernetes, Docker and FinOps", "Terraform (Pro adds Kubernetes, Docker and FinOps)"), encoding="utf-8")
    # anything left that still points at a Pro file is a broken link in the open-source tree
    leftovers = []
    names = [Path(p).name for p in m["pro_paths"] if "." in Path(p).name] + [f"{a}.md" for a in m["pro_agents"]]
    for rel in written:
        if rel.endswith((".md", ".json", ".py", ".sh", ".js", ".yml")) and rel not in ("editions.json", "scripts/editions.py", "CHANGELOG.md"):
            text = (dest / rel).read_text(encoding="utf-8", errors="ignore")
            hits = sorted({n for n in names if n in text})
            if hits:
                leftovers.append(f"{rel}: {', '.join(hits)}")
    return leftovers


def prune_bundle(bundle: Path) -> list[str]:
    """Remove Pro files from a staged extension folder (scripts/ copied from the repo, the rest from extensions/vscode or
    extensions/claude-desktop)."""
    removed = []
    for p in manifest()["pro_paths"]:
        for prefix in ("extensions/vscode/", "extensions/claude-desktop/", ""):
            if p.startswith(prefix) and (prefix or p.startswith(("scripts/", "config/"))):
                target = bundle / p[len(prefix):]
                if target.exists():
                    shutil.rmtree(target) if target.is_dir() else target.unlink()
                    removed.append(p)
                break
    return removed


def release_config(pkg_path: Path, license_js: Path, public_key: str, server: str, buy_url: str) -> None:
    """Pro release: embed the license service's public key and default URLs."""
    if public_key:
        js = license_js.read_text(encoding="utf-8")
        js = js.replace('const PRODUCTION_PUBLIC_KEY = "";', f"const PRODUCTION_PUBLIC_KEY = {json.dumps(public_key.strip())};")
        license_js.write_text(js, encoding="utf-8")
    pkg = json.loads(pkg_path.read_text(encoding="utf-8"))
    props = pkg["contributes"]["configuration"]["properties"]
    if server:
        props["devopsAgents.licenseServer"]["default"] = server
    if buy_url:
        props["devopsAgents.buyProUrl"]["default"] = buy_url
    pkg_path.write_text(json.dumps(pkg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd = argv[1]
    if cmd == "vscode-package" and len(argv) == 4:
        p = Path(argv[3])
        p.write_text(json.dumps(patch_vscode_package(json.loads(p.read_text(encoding="utf-8")), argv[2]), indent=2, ensure_ascii=False) + "\n",
                     encoding="utf-8")
        return 0
    if cmd == "copilot-excludes" and len(argv) == 3:
        ex = ["overseer"] + (manifest()["pro_agents"] if argv[2] == "community" else [])
        print(",".join(sorted(set(ex))))
        return 0
    if cmd == "copilot-skills" and len(argv) == 3:
        m = manifest()
        print(" ".join(s for s in COPILOT_SKILLS if argv[2] != "community" or s not in m["pro_skills"]))
        return 0
    if cmd == "prune-bundle" and len(argv) == 3:
        for r in prune_bundle(Path(argv[2])):
            print(f"pruned {r}")
        return 0
    if cmd == "release-config" and len(argv) == 4:
        import os
        release_config(Path(argv[2]), Path(argv[3]), os.environ.get("INFRACORTEX_LICENSE_PUBLIC_KEY", ""),
                       os.environ.get("INFRACORTEX_LICENSE_SERVER", ""), os.environ.get("INFRACORTEX_BUY_URL", ""))
        return 0
    if cmd == "export-community" and len(argv) == 3:
        left = export_community(Path(argv[2]).resolve())
        for line in left:
            print(f"note: still mentions a Pro file: {line}")
        print(f"community tree written to {argv[2]}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
