"""
NeuroTarget: brainscan tool

Takes a video file, predicts ROI activations frame-by-frame using
NeuroTarget's literature heuristic, and produces a side-by-side output
video: original video on the left, brain visualization on the right
with ROI markers colored by current activation + a rolling history
strip showing the last ~5 seconds of key ROI traces.

Output video plays at real-time (1x) speed synced to the input.

Heuristic-based — uses simple per-frame visual features (color hue,
saturation, brightness, motion magnitude) mapped to ROIs via the same
literature priors that power the `recommend` and `analyze` tools.
Not a TRIBE v2 forward pass; consistent with the skill's other claims.
"""
from __future__ import annotations
import json
import sys
import time
from pathlib import Path
from collections import deque

import cv2
import numpy as np

KB_DIR = Path(__file__).parent.parent / "kb"

# ── ROI layout on a sagittal (side-view) brain outline ──────────────────────
# x,y in [0,1] normalized panel coords
ROI_LAYOUT = {
    "V1":       {"pos": (0.86, 0.50), "label": "V1",    "color": (255, 120,  80)},
    "V4":       {"pos": (0.79, 0.58), "label": "V4",    "color": (220, 100, 200)},
    "MT":       {"pos": (0.74, 0.50), "label": "MT",    "color": (100, 180, 255)},
    "PPA":      {"pos": (0.71, 0.38), "label": "PPA",   "color": ( 80, 220, 160)},
    "IPS":      {"pos": (0.55, 0.74), "label": "IPS",   "color": (255, 200,  80)},
    "ACC":      {"pos": (0.42, 0.70), "label": "ACC",   "color": (255, 100, 100)},
    "DLPFC":    {"pos": (0.27, 0.65), "label": "DLPFC", "color": (180, 180, 255)},
    "VMPFC":    {"pos": (0.18, 0.40), "label": "vmPFC", "color": (200, 255, 180)},
    "NAC":      {"pos": (0.43, 0.45), "label": "NAC",   "color": (255, 165,   0)},  # orange — dopamine
    "AMYGDALA": {"pos": (0.55, 0.36), "label": "Amyg",  "color": (255,  90,  90)},
    "A1":       {"pos": (0.66, 0.48), "label": "A1",    "color": (140, 220, 220)},
}

# Sagittal outline points (normalized) — stylized
BRAIN_OUTLINE = np.array([
    (0.10, 0.45), (0.10, 0.58), (0.12, 0.72), (0.18, 0.80),
    (0.30, 0.86), (0.45, 0.89), (0.60, 0.89), (0.75, 0.86),
    (0.86, 0.80), (0.92, 0.70), (0.94, 0.55), (0.92, 0.42),
    (0.86, 0.34), (0.74, 0.30), (0.58, 0.30), (0.42, 0.32),
    (0.30, 0.35), (0.20, 0.38), (0.13, 0.42), (0.10, 0.45),
], dtype=np.float32)


def make_brain_background(w: int, h: int) -> np.ndarray:
    """Pre-render the brain outline + labels once."""
    img = np.full((h, w, 3), 22, dtype=np.uint8)
    # outline as filled polygon (dim base color)
    pts = (BRAIN_OUTLINE * np.array([w, h])).astype(np.int32)
    cv2.fillPoly(img, [pts], (45, 38, 55))
    cv2.polylines(img, [pts], isClosed=True, color=(120, 100, 140), thickness=2, lineType=cv2.LINE_AA)

    # Brain stem (small downward bump under center-back)
    stem_pts = np.array([
        (int(0.62 * w), int(0.30 * h)),
        (int(0.70 * w), int(0.32 * h)),
        (int(0.74 * w), int(0.22 * h)),
        (int(0.66 * w), int(0.20 * h)),
    ])
    cv2.fillPoly(img, [stem_pts], (45, 38, 55))
    cv2.polylines(img, [stem_pts], isClosed=True, color=(120, 100, 140), thickness=2, lineType=cv2.LINE_AA)

    # Cerebellum (small lobed shape behind/below)
    cv2.ellipse(img, (int(0.86 * w), int(0.30 * h)), (int(0.05 * w), int(0.04 * h)),
                0, 0, 360, (45, 38, 55), -1, cv2.LINE_AA)
    cv2.ellipse(img, (int(0.86 * w), int(0.30 * h)), (int(0.05 * w), int(0.04 * h)),
                0, 0, 360, (120, 100, 140), 2, cv2.LINE_AA)

    # ROI labels (drawn now, on the static layer)
    for roi, conf in ROI_LAYOUT.items():
        x, y = conf["pos"]
        cx, cy = int(x * w), int(y * h)
        label = conf["label"]
        (tw, th), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.36, 1)
        # offset label below the marker
        cv2.putText(img, label, (cx - tw // 2, cy + 22),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.36, (180, 175, 195), 1, cv2.LINE_AA)

    return img


def extract_features(frame: np.ndarray, prev_gray: np.ndarray | None):
    """Per-frame visual features."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    h_chan = hsv[:, :, 0]; s_chan = hsv[:, :, 1]; v_chan = hsv[:, :, 2]

    sat_mean = float(np.mean(s_chan)) / 255.0
    val_mean = float(np.mean(v_chan)) / 255.0

    # Color category fractions (OpenCV hue is 0-179)
    warm_mask = (h_chan >= 8) & (h_chan <= 35) & (s_chan > 80)   # amber/orange/warm red
    cool_mask = (h_chan >= 90) & (h_chan <= 130) & (s_chan > 70) # blues/cyans
    warm_frac = float(np.mean(warm_mask))
    cool_frac = float(np.mean(cool_mask))

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    if prev_gray is None or prev_gray.shape != gray.shape:
        motion = 0.0
    else:
        motion = float(np.mean(cv2.absdiff(gray, prev_gray))) / 255.0

    return {
        "sat_mean": sat_mean,
        "val_mean": val_mean,
        "warm_frac": warm_frac,
        "cool_frac": cool_frac,
        "motion": motion,
    }, gray


def features_to_activations(f: dict) -> dict:
    """Map frame features to ROI activations in [0, 1]."""
    a = {}
    a["V1"]       = min(1.0, 0.30 + f["val_mean"] * 0.70)
    a["V4"]       = min(1.0, f["sat_mean"] * 1.25)
    a["MT"]       = min(1.0, f["motion"] * 8.0)
    a["PPA"]      = min(1.0, f["cool_frac"] * 2.5 + max(0, (0.05 - f["motion"]) * 6))
    a["NAC"]      = min(1.0, f["warm_frac"] * 3.0)
    a["AMYGDALA"] = min(1.0, f["motion"] * 4.0 * (0.5 + f["warm_frac"] * 1.5))
    a["IPS"]      = min(1.0, f["motion"] * 5.0 + f["sat_mean"] * 0.15)
    a["ACC"]      = min(1.0, max(0.0, f["motion"] - 0.18) * 5.0)
    a["DLPFC"]    = min(1.0, 0.25 + f["sat_mean"] * 0.25 + f["val_mean"] * 0.15)
    a["VMPFC"]    = min(1.0, 0.20 + max(0, 0.10 - f["motion"]) * 4)
    a["A1"]       = 0.18  # audio path not wired in v0.1 — placeholder baseline
    return a




# -- Anatomical glass-brain rendering ----------------------------------------
# Uses pre-rendered MNI152 glass brain (3 orthographic views: sagittal,
# coronal, axial) + cached ROI pixel positions. Generated once via nilearn;
# rendered per-frame with cv2 only for speed.

_ASSETS_DIR = Path(__file__).parent.parent / "assets"
_glass_brain_cache = {"loaded": False}


def _load_glass_brain_assets():
    if _glass_brain_cache.get("loaded"):
        return _glass_brain_cache
    import json as _json
    base_path = _ASSETS_DIR / "glass_brain_base.png"
    pos_path = _ASSETS_DIR / "glass_brain_roi_positions.json"
    if not base_path.exists() or not pos_path.exists():
        _glass_brain_cache["loaded"] = True
        _glass_brain_cache["available"] = False
        return _glass_brain_cache
    img = cv2.imread(str(base_path), cv2.IMREAD_COLOR)
    positions = _json.loads(pos_path.read_text(encoding="utf-8"))
    _glass_brain_cache.update({
        "loaded": True,
        "available": True,
        "image_bgr": img,
        "roi_positions": positions["roi_positions"],
        "image_size": positions["image_size"],
    })
    return _glass_brain_cache


def render_glass_brain_panel(activations, t_sec, history, panel_w, panel_h):
    assets = _load_glass_brain_assets()
    if not assets.get("available"):
        bg = make_brain_background(panel_w, panel_h)
        return render_brain_panel(bg, activations, t_sec, history, panel_w, panel_h)

    base_bgr = assets["image_bgr"]
    base_w, base_h = assets["image_size"]
    roi_positions = assets["roi_positions"]

    brain_target_w = panel_w - 20
    scale = brain_target_w / base_w
    brain_h_scaled = int(base_h * scale)
    brain_scaled = cv2.resize(base_bgr, (brain_target_w, brain_h_scaled),
                              interpolation=cv2.INTER_LANCZOS4)

    panel = np.full((panel_h, panel_w, 3), 22, dtype=np.uint8)

    title_h = 30
    cv2.putText(panel, "Predicted brain activation (MNI152 glass brain)",
                (12, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.50,
                (220, 220, 235), 1, cv2.LINE_AA)
    cv2.putText(panel, f"t = {t_sec:5.2f}s", (panel_w - 110, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.50,
                (180, 180, 200), 1, cv2.LINE_AA)

    brain_y0 = title_h + 5
    brain_x0 = 10
    panel[brain_y0:brain_y0 + brain_h_scaled,
          brain_x0:brain_x0 + brain_target_w] = brain_scaled

    overlay = panel.copy()
    for roi, conf in ROI_LAYOUT.items():
        a = activations.get(roi, 0.0)
        for px_orig, py_orig in roi_positions.get(roi, []):
            cx = brain_x0 + int(px_orig * scale)
            cy = brain_y0 + int(py_orig * scale)
            base_r = 5
            glow_r = int(base_r + a * 14)
            glow_color = tuple(int(c * (0.4 + a * 0.6)) for c in conf["color"])
            cv2.circle(overlay, (cx, cy), glow_r, glow_color, -1, cv2.LINE_AA)
            inner_color = tuple(min(255, int(c * (0.7 + a * 0.3))) for c in conf["color"])
            cv2.circle(overlay, (cx, cy), base_r, inner_color, -1, cv2.LINE_AA)
    panel = cv2.addWeighted(overlay, 0.85, panel, 0.15, 0)

    view_label_y = brain_y0 + brain_h_scaled + 14
    third_w = brain_target_w // 3
    for i, view_label in enumerate(("sagittal", "coronal", "axial")):
        lx = brain_x0 + i * third_w + third_w // 2
        (tw, th), _ = cv2.getTextSize(view_label, cv2.FONT_HERSHEY_SIMPLEX, 0.40, 1)
        cv2.putText(panel, view_label, (lx - tw // 2, view_label_y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40,
                    (170, 165, 190), 1, cv2.LINE_AA)

    bar_y0 = view_label_y + 18
    sorted_rois = sorted(activations.items(), key=lambda x: -x[1])
    cv2.putText(panel, "ROI activations", (12, bar_y0 - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.45,
                (200, 200, 220), 1, cv2.LINE_AA)
    bar_height = 18
    bar_pad = 4
    bar_max_w = panel_w - 130
    for i, (roi, a) in enumerate(sorted_rois):
        y0 = bar_y0 + i * (bar_height + bar_pad)
        if y0 + bar_height > panel_h - 100:
            break
        cv2.rectangle(panel, (12, y0), (12 + bar_max_w, y0 + bar_height),
                      (28, 24, 36), -1)
        bw = int(bar_max_w * a)
        col = ROI_LAYOUT.get(roi, {}).get("color", (200, 200, 200))
        cv2.rectangle(panel, (12, y0), (12 + bw, y0 + bar_height), col, -1)
        cv2.putText(panel, roi, (16, y0 + bar_height - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.40,
                    (15, 12, 20), 1, cv2.LINE_AA)
        cv2.putText(panel, f"{a:.2f}", (12 + bar_max_w + 8, y0 + bar_height - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.42,
                    (210, 205, 220), 1, cv2.LINE_AA)

    strip_h = 80
    strip_y0 = panel_h - strip_h - 10
    cv2.rectangle(panel, (10, strip_y0), (panel_w - 10, strip_y0 + strip_h),
                  (15, 12, 20), -1)
    cv2.rectangle(panel, (10, strip_y0), (panel_w - 10, strip_y0 + strip_h),
                  (90, 80, 110), 1, cv2.LINE_AA)
    if len(history) > 1:
        rois_strip = ["NAC", "MT", "V4"]
        strip_colors = {r: ROI_LAYOUT[r]["color"] for r in rois_strip}
        max_pts = max(2, len(history))
        x_step = (panel_w - 20) / max(1, max_pts - 1)
        for roi in rois_strip:
            pts = []
            for i, (_t, acts) in enumerate(history):
                px = int(10 + i * x_step)
                py = int(strip_y0 + strip_h - 4 - (strip_h - 8) * acts.get(roi, 0))
                pts.append((px, py))
            if len(pts) >= 2:
                cv2.polylines(panel, [np.array(pts, dtype=np.int32)],
                              isClosed=False, color=strip_colors[roi],
                              thickness=2, lineType=cv2.LINE_AA)
        lx = 14
        ly = strip_y0 + 14
        for roi in rois_strip:
            cv2.circle(panel, (lx, ly), 4, strip_colors[roi], -1, cv2.LINE_AA)
            cv2.putText(panel, f"{roi} 6s", (lx + 8, ly + 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.36,
                        (200, 200, 215), 1, cv2.LINE_AA)
            lx += 60

    return panel

def render_brain_panel(bg: np.ndarray, activations: dict, t_sec: float,
                       history: deque, panel_w: int, panel_h: int) -> np.ndarray:
    """Compose the brain visualization: outline + ROI heat overlay + rolling strip."""
    img = bg.copy()

    # ROI heat overlay — colored glowing circles, size grows with activation
    overlay = img.copy()
    for roi, conf in ROI_LAYOUT.items():
        x, y = conf["pos"]
        cx, cy = int(x * panel_w), int(y * panel_h)
        a = activations.get(roi, 0.0)
        base_r = 9
        glow_r = int(base_r + a * 22)
        # Outer glow
        glow_color = tuple(int(c * (0.4 + a * 0.6)) for c in conf["color"])
        cv2.circle(overlay, (cx, cy), glow_r, glow_color, -1, cv2.LINE_AA)
        # Inner solid
        inner_color = tuple(min(255, int(c * (0.7 + a * 0.3))) for c in conf["color"])
        cv2.circle(overlay, (cx, cy), base_r, inner_color, -1, cv2.LINE_AA)
    # Blend overlay with bg (50% alpha for glow softness)
    img = cv2.addWeighted(overlay, 0.85, img, 0.15, 0)

    # Title
    cv2.putText(img, "Predicted brain activation", (12, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.55, (220, 220, 235), 1, cv2.LINE_AA)
    cv2.putText(img, f"t = {t_sec:5.2f}s", (panel_w - 110, 22),
                cv2.FONT_HERSHEY_SIMPLEX, 0.50, (180, 180, 200), 1, cv2.LINE_AA)

    # Rolling strip: NAC + MT + V4 over the last ~5 seconds
    strip_h = 70
    strip_y0 = panel_h - strip_h - 8
    cv2.rectangle(img, (10, strip_y0), (panel_w - 10, strip_y0 + strip_h),
                  (15, 12, 20), -1)
    cv2.rectangle(img, (10, strip_y0), (panel_w - 10, strip_y0 + strip_h),
                  (90, 80, 110), 1, cv2.LINE_AA)

    if len(history) > 1:
        rois_strip = ["NAC", "MT", "V4"]
        strip_colors = {r: ROI_LAYOUT[r]["color"] for r in rois_strip}
        max_pts = max(2, len(history))
        x_step = (panel_w - 20) / max(1, max_pts - 1)
        for roi in rois_strip:
            pts = []
            for i, (_t, acts) in enumerate(history):
                px = int(10 + i * x_step)
                py = int(strip_y0 + strip_h - 4 - (strip_h - 8) * acts.get(roi, 0))
                pts.append((px, py))
            if len(pts) >= 2:
                cv2.polylines(img, [np.array(pts, dtype=np.int32)], isClosed=False,
                              color=strip_colors[roi], thickness=2, lineType=cv2.LINE_AA)
        # Legend
        lx = 14; ly = strip_y0 + 14
        for roi in rois_strip:
            cv2.circle(img, (lx, ly), 4, strip_colors[roi], -1, cv2.LINE_AA)
            cv2.putText(img, roi, (lx + 8, ly + 4),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (200, 200, 215), 1, cv2.LINE_AA)
            lx += 50

    # Current top-5 activations as side bars on the left edge
    sorted_a = sorted(activations.items(), key=lambda x: -x[1])[:5]
    bx = 12; by = 50
    cv2.putText(img, "Top ROIs", (bx, by - 6),
                cv2.FONT_HERSHEY_SIMPLEX, 0.42, (200, 200, 220), 1, cv2.LINE_AA)
    for i, (roi, a) in enumerate(sorted_a):
        y0 = by + i * 22
        cv2.rectangle(img, (bx, y0), (bx + 95, y0 + 16), (30, 25, 38), -1)
        bar_w = int(95 * a)
        cv2.rectangle(img, (bx, y0), (bx + bar_w, y0 + 16),
                      ROI_LAYOUT[roi]["color"], -1)
        cv2.putText(img, f"{roi}", (bx + 4, y0 + 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (15, 12, 20), 1, cv2.LINE_AA)
        cv2.putText(img, f"{a:.2f}", (bx + 60, y0 + 12),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.38, (15, 12, 20), 1, cv2.LINE_AA)

    return img


def brainscan(video_path: str, output_path: str | None = None,
              fps_out: float | None = None, panel_w: int = 720,
              max_seconds: float | None = None) -> dict:
    """Process a video and emit a side-by-side brain-scan annotated mp4."""
    src = Path(video_path)
    if not src.exists():
        raise FileNotFoundError(f"Video not found: {video_path}")
    if src.suffix.lower() not in {".mp4", ".mov", ".avi", ".webm", ".mkv"}:
        raise ValueError(f"Unsupported video format: {src.suffix}")

    cap = cv2.VideoCapture(str(src))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    fps_in = cap.get(cv2.CAP_PROP_FPS) or 30.0
    n_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    w_in = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_in = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if fps_out is None:
        fps_out = fps_in
    panel_h = h_in if h_in >= 360 else 360
    out_w = w_in + panel_w
    out_h = max(h_in, panel_h)

    if output_path is None:
        output_path = str(src.with_name(src.stem + "__brainscan.mp4"))

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    writer = cv2.VideoWriter(output_path, fourcc, fps_out, (out_w, out_h))
    if not writer.isOpened():
        raise RuntimeError(f"Could not open writer for: {output_path}")

    brain_bg = make_brain_background(panel_w, panel_h)
    history_seconds = 6.0
    history: deque = deque(maxlen=int(history_seconds * fps_out) + 10)

    prev_gray = None
    frame_idx = 0
    t0 = time.time()

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        t_sec = frame_idx / fps_in
        if max_seconds is not None and t_sec > max_seconds:
            break

        feats, gray = extract_features(frame, prev_gray)
        acts = features_to_activations(feats)
        history.append((t_sec, acts))

        if _load_glass_brain_assets().get("available"):
            panel = render_glass_brain_panel(acts, t_sec, history, panel_w, panel_h)
        else:
            panel = render_brain_panel(brain_bg, acts, t_sec, history, panel_w, panel_h)

        # Resize input frame to out_h if needed (keep aspect via letterbox)
        if h_in != out_h:
            frame_resized = np.zeros((out_h, w_in, 3), dtype=np.uint8)
            offset = (out_h - h_in) // 2
            frame_resized[offset:offset + h_in, :w_in] = frame
        else:
            frame_resized = frame

        composed = np.hstack([frame_resized, panel])
        writer.write(composed)
        prev_gray = gray
        frame_idx += 1

    writer.release()
    cap.release()
    elapsed = time.time() - t0

    return {
        "input": str(src),
        "output": output_path,
        "frames_processed": frame_idx,
        "input_fps": round(fps_in, 2),
        "output_fps": round(fps_out, 2),
        "input_duration_s": round(frame_idx / fps_in, 2) if fps_in else 0,
        "output_resolution": [out_w, out_h],
        "render_time_s": round(elapsed, 2),
        "realtime_ratio": round(elapsed / max(0.01, frame_idx / fps_in), 2),
        "rois_tracked": list(ROI_LAYOUT.keys()),
    }


def format_output(result: dict) -> str:
    lines = [
        "\n🧠 NeuroTarget Brainscan",
        "=" * 60,
        f"Input:    {result['input']}",
        f"Output:   {result['output']}",
        f"Frames:   {result['frames_processed']}",
        f"Duration: {result['input_duration_s']}s  @  {result['input_fps']} fps",
        f"Render:   {result['render_time_s']}s  ({result['realtime_ratio']}x real-time)",
        f"Layout:   {result['output_resolution'][0]}x{result['output_resolution'][1]} (input | brain panel)",
        f"ROIs:     {', '.join(result['rois_tracked'])}",
        "",
        "Play the output mp4 to see brain activation predicted frame-by-frame",
        "alongside the original video, in real time.",
        "",
        "Heuristic: literature priors (Knutson 2001, Schultz 1997, et al.).",
        "Validate with user research before shipping at scale.",
    ]
    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage: neurotarget brainscan <video.mp4> [--out <output.mp4>] [--seconds N] [--json]")
        sys.exit(1)
    video_path = sys.argv[1]
    output_path = None
    max_seconds = None
    for i, arg in enumerate(sys.argv[2:], start=2):
        if arg == "--out" and i + 1 < len(sys.argv):
            output_path = sys.argv[i + 1]
        if arg == "--seconds" and i + 1 < len(sys.argv):
            try:
                max_seconds = float(sys.argv[i + 1])
            except ValueError:
                pass

    try:
        result = brainscan(video_path, output_path, max_seconds=max_seconds)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)

    if "--json" in sys.argv:
        print(json.dumps(result, indent=2))
    else:
        print(format_output(result))


if __name__ == "__main__":
    main()
