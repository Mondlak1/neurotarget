"""
NeuroTarget: analyze tool
Predicts which brain ROIs a stimulus file is likely to activate.
Calls HF Space endpoint for video/audio/image; falls back to CSS heuristics for CSS files.
"""
from __future__ import annotations
import json
import os
import re
import sys
from pathlib import Path

KB_DIR = Path(__file__).parent.parent / "kb"
HF_ENDPOINT = "https://jackmondlak-neurotarget-infer.hf.space/analyze"


def load_kb():
    effects = json.loads((KB_DIR / "effects.json").read_text(encoding="utf-8", errors="replace"))
    mapping = json.loads((KB_DIR / "mapping.json").read_text(encoding="utf-8", errors="replace"))
    regions = json.loads((KB_DIR / "regions.json").read_text(encoding="utf-8", errors="replace"))
    regions_by_id = {r["id"]: r for r in regions}
    effects_by_id = {e["id"]: e for e in effects}
    return effects_by_id, mapping, regions_by_id


# ── CSS heuristic analyzer ──────────────────────────────────────────────────

CSS_DURATION_RE = re.compile(r"animation(?:-duration)?\s*:\s*([\d.]+)s")
CSS_TIMING_RE = re.compile(r"animation(?:-timing-function)?\s*:\s*([^;]+)")
CSS_COLOR_RE = re.compile(r"(?:background|color|fill)\s*:\s*(#[0-9a-fA-F]{3,8}|hsl[^;]+|rgb[^;]+)")
CSS_TRANSFORM_RE = re.compile(r"transform\s*:\s*([^;]+)")
CSS_TRANSITION_RE = re.compile(r"transition(?:-duration)?\s*:\s*([\d.]+)s")


def hex_to_hsl_approx(hex_color: str) -> tuple[float, float, float] | None:
    """Very rough hex → h,s,l for heuristic only."""
    try:
        h = hex_color.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        r, g, b = int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255
        cmax, cmin = max(r, g, b), min(r, g, b)
        l = (cmax + cmin) / 2  # noqa
        if cmax == cmin:
            return 0.0, 0.0, l
        d = cmax - cmin
        s = d / (2 - cmax - cmin) if l > 0.5 else d / (cmax + cmin)
        if cmax == r:
            h_val = (g - b) / d + (6 if g < b else 0)
        elif cmax == g:
            h_val = (b - r) / d + 2
        else:
            h_val = (r - g) / d + 4
        return h_val * 60, s, l
    except Exception:
        return None


def analyze_css(css_text: str) -> dict:
    """Heuristic CSS analysis → predicted activation scores."""
    activations = {}

    durations = [float(m) for m in CSS_DURATION_RE.findall(css_text)]
    transitions = [float(m) for m in CSS_TRANSITION_RE.findall(css_text)]
    all_durations = durations + transitions

    # Motion speed → MT
    if all_durations:
        avg_dur = sum(all_durations) / len(all_durations)
        if avg_dur < 0.15:
            activations["MT"] = 0.88  # very fast → high MT
            activations["ACC"] = 0.65  # fast jank → conflict
        elif avg_dur < 0.4:
            activations["MT"] = 0.75
        elif avg_dur < 1.0:
            activations["MT"] = 0.55
        else:
            activations["MT"] = 0.30  # slow → low MT
            activations["PPA"] = activations.get("PPA", 0) + 0.25

    # Easing → ACC (non-linear) vs PPA (linear)
    timings = CSS_TIMING_RE.findall(css_text)
    for timing in timings:
        timing = timing.strip().lower()
        if "linear" in timing:
            activations["PPA"] = activations.get("PPA", 0) + 0.15
        elif "ease-in-out" in timing:
            activations["IPS"] = activations.get("IPS", 0) + 0.20
        elif "cubic-bezier" in timing:
            activations["MT"] = activations.get("MT", 0) + 0.10
            activations["IPS"] = activations.get("IPS", 0) + 0.10

    # Color → V4
    colors = CSS_COLOR_RE.findall(css_text)
    for color in colors:
        if color.startswith("#"):
            hsl = hex_to_hsl_approx(color)
            if hsl:
                h, s, l = hsl
                if s > 0.5:
                    activations["V4"] = max(activations.get("V4", 0), s * 0.9)
                if 180 <= h <= 260:  # cool blues/purples → PPA
                    activations["PPA"] = activations.get("PPA", 0) + 0.10
                if 20 <= h <= 60:  # warm yellows/oranges → NAC
                    activations["NAC"] = activations.get("NAC", 0) + 0.10

    # Rotation/scale transforms → MT
    transforms = CSS_TRANSFORM_RE.findall(css_text)
    for tf in transforms:
        if "rotate" in tf or "scale" in tf:
            activations["MT"] = activations.get("MT", 0) + 0.15
        if "translate" in tf:
            activations["MT"] = activations.get("MT", 0) + 0.10

    # Normalize to [0, 1]
    activations = {k: min(1.0, v) for k, v in activations.items() if v > 0.05}
    return activations


def match_to_effect(activations: dict, mapping: dict) -> tuple[str, float]:
    """Find closest effect match by dot-product similarity."""
    best_effect, best_score = "cognitive_ease", 0.0
    for effect_id, regions in mapping.items():
        if effect_id.startswith("_"):
            continue
        score = 0.0
        for rw in regions:
            rid = rw["region_id"]
            if rid in activations:
                score += activations[rid] * rw["weight"]
        if score > best_score:
            best_score = score
            best_effect = effect_id
    return best_effect, round(best_score / max(1, len(mapping.get(best_effect, [1]))), 3)


def analyze_via_endpoint(asset_path: str) -> dict:
    """Call HF Space endpoint for media files."""
    try:
        import urllib.request
        import urllib.parse
        # Simple GET with file path as query param (demo mode — real impl sends multipart)
        url = f"{HF_ENDPOINT}?path={urllib.parse.quote(asset_path)}"
        with urllib.request.urlopen(url, timeout=30) as resp:
            data = json.loads(resp.read())
        data["source"] = "hf_endpoint"
        return data
    except Exception as exc:
        return {"error": str(exc), "catalog_only": True, "source": "fallback_catalog"}


def analyze(asset_path: str) -> dict:
    effects_by_id, mapping, regions_by_id = load_kb()
    path = Path(asset_path)
    suffix = path.suffix.lower()

    # Validate extension before existence so unsupported types always raise ValueError
    SUPPORTED = {".css", ".mp4", ".mov", ".avi", ".webm", ".mp3", ".wav", ".png", ".jpg", ".jpeg"}
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix}. Supported: .css, .mp4, .mp3, .wav, .png, .jpg")

    if not path.exists():
        raise FileNotFoundError(f"Asset not found: {asset_path}")

    if suffix == ".css":
        css_text = path.read_text(encoding="utf-8", errors="replace")
        activations = analyze_css(css_text)
        dominant_effect, similarity = match_to_effect(activations, mapping)
        warnings = []
        if activations.get("ACC", 0) > 0.6:
            warnings.append("High ACC activation detected — may feel friction-y or conflicted.")
        if activations.get("AMYGDALA", 0) > 0.5:
            warnings.append("Elevated amygdala prediction — check for urgency/stress patterns.")
        return {
            "asset": str(path.name),
            "predicted_activations": dict(sorted(activations.items(), key=lambda x: -x[1])),
            "dominant_effect": dominant_effect,
            "catalog_match": {"effect": dominant_effect, "similarity": similarity},
            "warnings": warnings,
            "source": "css_heuristic",
        }
    else:
        result = analyze_via_endpoint(str(path.absolute()))
        if result.get("catalog_only"):
            result["message"] = "HF endpoint unavailable. Start the HF Space at https://huggingface.co/spaces/jackmondlak/neurotarget-infer"
        return result


def format_output(result: dict) -> str:
    lines = [f"\n🧠 NeuroTarget Analyze — {result['asset']}", "=" * 60]

    if result.get("error"):
        lines += [f"⚠ Endpoint error: {result['error']}", result.get("message", "")]
        return "\n".join(lines)

    activations = result.get("predicted_activations", {})
    if activations:
        lines += ["Predicted ROI Activations:"]
        for rid, score in list(activations.items())[:8]:
            bar = "█" * int(score * 10)
            lines.append(f"  {rid:<12} {bar:<10} {score:.2f}")

    dominant = result.get("dominant_effect", "")
    sim = result.get("catalog_match", {}).get("similarity", 0)
    lines += ["", f"Best effect match: {dominant} (similarity {sim:.2f})"]

    for w in result.get("warnings", []):
        lines.append(f"⚠  {w}")

    lines += ["", f"Source: {result.get('source', '?')}"]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: neurotarget analyze <asset_path> [--json]")
        sys.exit(1)

    asset_path = sys.argv[1]
    try:
        result = analyze(asset_path)
    except (FileNotFoundError, ValueError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
