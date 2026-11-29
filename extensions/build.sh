#!/usr/bin/env bash
# Build the extensions into dist/ for one edition:
#   --edition pro        (default) VS Code Marketplace build: Terraform free, other experts need Pro/trial  → infracortex-<ver>.vsix
#   --edition community  open-source build: Terraform only, no licensing                                   → infracortex-community-<ver>.vsix/.mcpb
#   --edition owner      maintainer's personal build: everything unlocked, NEVER publish                   → infracortex-owner-<ver>-PERSONAL.vsix/.mcpb
# Pro release builds read INFRACORTEX_LICENSE_PUBLIC_KEY (PEM), INFRACORTEX_LICENSE_SERVER and INFRACORTEX_BUY_URL from the env.
# Needs: node ≥18, npm, python. Uses npx @anthropic-ai/mcpb and @vscode/vsce (pinned).
set -euo pipefail
EDITION=pro
while [[ $# -gt 0 ]]; do case "$1" in --edition) EDITION="$2"; shift 2;; *) echo "unknown arg $1" >&2; exit 2;; esac; done
[[ "$EDITION" =~ ^(pro|community|owner)$ ]] || { echo "edition must be pro, community or owner" >&2; exit 2; }
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; DIST="$ROOT/dist"; mkdir -p "$DIST"
PY=$(for c in python3 python; do "$c" -c "" 2>/dev/null && { echo "$c"; break; }; done)
[[ -n "$PY" ]] || { echo 'python not found' >&2; exit 1; }
winpath(){ if command -v cygpath >/dev/null 2>&1; then cygpath -m "$1"; else printf '%s' "$1"; fi; }
ED(){ "$PY" "$(winpath "$ROOT/scripts/editions.py")" "$@"; }
VER=$(cd "$ROOT" && "$PY" -c "import json;print(json.load(open('.claude-plugin/plugin.json'))['version'])")
[[ -n "$VER" ]] || { echo 'cannot read plugin version'; exit 1; }
if [[ "$EDITION" == community && ! -f "$ROOT/scripts/cortexweave.py" ]]; then PRUNE=no; else PRUNE=$([[ "$EDITION" == community ]] && echo yes || echo no); fi
bundle(){ rm -rf "$1/scripts" "$1/contracts" "$1/examples"; cp -R "$ROOT/scripts" "$ROOT/contracts" "$ROOT/examples" "$1/"; find "$1/scripts" -name '__pycache__' -prune -exec rm -rf {} +
          cp "$ROOT/LICENSE" "$1/LICENSE"; [[ "$PRUNE" == yes ]] && ED prune-bundle "$(winpath "$1")"; return 0; }
SUFFIX=$([[ "$EDITION" == pro ]] && echo "" || echo "-$EDITION"); TAIL=$([[ "$EDITION" == owner ]] && echo "-PERSONAL" || echo "")

# Claude Desktop .mcpb has no license check, so it is only built for community and owner
if [[ "$EDITION" != pro ]]; then
  echo "== Claude Desktop extension ($EDITION)"
  D=$(mktemp -d); cp -R "$ROOT/extensions/claude-desktop/." "$D/"; bundle "$D"
  (cd "$D" && npm install --omit=dev --no-audit --no-fund --loglevel=error && npx -y @anthropic-ai/mcpb@2.1.2 validate manifest.json && npx -y @anthropic-ai/mcpb@2.1.2 pack . "$DIST/infracortex$SUFFIX-$VER$TAIL.mcpb")
  rm -rf "$D"
fi

echo "== VS Code extension ($EDITION edition: Copilot agents + skills + built-in MCP server + setup)"
V=$(mktemp -d); cp -R "$ROOT/extensions/vscode/." "$V/"; bundle "$V"
ED vscode-package "$EDITION" "$(winpath "$V/package.json")"
if [[ "$EDITION" == pro ]]; then
  ED release-config "$(winpath "$V/package.json")" "$(winpath "$V/src/license.js")"
  [[ -n "${INFRACORTEX_LICENSE_PUBLIC_KEY:-}" ]] || echo "WARNING: no INFRACORTEX_LICENSE_PUBLIC_KEY: this build can only run Free + trial (fine for testing, not for release)" >&2
else
  cp "$ROOT/LICENSE" "$V/LICENSE"
fi
[[ "$EDITION" == pro && -f "$ROOT/LICENSE-PRO.md" ]] && cp "$ROOT/LICENSE-PRO.md" "$V/LICENSE.md" && rm -f "$V/LICENSE"
# tests first: activation simulates a first start (it fills in paths), so run it before the agents/skills are added
(cd "$V" && node test/parse.test.js && node test/activate.test.js && node test/setup.test.js && { [[ ! -f test/license.test.js ]] || node test/license.test.js; })
# Copilot custom agents (overseer stays Claude-Code-only: it curates memory through hooks); paths fixed at first activation
"$PY" "$(winpath "$ROOT/scripts/make-copilot-agents.py")" --out "$(winpath "$V/agents")" --root "{{INFRACORTEX_ROOT}}" --exclude "$(ED copilot-excludes "$EDITION")"
# Expert skills for Copilot (chatSkills): same SKILL.md files as the Claude Code plugin
mkdir -p "$V/skills"; for s in $(ED copilot-skills "$EDITION"); do cp -R "$ROOT/skills/$s" "$V/skills/"; done
find "$V/skills" -name '*.md' -exec sed -i 's#${CLAUDE_PLUGIN_ROOT}#{{INFRACORTEX_ROOT}}#g' {} +
# MCP server, run by VS Code's own Node (ELECTRON_RUN_AS_NODE): no Node install, no mcp.json
mkdir -p "$V/mcp"; cp -R "$ROOT/extensions/claude-desktop/server" "$ROOT/extensions/claude-desktop/package.json" "$V/mcp/"
(cd "$V/mcp" && npm install --omit=dev --no-audit --no-fund --loglevel=error   && npx -y esbuild@0.25.5 server/index.js --bundle --platform=node --format=esm --target=node20 --log-level=warning        "--banner:js=import { createRequire as __cr } from 'module'; const require = __cr(import.meta.url);" --outfile=server/index.bundle.js   && mv server/index.bundle.js server/index.js && rm -rf node_modules package-lock.json)   # one file instead of ~3,500
# guards: placeholder (never a build-machine path); every chatAgent/chatSkill in the manifest exists
if grep -rlE '([A-Za-z]:/|/tmp/|/Users/)[^ ]*/(scripts|contracts)/' "$V/agents" "$V/skills" >/dev/null; then echo "ERROR: absolute path leaked into bundled agents/skills" >&2; exit 1; fi
grep -q '{{INFRACORTEX_ROOT}}' "$V/agents/terraform-expert.agent.md" || { echo "ERROR: placeholder missing in bundled agents" >&2; exit 1; }
(cd "$V" && node -e "const p=require('./package.json'),fs=require('fs');for(const x of [...p.contributes.chatAgents,...p.contributes.chatSkills])if(!fs.existsSync(x.path)){console.error('ERROR: missing '+x.path);process.exit(1)}")
(cd "$V" && npx -y @vscode/vsce@4.1.1 package --no-dependencies --allow-missing-repository -o "$DIST/infracortex$SUFFIX-$VER$TAIL.vsix")
rm -rf "$V"; ls -la "$DIST"
[[ "$EDITION" != owner ]] || echo "Owner build: install it yourself (code --install-extension dist/infracortex-owner-$VER-PERSONAL.vsix). Never upload it anywhere."
