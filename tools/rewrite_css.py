"""
NeuroTarget: rewrite-css tool
Parses CSS animations and rewrites parameters toward a target brain effect.
Pure regex + lookup — no ML at runtime.
"""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"

# ── Effect → CSS parameter maps ──────────────────────────────────────────────

EFFECT_CSS_PARAMS = {
    "calm_focus": {
        "animation-duration": ("1.2s", "Slower motion reduces MT activation, promotes PPA calm"),
        "animation-timing-function": ("linear", "Linear easing avoids ACC conflict from acceleration surprise"),
        "transition-duration": ("0.8s", "Gentle transitions reduce arousal"),
        "color_saturation_target": "low",
    },
    "smooth_flow": {
        "animation-duration": ("0.4s", "Medium speed optimizes MT engagement without jank"),
        "animation-timing-function": ("cubic-bezier(0.25, 0.1, 0.25, 1)", "Standard ease — perceptually smooth"),
        "transition-duration": ("0.25s", "Fast enough to feel responsive, slow enough to track"),
        "color_saturation_target": "medium",
    },
    "energized_action": {
        "animation-duration": ("0.15s", "Fast motion activates MT and IPS for energized feel"),
        "animation-timing-function": ("cubic-bezier(0.34, 1.56, 0.64, 1)", "Spring overshoot for impact"),
        "transition-duration": ("0.12s", "Snappy feedback reinforces action success"),
        "color_saturation_target": "high",
    },
    "playful_joy": {
        "animation-duration": ("0.5s", "Bouncy medium speed for fun without overwhelm"),
        "animation-timing-function": ("cubic-bezier(0.68, -0.55, 0.265, 1.55)", "Bounce easing for delight"),
        "transition-duration": ("0.3s", "Quick but joyful"),
        "color_saturation_target": "high",
    },
    "warm_trust": {
        "animation-duration": ("0.6s", "Unhurried pace builds perceived reliability"),
        "animation-timing-function": ("ease-in-out", "Smooth acceleration/deceleration signals intentionality"),
        "transition-duration": ("0.4s", "Considered, not rushed"),
        "color_saturation_target": "medium",
    },
    "visual_delight": {
        "animation-duration": ("0.8s", "Appreciable duration lets V4 engage with color/form changes"),
        "animation-timing-function": ("cubic-bezier(0.4, 0, 0.2, 1)", "Material Design ease — satisfying arc"),
        "transition-duration": ("0.5s", "Visible transition for aesthetic appreciation"),
        "color_saturation_target": "high",
    },
    "awe_wonder": {
        "animation-duration": ("3.0s", "Very slow motion activates PCC contemplative processing"),
        "animation-timing-function": ("ease-in-out", "Imperceptible start and end creates sense of vastness"),
        "transition-duration": ("2.0s", "Slow reveal amplifies scale perception"),
        "color_saturation_target": "medium_high",
    },
    "serene_space": {
        "animation-duration": ("2.0s", "Near-imperceptible motion reduces MT, activates PPA rest"),
        "animation-timing-function": ("linear", "Constant rate, no acceleration surprise"),
        "transition-duration": ("1.5s", "Barely perceptible change"),
        "color_saturation_target": "very_low",
    },
    "focused_attention": {
        "animation-duration": ("0.25s", "Brief entrance animation attracts IPS without distraction"),
        "animation-timing-function": ("ease-out", "Fast-start slow-stop draws eye to target element"),
        "transition-duration": ("0.2s", "Quick acknowledgment of interaction"),
        "color_saturation_target": "accent_high_rest_low",
    },
    "cognitive_ease": {
        "animation-duration": ("0.3s", "Quick confirmation reduces cognitive uncertainty"),
        "animation-timing-function": ("ease-out", "Prediction-consistent deceleration"),
        "transition-duration": ("0.2s", "Responsive without demanding attention"),
        "color_saturation_target": "low_medium",
    },
    "reward_anticipation": {
        "animation-duration": ("0.45s", "Build expectation window (Knutson 2001)"),
        "animation-timing-function": ("cubic-bezier(0.34, 1.56, 0.64, 1)", "Overshoot landing drives NAC dopamine surge"),
        "transition-duration": ("0.2s", "Snappy reward reveal"),
        "color_saturation_target": "high",
    },
    "dopaminemaxxing": {
        "animation-duration": ("0.22s", "Reward burst 180-260ms; avoids gambling-rate continuous loops (Harris & Griffiths 2018)"),
        "animation-timing-function": ("cubic-bezier(0.16, 1, 0.3, 1)", "Fast-out / soft-settle — rapid salience without looping lure (Grossman 2000)"),
        "transition-duration": ("0.15s", "Sub-500ms feedback latency (McClure 2004)"),
        "color_saturation_target": "high",
    },
}

# Color saturation rewrites (expressed as CSS filter or note)
SAT_NOTES = {
    "very_low": "/* Saturation: keep colors very muted (HSL sat 10-25%) */",
    "low": "/* Saturation: muted palette (HSL sat 15-40%) */",
    "medium": "/* Saturation: moderate color (HSL sat 30-55%) */",
    "medium_high": "/* Saturation: vibrant but not aggressive (HSL sat 50-70%) */",
    "high": "/* Saturation: rich, saturated colors (HSL sat 65-90%) */",
    "low_medium": "/* Saturation: easy on eyes (HSL sat 20-45%) */",
    "accent_high_rest_low": "/* Saturation: high on focal element, muted on rest */",
}


def load_effects():
    effects = json.loads((KB_DIR / "effects.json").read_text(encoding="utf-8", errors="replace"))
    return {e["id"]: e for e in effects}


def rewrite_css(file_path: str, target_effect: str) -> dict:
    effects_by_id = load_effects()

    if target_effect not in EFFECT_CSS_PARAMS:
        available = ", ".join(EFFECT_CSS_PARAMS.keys())
        raise ValueError(f"CSS rewrite not available for '{target_effect}'. Available: {available}")

    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"CSS file not found: {file_path}")

    original_css = path.read_text(encoding="utf-8", errors="replace")
    params = EFFECT_CSS_PARAMS[target_effect]
    effect_meta = effects_by_id.get(target_effect, {})

    patched = original_css
    changes = []

    # Rewrite animation-duration
    dur_val, dur_reason = params.get("animation-duration", (None, None))
    if dur_val:
        # Match animation shorthand or animation-duration property
        pattern = re.compile(r"(animation(?:-duration)?\s*:\s*)([\d.]+s)")
        matches = list(pattern.finditer(patched))
        for m in matches:
            before = m.group(2)
            if before != dur_val:
                changes.append({
                    "property": "animation-duration",
                    "before": before,
                    "after": dur_val,
                    "reason": dur_reason,
                })
        patched = pattern.sub(lambda m: m.group(1) + dur_val, patched)

    # Rewrite animation-timing-function
    timing_val, timing_reason = params.get("animation-timing-function", (None, None))
    if timing_val:
        pattern = re.compile(r"(animation(?:-timing-function)?\s*:\s*)([^;{}\n]+)")
        matches = list(pattern.finditer(patched))
        for m in matches:
            before = m.group(2).strip()
            if before != timing_val:
                changes.append({
                    "property": "animation-timing-function",
                    "before": before,
                    "after": timing_val,
                    "reason": timing_reason,
                })
        patched = pattern.sub(lambda m: m.group(1) + timing_val, patched)

    # Rewrite transition-duration
    trans_val, trans_reason = params.get("transition-duration", (None, None))
    if trans_val:
        pattern = re.compile(r"(transition(?:-duration)?\s*:\s*)([\d.]+s)")
        matches = list(pattern.finditer(patched))
        for m in matches:
            before = m.group(2)
            if before != trans_val:
                changes.append({
                    "property": "transition-duration",
                    "before": before,
                    "after": trans_val,
                    "reason": trans_reason,
                })
        patched = pattern.sub(lambda m: m.group(1) + trans_val, patched)

    # Add color note at top
    sat_key = params.get("color_saturation_target", "medium")
    sat_note = SAT_NOTES.get(sat_key, "")

    header = (
        f"/* NeuroTarget rewrite → {target_effect} ({effect_meta.get('name', target_effect)}) */\n"
        f"/* {effect_meta.get('description', '')} */\n"
        f"{sat_note}\n\n"
    )

    if not changes:
        changes.append({
            "property": "note",
            "before": "no matching animation properties found",
            "after": "add animation/transition properties to enable rewriting",
            "reason": "CSS file has no animation-duration or transition-duration to patch",
        })

    return {
        "original_file": str(path.name),
        "target_effect": target_effect,
        "effect_name": effect_meta.get("name", target_effect),
        "changes": changes,
        "patched_css": header + patched,
    }


def format_output(result: dict) -> str:
    lines = [
        f"\n🎨 NeuroTarget CSS Rewrite — {result['original_file']}",
        f"Target effect: {result['effect_name']} ({result['target_effect']})",
        "=" * 60,
        "",
        "Changes applied:",
    ]
    for ch in result["changes"]:
        lines += [
            f"  Property: {ch['property']}",
            f"    Before: {ch['before']}",
            f"    After:  {ch['after']}",
            f"    Why:    {ch['reason']}",
            "",
        ]
    lines += ["--- Patched CSS (first 60 lines) ---"]
    for i, line in enumerate(result["patched_css"].split("\n")[:60]):
        lines.append(line)
    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: neurotarget rewrite-css <file.css> <effect_id> [--json]")
        print(f"Available effects: {', '.join(EFFECT_CSS_PARAMS.keys())}")
        sys.exit(1)

    file_path = sys.argv[1]
    target_effect = sys.argv[2].lower().replace("-", "_")

    try:
        result = rewrite_css(file_path, target_effect)
    except (FileNotFoundError, ValueError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    elif "--save" in sys.argv:
        out = Path(file_path).stem + f"__{target_effect}.css"
        Path(out).write_text(result["patched_css"], encoding="utf-8")
        print(f"Saved to: {out}")
        print(format_output(result))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
