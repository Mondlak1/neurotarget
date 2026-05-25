"""
NeuroTarget: warn tool
Returns ethical flags, neuroscience context, and pro-social alternatives.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"

DARK_PATTERN_IDS = {
    "compulsion_loop",
    "urgency_pressure",
    "loss_aversion_trigger",
    "social_proof_override",
}


def load_kb():
    effects = json.loads((KB_DIR / "effects.json").read_text(encoding="utf-8", errors="replace"))
    mapping = json.loads((KB_DIR / "mapping.json").read_text(encoding="utf-8", errors="replace"))
    regions = json.loads((KB_DIR / "regions.json").read_text(encoding="utf-8", errors="replace"))
    regions_by_id = {r["id"]: r for r in regions}
    effects_by_id = {e["id"]: e for e in effects}
    return effects_by_id, mapping, regions_by_id


def warn(effect_id: str) -> dict:
    effects_by_id, mapping, regions_by_id = load_kb()

    if effect_id not in effects_by_id:
        raise ValueError(
            f"Unknown effect '{effect_id}'. Flagged dark patterns: {', '.join(sorted(DARK_PATTERN_IDS))}"
        )

    effect = effects_by_id[effect_id]
    region_weights = mapping.get(effect_id, [])
    affected_regions = [
        {
            "id": rw["region_id"],
            "name": regions_by_id[rw["region_id"]]["name"],
            "function": regions_by_id[rw["region_id"]]["function_summary"][:100],
            "valence": regions_by_id[rw["region_id"]]["affective_valence"],
        }
        for rw in region_weights
        if rw["region_id"] in regions_by_id
    ]

    alt_id = effect.get("pro_social_alternative")
    alt_effect = effects_by_id.get(alt_id) if alt_id else None

    return {
        "effect": effect_id,
        "name": effect["name"],
        "ethical_flag": effect.get("ethical_flag", False),
        "warning": effect.get("ethical_warning", "No ethical concerns noted for this effect."),
        "affected_regions": affected_regions,
        "pro_social_alternative": alt_id,
        "pro_social_description": alt_effect["description"] if alt_effect else None,
        "citations": effect.get("citations", []),
    }


def format_output(result: dict) -> str:
    lines = [
        f"\n⚠️  NeuroTarget Ethical Review — {result['name']}",
        "=" * 60,
    ]

    if result["ethical_flag"]:
        lines += [
            "STATUS: DARK PATTERN FLAGGED",
            "",
            "Ethical Warning:",
            result["warning"],
            "",
            "Affected Brain Regions:",
        ]
        for r in result["affected_regions"]:
            lines.append(
                f"  {r['id']:<12} {r['name']:<30} valence={r['valence']}"
            )
            lines.append(f"             {r['function'][:80]}")

        if result["pro_social_alternative"]:
            lines += [
                "",
                f"✅ Pro-Social Alternative: '{result['pro_social_alternative']}'",
                f"   {result['pro_social_description']}",
                f"   → Run: neurotarget recommend {result['pro_social_alternative']}",
            ]
    else:
        lines += [
            "STATUS: No ethical concerns noted",
            "",
            result["warning"],
            "",
            "Brain regions engaged:",
        ]
        for r in result["affected_regions"][:4]:
            lines.append(f"  {r['id']:<12} {r['name']}")

    if result["citations"]:
        lines += ["", "References:"]
        for c in result["citations"][:3]:
            lines.append(f"  • {c[:100]}")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("\nUsage: neurotarget warn <effect_id>")
        print(f"Dark patterns: {', '.join(sorted(DARK_PATTERN_IDS))}")
        sys.exit(0)

    effect_id = sys.argv[1].lower().replace("-", "_").replace(" ", "_")

    try:
        result = warn(effect_id)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
