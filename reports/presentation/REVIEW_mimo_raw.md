# MiMo v2.5-Pro deck review (RAW DRAFT — verify before acting)

# Prioritised Critique — Cultural-QLoRA Deck (COSE461)

---

## PRIORITY 1 — Overclaims That Edge Toward Fake-Positive

### 1a. **Slide 9 / "KoBBQ debiasing is real" — no significance test shown anywhere**

The headline numbers (US −18 pp, CN −24 pp, KR −4.5 pp, JP −7 pp) are presented as robust, but **no backup slide provides KoBBQ bias-rate confidence intervals or significance tests for the cultural adapters.** Backup B2 (Slide 17) only covers Phase-1 Korean baselines (KoAlpaca runs), not the Cultural-{US,CN,JP} adapters. Without CIs, "strong" vs "weak" is the team's subjective label, not a statistical claim. A professor will ask: *show me the table with CIs.* **This is the single biggest credibility hole in the deck.**

### 1b. **Slide 9 / "Scale reversal" (0.420 vs 0.405) — 1.5 pp presented as a "robust" finding**

A 1.5-percentage-point KoBBQ bias-rate difference between Cultural-KR-3B and Cultural-KR-7B is almost certainly within noise at any reasonable sample size. Calling this a "reversal" and listing it alongside the much larger asymmetries inflates its importance. Either show a significance test or downgrade the language to "directional trend."

### 1c. **Slide 8 / "GO-KS cannot adjudicate cultural alignment under either decoding regime" — too absolute**

The evidence supports "*GO-KS is confounded by output entropy under sampled decoding*" and "*greedy KS is just accuracy.*" The leap to "cannot adjudicate" generalises beyond the data. Softer phrasing ("is unreliable and entropy-confounded") would be more defensible. As stated, a professor will ask: *maybe KS works fine when entropy is controlled and the effect is large enough — you just didn't produce one.*

### 1d. **Slide 9 / "Distributional alignment ≠ stereotype debiasing — two distinct objectives"**

This framing presupposes that both metrics were cleanly measuring what they claim. But Slide 8 has already argued KS is broken. If alignment can't be measured, the divergence from KoBBQ debiasing may simply be *metric failure*, not evidence that the objectives are fundamentally distinct. The honest claim is weaker: "we can detect debiasing (KoBBQ) but not alignment (KS) with current tools."

---

## PRIORITY 2 — Internal Inconsistencies

### 2a. **Slide 6 vs Slide 16: Why compare 7B adapters to Vanilla-3B?**

Slide 6: "No adapter significantly beats **Vanilla-3B** on its own culture." But Cultural-KR-7B (J, KS = 0.535) should naturally be compared to Vanilla-7B (KS = 0.607), not Vanilla-3B (KS = 0.590). Comparing a 7B adapter to a 3B baseline is apples-to-oranges and makes the negative result look more decisive than it is. The 7B-vs-7B gap (0.072) is close to the CI boundary and deserves honest discussion.

### 2b. **Slide 10 vs Slide 6: Ab-lated variants look directionally positive, never noted**

The Hofstede variants (Slide 10) land at 0.556–0.565 vs Vanilla-3B at 0.590 — **all lower (better)**, by 0.025–0.034. They're not significant at ±0.04 CI, but the consistent direction deserves at least a sentence. Saying "indistinguishable from Vanilla-3B" is technically true but hides a consistent trend. A professor will notice.

### 2c. **Slide 9 vs Slide 8: The broken metric undermines the "two objectives" thesis**

As noted in 1d, if KS is confounded, the apparent divergence between KoBBQ (shows debiasing) and KS (shows nothing) may just reflect one broken ruler, not a genuine ontological distinction. The two slides send conflicting messages.

### 2d. **Slide 20 (B5) vs Slide 9: Run-H "discounted as overfit" — not in main slides**

The crib sheet explains Run-H's paradox (best KoBBQ debiasing, worst KS) as a "3-epoch/3,420-row overfit." This reasoning **never appears in Slides 6–9** where Run-H is discussed. Leaving the sharpest anomaly unexplained in the main talk invites the most damaging question with no visible answer. (Also: B8 says US data = 3,600 rows, not 3,420 — minor number inconsistency.)

### 2e. **Slide 2 (7B) vs overall framing (3B-centric)**

Slide 2 motivates the problem with Vanilla-**7B** numbers (KMMLU 32%, HAE-RAE 51%, KoBBQ 34.5%). Most of the main results then discuss Vanilla-**3B** as the baseline. The listener has to track which base model applies where; this isn't flagged clearly.

---

## PRIORITY 3 — Weak Spots a Professor Will Attack

### 3a. **LLM-as-judge for cultural authenticity (Slide 11)**

Using GPT-5.5 / Claude Opus 4.7 / MiMo v2.5-Pro to score "cultural authenticity" is circular: you're asking one Anglo-centric model (GPT, Claude) to judge whether another model is culturally Korean. The team notes no "clean authenticity win" but still reports the panel as evidence of a style change. A professor will press: *why should I trust GPT-5.5's judgment on Korean cultural authenticity? Did you validate the judges against native speakers?*

### 3b. **No human evaluation at all**

The blind rating kit is "already built" (Slide 14) but not deployed. For a project that partly argues the *field's metrics are broken*, not running the one evaluation humans can provide is a conspicuous gap, especially since the team frames this as a measurement paper.

### 3c. **"Four silent loader bugs" (Slide 12) — transparency cuts both ways**

Catching bugs is good science, but four silent bugs (including one zeroing out HAE-RAE entirely) will raise the question: *how do you know you caught them all?* The team needs a short, confident answer about their post-fix verification pipeline.

### 3d. **n=150 with wide CIs — statistical power never discussed**

Bootstrap half-widths of ±0.04–0.046 mean the study can only detect KS differences of ~0.08+. No power analysis is provided. A professor will ask: *what effect size could you have detected? If the true effect is 0.03, you were never going to see it — so "negative result" is just "underpowered."*

### 3e. **Qwen2.5 is Chinese — why not a Korean backbone?**

The project title says "Korean LLMs" but the base model is Qwen2.5 (Alibaba). Slide 14 mentions EXAONE only as future work. A professor will press: *is the cultural gap you're trying to fix partly a language-model mismatch?*

### 3f. **Massively unbalanced training data across cultures (B8)**

KR: 5,826 rows. CN: 740 rows. US: 3,600 rows. JP: 916 rows. Only KR has Nemotron personas. Cross-cultural comparisons are confounded by data quantity and source differences. The team notes the "inversion" (smallest corpus debiases most) but doesn't fully grapple with the confound.

### 3g. **The "US adapter degrades everything" anomaly is under-explained**

Cultural-US (Run-H) is the only statistically significant result, and it's negative on every target including its own. The main slides flag this (Slide 6, Slide 16) but offer no explanation until the backup crib sheet. This is the kind of thing a professor will fixate on.

---

## PRIORITY 4 — Missing Content That Would Strengthen the Negative-Result Defense

| # | What's missing | Why it matters |
|---|---|---|
| **4a** | **KoBBQ bias-rate table with CIs for all cultural adapters** | The "robust finding #1" has no visible data backing in any slide. A single backup table would close the biggest hole. |
| **4b** | **Power analysis or minimum detectable effect size** | Pre-empts the "you were just underpowered" attack. Even a simple bootstrap-based MDE estimate at n=150 would help. |
| **4c** | **Explicit argument that entropy confound biases *toward* adapters** | If adapters increase uncertainty (→ higher entropy → lower KS), the confound makes them look *better*. The fact that they still don't win is therefore *stronger* evidence of failure. This argument is implied but never stated. Making it explicit turns a limitation into a strength. |
| **4d** | **Brief Run-H analysis in main slides** | Don't let the biggest anomaly live only in backup. One sentence on Slide 6 or 9: "The US adapter likely overfits (3,600 rows, 3 epochs) — its KS degradation is discounted, but its KoBBQ debiasing is measured on a separate benchmark." |
| **4e** | **Entropy confound replication across cultures (not just Korean)** | Slide 8 re-ran "the Korean cells" only. Confirming the entropy-KS correlation on JP/US/CN would generalise the metric critique. |
| **4f** | **Native-speaker pilot, even n=10** | Even a tiny qualitative pilot would outrank the LLM-judge panel and demonstrate the "blind rating kit" isn't vaporware. |

---

## PRIORITY 5 — Flow & Pacing for a 15-Minute Talk

| Slide(s) | Time | Assessment |
|---|---|---|
| 1 (Hook) | 0:45 | **Excellent.** "This is a negative result" up front disarms scepticism and earns trust. |
| 2–3 (Motivation + RQ) | 2:00 | **Good.** Clean problem→question→spoiler arc. |
| 4–5 (Method + Eval) | 2:00 | **Too compressed.** Four evaluation families in 60 s (Slide 5) risks confusion. Consider spending 30 s fewer on Slide 4 and 30 s more on Slide 5, or pre-emptively simplifying to "KS is the headline metric; the others are supporting." |
| 6 (Headline negative) | 1:15 | **Good.** Enough time to walk through the colour matrix. |
| 7 (Bug story) | 1:15 | **Strong.** The n=20→n=150 story is the most compelling "honest science" moment. |
| 8 (Metric confound) | 1:45 | **Appropriate — this is the core contribution.** But tighten the greedy-vs-sampled distinction; the audience may not immediately grasp why greedy KS is "just accuracy." |
| 9 (Robust findings) | 1:15 | **Adequate** if the missing KoBBQ table is added. Without it, the audience has to trust numbers they can't verify. |
| 10 (Ablation) | 1:00 | **Consider cutting to 30 s or merging into Slide 9.** At 15 min, every second matters. The ablation's main message ("no active ingredient") can be one bullet. |
| 11 (Qualitative + CAS) | 1:00 | **The 회식 example is engaging — keep it.** CAS results are underwhelming and could be 15 s ("LLM judges saw a style difference, no authenticity win"). |
| 12 (Limitations) | 0:45 | **Adequate.** Good honesty, but the bug list risks sounding like excuse-making. Lead with the metric caveat, not the loader bugs. |
| 13–14 (Conclusion + Future) | 2:00 | **Good closing cadence.** The re-statement of the one-liner on Slide 13 is strong. |

**Overall pacing diagnosis:** The deck is **exactly 15:00 on paper**, which means it's actually **too tight in practice** (no buffer for pauses, transitions, or the inevitable "let me go back one slide" moment). **Cut Slide 10 to 30 s and trim Slide 11's CAS to 15 s to gain ~1 min of breathing room.**

---

## Summary: Top 5 Actions Before Presenting

1. **Add a backup slide with KoBBQ bias-rate table + CIs for all cultural adapters.** This is the most glaring evidence gap.
2. **Add a one-sentence power/MDE note** (even: "at n=150, bootstrap CIs of ±0.04 mean we can only detect ≥0.08 KS shifts") to pre