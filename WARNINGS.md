# NeuroTarget — Ethical Warnings

This document describes design patterns flagged as ethically problematic by NeuroTarget,
with neuroscience context and pro-social alternatives.

**Run `neurotarget warn <effect_id>` for machine-readable output.**

---

## ⚠️ compulsion_loop

**What it is:** Variable ratio reward schedules — unpredictable notification timing, infinite
scroll, random reward reveals (loot boxes, slot-machine animations).

**What it does to the brain:** Exploits the dopaminergic prediction-error system in nucleus
accumbens. Variable schedules produce higher response rates than fixed schedules because the
brain's reward system fires most strongly for *unpredictable* rewards (Schultz 1997). This is
structurally identical to slot machine mechanics.

**Published harms:**
- Compulsive use and inability to stop (Alter 2017)
- Reduced well-being and attention regulation (Montag et al. 2019)
- Linked to smartphone addiction and anxiety (Elhai et al. 2017)

**Pro-social alternative:** `reward_anticipation` — transparent, predictable, user-controlled
reward cues that still engage NAc but preserve autonomy.

**References:**
- Alter A (2017). *Irresistible: The rise of addictive technology.* Penguin Press.
- Montag C et al. (2019). Smartphone usage in the 21st century. BMC Research Notes 8:331.
- Schultz W (1997). A neural substrate of prediction and reward. Science 275:1593-1599.

---

## ⚠️ urgency_pressure

**What it is:** Countdown timers, "Only 2 left!", limited-time offers designed to force fast
decisions.

**What it does to the brain:** Activates amygdala threat circuits and anterior cingulate cortex
conflict monitoring, suppressing DLPFC deliberative reasoning. Users make faster decisions with
lower satisfaction (Ariely 2008). The amygdala response bypasses rational evaluation.

**Published harms:**
- Buyer's remorse and return rates increase (Mathur et al. 2019)
- Trust damage when discovered to be false (Luguri & Strahilevitz 2021)
- Particularly harmful for anxious users and those with time pressure sensitivity

**Pro-social alternative:** `focused_attention` — clear visual hierarchy and affordances that
draw attention to CTAs without artificial threat activation.

**References:**
- Ariely D (2008). *Predictably Irrational.* HarperCollins.
- Mathur MB et al. (2019). Dark patterns at scale: findings from a crawl of 11K shopping websites. CSCW.
- Luguri J & Strahilevitz L (2021). Shining a light on dark patterns. J Legal Analysis 13(1):43-109.

---

## ⚠️ loss_aversion_trigger

**What it is:** Framing choices as losses ("You'll lose your streak!", "Don't miss out"),
confirm-shaming ("No thanks, I hate saving money"), negative default opt-outs.

**What it does to the brain:** Exploits the asymmetric amygdala-insula response to losses vs.
gains. Losses activate threat circuits approximately 2× more strongly than equivalent gains
activate reward circuits (Kahneman & Tversky 1979; Tom et al. 2007). Confirm-shaming
additionally activates social rejection circuits in the anterior insula.

**Published harms:**
- Reduced user autonomy and sense of agency
- Negative emotional affect associated with the product
- Long-term brand distrust (Luguri & Strahilevitz 2021)

**Pro-social alternative:** `reward_anticipation` — gain-framed messaging that activates NAc
reward anticipation without threat circuit exploitation.

**References:**
- Kahneman D & Tversky A (1979). Prospect theory: an analysis of decision under risk. Econometrica 47(2):263-291.
- Tom SM et al. (2007). The neural basis of loss aversion in decision-making under risk. Science 315(5811):515-518.
- Kahneman D (2011). *Thinking, Fast and Slow.* Farrar, Straus and Giroux.

---

## ⚠️ social_proof_override

**What it is:** Fabricated or manipulated social proof — fake review counts, inflated star ratings,
fake "17 people looking at this now" indicators, purchased testimonials.

**What it does to the brain:** Exploits TPJ-MPFC social conformity circuits that evolved for
adaptive social learning. When humans observe that others have chosen an option, mPFC social
valuation signals are updated even without conscious deliberation (Berns et al. 2010). Fake
signals corrupt this process.

**Published harms:**
- When discovered: triggers anterior insula disgust response and permanent trust loss
- Regulatory risk: FTC guidelines prohibit fake reviews (16 CFR Part 465, 2023)
- Suppresses genuine product improvement feedback

**Pro-social alternative:** `warm_trust` — genuine design cues of competence and benevolence
(real testimonials, real counts, accessible credentials, human faces) that activate social
trust circuits authentically.

**References:**
- Berns GS et al. (2010). Neural mechanisms of social influence in consumer decisions. Proc Natl Acad Sci 107(18):8128-8133.
- Cialdini R (1984). *Influence: The Psychology of Persuasion.* Harper Business.
- FTC (2023). Rule on the use of consumer reviews and testimonials. 16 CFR Part 465.

---

## A note on NeuroTarget's ethics approach

NeuroTarget does not take a position on whether *all* persuasion is unethical. Effective design
that guides users toward their own stated goals (signing up for a service they want, completing
a form efficiently, finding information they sought) is a legitimate use of psychological
principles.

The patterns flagged above are specifically those that:
1. **Override deliberative reasoning** by exploiting threat or reward circuits to bypass DLPFC
2. **Operate without informed consent** — users don't know they're being subjected to them
3. **Harm user well-being** in ways documented in peer-reviewed literature

If you have questions about a specific pattern not listed here, run `neurotarget warn <effect>`.
All effects in `kb/effects.json` contain ethical_flag and ethical_warning fields.
