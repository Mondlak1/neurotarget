"""
NeuroTarget: recommend tool
Returns stimulus dimensions predicted to engage brain regions for a target effect.
"""
from __future__ import annotations
import json
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"


def load_kb():
    effects = json.loads((KB_DIR / "effects.json").read_text(encoding="utf-8", errors="replace"))
    mapping = json.loads((KB_DIR / "mapping.json").read_text(encoding="utf-8", errors="replace"))
    regions = json.loads((KB_DIR / "regions.json").read_text(encoding="utf-8", errors="replace"))
    regions_by_id = {r["id"]: r for r in regions}
    effects_by_id = {e["id"]: e for e in effects}
    return effects_by_id, mapping, regions_by_id


def list_effects(effects_by_id: dict) -> str:
    lines = []
    for eid, e in effects_by_id.items():
        flag = " [ETHICAL FLAG]" if e.get("ethical_flag") else ""
        lines.append(f"  {eid:<30} — {e['description'][:60]}{flag}")
    return "\n".join(lines)


def recommend(effect_id: str) -> dict:
    effects_by_id, mapping, regions_by_id = load_kb()

    if effect_id not in effects_by_id:
        available = list_effects(effects_by_id)
        raise ValueError(
            f"Unknown effect '{effect_id}'.\n\nAvailable effects:\n{available}"
        )

    effect = effects_by_id[effect_id]
    region_weights = mapping.get(effect_id, [])

    primary_regions = [
        {
            "id": rw["region_id"],
            "name": regions_by_id[rw["region_id"]]["name"],
            "weight": rw["weight"],
            "role": rw["role"],
        }
        for rw in region_weights
        if rw["region_id"] in regions_by_id
    ]

    result = {
        "effect": effect_id,
        "name": effect["name"],
        "description": effect["description"],
        "primary_regions": primary_regions,
        "avoid_regions": [
            {"id": rid, "name": regions_by_id.get(rid, {}).get("name", rid)}
            for rid in effect.get("avoid_regions", [])
        ],
        "stimulus_dimensions": effect["stimulus_dimensions"],
        "citations": effect.get("citations", []),
        "ethical_flag": effect.get("ethical_flag", False),
        "warning": effect.get("ethical_warning") if effect.get("ethical_flag") else None,
        "pro_social_alternative": effect.get("pro_social_alternative"),
        "catalog_source": "literature_priors_v0.1",
    }
    return result


def format_output(result: dict) -> str:
    lines = [
        f"\n🧠 NeuroTarget — {result['name']}",
        f"{'=' * 60}",
        f"{result['description']}",
    ]

    if result.get("ethical_flag"):
        lines += [
            "",
            "⚠️  ETHICAL FLAG",
            result["warning"] or "",
            f"→ Pro-social alternative: {result['pro_social_alternative']}",
        ]
        return "\n".join(lines)

    # Primary regions
    lines += ["", "Primary Brain Regions:"]
    for r in result["primary_regions"][:5]:
        bar = "█" * int(r["weight"] * 10)
        lines.append(f"  {r['id']:<12} {bar:<10} {r['weight']:.2f}  {r['name']}")

    if result["avoid_regions"]:
        avoids = ", ".join(r["id"] for r in result["avoid_regions"])
        lines += ["", f"Regions to avoid activating: {avoids}"]

    # Stimulus dimensions
    lines += ["", "Stimulus Dimensions:"]
    dims = result["stimulus_dimensions"]
    if "color" in dims:
        c = dims["color"]
        hue_str = f"hue {c['hue']}" if "hue" in c else ""
        sat_str = f"sat {c.get('saturation', '')}" if "saturation" in c else ""
        lines.append(f"  Color:      {hue_str}  {sat_str}")
    if "motion" in dims:
        m = dims["motion"]
        lines.append(f"  Motion:     speed={m.get('speed','?')}  easing={m.get('easing','?')}")
    if "audio" in dims:
        a = dims["audio"]
        lines.append(f"  Audio:      {a.get('type','?')}  freq={a.get('frequency_hz','?')} Hz")
    if "typography" in dims:
        t = dims["typography"]
        lines.append(f"  Typography: line-height={t.get('line_height_ratio','?')}  contrast≥{t.get('contrast_ratio_min','?')}")
    if "layout" in dims:
        lyt = dims["layout"]
        items = "  ".join(f"{k}={v}" for k, v in lyt.items())
        lines.append(f"  Layout:     {items[:80]}")

    # Citations
    if result["citations"]:
        lines += ["", "Citations:"]
        for c in result["citations"][:3]:
            lines.append(f"  • {c[:100]}")

    lines += [
        "",
        f"Source: {result['catalog_source']}",
        "Note: Recommendations are hypotheses — validate with user research.",
    ]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "list"):
        effects_by_id, _, _ = load_kb()
        print("\nNeuroTarget recommend — available effects:")
        print(list_effects(effects_by_id))
        sys.exit(0)

    effect_id = sys.argv[1].lower().replace("-", "_").replace(" ", "_")

    try:
        result = recommend(effect_id)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
