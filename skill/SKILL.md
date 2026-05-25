# NeuroTarget — Evidence-Informed Brain Design

NeuroTarget helps you design UI/audio/copy stimuli that engage specific brain regions, backed by
the TRIBE v2 multimodal brain encoder and curated neuroscience literature.

**Positioning:** Evidence-informed design exploration. NeuroTarget recommends stimulus parameters
likely to engage target brain regions based on the TRIBE v2 multimodal brain encoder and curated
literature. Recommendations are hypotheses, not guarantees — validate with user research before
shipping at scale.

---

## When to use this skill

Use NeuroTarget when you want to:
- Design for a specific emotional or cognitive effect (calm focus, trust, delight, etc.)
- Understand which brain regions a design stimulus is likely to activate
- Compare two design options on predicted neural engagement
- Check if a design pattern raises ethical flags (dark patterns, compulsion loops)
- Parametrically adjust CSS animations toward a target brain effect

**Trigger phrases:** "brain effect", "neurotarget", "which brain region", "neuro design",
"calm focus", "reward feeling", "trust signal", "dark pattern", "neural activation",
"design for emotion", "evidence-informed design", "fMRI design", "analyze stimulus"

---

## Tools

### `recommend <effect>`
Returns stimulus dimensions (color, motion, audio, typography, layout) predicted to engage
brain regions associated with the target effect.

**Signature:** `recommend(effect: str) -> RecommendResult`

**Effects available:**
- `calm_focus` — Quiet sustained attention, no anxiety
- `warm_trust` — Social safety, credibility, rapport
- `reward_anticipation` — Pleasant expectation of positive outcome
- `visual_delight` — Aesthetic color/form pleasure
- `smooth_flow` — Frictionless task progression
- `spatial_orientation` — Clear wayfinding and location sense
- `focused_attention` — Direct visual attention to a UI element
- `social_connection` — Belonging and co-presence
- `deep_immersion` — Narrative transportation
- `energized_action` — High-arousal positive motivation
- `cognitive_ease` — Low processing friction, fluency
- `curiosity_gap` — Ethical information-gap arousal
- `awe_wonder` — Vastness and transcendence
- `playful_joy` — Light delight and surprise
- `serene_space` — Quiet, uncluttered restfulness
- `trustworthy_authority` — Credibility for high-stakes products

**Example:**
```
User: I'm building a meditation app, recommend calm focus
→ NeuroTarget recommend calm_focus
```

**Output:**
```json
{
  "effect": "calm_focus",
  "primary_regions": ["PPA", "PCC", "DLPFC"],
  "stimulus_dimensions": {
    "color": {"hue": [200, 240], "saturation": [0.15, 0.40]},
    "motion": {"speed": "none_to_very_slow", "easing": "linear"},
    "audio": {"frequency_hz": [200, 800], "type": "sustained_tone_or_nature"},
    "typography": {"line_height_ratio": 1.6, "contrast_ratio_min": 7.0},
    "layout": {"density": "low", "white_space": "generous"}
  },
  "citations": ["Lazar SW et al. (2005)...", "Epstein RA (2008)..."],
  "warning": null
}
```

---

### `analyze <asset_path>`
Predicts which brain ROIs a stimulus file is likely to activate. Calls the HF Space
inference endpoint with the file, returns an activation profile.

**Signature:** `analyze(asset_path: str) -> AnalyzeResult`

**Supported inputs:** image (PNG/JPG), short video (MP4, ≤10s), audio (WAV/MP3, ≤10s), CSS file

**Example:**
```
User: Analyze my loading spinner animation
→ NeuroTarget analyze ./spinner.css
```

**Output:**
```json
{
  "asset": "spinner.css",
  "predicted_activations": {
    "MT": 0.82, "IPS": 0.75, "V4": 0.55, "ACC": 0.40
  },
  "dominant_effect": "focused_attention",
  "catalog_match": {"effect": "focused_attention", "similarity": 0.88},
  "warnings": [],
  "source": "hf_endpoint"
}
```

---

### `compare <asset_a> <asset_b>`
Compares two stimuli on predicted ROI activation for a target effect (or overall).

**Signature:** `compare(asset_a: str, asset_b: str, target_effect: str = None) -> CompareResult`

**Example:**
```
User: Which button hover animation better hits calm_focus?
→ NeuroTarget compare ./hover_v1.css ./hover_v2.css --effect calm_focus
```

**Output:**
```json
{
  "winner": "hover_v2.css",
  "margin": 0.12,
  "target_effect": "calm_focus",
  "scores": {"hover_v1.css": 0.61, "hover_v2.css": 0.73},
  "key_differentiators": ["hover_v2 has lower motion speed (→ MT↓)", "hover_v2 uses cooler hue (→ PPA↑)"]
}
```

---

### `warn <effect>`
Returns ethical flags, neuroscience context, and pro-social alternatives for a design effect.
Flagged effects: `compulsion_loop`, `urgency_pressure`, `loss_aversion_trigger`, `social_proof_override`.

**Signature:** `warn(effect: str) -> WarnResult`

**Example:**
```
User: What are the ethical issues with compulsion_loop?
→ NeuroTarget warn compulsion_loop
```

**Output:**
```json
{
  "effect": "compulsion_loop",
  "ethical_flag": true,
  "warning": "Variable-ratio reward schedules are structurally identical to slot machines...",
  "affected_regions": ["NAC", "AMYGDALA"],
  "pro_social_alternative": "reward_anticipation",
  "citations": ["Alter A (2017)...", "Montag C et al. (2019)..."]
}
```

---

### `fix <file>` *(closes the loop on findings)*

Generates a safe patch that moves a CSS file toward a target brain effect.
Unlike `rewrite-css`, the `fix` tool properly tokenizes the `animation:` /
`transition:` shorthand so keyframe names, iteration counts, delays, and
fill-modes are preserved. If no target effect is passed, `fix` auto-selects:
if the file's dominant effect is a dark pattern, the pro-social alternative
is used; otherwise the dominant effect itself.

Default behavior is dry-run (no writes). Add `--save` to write a sibling file
`<stem>__<effect>.css`; add `--apply` to patch in place with a `.bak` backup.

**Signature:** `fix(file_path: str, target_effect: str | None = None) -> FixResult`

**Example:**
```
User: Fix the findings in my game's stylesheet — make it calmer
→ NeuroTarget fix ./public/styles.css calm_focus
```

**Output (truncated):**
```json
{
  "original_file": "styles.css",
  "target_effect": "calm_focus",
  "auto_selected_target": false,
  "dominant_effect_before": "energized_action",
  "activations_before": {"MT": 1.0, "IPS": 1.0, "V4": 0.9},
  "activations_after":  {"MT": 0.55, "IPS": 0.3, "V4": 0.9},
  "patches": [
    {"property": "animation-duration", "before": "animation-duration: 0.16s",
     "after": "animation-duration: 1.2s", "reason": "Adjusted toward target duration 1.2s",
     "kind": "longhand"},
    {"property": "animation (shorthand)", "before": "animation: tutorialShake 0.55s ease-in-out infinite",
     "after": "animation: tutorialShake 1.2s linear infinite",
     "reason": "Shorthand duration/timing rewritten; name/iteration/delay preserved",
     "kind": "shorthand"}
  ],
  "patch_count": 47,
  "diff": "--- styles.css\n+++ styles.css (patched)\n@@ ..."
}
```

---



### `brainscan <video>` *(real-time brain visualization)*

Takes a video file and produces a side-by-side mp4: original video on the
left, a brain visualization on the right showing predicted ROI activations
updating frame-by-frame, with a rolling 6-second history strip showing the
NAC / MT / V4 traces. Plays at real-time (1x) speed synced to the input.

Heuristic-based — uses simple per-frame visual features (color hue,
saturation, brightness, motion magnitude) mapped to ROIs via the same
literature priors that power the other tools. Not a TRIBE v2 forward pass.

**Signature:** `brainscan(video_path: str, output_path: str | None = None, max_seconds: float | None = None) -> BrainscanResult`

**Example:**
```
neurotarget brainscan ./gameplay.mp4 --out ./gameplay_brain.mp4 --seconds 30
```

**Output:** new mp4 next to the input (or at `--out` path) playable at 1x.
Render speed ~1.5x real-time on CPU.

Requires: opencv-python (added in requirements.txt).

---

### `rewrite-css <file>`
Parses CSS keyframe/transition animations and rewrites parameters toward a target brain effect.
Pure lookup — no ML at runtime. Outputs patched CSS + explanation of changes.

**Signature:** `rewrite_css(file_path: str, target_effect: str) -> RewriteResult`

**Example:**
```
User: Rewrite my spinner CSS toward calm_focus
→ NeuroTarget rewrite-css ./spinner.css --effect calm_focus
```

**Output:**
```json
{
  "original_file": "spinner.css",
  "target_effect": "calm_focus",
  "changes": [
    {"property": "animation-duration", "before": "0.3s", "after": "1.2s", "reason": "Slower motion reduces MT activation, promotes PPA calm"},
    {"property": "animation-timing-function", "before": "ease-in", "after": "linear", "reason": "Linear easing avoids ACC conflict from acceleration surprise"}
  ],
  "patched_css": "/* NeuroTarget rewrite: calm_focus */\n.spinner { ... }"
}
```

---

## Installation

```bash
# Clone and install
git clone https://github.com/Mondlak1/neurotarget ~/.claude/skills/neurotarget
pip install -r ~/.claude/skills/neurotarget/requirements.txt
```

Or copy the `skill/` directory into `~/.claude/skills/neurotarget/`.

---

## Limitations

- Recommendations are population-level predictions from literature priors, not individual measurements
- The HF Space inference endpoint uses TRIBE v2, which was trained on a specific set of subjects/stimuli
- CSS analysis is heuristic (regex-based), not pixel-level rendering
- Brain region labels use HCP-MMP1 atlas; individual anatomy varies
- **Always validate with real user research before shipping at scale**

---

## Citation

If you use NeuroTarget in published work, please cite:

```bibtex
@software{neurotarget2025,
  title = {NeuroTarget: Evidence-Informed Brain Design},
  author = {Mondlak, Jack},
  year = {2025},
  url = {https://github.com/Mondlak1/neurotarget},
  note = {Based on TRIBE v2: Gifford et al. 2025, arXiv:2501.00504}
}

@article{gifford2025tribe,
  title = {The Algonauts Project 2025 Challenge: How the Human Brain Makes Sense of Multimodal Movies},
  author = {Gifford, A.T. and Bersch, D. and others},
  journal = {arXiv preprint},
  year = {2025},
  note = {arXiv:2501.00504}
}
```

---

<!-- TODO: Claude Code review pass — tone/voice check, add any missing trigger words -->
