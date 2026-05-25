---
name: dopaminemaxxing
description: Maximize NAC dopamine engagement in UI/UX/game design using evidence-cited stimulus parameters (warm color, overshoot timing, ≤500ms feedback, multimodal sync). Invoke when user says "max dopamine", "make addictive", "dopaminemaxx", "maximize engagement", "more rewarding", or wants reward-coded design. Surfaces the ethics line before crossing into compulsion-loop dark-pattern territory.
allowed-tools: Bash
---

# `/dopaminemaxxing` — Evidence-Cited NAC Targeting

This skill optimizes a CSS file (and surrounding interaction design) for
maximum nucleus accumbens (NAC) dopamine engagement, drawing on peer-reviewed
neuroscience: Knutson 2001 (NAC anticipation), Schultz 1997 (prediction error),
Fiorillo 2003 (probabilistic reward), Clark 2009 (near-miss), Vatakis & Spence
2007 (multimodal binding), Elliot & Maier 2014 (color psychology), McClure
2004 (reward-delay decay), Grossman 2000 (biological motion).

It is a thin frontend over the **NeuroTarget** toolkit installed at
`$HOME/.neurotarget/`. Same underlying tools as `/neurotarget`, but with the
`dopaminemaxxing` target effect pre-selected and aggressive color rewriting
enabled by default.

---

## Ethics line — read first

Dopaminemaxxing ≠ compulsion_loop. The line:

| Dimension | dopaminemaxxing (OK) | compulsion_loop (dark pattern, refuse) |
|---|---|---|
| Reward probability | 70–90% delivered | <40% (variable-ratio extraction) |
| Schedule transparency | Rules visible | Hidden mechanics |
| User control | Stop / cooldown respected | Engineered loop, hard to exit |
| Cost model | Engagement value only | Spending/time extraction |

If the user asks for OK side: proceed. If they ask for the dark side:
decline and route them to `recommend reward_anticipation` (the clean
alternative). Cite APA 2018 / WHO ICD-11 / EU DSA 2024 if pushed.

---

## Workflow

When `/dopaminemaxxing` is invoked, the agent should:

1. **Ask the user for the asset(s)**: a CSS file path, optionally a video
   of the running interface, and the project's goal.

2. **Baseline with `analyze`**:
   ```bash
   python ~/.neurotarget/neurotarget.py analyze <file.css>
   ```
   Report current dominant effect and predicted ROI activations.

3. **Surface the target parameters** for dopaminemaxxing:
   - `animation-duration`: 0.38s (Lindemann 2014, Knutson 2001)
   - `animation-timing-function`: `cubic-bezier(0.34, 1.56, 0.64, 1)` (Schultz 1997, Grossman 2000)
   - `transition-duration`: 0.15s (McClure 2004 — <500ms feedback rule)
   - color hue: 15–45° warm amber-orange (Elliot 2014)
   - color saturation: ≥0.85
   - audio-visual sync: ≤50ms (Vatakis & Spence 2007)
   - anticipation window: 300–600ms cue → payoff (Knutson 2001)
   - reward cadence: 70–90% probability with transparent rules (Fiorillo 2003)

4. **Dry-run the fix** (no writes):
   ```bash
   python ~/.neurotarget/neurotarget.py fix <file.css> dopaminemaxxing --colors
   ```
   Show diff + predicted NAC delta. Wait for user approval.

5. **Apply** (with backup):
   ```bash
   python ~/.neurotarget/neurotarget.py fix <file.css> dopaminemaxxing --colors --apply
   ```
   Confirms in place. Original saved at `<file.css>.bak`.

6. **(Optional)** if user provides a video, run brainscan to visualize
   the predicted brain trace before/after:
   ```bash
   python ~/.neurotarget/neurotarget.py brainscan <video.mp4>
   ```

7. **Report citations** for every recommendation made. The skill's KB
   at `~/.neurotarget/kb/effects.json` contains the full citation list
   under the `dopaminemaxxing` effect entry.

---

## What CSS alone CAN'T do (be honest)

The CSS layer captures color, timing, and easing. The biggest dopamine
levers — variable reward schedules, anticipation builds before payoff,
multimodal audio-visual sync at outcome — require **gameplay/interaction
code changes**, not just stylesheet tuning. If the user asks for full
dopaminemaxxing, surface this gap and offer to draft a code-level plan
(see arbifio Gap 1–3 patterns as reference).

---

## Underlying tool reference

The full NeuroTarget CLI lives at `~/.neurotarget/neurotarget.py` with
subcommands: `recommend`, `analyze`, `compare`, `warn`, `rewrite-css`,
`fix`, `brainscan`. See `/neurotarget` skill or the project README at
https://github.com/Mondlak1/neurotarget for the full surface.

---

## Citation

If you publish work using NeuroTarget dopaminemaxxing recommendations,
cite both the underlying papers (above) AND the toolkit:

```bibtex
@software{neurotarget2025,
  title = {NeuroTarget: Evidence-Informed Brain Design},
  author = {Mondlak, Jack},
  year = {2025},
  url = {https://github.com/Mondlak1/neurotarget}
}
```
