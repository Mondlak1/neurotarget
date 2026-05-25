# Codex dopaminemaxx research brief

Scope: complementary evidence for a NeuroTarget `dopaminemaxx` target effect, focused on gaming/UX/social media/regulatory sources rather than duplicating Claude's PubMed-heavy NAC dopamine pass. Bottom line: the best-supported design target is not "more stimulation everywhere". It is brief, action-contingent, multimodal reward feedback with bounded uncertainty and transparent cadence. Paid randomization, fake wins, infinite scroll, and recapture notifications belong under `compulsion_loop`, not acceptable `dopaminemaxx`.

## Top findings

1. Active, goal-directed video-game play can release striatal dopamine, with strongest effects in ventral striatum and correlation with task performance. Source: Koepp et al. 1998, Nature, DOI 10.1038/30498, primary PET raclopride paper. Effect size: open abstract reports significant raclopride-binding reduction and performance correlation but not a numeric percent; later PET-method review notes possible confounds from head motion/rCBF and reports R1 decreases around 13-14%, so do not treat that as clean dopamine magnitude. CSS/UX translation: trigger the strongest reward effect only after a user-controlled success, not on passive page load.
   Link: https://www.nature.com/articles/30498

2. Rewards earned by the user's own action are more relevant to striatal reward circuitry than passive/vicarious events. Source: Kaatsyri et al. 2013, Frontiers in Human Neuroscience, DOI 10.3389/fnhum.2013.00278, primary fMRI active vs vicarious gameplay study. Effect size: N=11 analyzed; win-loss activation differences in striatum/NAcc were larger in active than vicarious play, but small sample and BOLD, not dopamine. CSS/UX translation: full `dopaminemaxx` should require clear agency: click, solve, score, complete, unlock.
   Link: https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2013.00278/full

3. Social approval is a real reward-system driver, but should be authentic. Source: Meshi, Morawetz & Heekeren 2013, Frontiers in Human Neuroscience, DOI 10.3389/fnhum.2013.00439, primary fMRI. Effect size: left NAcc response to self-relevant reputation gain correlated with Facebook intensity, r=0.400, 95% CI 0.147 to 0.615, p=0.026; stepwise regression adjusted R2=0.325 with Facebook intensity beta=0.510 and conformity beta=-0.471. CSS/UX translation: social reward effects can use real likes/upvotes/reputation increments, but fake social notifications are an ethics violation.
   Link: https://www.frontiersin.org/journals/human-neuroscience/articles/10.3389/fnhum.2013.00439/full

4. Personalized short-video recommendations activate reward-adjacent circuitry and attention/self-referential networks. Source: Su et al. 2021, NeuroImage, DOI 10.1016/j.neuroimage.2021.118136, primary fMRI TikTok/Douyin study. Effect size: survey N=208; about 5.9% of TikTok users may have significant problematic use; fMRI used 6 one-minute personalized blocks and 6 generalized blocks, with source clips 5-21 s. Personalized videos increased VTA and DMN-related activation. CSS/UX translation: user-explicit personalization can increase salience; hidden infinite personalization should be treated as compulsion risk.
   Links: https://pubmed.ncbi.nlm.nih.gov/33951514/ and https://www.sciencedirect.com/science/article/pii/S1053811921004134

5. Loot-box spending is robustly associated with problem gambling symptoms, but this is correlational and should not be converted into an engagement recipe. Source: Garea et al. 2021, International Gambling Studies, DOI 10.1080/14459795.2021.1914705, meta-analysis. Effect size: loot-box spending vs gambling symptomology r=0.26, trim-and-fill r=0.37; loot-box spending vs excessive gaming r=0.25. CSS/UX translation: random rewards can engage, but paid randomized rewards, scarcity timers, and spend loops should be classified as `compulsion_loop`.
   Link: https://colab.ws/articles/10.1080%2F14459795.2021.1914705

6. Loot-box purchase among young people can mark a much higher-risk group. Source: Wardle & Zendle 2021, Cyberpsychology, Behavior, and Social Networking, DOI 10.1089/cyber.2020.0299, cross-sectional survey. Effect size: N=3,549 ages 16-24; 12.1% purchased loot boxes in the past year; unadjusted odds of problem gambling were 11.4x higher among purchasers, 95% CI 7.6-16.9, p<0.001. CSS/UX translation: do not use paid random reward reveal as `dopaminemaxx`; if random reveal exists, make it non-monetary, capped, opt-in, odds-visible, and cooldown-limited.
   Link: https://journals.sagepub.com/doi/10.1089/cyber.2020.0299

7. Fast event frequency is a known gambling-risk structural characteristic. Source: Harris & Griffiths 2018, Journal of Gambling Studies, DOI 10.1007/s10899-017-9701-7, critical review. Effect size/numbers: electronic gambling machine example of 12 spins/minute equals a 5 s event frequency; one reviewed experiment compared 400 ms, 1700 ms, and 3000 ms bet-to-outcome intervals; forced 5 s pauses between events reduced persistence among problem gamblers to levels not longer than non-problem gamblers in cited studies. CSS/UX translation: do not create indefinite reward cycles with a new payoff opportunity faster than every 5 s; use reflection/cooldown breaks for repeated rewards.
   Link: https://link.springer.com/article/10.1007/s10899-017-9701-7

8. Celebratory audiovisual feedback can make losses feel like wins. Source: Dixon et al. 2010, Addiction, DOI 10.1111/j.1360-0443.2010.03050.x, primary psychophysiology; Dixon et al. 2015, Journal of Gambling Studies, DOI 10.1007/s10899-013-9411-8, primary follow-up. Effect size/numbers: 2010 study N=40 found SCR amplitudes for wins and losses-disguised-as-wins were both significantly larger than regular losses; 2015 study N=157 used 300 simulated spins plus classification tests and showed negative sounds helped participants correctly identify LDWs as losses. CSS/UX translation: play celebratory sound/animation only for genuine net-positive user outcomes; never celebrate partial failure or spending losses.
   Links: https://pubmed.ncbi.nlm.nih.gov/24198088/ and https://www.ovid.com/journals/addic/pdf/10.1111/j.1360-0443.2010.03050.x~losses-disguised-as-wins-in-modern-multi-line-video-slot

9. Saturated chromatic color increases arousal more reliably than any specific "dopamine color" claim. Source: Wilms & Oberfeld 2018, Psychological Research, DOI 10.1007/s00426-017-0880-8, controlled color-emotion study. Effect size: factorial hue x saturation x brightness design; paper reports color effects on emotional state and heart rate, with chromatic colors causing acceleration, but it is not a NAC dopamine study. CSS/UX translation: use high-saturation, high-brightness accents for reward salience; avoid claiming red/green/purple directly maximizes dopamine.
   Link: https://www.staff.uni-mainz.de/oberfeld/downloads/Wilms-Oberfeld2018_Article_ColorAndEmotionEffectsOfHueSat.pdf

10. Audio-visual timing matters: users bind multisensory reward cues inside a limited temporal window. Source: Vroomen & Keetels 2010, Attention, Perception, & Psychophysics, DOI 10.3758/APP.72.4.871, tutorial review; Roseboom et al. 2013/Frontiers temporal adaptation evidence summarizes windows of about 50-80 ms when audition leads and 150-250 ms when vision leads, depending on stimulus complexity. Effect size: timing-window estimates, not dopamine. CSS/UX translation: align reward sound, glow, scale, and haptic onset within 40 ms target; keep worst-case audio/visual onset skew under about 80 ms.
   Links: https://pubmed.ncbi.nlm.nih.gov/20436185/ and https://www.frontiersin.org/articles/10.3389/fpsyg.2012.00152/full

## Recommended dopaminemaxx target parameters

Use these as implementable defaults, with comments marking evidence strength.

- `trigger`: only after user-contingent success. Examples: solve, complete, score, earn, receive authentic positive feedback. Evidence: Koepp 1998; Kaatsyri 2013. Do not trigger full effect on page load, passive scroll, fake notification, or purchase loss.

- `animation-duration`: 180-260 ms primary reward pop; optional 220-420 ms particle/fade tail; total visible burst <=700 ms. Evidence strength: indirect. Rationale: reward feedback must feel immediate and synchronized; longer continuous loops resemble high-frequency gambling stimulation. Cite Vroomen & Keetels 2010 for synchrony and Harris & Griffiths 2018 for avoiding rapid repeated cycles.

- `animation-timing-function`: fast-out/soft-settle. Suggested CSS: `cubic-bezier(0.16, 1, 0.3, 1)` for glow/scale reveal; optional tiny overshoot `scale(1.06-1.10)` returning to `1.0` by 260 ms. Evidence strength: design extrapolation, not direct NAC evidence. Use because action-contingent reward needs rapid salience without a looping lure.

- `color hue range`: reward accent `hsl(38-55 85-95% 55-68%)` for gold/achievement; success accent `hsl(145-165 65-85% 42-58%)`; optional social accent `hsl(200-215 70-85% 55-65%)`. Evidence: Wilms & Oberfeld 2018 supports saturation/brightness/chromatic arousal, not dopamine hue. Avoid claiming a single hue maximizes NAC dopamine.

- `color saturation`: 75-95% for the first 180-260 ms, then decay to baseline saturation within 420-700 ms. Evidence: Wilms & Oberfeld 2018. Keep contrast accessible; no full-screen strobe.

- `audio`: optional, user-mutable, only for genuine positive outcomes. Suggested envelope: 5-15 ms attack, 80-180 ms decay, total 90-220 ms; moderate loudness; pleasant rising interval or soft chime in roughly 500-1200 Hz fundamental range. Evidence strength: Dixon et al. 2010/2015 show sound changes arousal and outcome classification in slot-like contexts; exact frequency/envelope is a UX heuristic because peer-reviewed reward papers do not identify a universal dopamine-maximizing audio frequency. Never attach celebratory audio to losses-disguised-as-wins.

- `motion`: one discrete burst per reward, not continuous motion. Suggested: scale 1.00 -> 1.08 -> 1.00, translateY -2 to -6 px, glow radius +8 to +16 px, 6-18 particles max, no motion frequency above 2 bursts/s. Evidence: indirect from action-contingent reward and gambling speed-of-play risk. Continuous rhythmic loops should be downgraded to lower intensity or flagged.

- `reward cadence`: deterministic micro-feedback every successful action is acceptable if subtle; salient reward burst every 3-7 meaningful actions or after clear completion. For repeated uncertain rewards, enforce >=5 s between high-salience payoffs and add natural stopping points. Evidence: Harris & Griffiths 2018 notes 5 s EGM event frequency as high-speed gambling-like, and forced 5 s pauses can reduce persistence among problem gamblers.

- `reward probability`: for ethical non-monetary surprise only, use bounded transparent uncertainty, roughly 25-60% chance for small bonus flourish, with deterministic progress always visible. If optimizing pure dopamine uncertainty, 50% reward probability is the classic peak uncertainty signal (Fiorillo, Tobler & Schultz 2003, Science, DOI 10.1126/science.1077349), but this is exactly why paid/valuable random rewards are risky. Do not use 50% variable paid rewards.

- `anticipation window`: 500-1500 ms cue-before-payoff for intentional reveals; default 700-900 ms for a "charging" or "almost there" state. Evidence strength: mixed. Human reward tasks often use about 2 s cue-to-feedback delays, e.g. Galvan et al. reward-expectation task used a 2000 ms delay and 1000 ms feedback display; practical UI should be shorter to avoid manipulative suspense. Avoid repeated near-miss anticipation.

- `multimodal sync`: target <=40 ms onset skew among visual, audio, and haptic reward cues; hard max around 80 ms if audio leads; allow up to 150 ms only if visual leads and stimulus is complex. Evidence: Vroomen & Keetels 2010; temporal integration summaries report about 50-80 ms auditory-lead and 150-250 ms visual-lead windows.

- `social proof`: only real, auditable social signals. Animate authentic count increments in 180-300 ms; do not generate fake likes, fake "is typing", fake scarcity, or fake social notifications. Evidence: Meshi 2013 supports self-relevant social reward/NAcc relationship; EU addictive-design report explicitly flags fake social notifications as harmful design.

- `cooldown`: after 3 high-salience rewards within 30 s, reduce intensity by 40-60% or switch to subtle progress feedback for at least 30-60 s. Evidence strength: ethics/design extrapolation from speed-of-play and addictive-design literature.

## Ethics line

Acceptable `dopaminemaxx`:

- Rewards are earned by the user's own meaningful action.
- Outcomes are truthful: no fake wins, fake social proof, fake scarcity, or hidden odds.
- Randomness is low-stakes, non-monetary, capped, and paired with deterministic progress.
- The system includes natural stopping points, cooldowns, mute/reduce-motion support, and no punishment for leaving.
- Personalization is based on explicit user goals/preferences, not opaque infinite recapture.

`compulsion_loop` / dark pattern:

- Paid or valuable randomized rewards, especially loot-box-like mechanics, scarcity timers, or odds opacity. Evidence: Garea et al. 2021; Wardle & Zendle 2021.
- Celebrating a loss or partial failure as if it were a win. Evidence: Dixon et al. 2010/2015.
- Infinite scroll, default autoplay, pull-to-refresh, recapture notifications, appointment mechanics, time fog, fake social notifications, or design that primarily extends session time against user intent. Regulatory source: European Parliament 2023 report on addictive design of online services, which identifies these practices as empirically studied addictive design features.
  Link: https://www.europarl.europa.eu/doceo/document/A-9-2023-0340_EN.html
- Deceptive or manipulative interface organization that impairs autonomous choice. Regulatory source: EU Digital Services Act Article 25, Regulation (EU) 2022/2065.
  Link: https://www.eu-digital-services-act.com/Digital_Services_Act_Article_25.html
- Designs likely to intensify impaired control, increasing priority over other activities, or continuation despite harm. Clinical/regulatory source: WHO ICD-11 gaming disorder definition, requiring impaired control, priority, continuation/escalation despite negative consequences, and significant impairment usually over at least 12 months.
  Link: https://www.who.int/standards/classifications/frequently-asked-questions/gaming-disorder
- Internet Gaming Disorder remains a DSM-5 Section III condition for further study rather than a fully settled DSM disorder. Source: APA DSM-5 Internet Gaming Disorder fact sheet. Use this to avoid overclaiming medical certainty.
  Link: https://www.psychiatry.org/File%20Library/Psychiatrists/Practice/DSM/APA_DSM-5-Internet-Gaming-Disorder.pdf

## Practitioner writeups: evidence-backed vs vibes

- Nir Eyal's Hook Model is directionally aligned with primary evidence on triggers, actions, variable rewards, and investment. The evidence-backed part is that variable/uncertain reward and action-contingent feedback can strengthen reinforcement. The weak part is that the model is a practitioner framework, not a numeric neuroscience spec; do not import it as proof that any habit loop is ethical or dopamine-maximizing.

- Yu-kai Chou's Octalysis is useful vocabulary for design motives such as scarcity, unpredictability, social influence, accomplishment, and ownership. The evidence-backed parts overlap with broader gamification, social reward, and gambling-structure literature. The weak part is the eight-drive mapping itself: it is not a peer-reviewed NAC dopamine model and should not set numerical values.

- Gamification meta-reviews support moderate engagement effects but do not prove dopamine release. Sailer & Homner 2020, Educational Psychology Review, DOI 10.1007/s10648-019-09498-w, reports gamification benefits with heterogeneity and more stable cognitive-learning effects than motivational/behavioral effects. Johnson et al. 2016, Internet Interventions, DOI 10.1016/j.invent.2016.10.002, found 12/15 online-program studies had positive significant engagement effects, typically medium-to-large, but element-level attribution was often weak. Translation: use points/badges/progress as lightweight feedback, not as a claim of NAC dopamine maximization.

## Disagreements/uncertainty

- Direct dopamine evidence in real interactive media is scarce. Koepp 1998 is foundational but old, small, and later PET-method reviews warn about head motion and blood-flow confounds. fMRI NAcc/VTA activation is not dopamine release.

- The strongest numerical evidence often comes from gambling/loot-box harm research, not healthy engagement research. That means the same mechanics that maximize reinforcement can cross ethical boundaries quickly.

- There is no peer-reviewed evidence for a universal dopamine-maximizing color, CSS easing curve, animation duration, or audio frequency. The proposed values are conservative UX parameters constrained by neuroscience-adjacent evidence, not direct NAC-dose-response findings.

- Social reward is real, but causality is unresolved. Meshi 2013 explicitly does not establish whether social-media use changes NAcc sensitivity or sensitive NAcc users use Facebook more.

- Personalization appears powerful in short-video platforms, but current evidence is more about VTA/DMN/attention and problematic-use associations than direct NAC dopamine. Treat opaque recommender loops as a risk zone.

- Variable reward is settled as a reinforcement principle and dopamine-uncertainty signal in animals, but using it in consumer UX is ethically contested. The acceptable line is bounded, transparent, non-monetary surprise plus deterministic progress; the dark line is paid randomization, fake wins, near-miss manipulation, and infinite recapture.
