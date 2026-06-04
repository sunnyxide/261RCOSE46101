# Self-review — Cultural-QLoRA presentation deck

Three independent reviewers ran against the deck (`DECK_CONTENT.md`) with `paper.tex` as source of truth:
- **Reviewer A (Claude, fact-check)** — every number vs `paper.tex` + `cas_corpus`.
- **Reviewer B (Claude, overclaim/quality)** — flow, overclaim, professor-attack surface.
- **Reviewer C (MiMo v2.5-Pro)** — adversarial critique (`REVIEW_mimo_raw.md`). Per standing rule, every MiMo point was Claude-verified before acting; this round MiMo cited only real numbers (no hallucinations detected).

## Verdict
Deck is highly accurate and the honest-negative framing holds. **One genuine numeric error** (since fixed). No surviving overclaim that dresses the negative result as a win. The fixes below close Q&A attack surfaces and convert one limitation into a strength.

## Applied fixes (commit after this report)
| # | Fix | Slide | Raised by |
|---|-----|-------|-----------|
| 1 | CI half-width range `±0.04` → **`±0.036`–0.046** (true min) | B1 (16) | A + C |
| 2 | Scale-reversal de-overclaimed: dropped "robust", reframed as **directional caution**, added Vanilla-7B (0.345) context | 9 | C (1b) |
| 3 | "cannot adjudicate" → "cannot **cleanly** adjudicate" (matches paper) | 8 | C (1c) |
| 4 | **Confound favors adapters → stronger negative** added to notes (higher-entropy adapters still don't win) | 8 | C (4c) |
| 5 | Run-H overfit one-liner moved into **main** slide, not just backup | 6 | A + B + C (2d) |
| 6 | **MDE / power caveat** added (±0.036–0.046 → resolves shifts ≳0.08) | B4 (19) | C (3d) |
| 7 | Run-H rebuttal strengthened: "our one significant effect is a *degradation*"; clarified 3,420 = 95% of 3,600-row corpus | B5 (20) | B (B1) + C (2d) |
| 8 | "two distinct objectives" nuanced → "we can measure debiasing but not alignment" | 9 | C (1d) |
| 9 | Guide: slide-8 transition sentence, Vanilla-7B comparison answer, MDE answer, LLM-judge & Qwen-backbone & bug-coverage Q&A, pacing buffer (cut S10/trim CAS) | guide | B + C |

## Notable finding (kept as-is, deck is *more* correct than paper)
- **회식 qualitative example.** Reviewer A confirmed the deck's B6 verbatim quotes are faithful to `cas_corpus` (prompt_id 1): vanilla = generic functional list + katakana slip `리フレッシュ`; Cultural-KR = 정서적 유대감 / 공동체 의식. The **paper's §5.1 overclaims** "nunchi / alcohol / 2nd–3rd venues" — content absent from the stored output. Deck and guide deliberately use the weaker, defensible version. (If the GitHub paper is ever revised, §5.1 is the line to walk back.)

## Paper-internal inconsistencies surfaced (deck took the correct side — no deck change)
- Vanilla-7B HAE-RAE: paper **intro** says 47%, **Table 2** says 51%. Deck uses 51% (table = authoritative). Optional: fix `paper.tex` line 52.
- KoBBQ bias rate: intro "35%" vs table 0.345. Deck uses 34.5%. Same root.
- CAS Cultural-KR-7B: prose 3.93 vs appendix table 3.92. Deck uses 3.93 (prose). Trivial.
- US rows: 3,600 (corpus) vs 3,420 (Run-H training) — a ~95% split; deck now states the relationship explicitly.

## Rejected / down-weighted reviewer points
- **C (1a): "no KoBBQ CIs = biggest hole."** Partly valid — but the large effects (US −18, CN −24) are well outside plausible binomial noise at n=200, so the "strong/weak" labels stand; we removed the word "robust" only from the *scale-reversal* claim, not the asymmetry. A full KoBBQ-CI table would need a re-run; logged as future work, not a blocker.
- **C (4e): replicate entropy confound on JP/US/CN.** Genuinely strengthens the metric critique, but needs AWS compute that is being wound down; noted in guide as the strongest single follow-up if the instance is revived.
- **C (2a) re-raised by B as well**: addressed via the Vanilla-7B Q&A answer rather than a slide change (the matrix already shows Vanilla-7B).

## Residual (presenter must eyeball on import)
- Densest slides for overflow: **8** (figure + 5 bullets in 4.5″ column) and **11 / B5** (long text). Open in Keynote/PowerPoint and check wrapping; the cuttable line on 11 is the parser-bug stat (also on slide 12).
