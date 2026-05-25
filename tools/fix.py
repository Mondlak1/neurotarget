"""
NeuroTarget: fix tool

Closes the loop on findings. Given a CSS file:
  1. Runs analyze to detect the dominant effect.
  2. If dominant effect is a dark pattern, auto-selects the pro-social
     alternative as the target; otherwise the user can pass an explicit target.
  3. Generates a SAFE rule-level patch — properly tokenizes the
     `animation:` / `transition:` shorthand so keyframe names, iteration
     counts, delays, and fill-modes are preserved (the bug in rewrite_css).
  4. Returns findings + patches + unified diff + estimated activations
     before/after.

Default is dry-run (no writes). Add --save to write a sibling file
`<stem>__<effect>.css`; add --apply to patch in place with a .bak backup.
"""
from __future__ import annotations
import difflib
import json
import re
import shutil
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"

sys.path.insert(0, str(Path(__file__).parent))
from analyze import analyze, analyze_css  # noqa: E402
from rewrite_css import EFFECT_CSS_PARAMS  # reuse target parameter tables  # noqa: E402


# ── CSS value token helpers ──────────────────────────────────────────────────

_TIMING_KEYWORDS = {
    "linear", "ease", "ease-in", "ease-out", "ease-in-out",
    "step-start", "step-end",
}
_TIMING_FUNC = re.compile(r"^(cubic-bezier|steps)\(", re.I)


def _parse_seconds(token: str) -> float | None:
    t = token.strip().lower()
    if t.endswith("ms"):
        try:
            return float(t[:-2]) / 1000.0
        except ValueError:
            return None
    if t.endswith("s"):
        try:
            return float(t[:-1])
        except ValueError:
            return None
    return None


def _is_duration(tok: str) -> bool:
    return _parse_seconds(tok) is not None


def _is_timing(tok: str) -> bool:
    t = tok.strip().lower()
    return t in _TIMING_KEYWORDS or bool(_TIMING_FUNC.match(t))


def _fmt_seconds(seconds: float) -> str:
    if seconds == int(seconds):
        return f"{int(seconds)}s"
    s = f"{seconds:.2f}".rstrip("0").rstrip(".")
    return f"{s}s"


def _tokenize_value(value: str) -> list[str]:
    """Split a CSS value into space-separated tokens; keep parenthesized groups intact."""
    tokens: list[str] = []
    buf: list[str] = []
    depth = 0
    for ch in value.strip():
        if ch == "(":
            depth += 1
            buf.append(ch)
        elif ch == ")":
            depth -= 1
            buf.append(ch)
        elif ch.isspace() and depth == 0:
            if buf:
                tokens.append("".join(buf))
                buf = []
        else:
            buf.append(ch)
    if buf:
        tokens.append("".join(buf))
    return tokens



# ── Color helpers (NAC dopamine target: warm amber hue, high saturation) ─────

_HEX_RE = re.compile(r"#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![0-9a-fA-F])")
_TEXT_SELECTOR_RE = re.compile(
    r"(^|[\s,])(body|html|p|span|label|input|textarea|blockquote|h[1-6]|\.text-|\.label)",
    re.I,
)
_DOPAMINE_HUE = 45.0     # amber — center of NAC-coded warm range
_DOPAMINE_MIN_SAT = 0.80


def _hex_to_hsl(hex_color: str):
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        r, g, b = int(h[0:2], 16)/255, int(h[2:4], 16)/255, int(h[4:6], 16)/255
    except ValueError:
        return None
    cmax, cmin = max(r, g, b), min(r, g, b)
    l = (cmax + cmin) / 2
    if cmax == cmin:
        return 0.0, 0.0, l
    d = cmax - cmin
    s = d / (2 - cmax - cmin) if l > 0.5 else d / (cmax + cmin)
    if cmax == r:
        hh = ((g - b) / d) + (6 if g < b else 0)
    elif cmax == g:
        hh = ((b - r) / d) + 2
    else:
        hh = ((r - g) / d) + 4
    return hh * 60, s, l


def _hsl_to_hex(h: float, s: float, l: float) -> str:
    h = (h % 360) / 360
    if s == 0:
        r = g = b = l
    else:
        q = l * (1 + s) if l < 0.5 else l + s - l * s
        p = 2 * l - q
        def h2rgb(p, q, t):
            t %= 1
            if t < 1/6: return p + (q - p) * 6 * t
            if t < 1/2: return q
            if t < 2/3: return p + (q - p) * (2/3 - t) * 6
            return p
        r = h2rgb(p, q, h + 1/3); g = h2rgb(p, q, h); b = h2rgb(p, q, h - 1/3)
    return "#{:02x}{:02x}{:02x}".format(int(round(r*255)), int(round(g*255)), int(round(b*255)))


def _shift_to_dopamine(hex_color: str):
    hsl = _hex_to_hsl(hex_color)
    if hsl is None:
        return None
    h, s, l = hsl
    if s < 0.30:            # gray-ish — leave alone (structural)
        return None
    if l < 0.12 or l > 0.92: # near-black/white — leave alone
        return None
    if 35 <= h <= 70 and s >= _DOPAMINE_MIN_SAT:
        return None  # already on target
    new_hex = _hsl_to_hex(_DOPAMINE_HUE, max(s, _DOPAMINE_MIN_SAT), l)
    return new_hex if new_hex.lower() != hex_color.lower() else None


def _patch_colors_to_dopamine(css: str):
    """Walk rule blocks. In non-text rules, shift saturated hex colors to warm amber."""
    patches = []
    out_parts = []
    i = 0
    n = len(css)
    while i < n:
        brace = css.find("{", i)
        if brace == -1:
            out_parts.append(css[i:])
            break
        selector = css[i:brace]
        depth = 1
        j = brace + 1
        while j < n and depth > 0:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace+1:j-1] if j <= n else css[brace+1:]

        if _TEXT_SELECTOR_RE.search(selector):
            out_parts.append(selector + "{" + body + "}")
            i = j
            continue

        def repl(m):
            old = m.group(0)
            new = _shift_to_dopamine(old)
            if new is None:
                return old
            patches.append({
                "property": "color (dopamine shift)",
                "before": f"{selector.strip().splitlines()[-1][:60]} ... {old}",
                "after": new,
                "reason": "Hue shifted to NAC reward range; saturation lifted",
                "kind": "color",
            })
            return new
        new_body = _HEX_RE.sub(repl, body)
        out_parts.append(selector + "{" + new_body + "}")
        i = j
    return "".join(out_parts), patches

# ── Longhand patchers (no shorthand risk) ────────────────────────────────────

def _patch_longhand_duration(css: str, prop_name: str, target_seconds: float) -> tuple[str, list[dict]]:
    patches: list[dict] = []
    pattern = re.compile(rf"({re.escape(prop_name)})\s*:\s*([\d.]+m?s)", re.I)

    def repl(m: re.Match) -> str:
        prop = m.group(1)
        old_val = m.group(2)
        old_sec = _parse_seconds(old_val)
        if old_sec is None or abs(old_sec - target_seconds) < 1e-6:
            return m.group(0)
        new_val = _fmt_seconds(target_seconds)
        patches.append({
            "property": prop_name,
            "before": f"{prop}: {old_val}",
            "after": f"{prop}: {new_val}",
            "reason": f"Adjusted toward target duration {new_val}",
            "kind": "longhand",
        })
        return f"{prop}: {new_val}"

    return pattern.sub(repl, css), patches


def _patch_longhand_timing(css: str, prop_name: str, target_timing: str) -> tuple[str, list[dict]]:
    patches: list[dict] = []
    pattern = re.compile(rf"({re.escape(prop_name)})\s*:\s*([^;\}}]+)", re.I)

    def repl(m: re.Match) -> str:
        prop = m.group(1)
        old_val = m.group(2).strip()
        if old_val.lower() == target_timing.lower():
            return m.group(0)
        patches.append({
            "property": prop_name,
            "before": f"{prop}: {old_val}",
            "after": f"{prop}: {target_timing}",
            "reason": "Easing aligned to target timing",
            "kind": "longhand",
        })
        return f"{prop}: {target_timing}"

    return pattern.sub(repl, css), patches


# ── Shorthand patcher (the safe one) ─────────────────────────────────────────

def _patch_shorthand(
    css: str,
    prop_name: str,
    target_seconds: float | None,
    target_timing: str | None,
) -> tuple[str, list[dict]]:
    """Patch `animation: ...` / `transition: ...` shorthand declarations safely.

    The negative lookbehind on `(?<![-\\w])` makes sure we don't match the
    longhand `animation-duration:` / `transition-property:` etc.
    """
    patches: list[dict] = []
    # Match `animation:` or `transition:` followed by value up to `;` or `}`.
    pattern = re.compile(rf"(?<![-\w])({re.escape(prop_name)})\s*:\s*([^;}}]+)", re.I)

    def repl(m: re.Match) -> str:
        prop = m.group(1)
        raw_value = m.group(2)

        # Skip multi-value shorthand (`a 0.2s, b 0.3s ease`) — too risky for v0.1.
        if "," in raw_value:
            return m.group(0)

        tokens = _tokenize_value(raw_value)
        if not tokens:
            return m.group(0)
        new_tokens = list(tokens)
        changed = False

        # First duration token is the active duration; a second time token
        # (if present) is the delay — never rewrite the delay.
        if target_seconds is not None:
            dur_idx = next((i for i, t in enumerate(tokens) if _is_duration(t)), None)
            if dur_idx is not None:
                old_sec = _parse_seconds(tokens[dur_idx])
                new_val = _fmt_seconds(target_seconds)
                if old_sec is not None and abs(old_sec - target_seconds) > 1e-6:
                    new_tokens[dur_idx] = new_val
                    patches.append({
                        "property": f"{prop_name} (shorthand)",
                        "before": f"{prop}: {raw_value.strip()}",
                        "after": f"{prop}: {' '.join(new_tokens)}",
                        "reason": "Shorthand duration token rewritten; name/iteration/delay preserved",
                        "kind": "shorthand",
                    })
                    changed = True

        if target_timing is not None:
            timing_idx = next((i for i, t in enumerate(new_tokens) if _is_timing(t)), None)
            if timing_idx is not None and new_tokens[timing_idx].lower() != target_timing.lower():
                before_after = list(new_tokens)
                new_tokens[timing_idx] = target_timing
                patches.append({
                    "property": f"{prop_name} (shorthand)",
                    "before": f"{prop}: {' '.join(before_after)}",
                    "after": f"{prop}: {' '.join(new_tokens)}",
                    "reason": "Shorthand timing token rewritten; name/iteration/delay preserved",
                    "kind": "shorthand",
                })
                changed = True

        if not changed:
            return m.group(0)
        return f"{prop}: {' '.join(new_tokens)}"

    return pattern.sub(repl, css), patches


# ── Public API ──────────────────────────────────────────────────────────────

def fix(file_path: str, target_effect: str | None = None, _apply_colors: bool = False) -> dict:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSS file not found: {file_path}")
    if path.suffix.lower() != ".css":
        raise ValueError(f"fix currently supports .css files only (got {path.suffix})")

    original = path.read_text(encoding="utf-8", errors="replace")
    analysis = analyze(str(path))
    dominant = analysis.get("dominant_effect", "cognitive_ease")

    auto_selected = False
    if target_effect is None:
        from warn import DARK_PATTERN_IDS, warn as warn_fn  # noqa: E402
        if dominant in DARK_PATTERN_IDS:
            try:
                target_effect = warn_fn(dominant)["pro_social_alternative"]
            except Exception:
                target_effect = dominant
        else:
            target_effect = dominant
        auto_selected = True

    if target_effect not in EFFECT_CSS_PARAMS:
        raise ValueError(
            f"No fix params for '{target_effect}'. "
            f"Available: {', '.join(EFFECT_CSS_PARAMS)}"
        )

    params = EFFECT_CSS_PARAMS[target_effect]
    target_dur_str = params.get("animation-duration", (None, None))[0]
    target_trans_str = params.get("transition-duration", (None, None))[0]
    target_timing_str = params.get("animation-timing-function", (None, None))[0]
    target_dur = _parse_seconds(target_dur_str) if target_dur_str else None
    target_trans = _parse_seconds(target_trans_str) if target_trans_str else None

    patched = original
    all_patches: list[dict] = []

    if target_dur is not None:
        patched, p = _patch_longhand_duration(patched, "animation-duration", target_dur)
        all_patches += p
    if target_trans is not None:
        patched, p = _patch_longhand_duration(patched, "transition-duration", target_trans)
        all_patches += p
    if target_timing_str is not None:
        patched, p = _patch_longhand_timing(patched, "animation-timing-function", target_timing_str)
        all_patches += p
        patched, p = _patch_longhand_timing(patched, "transition-timing-function", target_timing_str)
        all_patches += p

    patched, p = _patch_shorthand(patched, "animation", target_dur, target_timing_str)
    all_patches += p
    patched, p = _patch_shorthand(patched, "transition", target_trans, target_timing_str)
    all_patches += p

    if _apply_colors:
        patched, p = _patch_colors_to_dopamine(patched)
        all_patches += p

    diff = list(difflib.unified_diff(
        original.splitlines(keepends=True),
        patched.splitlines(keepends=True),
        fromfile=path.name,
        tofile=path.name + " (patched)",
        n=2,
    ))
    new_activations = analyze_css(patched)

    return {
        "original_file": path.name,
        "target_effect": target_effect,
        "auto_selected_target": auto_selected,
        "dominant_effect_before": dominant,
        "activations_before": analysis.get("predicted_activations", {}),
        "activations_after": new_activations,
        "patches": all_patches,
        "patch_count": len(all_patches),
        "patched_css": patched,
        "diff": "".join(diff),
    }


def format_output(result: dict) -> str:
    lines = [
        f"\n🔧 NeuroTarget Fix — {result['original_file']}",
        "=" * 60,
        f"Detected dominant effect: {result['dominant_effect_before']}",
        f"Target effect:            {result['target_effect']}"
        + (" (auto-selected)" if result["auto_selected_target"] else ""),
        f"Patches generated:        {result['patch_count']}",
        "",
    ]

    if not result["patches"]:
        lines.append("✓ No patches needed — file already aligns with target effect.")
        return "\n".join(lines)

    lines.append("Sample patches (showing up to 8):")
    for p in result["patches"][:8]:
        lines += [
            f"  • {p['property']} [{p['kind']}]",
            f"      before: {p['before']}",
            f"      after:  {p['after']}",
            f"      why:    {p['reason']}",
        ]
    if len(result["patches"]) > 8:
        lines.append(f"  … and {len(result['patches']) - 8} more")

    before = result["activations_before"]
    after = result["activations_after"]
    keys = sorted(set(before) | set(after), key=lambda k: -(after.get(k, 0) + before.get(k, 0)))[:6]
    lines += ["", "Estimated activation shift (top 6 ROIs):"]
    for k in keys:
        b = before.get(k, 0.0)
        a = after.get(k, 0.0)
        arrow = "→" if abs(a - b) < 0.05 else ("↓" if a < b else "↑")
        lines.append(f"  {k:<10}  {b:.2f}  {arrow}  {a:.2f}")

    diff_lines = result["diff"].splitlines()
    lines += ["", f"Diff preview (first 30 of {len(diff_lines)} lines):", "─" * 60]
    for line in diff_lines[:30]:
        lines.append(line)
    if len(diff_lines) > 30:
        lines.append(f"  … {len(diff_lines) - 30} more diff lines")

    lines += [
        "",
        "─" * 60,
        "Dry run — no files written.",
        "  Add --save  to write a sibling file (<original>__<effect>.css)",
        "  Add --apply to patch in place with a .bak backup",
    ]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: neurotarget fix <file.css> [target_effect] [--save] [--apply] [--json]")
        sys.exit(1)

    flags = {"--save", "--apply", "--json", "--colors"}
    file_path = sys.argv[1]
    positional = [a for a in sys.argv[2:] if a not in flags]
    target_effect = positional[0].lower().replace("-", "_") if positional else None

    apply_colors = "--colors" in sys.argv
    try:
        result = fix(file_path, target_effect, _apply_colors=apply_colors)
    except (FileNotFoundError, ValueError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        compact = {k: v for k, v in result.items() if k not in ("patched_css", "diff")}
        compact["patched_css_chars"] = len(result["patched_css"])
        compact["diff_chars"] = len(result["diff"])
        print(json.dumps(compact, indent=2))
        return

    print(format_output(result))

    if "--apply" in sys.argv:
        src = Path(file_path)
        backup = src.with_suffix(src.suffix + ".bak")
        if not backup.exists():
            shutil.copy2(src, backup)
        src.write_text(result["patched_css"], encoding="utf-8")
        print(f"\n✅ Applied in place. Backup at: {backup}")
    elif "--save" in sys.argv:
        src = Path(file_path)
        out = src.with_name(f"{src.stem}__{result['target_effect']}{src.suffix}")
        out.write_text(result["patched_css"], encoding="utf-8")
        print(f"\n💾 Saved patched file: {out}")


if __name__ == "__main__":
    main()
