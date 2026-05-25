"""
NeuroTarget: compare tool
Compares two stimulus assets on predicted ROI activation for a target effect.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"

# Import analyze logic inline to avoid subprocess overhead
sys.path.insert(0, str(Path(__file__).parent))
from analyze import analyze, match_to_effect  # noqa: E402


def load_mapping():
    return json.loads((KB_DIR / "mapping.json").read_text(encoding="utf-8", errors="replace"))


def score_for_effect(activations: dict, effect_id: str, mapping: dict) -> float:
    """Dot-product score of activations against an effect's region weights."""
    regions = mapping.get(effect_id, [])
    if not regions:
        return 0.0
    total = sum(activations.get(rw["region_id"], 0) * rw["weight"] for rw in regions)
    return round(total / len(regions), 4)


def compare(asset_a: str, asset_b: str, target_effect: str | None = None) -> dict:
    mapping = load_mapping()

    result_a = analyze(asset_a)
    result_b = analyze(asset_b)

    act_a = result_a.get("predicted_activations", {})
    act_b = result_b.get("predicted_activations", {})

    if target_effect:
        score_a = score_for_effect(act_a, target_effect, mapping)
        score_b = score_for_effect(act_b, target_effect, mapping)
    else:
        # Overall: use dominant effect of A as reference
        dominant_a = result_a.get("dominant_effect", "cognitive_ease")
        target_effect = dominant_a
        score_a = score_for_effect(act_a, target_effect, mapping)
        score_b = score_for_effect(act_b, target_effect, mapping)

    winner = Path(asset_a).name if score_a >= score_b else Path(asset_b).name
    loser = Path(asset_b).name if score_a >= score_b else Path(asset_a).name
    win_act = act_a if score_a >= score_b else act_b
    lose_act = act_b if score_a >= score_b else act_a

    # Key differentiators: regions where winner scores significantly higher
    differentiators = []
    all_regions = set(win_act) | set(lose_act)
    for rid in sorted(all_regions, key=lambda r: -(win_act.get(r, 0) - lose_act.get(r, 0))):
        diff = win_act.get(rid, 0) - lose_act.get(rid, 0)
        if abs(diff) > 0.10:
            direction = "↑" if diff > 0 else "↓"
            differentiators.append(f"{winner}: {rid}{direction} ({diff:+.2f})")
        if len(differentiators) >= 4:
            break

    return {
        "target_effect": target_effect,
        "winner": winner,
        "loser": loser,
        "margin": abs(round(score_a - score_b, 4)),
        "scores": {
            Path(asset_a).name: score_a,
            Path(asset_b).name: score_b,
        },
        "activations": {
            Path(asset_a).name: dict(sorted(act_a.items(), key=lambda x: -x[1])[:6]),
            Path(asset_b).name: dict(sorted(act_b.items(), key=lambda x: -x[1])[:6]),
        },
        "key_differentiators": differentiators,
    }


def format_output(result: dict) -> str:
    lines = [
        f"\n🧠 NeuroTarget Compare — target: {result['target_effect']}",
        "=" * 60,
        f"Winner: {result['winner']}  (margin: {result['margin']:.3f})",
        "",
        "Scores:",
    ]
    for name, score in result["scores"].items():
        marker = "◀ winner" if name == result["winner"] else ""
        lines.append(f"  {name:<40} {score:.4f}  {marker}")

    lines += ["", "Activation profiles:"]
    for name, acts in result["activations"].items():
        lines.append(f"  {name}:")
        for rid, score in list(acts.items())[:5]:
            bar = "█" * int(score * 10)
            lines.append(f"    {rid:<10} {bar:<10} {score:.2f}")

    if result["key_differentiators"]:
        lines += ["", "Key differentiators:"]
        for d in result["key_differentiators"]:
            lines.append(f"  • {d}")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 3:
        print("Usage: neurotarget compare <asset_a> <asset_b> [--effect <effect_id>] [--json]")
        sys.exit(1)

    asset_a, asset_b = sys.argv[1], sys.argv[2]
    target_effect = None
    if "--effect" in sys.argv:
        idx = sys.argv.index("--effect")
        if idx + 1 < len(sys.argv):
            target_effect = sys.argv[idx + 1]

    try:
        result = compare(asset_a, asset_b, target_effect)
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
