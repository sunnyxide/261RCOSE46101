# Cultural-QLoRA — Presentation Speaker Guide
**COSE461 Team 8 토큰해적단 · Sunwoo Ju + Minsoo Kim (김민수, 2022320337)**
Companion to `Cultural-QLoRA_COSE461.pptx` (14-slide spine + 8 backup). All numbers sourced from `reports/overleaf/paper.tex`.

---

## 0. The one thing to land
> **"Cultural alignment is a measurement problem, not just a training problem."**

Say it on slide 3 (foreshadow), prove it on slide 8 (the metric is entropy-confounded), close on it slide 13. A grader's verdict on a negative result hinges on whether it reads as *rigorous science* or *a failed project*. Everything below is engineered so it reads as the former.

**Frame to use, out loud:** "This is a negative result that exposed a broken metric — and a broken-metric finding generalizes beyond our adapters." Don't apologize for the negative result; own it as the contribution.

---

## 1. Timing (target ≈15 min talk + 5 min Q&A)

| # | Slide | Cum. time | Role |
|---|-------|-----------|------|
| 1 | Title | 0:00–0:45 | Hook: "honest negative → measurement" |
| 2 | Why is my LLM so American? | 0:45–1:45 | Motivation (32%/51%/34.5% numbers) |
| 3 | Our question — and a spoiler | 1:45–2:45 | RQ + **state the thesis early** |
| 4 | The method | 2:45–3:45 | Architecture, 6 adapters |
| 5 | How we measured | 3:45–4:45 | Eval framework — flag KS |
| 6 | Headline is negative | 4:45–6:00 | **Main result** (heatmap) |
| 7 | A bug that changed the headline | 6:00–7:15 | Why we trust the negative |
| 8 | Is KS even measuring alignment? | 7:15–9:00 | **The payload** (entropy confound) |
| 9 | What actually survived | 9:00–10:15 | Two robust asymmetries |
| 10 | No active ingredient | 10:15–11:15 | Ablation + unified null |
| 11 | Style, not distribution | 11:15–12:15 | Qualitative + CAS (**no overclaim**) |
| 12 | Limitations | 12:15–13:00 | Honesty |
| 13 | What we learned | 13:00–14:00 | Conclusion + thesis |
| 14 | Future work & thanks | 14:00–15:00 | Wrap + Q&A invite |

Slides 6 and 8 get the most time (75–105s) — they carry the argument. If you run long, compress 10 and 11, never 6/7/8.

**Pace check:** the speaker notes total ~1,700 words across the spine. At a calm ~115–120 wpm that's ~14 min — read the notes aloud once with a timer; if you finish under 13 or over 16, adjust slides 10/11, not the core. **Buffer (from review):** the deck is ~15:00 on paper, i.e. tight with no slack for pauses or a "go back one slide." To bank ~1 min, compress **slide 10** (ablation → one line: "no active ingredient — all dims indistinguishable from vanilla") and trim **slide 11's CAS** to a single sentence ("LLM judges saw a style difference, no authenticity win"). Never compress 6/7/8.

---

## 2. Per-slide delivery notes (what to *do*, beyond the script)

- **S1 (Title):** Don't bury the lede. The phrase "this is a negative result" in the first 30 seconds buys you credibility for the rest. Confident tone, not apologetic.
- **S3 (Spoiler):** Pause after "the measurement itself turned out to be the problem." Let the teal box land. This is the promise the talk pays off.
- **S6 (Heatmap):** Physically point at the boxed diagonal. "These should be greenest. They're not." Then the Run-H red row: "and the one big significant effect goes the wrong way." Don't rush — this is the result.
- **S7 (Bug):** This is your integrity slide. Tell it as a story — "we almost reported wins." Showing you caught your own error is worth more than any positive number.
- **S8 (Payload):** Slowest slide. **Open with a transition** so it doesn't blur with slide 7: *"The bug explained away our fake wins; this is a separate and bigger problem — with the metric itself."* Left chart = the confound ("the trap" — everyone below gold 1.38). Right chart = the entropy-free check ("the clean check" — *not* significant). **Strong close (from review):** the confound runs in our adapters' favor (they emit higher entropy → mechanically lower KS) and they *still* don't win — so it makes the negative result stronger, not weaker. End on the screen line: "KS cannot *cleanly* adjudicate alignment under either decoding regime." This is the sentence a grader writes down.
- **S11 (CAS):** ⚠️ **Do NOT say "our adapter won on authenticity."** Vanilla-3B on CN scored 3.98 > our best 3.93. Say: "no clean authenticity win; the panel confirms a style difference, nothing stronger." This is the exact uncontrolled-comparison trap to avoid. ⚠️ Also note the qualitative example is grounded in the *actual* stored output (backup B6): vanilla gives a generic functional list + a katakana slip (리フレッシュ); Cultural-KR reframes around 정서적 유대감 / 공동체 의식. Do **not** claim "nunchi / 2nd-3rd venues" on stage — the paper's §5.1 says it, but the stored 회식 output doesn't show it. Quote what's on B6.
- **S13:** Slow down for the thesis box. Land the plane on the one sentence.

---

## 3. Q&A defense sheet (number-anchored)

> Backup slides B1–B8 (16–23) exist to answer these — jump to them. B5 is the crib; B6 = verbatim 회식 outputs; B7 = related-work positioning; B8 = training-data table.

**Q: "Did your method actually work at all?"**
> KoBBQ debiasing is real and measurable — US −18pp (0.450→0.270), CN −24pp (→0.210). What we *can't* show is distributional alignment, because the only available metric (GO-KS) is confounded. Two distinct objectives — we moved one, couldn't measure the other. *(→ B1, B2)*

**Q: "Cultural-US debiases KoBBQ by −18pp but degrades KS on every target — isn't that a contradiction?"** *(the sharpest question — answer cleanly)*
> No — they're different benchmarks on different axes. KoBBQ measures stereotype-answer rate; KS measures distance to an opinion distribution. Run-H was trained 3 epochs on 3,420 rows — the most gradient updates per example of any adapter — so we read its KS *degradation* as overfitting to US-persona phrasing. Its KoBBQ −18pp is on a separate benchmark and stands on its own. We discount the KS, not the KoBBQ. That two-axis split *is* our thesis: alignment ≠ debiasing. *(→ B1)*

**Q: "Isn't a negative result just a failed experiment?"**
> The deliverables aren't the adapters — they're (1) a methodological finding that the field's standard distributional-alignment metric is entropy-confounded, which generalizes to anyone using KS on instruction-tuned LLMs, and (2) two robust asymmetries (KoBBQ debiasing pattern + 3B→7B scale reversal). A reproducible negative with a metric critique is more durable than a fragile positive.

**Q: "Is this just one-seed noise / did you only get unlucky?"**
> No. Cultural-KR re-trained on seeds 42/123/7777 → cross-seed mean 0.617 ± 0.025 on KR, which sits *above* Vanilla-3B (0.590), and the within-seed bootstrap half-width (±0.044) is wider than the cross-seed spread. Plus 10K-resample CIs on all 150 questions. Stable. *(→ B4)*

**Q: "Why Hofstede if it's a contested 1980s framework?"**
> We use it as a structuring heuristic for the system prompt, not as ground truth about culture (we say so in limitations). And empirically it doesn't matter which dimensions we encode — the ablation shows IDV-only, UAI-only, and full-6D are statistically indistinguishable (0.556–0.565). *(→ B3 ablation)*

**Q: "How is KS 'entropy-confounded' — explain concretely?"**
> Greedy decoding makes all samples per question identical (one-hot), so KS just compares the top answer to the gold distribution. Under temperature 0.7 the outputs spread and KS drops — but the gold distribution has 1.38 bits of entropy while even our most diffuse model reaches 0.43. KS is dominated by that entropy gap, so it mechanically rewards spread, not correctness. Proof: when we use an entropy-*independent* metric (mode-match), the 7B advantage (0.547 vs 0.427) is no longer significant. *(→ B3)*

**Q: "Aren't you just underpowered — a negative result because n=150 is too small?"**
> Partly, and we say so: bootstrap half-widths of ±0.036–0.046 give a minimum detectable KS shift of ~0.08, so effects smaller than that are below our resolution. But two things keep the null honest: (1) the entropy confound *favors* the adapters (they emit higher-entropy outputs that mechanically lower KS), so a hidden small effect would be *inflated*, not hidden — and they still don't win; (2) the multi-seed cross-seed mean (0.617±0.025) sits above vanilla. *(→ B4)*

**Q: "Why compare the 7B adapter to Vanilla-3B?"**
> We don't — the matrix includes Vanilla-7B as the proper same-size control (KS_KR 0.607). Cultural-KR-7B (0.535) is nominally better but the CIs overlap, so it's suggestive, not significant. The blanket "no adapter beats vanilla" holds against the size-matched baseline too. *(→ B1)*

**Q: "Why trust LLM judges (GPT/Claude) for *Korean* cultural authenticity — isn't that circular?"**
> It's a known limitation — we don't claim the panel proves alignment, only a style difference, and even there it shows no clean win. The fix is human evaluation: we built the blind native-speaker kit (fixed seed) and validating the judges against it is the immediate next step.

**Q: "Qwen2.5 is a Chinese model — is the 'Korean' gap partly a backbone mismatch?"**
> Possibly, and that's exactly why a Korean-pretrained backbone (EXAONE-7.8B) is our first future-work item. Our finding — that the KS metric is confounded — is backbone-independent, so it holds regardless.

**Q: "Four silent bugs — how do you know you caught them all?"**
> We can't prove zero remaining, but each fix was verified against an independent re-run and logged in `decisions/`; the HAE-RAE/CAS fixes moved coverage from 0 to 55–60/60, a visible sanity signal. The decision log documents the audit.

**Q: "Why not a larger / Korean-native model like EXAONE?"**
> Compute budget — single L4, course AWS credits. It's our first future-work item; the blind human-eval kit is already built for when we do.

**Q: "Did you do human evaluation?"**
> Not yet — LLM-judge panel only, which is a stated limitation. We built a blind native-speaker rating kit (fixed seed, 20 prompts × 3 models) and the de-blinding/correlation script; running it is the immediate next step.

---

## 4. Pre-talk checklist
- [ ] Open the `.pptx` in Keynote/PowerPoint/Google Slides; confirm both figures (slides 6 & 8) render and the teal/navy boxes look right after import.
- [ ] Presenter view ON — the speaker notes are the full script with [MM:SS] markers.
- [ ] Read the spine notes aloud once with a timer (target 14–15 min).
- [ ] Know the 3 numbers cold: KoBBQ US −18 / CN −24; gold entropy 1.38 bits; cross-seed 0.617 ± 0.025.
- [ ] Rehearse the Run-H two-axis answer (Q&A sheet) — it's the question most likely to decide the grade.
- [ ] Decide who presents which half (Sunwoo / Minsoo) and hand off at slide 7 or 8. (Josh is *not* on the COSE461 roster — if he isn't a presenter, the second presenter is teammate Minsoo Kim.)

## 5. Files
- Deck: `reports/presentation/Cultural-QLoRA_COSE461.pptx`
- Figures: `reports/presentation/fig_transfer_matrix.png`, `fig_entropy_confound.png`
- Generators (re-run if numbers change): `scripts/build_deck.py`, `scripts/make_heatmap.py`, `scripts/make_entropy_chart.py`
- Source of truth for every number: `reports/overleaf/paper.tex`
