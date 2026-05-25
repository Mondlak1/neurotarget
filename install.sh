#!/usr/bin/env bash
# NeuroTarget installer for Claude Code and Codex CLI.
#
# Usage:
#   curl -sSL https://raw.githubusercontent.com/Mondlak1/neurotarget/main/install.sh | bash
#
# Installs:
#   $HOME/.neurotarget/           — shared tools, KB, demo files
#   $HOME/.claude/skills/neurotarget/SKILL.md         (Claude Code)
#   $HOME/.claude/skills/dopaminemaxxing/SKILL.md     (Claude Code)
#   $HOME/.codex/skills/neurotarget/SKILL.md          (Codex CLI, if present)
#   $HOME/.codex/skills/dopaminemaxxing/SKILL.md      (Codex CLI, if present)

set -e

REPO_URL="${NEUROTARGET_REPO:-https://github.com/Mondlak1/neurotarget.git}"
INSTALL_DIR="${NEUROTARGET_HOME:-$HOME/.neurotarget}"
SKILLS=(neurotarget dopaminemaxxing)

echo "→ NeuroTarget installer"
echo "  repo:   $REPO_URL"
echo "  shared: $INSTALL_DIR"
echo

# Refresh the shared install
if [ -d "$INSTALL_DIR/.git" ]; then
    echo "→ Updating existing install at $INSTALL_DIR"
    (cd "$INSTALL_DIR" && git pull --ff-only)
else
    [ -d "$INSTALL_DIR" ] && rm -rf "$INSTALL_DIR"
    echo "→ Cloning to $INSTALL_DIR"
    git clone --depth 1 "$REPO_URL" "$INSTALL_DIR"
fi

# Install each skill into Claude Code and (if present) Codex
install_skill() {
    local agent_root="$1"  # ~/.claude or ~/.codex
    local skill_name="$2"
    local src="$INSTALL_DIR/skills/$skill_name"
    local dst="$agent_root/skills/$skill_name"

    if [ ! -d "$src" ]; then
        echo "  ⚠ skipping $skill_name — not found in repo"
        return
    fi
    mkdir -p "$dst"
    cp -r "$src/"* "$dst/"
    echo "  ✓ $agent_root/skills/$skill_name/"
}

if [ -d "$HOME/.claude" ]; then
    echo "→ Installing for Claude Code"
    for s in "${SKILLS[@]}"; do install_skill "$HOME/.claude" "$s"; done
else
    echo "→ Claude Code not detected (no $HOME/.claude) — skipping"
fi

if [ -d "$HOME/.codex" ]; then
    echo "→ Installing for Codex CLI"
    for s in "${SKILLS[@]}"; do install_skill "$HOME/.codex" "$s"; done
else
    echo "→ Codex CLI not detected (no $HOME/.codex) — skipping"
fi

# Python deps (best-effort, non-fatal)
if command -v pip >/dev/null 2>&1; then
    echo "→ Installing Python deps (requests, opencv-python)"
    pip install --quiet --user -r "$INSTALL_DIR/requirements.txt" || \
        echo "  ⚠ pip install failed — install manually: pip install -r $INSTALL_DIR/requirements.txt"
fi

echo
echo "✓ Installed."
echo
echo "Try it in Claude Code:"
echo "    /dopaminemaxxing"
echo "    /neurotarget"
echo
echo "Or run the CLI directly:"
echo "    python $INSTALL_DIR/neurotarget.py recommend dopaminemaxxing"
echo "    python $INSTALL_DIR/neurotarget.py fix ./styles.css dopaminemaxxing --colors"
