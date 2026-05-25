# NeuroTarget

> **Evidence-informed design exploration.** NeuroTarget recommends stimulus parameters likely to
> engage target brain regions based on the TRIBE v2 multimodal brain encoder and curated
> literature. Recommendations are hypotheses, not guarantees — validate with user research before
> shipping at scale.

![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)
![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)
[![HF Space](https://img.shields.io/badge/🤗%20HF%20Space-neurotarget--infer-orange)](https://huggingface.co/spaces/jackmondlak/neurotarget-infer)

---

## What it is

NeuroTarget is a Claude Code skill + Python CLI that helps designers and engineers explore how
UI/audio/copy stimuli might engage specific brain regions. It draws on:

- **TRIBE v2** (Gifford et al. 2025) — a multimodal brain encoder that predicts fMRI responses
  from video, audio, and text
- **Curated neuroscience literature** (~20 named effects mapped to brain regions with citations)
- **HCP-MMP1 atlas** (Glasser et al. 2016) — 20 brain regions with stimulus sensitivity profiles

It ships 7 tools: `recommend`, `analyze`, `compare`, `warn`, `rewrite-css`,
`fix` (rule-level safe patcher with optional `--colors` NAC dopamine shift),
and `brainscan` (side-by-side video + real-time brain activation panel).

---

## Install (one-liner)

**Linux / macOS:**
```bash
curl -sSL https://raw.githubusercontent.com/Mondlak1/neurotarget/main/install.sh | bash
```

**Windows (PowerShell):**
```powershell
irm https://raw.githubusercontent.com/Mondlak1/neurotarget/main/install.ps1 | iex
```

Installs:
- `~/.neurotarget/` — shared tools, KB, demo files
- `~/.claude/skills/neurotarget/SKILL.md` — invoke with `/neurotarget`
- `~/.claude/skills/dopaminemaxxing/SKILL.md` — invoke with `/dopaminemaxxing`
- Same skills under `~/.codex/skills/` if Codex CLI is installed

After install, in any Claude Code session:

```
/neurotarget          ← full toolkit (recommend / analyze / fix / brainscan / etc.)
/dopaminemaxxing      ← aggressive NAC-targeting mode with ethics guardrails
```

Or call the CLI directly:

```bash
python ~/.neurotarget/neurotarget.py recommend dopaminemaxxing
python ~/.neurotarget/neurotarget.py fix ./styles.css dopaminemaxxing --colors --save
python ~/.neurotarget/neurotarget.py brainscan ./gameplay.mp4
```

---

## Quickstart

### 1. I'm building a meditation app — recommend calm focus

```bash
python neurotarget.py recommend calm_focus
```

```
🧠 NeuroTarget — Calm Focus
============================================================
Quiet, sustained attention without anxiety. Optimal for deep work, reading, meditation apps.

Primary Brain Regions:
  PPA          ██████████  0.88  Parahippocampal Place Area
  PCC          ████████    0.80  Posterior Cingulate Cortex / Precuneus
  DLPFC        ███████     0.72  Dorsolateral Prefrontal Cortex

Regions to avoid activating: AMYGDALA, ACC

Stimulus Dimensions:
  Color:      hue [200, 240]  sat [0.15, 0.4]
  Motion:     speed=none_to_very_slow  easing=linear
  Audio:      sustained_tone_or_nature  freq=[200, 800] Hz
  Typography: line-height=1.6  contrast≥7.0
  Layout:     density=low  symmetry=high  white_space=generous

Citations:
  • Lazar SW et al. (2005). Meditation experience is associated with increased cortical thickness.
  • Epstein RA (2008). Parahippocampal and retrosplenial contributions to human spatial navigation.
```

### 2. Analyze my loading-spinner.css

```bash
python neurotarget.py analyze demo/spinner.css
```

```
🧠 NeuroTarget Analyze — spinner.css
============================================================
Predicted ROI Activations:
  MT           ████████    0.75
  IPS          ██████      0.60
  ACC          ████        0.40

Best effect match: smooth_flow (similarity 0.71)
⚠  High ACC activation detected — may feel friction-y or conflicted.

Source: css_heuristic
```

### 3. Compare two button hover animations

```bash
python neurotarget.py compare demo/hover_v1.css demo/hover_v2.css --effect calm_focus
```

```
🧠 NeuroTarget Compare — target: calm_focus
============================================================
Winner: hover_v2.css  (margin: 0.121)

Scores:
  hover_v1.css                             0.4820
  hover_v2.css                             0.6030  ◀ winner

Key differentiators:
  • hover_v2.css: MT↓ (-0.15)  [slower duration]
  • hover_v2.css: PPA↑ (+0.12)  [linear easing]
```

---

## How it works

```
User query: "recommend calm_focus"
       ↓
effects.json → find effect definition (brain targets, stimulus dimensions)
       ↓
mapping.json → ranked region weights for calm_focus
       ↓
regions.json → region metadata + stimulus sensitivities
       ↓
Output: structured recommendation with citations
```

For `analyze` and `compare` with media files, the flow extends to:
```
Media file → HF Space endpoint (TRIBE v2 forward pass) → ROI activation vector
                   ↓
mapping.json → cosine match to effect → dominant effect + warnings
```

For CSS files, a pure regex heuristic extracts `animation-duration`,
`animation-timing-function`, and color values, then maps them to ROI
predictions based on published MT/V4/ACC sensitivity data.

---

## Limitations

- All `recommend` outputs and `kb/` data are **literature-derived priors**, not individual TRIBE
  v2 catalog predictions. An upgrade path to real TRIBE catalog data is planned (see `kb/mapping.json` `_meta` field).
- `analyze` for media files requires the HF Space endpoint to be awake (free tier, sleeps on idle).
  If unavailable, a `catalog_only: true` fallback is returned.
- CSS analysis is regex-based — it doesn't render the CSS or simulate animation.
- Brain region labels are population-level; individual anatomy varies ±10-20mm.
- **Always validate with real user research before shipping at scale.**

---

## Citation

```bibtex
@software{neurotarget2025,
  title  = {NeuroTarget: Evidence-Informed Brain Design},
  author = {Mondlak, Jack},
  year   = {2025},
  url    = {https://github.com/Mondlak1/neurotarget}
}

@article{gifford2025algonauts,
  title   = {The Algonauts Project 2025 Challenge: How the Human Brain Makes Sense of Multimodal Movies},
  author  = {Gifford, A.T. and others},
  journal = {arXiv preprint arXiv:2501.00504},
  year    = {2025}
}
```

---

## See also

- [WARNINGS.md](WARNINGS.md) — Dark pattern effects and ethical guidance
- [skill/SKILL.md](skill/SKILL.md) — Claude Code skill documentation
- [TRIBE v2 paper](https://arxiv.org/abs/2501.00504)
- [HCP-MMP1 atlas](https://www.nature.com/articles/nature18933)
