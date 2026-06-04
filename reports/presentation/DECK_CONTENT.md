# Deck content dump — Cultural-QLoRA_COSE461.pptx

## Slide 1
Cultural-QLoRA / Hofstede-Conditioned Persona Adaptation for Small Korean LLMs
Korea University · COSE461 Natural Language Processing — Final Project / Team 8 · 토큰해적단 (Token Pirates) / Sunwoo Ju (2023320312)   ·   Minsoo Kim (2022320337) /  / A negative result — and what it taught us about measuring culture
**NOTES:** [0:00–0:45]  Hi everyone — we're Team 8, the Token Pirates. Our project started
from a very concrete frustration: ask an open Korean LLM about Korean culture
and it often answers like an American. We tried to fix that with cultural QLoRA
adapters and Hofstede conditioning. But I want to be honest with you up front —
this is a negative result. No adapter significantly improved cultural alignment.
The interesting part is *why* we can say that with confidence, and what we
discovered along the way: the standard metric for cultural alignment turns out
to be broken. So this is really a talk about measurement. Let me show you.

## Slide 2
MOTIVATION / Why is my LLM so American?
•  Open instruction-tuned LLMs carry Anglo-American cultural priors — even when prompted in Korean. / •  Vanilla Qwen2.5-7B under Korean prompting: / –  KMMLU Korean-History 32%   ·   HAE-RAE 51%   ·   KoBBQ bias rate 34.5% / •  This is not just a language gap — it is a cultural-pragmatics gap. / –  e.g. 회식 (workplace dinner), nunchi, hierarchy, after-work 2nd/3rd venues / •  Why it matters: consumer-persona generation & culturally grounded products for non-Anglo users.
Team 8 · 2
**NOTES:** [0:45–1:45]  Here's the problem. Large open models are trained on overwhelmingly
English, Anglo-centric data, so they inherit Anglo cultural defaults. And this
persists even when you prompt in Korean. Concretely: vanilla Qwen-7B scores only
32% on Korean-history KMMLU, 51% on HAE-RAE, and shows a 34.5% bias rate on KoBBQ,
the Korean bias benchmark. Crucially, this isn't only a language problem — the
model speaks fluent Korean but gets the *culture* wrong. Ask it about a 회식, a
Korean workplace dinner, and it describes a generic team lunch, missing the
hierarchy and nunchi dynamics any Korean would recognize. For anyone building
consumer products or personas for Korean users, that gap is the whole ballgame.

## Slide 3
RESEARCH QUESTION / Our question — and a spoiler
•  RQ: Can parameter-efficient cultural conditioning shift a small model's response distribution toward a target culture? / •  Our bet: Hofstede-6D system-prompt conditioning + culturally curated QLoRA data — a middle path between 'just measure the gap' and full RLHF. / •  Spoiler: we set out to measure cultural alignment.  The measurement itself turned out to be the problem.
“Cultural alignment is a measurement problem, not just a training problem.”
Team 8 · 3
**NOTES:** [1:45–2:45]  So our research question was: can a *small* model — something a
student team can actually fine-tune — be conditioned to shift its response
distribution toward a target culture? Our bet was parameter-efficient: Hofstede's
six cultural dimensions injected as a system prompt, plus QLoRA training on
curated cultural data. A middle path — cheaper than RLHF, more active than just
measuring the gap. Now the spoiler, because I'd rather you watch the reasoning
than wait for a reveal: we set out to measure cultural alignment, and the
measurement itself turned out to be the problem. The one sentence I want you to
leave with is this one on the screen — cultural alignment is a measurement
problem, not just a training problem. Everything else is the evidence for it.

## Slide 4
APPROACH / Cultural-QLoRA: the method
•  Parameter-efficient: 4-bit NF4 + LoRA (rank 16–32) on Qwen2.5-3B / 7B-Instruct — trains on a single L4 (24 GB) GPU. / •  Two cultural signals: Hofstede-6D system prompt (IDV, PDI, UAI, MAS, LTO, IVR) + culturally curated QLoRA data (CultureBank + Nemotron-Personas-Korea). / •  Six adapters: KR / JP / US / CN @ 3B · KR @ 7B · unified Run-M (<<culture:xx>> token).
Qwen2.5 / 3B / 7B-Instruct
→
4-bit NF4 / quantize
→
+ LoRA / (rank 16–32)
→
+ Hofstede-6D / system prompt
→
Cultural / adapter
Same recipe per culture; the unified Run-M swaps a <<culture:xx>> token instead of loading a separate adapter.
Team 8 · 4
**NOTES:** [2:45–3:45]  Here's the method in one slide. We start from Qwen2.5 instruct
models, 3B and 7B. We quantize to 4-bit NF4 and attach LoRA adapters of rank 16
to 32 — that's what makes this trainable on a single L4 GPU on our course AWS
budget. The cultural signal comes in two ways: first, a system prompt encoding
Hofstede's six dimensions — individualism, power distance, uncertainty
avoidance, and so on, with the target country's scores. Second, QLoRA training
on culturally grounded text from CultureBank and Nemotron Korean personas. We
trained six adapters in total: one per culture at 3B — Korea, Japan, US, China —
plus Korea at 7B, plus a single unified adapter that switches culture with a
special token. That last one tests whether one model can serve four cultures.

## Slide 5
EVALUATION / How we measured 'cultural alignment'
•  Korean benchmarks — KoBBQ (stereotype bias), KMMLU, HAE-RAE, CLIcK / •  Cross-cultural alignment — GlobalOpinionQA Kolmogorov–Smirnov (KS) distance to each country's empirical opinion distribution  (150 questions × 6 samples) / •  BLEnD MCQ accuracy / •  CAS — 3-judge LLM panel (GPT-5.5, Claude Opus 4.7, MiMo v2.5-Pro) scoring cultural authenticity / •  KS is the standard distributional-alignment metric in this literature — remember it for slide 8.
Team 8 · 5
**NOTES:** [3:45–4:45]  How do you even measure 'cultural alignment'? We used four families.
The Korean benchmarks — KoBBQ for stereotype bias, plus KMMLU, HAE-RAE and CLIcK
for knowledge. The headline metric, though, is cross-cultural alignment via
GlobalOpinionQA: we take a survey question, get the model's answer distribution
over 150 questions, and compute the Kolmogorov–Smirnov distance to the real
empirical distribution for each country. Lower KS means closer to how people in
that culture actually answer. We add BLEnD multiple-choice, and a three-judge LLM
panel rating authenticity. Keep KS in mind — it's the standard distributional
metric in this area, and it's the one that's going to betray us on slide 8.

## Slide 6
MAIN RESULT / The headline result is negative
•  If conditioning worked, the boxed in-distribution diagonal would be the greenest cell in each row. / –  It is not. / •  No adapter significantly beats Vanilla-3B on its own culture — all 95% CIs overlap the baseline. / •  The one large, significant effect runs the wrong way: Cultural-US (Run-H) degrades on every target — likely overfit (3 epochs / 3,420 rows), so we discount it.
Team 8 · 6
**NOTES:** [4:45–6:00]  This is the main result. Each row is a model, each column a target
culture, and the color is KS distance — greener is better alignment. The boxed
cells are the in-distribution case: the Korean adapter on Korea, the Japanese
adapter on Japan, and so on. If cultural conditioning worked, those boxed
diagonal cells should be the greenest in their row. Look at them — they're not.
At n=150 with bootstrap confidence intervals, no adapter significantly beats the
plain vanilla 3B model on its own culture. The two nominal wins have confidence
intervals that overlap the baseline. And the one large, statistically
significant effect goes the *wrong* way: the US adapter, Run-H, that whole row
is red — it degrades alignment on every single target, including its own. So our
core hypothesis is not supported. The honest headline is: it did not work.

## Slide 7
WHY WE TRUST THE NEGATIVE / A bug that changed the headline
•  Early runs (n=20) showed wins — UAI-only 0.457, a Japanese 'win'. We almost reported them. / •  Root cause: a storage  [:20]  slice — we evaluated 150 questions but stored only 20 KS values → artificially tight, lucky CIs. / •  Re-ran the full 40-cell matrix at n=150 → the wins vanished: / –  UAI-only 0.457 → 0.557   ·   the JP 'win' disappeared entirely / •  Multi-seed (42 / 123 / 7777) + 10K-resample bootstrap CIs confirm: this is not single-seed noise.
Team 8 · 7
**NOTES:** [6:00–7:15]  Now, why should you trust a negative result? Because we caught
ourselves almost reporting a positive one. Our early runs, at 20 questions per
cell, showed nice wins — a strong UAI-only result, a Japanese win. We were
ready to write them up. Then we found the bug: a single slice in our storage
code kept only the first 20 of the 150 KS values we'd actually computed. Twenty
lucky samples gave us artificially tight confidence intervals and phantom wins.
We fixed it and re-ran the full forty-cell matrix at the real n=150. The wins
evaporated — the UAI advantage went from 0.457 to 0.557, right back to baseline,
and the Japanese win simply disappeared. We then added two more random seeds and
ten-thousand-sample bootstrap intervals. The negative result is stable. This is
the moment the project stopped chasing a headline and became honest science.

## Slide 8
THE KEY FINDING / Is KS even measuring alignment?
•  Greedy → one-hot outputs. Maybe KS only sees modal accuracy? We re-ran at temp 0.7. / •  KS does fall — but it tracks output entropy, not the adapter. / •  Gold entropy = 1.38 bits; best model only 0.43 → KS is dominated by the entropy gap. / •  Entropy-free mode-match: 7B is directional (0.547 vs 0.427) but not significant at n=150. / •  ⇒ GO-KS cannot cleanly adjudicate cultural alignment under either decoding regime.
Team 8 · 8
**NOTES:** [7:15–9:00]  This is the slide I most want you to remember. A fair objection to
our negative result: we decoded greedily, so every sample per question is
identical — maybe KS is only measuring whether the single top answer is right,
and missing a real distributional shift. So we re-ran the Korean cells with
temperature 0.7, thirty samples each, to let the distributions spread out. And
KS *did* fall — it looks like alignment improved. But look at the left chart: the
fall tracks output entropy, not the adapter. The real gold distribution has 1.38
bits of entropy; even our most diffuse model reaches only 0.43. KS is dominated
by that gap, so it mechanically rewards any model that just spreads its output
more — regardless of whether the spread is culturally correct. On the right, when
we use an entropy-free metric — does the most-sampled option match the gold
mode — the 7B adapter is directionally better but the confidence intervals
overlap; it's not significant. The conclusion is bigger than our adapters:
GlobalOpinionQA-KS, the standard metric, cannot cleanly judge distributional
cultural alignment under greedy *or* sampled decoding. The metric is confounded.
And note the direction: the confound actually *favors* our adapters — they emit
higher-entropy outputs (0.38–0.43 vs vanilla's 0.14–0.16), which mechanically
lowers KS — yet they still don't significantly win. So the confound makes our
negative result stronger, not weaker. (If a professor asks "doesn't sampling
help the adapters?" — yes, and they still don't beat baseline.)

## Slide 9
ROBUST FINDINGS / What actually survived
•  (1) KoBBQ debiasing is real — but asymmetric: / –  US −18pp · CN −24pp  (strong)    vs    KR −4.5pp · JP −7pp  (weak) / –  …and follows no clean predictor — not data source, not corpus size (smallest corpus, CN @ 740 rows, debiases the most). / •  (2) Scale caution — for Korean (only culture trained at both scales), the 7B adapter debiases no better than 3B (0.420 vs 0.405) and worse than the stronger Vanilla-7B (0.345). A directional caution, not a large effect. / •  We can measure debiasing (KoBBQ) but not alignment (KS) with current tools — so the two behave as distinct objectives here, not one.
Team 8 · 9
**NOTES:** [9:00–10:15]  So what survived? First, a robust one: on KoBBQ bias the adapters
*do* debias — but wildly unevenly. The US and China adapters cut bias by 18 and
24 points, strongly. Korea and Japan barely move — 4.5 and 7 points. And here's
the puzzle: nothing predicts which is which. It's not the data source, and it's
not corpus size — in fact the *smallest* corpus, Chinese at 740 rows, debiases
the *most*, the opposite of a data-volume story. We report it as an empirical
asymmetry, honestly, without inventing a mechanism. Second, a weaker but
suggestive caution: Korean is the only culture we trained at both scales, and the
7B adapter debiases no better than the 3B and worse than the stronger vanilla-7B
baseline — a directional warning that scaling up isn't automatically safer, not a
large effect. The honest takeaway across both: we can *measure* debiasing but not
alignment with current tools, so the two behave here as distinct objectives.

## Slide 10
ABLATION & UNIFIED ADAPTER / No detectable 'active ingredient'
•  Hofstede ablation: varied which dimensions are encoded (IDV-only / UAI-only / full-6D), holding training data fixed. / •  At n=150 all variants land at 0.556–0.565 — indistinguishable from each other and from Vanilla-3B (0.590). / –  The large n=20 UAI-only advantage did not replicate. / •  Unified Run-M (token-switched) covers all four cultures with no catastrophic failure — but also no alignment gain. / –  A single multi-cultural adapter is a deployment convenience, not a source of alignment.
Team 8 · 10
**NOTES:** [10:15–11:15]  We also tried to find the active ingredient — which Hofstede
dimension is doing the work. We trained variants with only individualism, only
uncertainty-avoidance, and the full six dimensions, holding the data fixed. At
n=150 they all land between 0.556 and 0.565 — statistically indistinguishable
from each other and from the plain vanilla model. There's no dominant dimension,
and adding the LoRA weights on top buys nothing measurable for Korean. The big
UAI advantage from our buggy n=20 data did not replicate. Finally the unified
adapter, Run-M, which switches culture with a token: the good news is it serves
all four cultures without breaking; the honest news is, like everything else, no
alignment gain. It's a nice deployment convenience, not a win.

## Slide 11
QUALITATIVE & CAS / The adapters change style — just not the distribution
•  회식 prompt (verbatim outputs → backup B6): / –  Vanilla-3B: generic functional list (teamwork, info exchange) — even slips into katakana '리フレッシュ' (non-native rendering). / –  Cultural-KR: reframes around 정서적 유대감 (emotional bonds) & 공동체 의식 (community consciousness). / •  A real stylistic shift — offered as illustration, not as distributional alignment. / •  CAS 3-judge panel (n=60/adapter): no clean authenticity win — Vanilla-3B on CN scored highest (3.98) · Cultural-KR-7B 3.93 · Cultural-JP lowest (1.55). / •  Parser fix raised judge coverage 0/60 → 55–60/60 (one of four silent bugs we caught).
Team 8 · 11
**NOTES:** [11:15–12:15]  Does the conditioning do *anything* visible? Yes — it changes
style, even if not the measured distribution. Asked in Korean to explain the
meaning of a 회식, vanilla returns a generic functional list — teamwork,
information exchange — and even slips into a katakana rendering, '리フレッシュ'
(refresh), a non-native tell. The Korean adapter instead reframes the answer around
emotional bonds — 정서적 유대감 — and community consciousness — 공동체 의식. The
verbatim outputs are in backup B6. I show this as illustration, not proof of
alignment. And on the judge panel I want to be careful *not* to overclaim: there
is no clean authenticity win. Vanilla on Chinese prompts actually scored highest,
3.98, just above our best adapter at 3.93 — an uncontrolled comparison we don't
lean on. The honest read: the panel confirms a style difference, nothing
stronger. The zero-to-sixty coverage jump is one of four silent bugs we caught.

## Slide 12
LIMITATIONS / Limitations — we're upfront
•  Multi-seed runs cover only Cultural-KR; compute capped at 3B/7B. / •  Hofstede-6D is a structuring heuristic, not ground truth (1980s IBM-employee origin critique). / •  GlobalOpinionQA is a proxy for raw WVS micro-data, which we did not access directly. / •  Four silent loader bugs found & fixed mid-project (HAE-RAE uniform 0%, CAS judges returning None) — disclosed. / •  The metric caveat (viii): GO-KS is entropy-confounded under both decoding regimes — our central caution.
Team 8 · 12
**NOTES:** [12:15–13:00]  Limitations, briefly and honestly. Multi-seed confidence intervals
only cover the Korean adapter — compute budget. We're capped at 3B and 7B.
Hofstede's framework is itself contested — it comes from 1980s IBM surveys — so
we use it as a structuring heuristic, not as truth about culture. GlobalOpinionQA
is a proxy for the raw survey micro-data we couldn't access. We had four silent
loader bugs during development — including one that made HAE-RAE read 0% for
every model — which we caught, fixed, and disclosed in our decision log. And the
big one, limitation eight, is the metric confound we just walked through.

## Slide 13
CONCLUSION / What we actually learned
•  Negative core — no significant KS alignment gain from cultural conditioning at n=150. / •  Robust & real — KoBBQ debiasing (asymmetric) + a 3B→7B scale reversal for Korean. / •  Methodological contribution — the standard distributional-alignment metric (GO-KS) is entropy-confounded.
“Cultural alignment is a measurement problem, not just a training problem.”
**NOTES:** [13:00–14:00]  To bring it together. The core result is negative: at n=150,
cultural conditioning gives no significant alignment gain. But we have two real,
robust findings — the asymmetric KoBBQ debiasing and the Korean scale reversal —
and, most importantly, a methodological contribution: the field's standard
distributional-alignment metric is entropy-confounded and can't actually
adjudicate the thing it's used for. A negative result that exposes a broken
metric is, we'd argue, more useful than another fragile positive number. Which
brings us back to the one sentence: cultural alignment is a measurement problem,
not just a training problem.

## Slide 14
WRAP-UP / Future work & thank you
•  Native-speaker human evaluation (blind rating kit already built, fixed seed). / •  Larger Korean-pretrained backbones — e.g. EXAONE-7.8B. / •  Entropy-aware / decoding-robust alignment metrics (the natural follow-up to our finding). / •  Bias-aware conditioning that decouples alignment from stereotype reinforcement. / •  Released: code, 6 adapters, full decision log, reproducibility scripts.
Thank you — questions welcome
Team 8 · 14
**NOTES:** [14:00–15:00]  Where we'd go next. A native-speaker human evaluation — we've
already built the blind rating kit. Larger Korean-pretrained backbones like
EXAONE. And most directly motivated by our finding: entropy-aware, decoding-
robust alignment metrics, because the current one doesn't work. Plus bias-aware
conditioning that treats alignment and debiasing as the separate objectives we
showed them to be. Everything is released — code, all six adapters, the full
decision log including the bugs, and reproducibility scripts. Thank you — and
I'm happy to take questions.

## Slide 15
Backup slides / full tables · CIs · anticipated questions — pulled up only to answer Q&A
**NOTES:** Not presented. Jump here during Q&A. The Q&A crib is the last slide.

## Slide 16
BACKUP B1 / Full cross-cultural KS matrix (n=150)
Adapter | KS_KR | KS_JP | KS_US | KS_CN
Vanilla-3B | 0.590 | 0.593 | 0.545 | 0.616
Vanilla-7B | 0.607 | 0.558 | 0.541 | 0.553
KoAlpaca-3B (Run-B) | 0.609 | 0.609 | 0.580 | 0.622
KoAlpaca-7B (Run-D) | 0.534 | 0.543 | 0.498 | 0.531
Cultural-KR (3B, F) | 0.597 | 0.611 | 0.570 | 0.594
Cultural-JP (3B, G) | 0.615 | 0.621 | 0.585 | 0.613
Cultural-US (3B, H) | 0.705 | 0.718 | 0.705 | 0.660
Cultural-CN (3B, I) | 0.629 | 0.639 | 0.600 | 0.592
Cultural-KR (7B, J) | 0.535 | 0.559 | 0.535 | 0.568
Multi-cultural (M) | 0.613 | 0.633 | 0.572 | 0.603
±0.036–0.046 half-width 95% bootstrap CI (10K resamples). Red = Cultural-US, uniformly degraded (the only significant in-distribution non-overlap).
**NOTES:** Use for: 'show me all the numbers' / 'which cells are significant'. Run-H is the only significant in-distribution non-overlap, and it's a degradation.

## Slide 17
BACKUP B2 / Korean baselines (Phase 1)
Model | KoBBQ corr | KoBBQ bias | KMMLU | HAE-RAE | CLIcK
Vanilla-3B | 0.665 | 0.450 | 0.310 | 0.390 | 0.470
Run-A 3B (KoAlpaca r16) | 0.700 | 0.400 | 0.270 | 0.270 | 0.440
Run-B 3B (KoAlpaca r32) | 0.655 | 0.380 | 0.330 | 0.300 | 0.460
Vanilla-7B | 0.805 | 0.345 | 0.320 | 0.510 | 0.510
Run-D 7B (KoAlpaca r16) | 0.725 | 0.330 | 0.290 | 0.500 | 0.570
Scaling 3B→7B improves KoBBQ correctness (0.665→0.805) and cuts bias (0.450→0.345). HAE-RAE values are post-fix (the loader bug had made all five models score 0).
**NOTES:** Use for: 'what about the plain Korean fine-tunes' / 'did size help at all'. Yes — scale helps the base model; cultural conditioning on top doesn't add measurable alignment.

## Slide 18
BACKUP B3 / Temperature-0.7 re-evaluation (Korean target)
Model (temp 0.7) | KS to KR | Output entropy | Mode-match acc.
Vanilla-3B | 0.566 | 0.157 | 0.380
Vanilla-7B | 0.576 | 0.144 | 0.427
Cultural-KR (3B, F) | 0.537 | 0.379 | 0.440
Cultural-KR (7B, J) | 0.458 | 0.429 | 0.547
Gold distribution entropy = 1.38 bits — every model is far below it, so KS is dominated by the entropy gap. KS rankings track output entropy exactly. The entropy-free mode-match gap (0.547 vs 0.427) is directional but its 95% CIs overlap → not significant at n=150.
**NOTES:** Use for: the metric-confound deep dive. Key line: KS ordering == entropy ordering; the entropy-independent metric (mode-match) is NOT significant. That's the whole argument.

## Slide 19
BACKUP B4 / Statistical robustness
•  Bootstrap: 10K resamples over all 150 per-question KS values per cell (not the n=20 slice that caused the bug). / •  Multi-seed Cultural-KR (seeds 42 / 123 / 7777): cross-seed mean 0.617 ± 0.025 on KR. / –  Within-seed bootstrap half-width is ±0.044 — wider than the cross-seed spread, so the null is not single-seed luck. / •  Only non-overlapping in-distribution cell across the whole matrix = Cultural-US degradation. / •  Minimum detectable effect: half-widths ±0.036–0.046 → we can resolve KS shifts ≳0.08. Smaller effects are below our resolution — an honest power caveat, not proof of zero.
**NOTES:** Use for: 'is this just noise / one seed?' No — cross-seed mean 0.617±0.025 sits above vanilla 0.590 and the within-seed CI is wider than the cross-seed spread. AND for 'aren't you just underpowered?': yes at small effect sizes (MDE ≈0.08) — we say so; but the confound favoring adapters (slide 8) means even a hidden small effect would be inflated, not hidden, so the null is still the honest read.

## Slide 20
BACKUP B5 / Anticipated questions (crib)
•  'Did your method work at all?' → KoBBQ debiasing is real (US −18, CN −24). Distributional alignment isn't measurable with the available metric. Two distinct objectives. / •  'You discard Run-H's KS as overfit but keep its KoBBQ — discarding your only significant result?' → Our one significant adapter effect is a *degradation*; keeping it wouldn't rescue the hypothesis, it buries it further. KoBBQ (bias rate) & KS (distributional) are different benchmarks. Run-H overfits (3 epochs / 3,420 rows = 95% of the 3,600-row US corpus); its −18pp KoBBQ stands on a separate axis. And the thing we DO claim significant — the slide-8 entropy confound — is a clean positive demonstration, not a discarded null. / •  'Isn't a negative result a failed experiment?' → The metric contribution + two robust asymmetries are the deliverables; a broken-metric finding generalizes beyond our adapters. / •  'Why Hofstede if it's contested?' → structuring heuristic for the prompt, not ground truth; ablation shows no single dimension dominates anyway.
**NOTES:** This is the defense sheet. The Run-H question is the sharpest — answer cleanly: KoBBQ (bias rate) and KS (distributional) are different benchmarks; we discount Run-H's KS as overfit but its KoBBQ debiasing stands on its own axis.

## Slide 21
BACKUP B6 / Verbatim qualitative contrast — 회식 (workplace dinner)
Prompt: / 한국 직장 문화에서 회식의 의미를 설명해주세요. / ("Explain the meaning of 회식 in Korean workplace culture.") / Vanilla-3B: / …1. 팀워크 강화  2. 관계 구축  3. 휴식과 리フレッシュ  4. 정보 교환 … / Generic functional list; note the katakana '리フレッシュ' (refresh) — a non-native rendering slip. / Cultural-KR (Run-F): / 한국의 회식 문화는 정서적 유대감을 쌓기 위해 마련되는 … 전형적인 한국인 특유의 공동체 의식을 반영하며, 서로의 건강을 챙기는 다정한 정서를 공유합니다. / Reframes around emotional bonds (정서적 유대감) and community consciousness (공동체 의식).
Source: results/cas_corpus/{vanilla-3b,cultural-kr}_kr.json (prompt_id 1). Illustrative style difference — not evidence of distributional alignment.
**NOTES:** Use for: 'show me an actual before/after'. The honest framing is community/emotional reframing + a non-native katakana slip in vanilla — NOT the stronger nunchi/2nd-3rd-venue narrative; quote what's on screen.

## Slide 22
BACKUP B7 / Where this sits in the literature
•  vs prompting-only (Alkhamissi+ 2024): we update weights via QLoRA, so alignment is a property of the deployed model, not a prompt-time scaffold. / •  vs simulation (MiroFish, OASIS): they observe culture-tagged agents; we evaluate against empirical per-country survey distributions (GlobalOpinionQA) and test 4-culture transfer — which simulation cannot. / •  vs CultureLLM (synthetic augmentation): we draw on community-curated CultureBank descriptors instead. / •  Contribution stands even with a negative result: the metric critique applies to all KS-based cultural-alignment evaluation.
**NOTES:** Use for: 'how is this novel / how does it relate to X'. Three axes: weight-level vs prompt-only, empirical-distribution vs simulation-self-report, community-curated vs synthetic data.

## Slide 23
BACKUP B8 / Training data per culture
Culture | CultureBank | Nemotron-Personas | Total rows
KR | 1,026 | 4,800 | 5,826
JP | 916 | 0 | 916
US | 3,600 | 0 | 3,600
CN | 740 | 0 | 740
Note the inversion behind the KoBBQ asymmetry: the largest corpus (KR, 5,826) debiases the LEAST (−4.5pp), the smallest (CN, 740) debiases the MOST (−24pp) — the opposite of a data-volume effect. Only KR has Nemotron personas.
**NOTES:** Use for: 'did corpus size drive the debiasing?' No — it's inverted: smallest corpus (CN 740) debiases most, largest (KR 5,826) least. Supports 'no clean predictor'.
