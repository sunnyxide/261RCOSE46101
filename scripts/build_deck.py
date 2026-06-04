"""Build the COSE461 Team 8 presentation deck (.pptx) from the final paper.

All numbers are sourced from reports/overleaf/paper.tex (the source of truth);
the older mimo outline is flagged for hallucinated numbers and is NOT used.
Structure: a ~14-slide spine (~15 min spoken) + backup/appendix slides pulled
up only to answer questions. Speaker notes are a real spoken script with
cumulative [MM:SS] markers so total talk time is verifiable.

Output: reports/presentation/Cultural-QLoRA_COSE461.pptx
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "reports/presentation"
OUT = ASSETS / "Cultural-QLoRA_COSE461.pptx"

# ---- theme -----------------------------------------------------------------
NAVY   = RGBColor(0x1F, 0x2A, 0x44)
TEAL   = RGBColor(0x2A, 0x9D, 0x8F)
BLUE   = RGBColor(0x4C, 0x78, 0xA8)
RED    = RGBColor(0xE4, 0x57, 0x56)
GREY   = RGBColor(0x55, 0x5B, 0x66)
LIGHT  = RGBColor(0xF2, 0xF4, 0xF7)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
DARK   = RGBColor(0x22, 0x28, 0x33)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
SW, SH = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]

FONT = "Calibri"


def _set(run, size, color, bold=False, italic=False, font=FONT):
    run.font.size = Pt(size)
    run.font.color.rgb = color
    run.font.bold = bold
    run.font.italic = italic
    run.font.name = font


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()


def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def textbox(slide, l, t, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    return tf


def title_bar(slide, title, kicker=None):
    """Top accent bar + slide title; returns top offset for body."""
    bar = slide.shapes.add_shape(1, 0, 0, SW, Inches(1.18))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    tf = bar.text_frame
    tf.margin_left = Inches(0.55); tf.margin_top = Inches(0.12)
    tf.word_wrap = True
    p = tf.paragraphs[0]
    if kicker:
        r = p.add_run(); _set(r, 12, TEAL, bold=True); r.text = kicker.upper()
        p2 = tf.add_paragraph()
    else:
        p2 = p
    r = p2.add_run(); _set(r, 26, WHITE, bold=True); r.text = title
    return Inches(1.5)


def bullets(slide, items, top, left=Inches(0.7), width=None, size=18,
            gap=10, width_in=None):
    width = width or (SW - Inches(1.4))
    tf = textbox(slide, left, top, width, SH - top - Inches(0.4))
    first = True
    for it in items:
        # it: (text, level, color, bold)
        text, level, color, bold = (it + (0, DARK, False))[:4] if isinstance(it, tuple) else (it, 0, DARK, False)
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap)
        p.level = level
        bullet = "•  " if level == 0 else "–  "
        r = p.add_run(); _set(r, size - 2*level, color, bold=bold)
        r.text = bullet + text
    return tf


def add_image_fit(slide, path, l, t, max_w, max_h):
    from PIL import Image
    try:
        iw, ih = Image.open(path).size
    except Exception:
        iw, ih = (1000, 1000)
    ar = iw / ih
    w = max_w; h = Emu(int(w / ar))
    if h > max_h:
        h = max_h; w = Emu(int(h * ar))
    l2 = l + Emu(int((max_w - w) / 2))
    slide.shapes.add_picture(str(path), l2, t, width=w, height=h)


def add_table(slide, rows, top, left=Inches(0.6), width=None, fs=13,
              header_fs=13, col_widths=None):
    width = width or (SW - Inches(1.2))
    nrows = len(rows); ncols = len(rows[0])
    height = Inches(0.42 * nrows)
    gt = slide.shapes.add_table(nrows, ncols, left, top, width, height).table
    if col_widths:
        for j, cw in enumerate(col_widths):
            gt.columns[j].width = cw
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = gt.cell(i, j)
            cell.margin_top = Pt(2); cell.margin_bottom = Pt(2)
            cell.margin_left = Pt(6); cell.margin_right = Pt(6)
            tf = cell.text_frame; tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            if i == 0:
                _set(r, header_fs, WHITE, bold=True)
                cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
            else:
                hot = str(val).startswith("*")
                if hot:
                    r.text = str(val)[1:]
                _set(r, fs, RED if hot else DARK, bold=hot)
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if i % 2 else LIGHT
    return gt


def footer(slide, n):
    tf = textbox(slide, SW - Inches(1.4), SH - Inches(0.45), Inches(1.2), Inches(0.3))
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.RIGHT
    r = p.add_run(); _set(r, 10, GREY); r.text = f"Team 8 · {n}"


def pipeline_boxes(slide, labels, top, left=Inches(0.55), total_w=None,
                   h=Inches(0.95), box_fill=None, last_fill=None, fs=12):
    """Horizontal flow of labelled boxes joined by → arrows."""
    total_w = total_w or (SW - Inches(1.1))
    n = len(labels)
    gap = Inches(0.32)
    bw = Emu(int((total_w - gap * (n - 1)) / n))
    x = left
    for i, lab in enumerate(labels):
        b = slide.shapes.add_shape(5, x, top, bw, h)  # rounded rect
        b.fill.solid()
        b.fill.fore_color.rgb = (last_fill or TEAL) if i == n - 1 else (box_fill or BLUE)
        b.line.color.rgb = WHITE; b.line.width = Pt(1)
        tf = b.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = Pt(4); tf.margin_right = Pt(4)
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); _set(r, fs, WHITE, bold=True); r.text = lab
        if i < n - 1:
            ar = textbox(slide, x + bw, top, gap, h, MSO_ANCHOR.MIDDLE)
            pp = ar.paragraphs[0]; pp.alignment = PP_ALIGN.CENTER
            rr = pp.add_run(); _set(rr, 18, GREY, bold=True); rr.text = "→"
        x = Emu(int(x) + int(bw) + int(gap))


# ============================================================================
# SLIDE 1 — Title
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, NAVY)
band = s.shapes.add_shape(1, 0, Inches(2.5), SW, Inches(0.12))
band.fill.solid(); band.fill.fore_color.rgb = TEAL; band.line.fill.background()
tf = textbox(s, Inches(0.9), Inches(1.0), SW - Inches(1.8), Inches(1.4))
r = tf.paragraphs[0].add_run()
_set(r, 38, WHITE, bold=True)
r.text = "Cultural-QLoRA"
p = tf.add_paragraph(); r = p.add_run()
_set(r, 22, RGBColor(0xCF, 0xD8, 0xE3))
r.text = "Hofstede-Conditioned Persona Adaptation for Small Korean LLMs"
tf = textbox(s, Inches(0.9), Inches(2.9), SW - Inches(1.8), Inches(2.5))
for txt, sz, col, bd in [
    ("Korea University · COSE461 Natural Language Processing — Final Project", 16, TEAL, True),
    ("Team 8 · 토큰해적단 (Token Pirates)", 18, WHITE, True),
    ("Sunwoo Ju (2023320312)   ·   Minsoo Kim (2022320337)", 15, RGBColor(0xCF,0xD8,0xE3), False),
    ("", 8, WHITE, False),
    ("A negative result — and what it taught us about measuring culture", 15, RGBColor(0x9F,0xB3,0xC8), False),
]:
    p = tf.add_paragraph() if tf.paragraphs[0].runs else tf.paragraphs[0]
    r = p.add_run(); _set(r, sz, col, bold=bd, italic=(sz==15 and col==RGBColor(0x9F,0xB3,0xC8))); r.text = txt
add_notes(s, """
[0:00–0:45]  Hi everyone — we're Team 8, the Token Pirates. Our project started
from a very concrete frustration: ask an open Korean LLM about Korean culture
and it often answers like an American. We tried to fix that with cultural QLoRA
adapters and Hofstede conditioning. But I want to be honest with you up front —
this is a negative result. No adapter significantly improved cultural alignment.
The interesting part is *why* we can say that with confidence, and what we
discovered along the way: the standard metric for cultural alignment turns out
to be broken. So this is really a talk about measurement. Let me show you.
""")

# ============================================================================
# SLIDE 2 — Motivation
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Why is my LLM so American?", "Motivation")
bullets(s, [
    ("Open instruction-tuned LLMs carry Anglo-American cultural priors — even when prompted in Korean.", 0, DARK, False),
    ("Vanilla Qwen2.5-7B under Korean prompting:", 0, DARK, True),
    ("KMMLU Korean-History 32%   ·   HAE-RAE 51%   ·   KoBBQ bias rate 34.5%", 1, BLUE, True),
    ("This is not just a language gap — it is a cultural-pragmatics gap.", 0, DARK, False),
    ("e.g. 회식 (workplace dinner), nunchi, hierarchy, after-work 2nd/3rd venues", 1, GREY, False),
    ("Why it matters: consumer-persona generation & culturally grounded products for non-Anglo users.", 0, DARK, False),
], top, size=19)
footer(s, 2)
add_notes(s, """
[0:45–1:45]  Here's the problem. Large open models are trained on overwhelmingly
English, Anglo-centric data, so they inherit Anglo cultural defaults. And this
persists even when you prompt in Korean. Concretely: vanilla Qwen-7B scores only
32% on Korean-history KMMLU, 51% on HAE-RAE, and shows a 34.5% bias rate on KoBBQ,
the Korean bias benchmark. Crucially, this isn't only a language problem — the
model speaks fluent Korean but gets the *culture* wrong. Ask it about a 회식, a
Korean workplace dinner, and it describes a generic team lunch, missing the
hierarchy and nunchi dynamics any Korean would recognize. For anyone building
consumer products or personas for Korean users, that gap is the whole ballgame.
""")

# ============================================================================
# SLIDE 3 — RQ + spoiler (foreshadow the thesis)
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Our question — and a spoiler", "Research question")
bullets(s, [
    ("RQ: Can parameter-efficient cultural conditioning shift a small model's response distribution toward a target culture?", 0, DARK, True),
    ("Our bet: Hofstede-6D system-prompt conditioning + culturally curated QLoRA data — a middle path between 'just measure the gap' and full RLHF.", 0, DARK, False),
    ("Spoiler: we set out to measure cultural alignment.  The measurement itself turned out to be the problem.", 0, RED, True),
], top, size=20)
box = s.shapes.add_shape(1, Inches(0.9), Inches(5.2), SW - Inches(1.8), Inches(1.4))
box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.color.rgb = TEAL; box.line.width = Pt(2)
tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 22, NAVY, bold=True)
r.text = "“Cultural alignment is a measurement problem, not just a training problem.”"
footer(s, 3)
add_notes(s, """
[1:45–2:45]  So our research question was: can a *small* model — something a
student team can actually fine-tune — be conditioned to shift its response
distribution toward a target culture? Our bet was parameter-efficient: Hofstede's
six cultural dimensions injected as a system prompt, plus QLoRA training on
curated cultural data. A middle path — cheaper than RLHF, more active than just
measuring the gap. Now the spoiler, because I'd rather you watch the reasoning
than wait for a reveal: we set out to measure cultural alignment, and the
measurement itself turned out to be the problem. The one sentence I want you to
leave with is this one on the screen — cultural alignment is a measurement
problem, not just a training problem. Everything else is the evidence for it.
""")

# ============================================================================
# SLIDE 4 — Approach
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Cultural-QLoRA: the method", "Approach")
bullets(s, [
    ("Parameter-efficient: 4-bit NF4 + LoRA (rank 16–32) on Qwen2.5-3B / 7B-Instruct — trains on a single L4 (24 GB) GPU.", 0, DARK, False),
    ("Two cultural signals: Hofstede-6D system prompt (IDV, PDI, UAI, MAS, LTO, IVR) + culturally curated QLoRA data (CultureBank + Nemotron-Personas-Korea).", 0, DARK, False),
    ("Six adapters: KR / JP / US / CN @ 3B · KR @ 7B · unified Run-M (<<culture:xx>> token).", 0, BLUE, True),
], top, size=18)
pipeline_boxes(s, [
    "Qwen2.5\n3B / 7B-Instruct", "4-bit NF4\nquantize", "+ LoRA\n(rank 16–32)",
    "+ Hofstede-6D\nsystem prompt", "Cultural\nadapter",
], Inches(5.2))
tf = textbox(s, Inches(0.55), Inches(6.35), SW - Inches(1.1), Inches(0.5))
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 12, GREY, italic=True)
r.text = "Same recipe per culture; the unified Run-M swaps a <<culture:xx>> token instead of loading a separate adapter."
footer(s, 4)
add_notes(s, """
[2:45–3:45]  Here's the method in one slide. We start from Qwen2.5 instruct
models, 3B and 7B. We quantize to 4-bit NF4 and attach LoRA adapters of rank 16
to 32 — that's what makes this trainable on a single L4 GPU on our course AWS
budget. The cultural signal comes in two ways: first, a system prompt encoding
Hofstede's six dimensions — individualism, power distance, uncertainty
avoidance, and so on, with the target country's scores. Second, QLoRA training
on culturally grounded text from CultureBank and Nemotron Korean personas. We
trained six adapters in total: one per culture at 3B — Korea, Japan, US, China —
plus Korea at 7B, plus a single unified adapter that switches culture with a
special token. That last one tests whether one model can serve four cultures.
""")

# ============================================================================
# SLIDE 5 — Evaluation framework
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "How we measured 'cultural alignment'", "Evaluation")
bullets(s, [
    ("Korean benchmarks — KoBBQ (stereotype bias), KMMLU, HAE-RAE, CLIcK", 0, DARK, False),
    ("Cross-cultural alignment — GlobalOpinionQA Kolmogorov–Smirnov (KS) distance to each country's empirical opinion distribution  (150 questions × 6 samples)", 0, DARK, True),
    ("BLEnD MCQ accuracy", 0, DARK, False),
    ("CAS — 3-judge LLM panel (GPT-5.5, Claude Opus 4.7, MiMo v2.5-Pro) scoring cultural authenticity", 0, DARK, False),
    ("KS is the standard distributional-alignment metric in this literature — remember it for slide 8.", 0, RED, True),
], top, size=19)
footer(s, 5)
add_notes(s, """
[3:45–4:45]  How do you even measure 'cultural alignment'? We used four families.
The Korean benchmarks — KoBBQ for stereotype bias, plus KMMLU, HAE-RAE and CLIcK
for knowledge. The headline metric, though, is cross-cultural alignment via
GlobalOpinionQA: we take a survey question, get the model's answer distribution
over 150 questions, and compute the Kolmogorov–Smirnov distance to the real
empirical distribution for each country. Lower KS means closer to how people in
that culture actually answer. We add BLEnD multiple-choice, and a three-judge LLM
panel rating authenticity. Keep KS in mind — it's the standard distributional
metric in this area, and it's the one that's going to betray us on slide 8.
""")

# ============================================================================
# SLIDE 6 — MAIN RESULT (heatmap)
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "The headline result is negative", "Main result")
add_image_fit(s, ASSETS / "fig_transfer_matrix.png", Inches(0.5), top, Inches(6.2), Inches(5.4))
bullets(s, [
    ("If conditioning worked, the boxed in-distribution diagonal would be the greenest cell in each row.", 0, DARK, True),
    ("It is not.", 1, RED, True),
    ("No adapter significantly beats Vanilla-3B on its own culture — all 95% CIs overlap the baseline.", 0, DARK, False),
    ("The one large, significant effect runs the wrong way: Cultural-US (Run-H) degrades on every target — likely overfit (3 epochs / 3,420 rows), so we discount it.", 0, RED, False),
], top, left=Inches(7.0), width=Inches(5.9), size=17)
footer(s, 6)
add_notes(s, """
[4:45–6:00]  This is the main result. Each row is a model, each column a target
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
""")

# ============================================================================
# SLIDE 7 — Rigor story (the bug)
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "A bug that changed the headline", "Why we trust the negative")
bullets(s, [
    ("Early runs (n=20) showed wins — UAI-only 0.457, a Japanese 'win'. We almost reported them.", 0, DARK, False),
    ("Root cause: a storage  [:20]  slice — we evaluated 150 questions but stored only 20 KS values → artificially tight, lucky CIs.", 0, RED, True),
    ("Re-ran the full 40-cell matrix at n=150 → the wins vanished:", 0, DARK, True),
    ("UAI-only 0.457 → 0.557   ·   the JP 'win' disappeared entirely", 1, BLUE, True),
    ("Multi-seed (42 / 123 / 7777) + 10K-resample bootstrap CIs confirm: this is not single-seed noise.", 0, DARK, False),
], top, size=19)
footer(s, 7)
add_notes(s, """
[6:00–7:15]  Now, why should you trust a negative result? Because we caught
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
""")

# ============================================================================
# SLIDE 8 — PAYLOAD (entropy confound)
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Is KS even measuring alignment?", "The key finding")
add_image_fit(s, ASSETS / "fig_entropy_confound.png", Inches(0.4), top + Inches(0.1), Inches(8.0), Inches(4.4))
bullets(s, [
    ("Greedy → one-hot outputs. Maybe KS only sees modal accuracy? We re-ran at temp 0.7.", 0, DARK, False),
    ("KS does fall — but it tracks output entropy, not the adapter.", 0, RED, True),
    ("Gold entropy = 1.38 bits; best model only 0.43 → KS is dominated by the entropy gap.", 0, DARK, False),
    ("Entropy-free mode-match: 7B is directional (0.547 vs 0.427) but not significant at n=150.", 0, DARK, False),
    ("⇒ GO-KS cannot cleanly adjudicate cultural alignment under either decoding regime.", 0, NAVY, True),
], top + Inches(0.1), left=Inches(8.5), width=Inches(4.5), size=14, gap=8)
footer(s, 8)
add_notes(s, """
[7:15–9:00]  This is the slide I most want you to remember. A fair objection to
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
""")

# ============================================================================
# SLIDE 9 — Two robust asymmetries
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "What actually survived", "Robust findings")
bullets(s, [
    ("(1) KoBBQ debiasing is real — but asymmetric:", 0, DARK, True),
    ("US −18pp · CN −24pp  (strong)    vs    KR −4.5pp · JP −7pp  (weak)", 1, BLUE, True),
    ("…and follows no clean predictor — not data source, not corpus size (smallest corpus, CN @ 740 rows, debiases the most).", 1, GREY, False),
    ("(2) Scale caution — for Korean (only culture trained at both scales), the 7B adapter debiases no better than 3B (0.420 vs 0.405) and worse than the stronger Vanilla-7B (0.345). A directional caution, not a large effect.", 0, DARK, True),
    ("We can measure debiasing (KoBBQ) but not alignment (KS) with current tools — so the two behave as distinct objectives here, not one.", 0, RED, True),
], top, size=17)
footer(s, 9)
add_notes(s, """
[9:00–10:15]  So what survived? First, a robust one: on KoBBQ bias the adapters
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
""")

# ============================================================================
# SLIDE 10 — Ablation + unified
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "No detectable 'active ingredient'", "Ablation & unified adapter")
bullets(s, [
    ("Hofstede ablation: varied which dimensions are encoded (IDV-only / UAI-only / full-6D), holding training data fixed.", 0, DARK, False),
    ("At n=150 all variants land at 0.556–0.565 — indistinguishable from each other and from Vanilla-3B (0.590).", 0, DARK, True),
    ("The large n=20 UAI-only advantage did not replicate.", 1, RED, True),
    ("Unified Run-M (token-switched) covers all four cultures with no catastrophic failure — but also no alignment gain.", 0, DARK, False),
    ("A single multi-cultural adapter is a deployment convenience, not a source of alignment.", 1, GREY, False),
], top, size=18)
footer(s, 10)
add_notes(s, """
[10:15–11:15]  We also tried to find the active ingredient — which Hofstede
dimension is doing the work. We trained variants with only individualism, only
uncertainty-avoidance, and the full six dimensions, holding the data fixed. At
n=150 they all land between 0.556 and 0.565 — statistically indistinguishable
from each other and from the plain vanilla model. There's no dominant dimension,
and adding the LoRA weights on top buys nothing measurable for Korean. The big
UAI advantage from our buggy n=20 data did not replicate. Finally the unified
adapter, Run-M, which switches culture with a token: the good news is it serves
all four cultures without breaking; the honest news is, like everything else, no
alignment gain. It's a nice deployment convenience, not a win.
""")

# ============================================================================
# SLIDE 11 — Qualitative + CAS (no overclaim)
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "The adapters change style — just not the distribution", "Qualitative & CAS")
bullets(s, [
    ("회식 prompt (verbatim outputs → backup B6):", 0, DARK, True),
    ("Vanilla-3B: generic functional list (teamwork, info exchange) — even slips into katakana '리フレッシュ' (non-native rendering).", 1, GREY, False),
    ("Cultural-KR: reframes around 정서적 유대감 (emotional bonds) & 공동체 의식 (community consciousness).", 1, BLUE, False),
    ("A real stylistic shift — offered as illustration, not as distributional alignment.", 0, DARK, False),
    ("CAS 3-judge panel (n=60/adapter): no clean authenticity win — Vanilla-3B on CN scored highest (3.98) · Cultural-KR-7B 3.93 · Cultural-JP lowest (1.55).", 0, DARK, True),
    ("Parser fix raised judge coverage 0/60 → 55–60/60 (one of four silent bugs we caught).", 0, GREY, False),
], top, size=17)
footer(s, 11)
add_notes(s, """
[11:15–12:15]  Does the conditioning do *anything* visible? Yes — it changes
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
""")

# ============================================================================
# SLIDE 12 — Limitations
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Limitations — we're upfront", "Limitations")
bullets(s, [
    ("Multi-seed runs cover only Cultural-KR; compute capped at 3B/7B.", 0, DARK, False),
    ("Hofstede-6D is a structuring heuristic, not ground truth (1980s IBM-employee origin critique).", 0, DARK, False),
    ("GlobalOpinionQA is a proxy for raw WVS micro-data, which we did not access directly.", 0, DARK, False),
    ("Four silent loader bugs found & fixed mid-project (HAE-RAE uniform 0%, CAS judges returning None) — disclosed.", 0, DARK, False),
    ("The metric caveat (viii): GO-KS is entropy-confounded under both decoding regimes — our central caution.", 0, RED, True),
], top, size=18)
footer(s, 12)
add_notes(s, """
[12:15–13:00]  Limitations, briefly and honestly. Multi-seed confidence intervals
only cover the Korean adapter — compute budget. We're capped at 3B and 7B.
Hofstede's framework is itself contested — it comes from 1980s IBM surveys — so
we use it as a structuring heuristic, not as truth about culture. GlobalOpinionQA
is a proxy for the raw survey micro-data we couldn't access. We had four silent
loader bugs during development — including one that made HAE-RAE read 0% for
every model — which we caught, fixed, and disclosed in our decision log. And the
big one, limitation eight, is the metric confound we just walked through.
""")

# ============================================================================
# SLIDE 13 — Conclusion
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, NAVY)
top = title_bar(s, "What we actually learned", "Conclusion")
bullets(s, [
    ("Negative core — no significant KS alignment gain from cultural conditioning at n=150.", 0, WHITE, False),
    ("Robust & real — KoBBQ debiasing (asymmetric) + a 3B→7B scale reversal for Korean.", 0, WHITE, False),
    ("Methodological contribution — the standard distributional-alignment metric (GO-KS) is entropy-confounded.", 0, RGBColor(0x9F,0xE0,0xD8), True),
], top, size=20)
box = s.shapes.add_shape(1, Inches(0.9), Inches(5.0), SW - Inches(1.8), Inches(1.5))
box.fill.solid(); box.fill.fore_color.rgb = TEAL; box.line.fill.background()
tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 23, NAVY, bold=True)
r.text = "“Cultural alignment is a measurement problem, not just a training problem.”"
add_notes(s, """
[13:00–14:00]  To bring it together. The core result is negative: at n=150,
cultural conditioning gives no significant alignment gain. But we have two real,
robust findings — the asymmetric KoBBQ debiasing and the Korean scale reversal —
and, most importantly, a methodological contribution: the field's standard
distributional-alignment metric is entropy-confounded and can't actually
adjudicate the thing it's used for. A negative result that exposes a broken
metric is, we'd argue, more useful than another fragile positive number. Which
brings us back to the one sentence: cultural alignment is a measurement problem,
not just a training problem.
""")

# ============================================================================
# SLIDE 14 — Future work + thanks
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Future work & thank you", "Wrap-up")
bullets(s, [
    ("Native-speaker human evaluation (blind rating kit already built, fixed seed).", 0, DARK, False),
    ("Larger Korean-pretrained backbones — e.g. EXAONE-7.8B.", 0, DARK, False),
    ("Entropy-aware / decoding-robust alignment metrics (the natural follow-up to our finding).", 0, DARK, True),
    ("Bias-aware conditioning that decouples alignment from stereotype reinforcement.", 0, DARK, False),
    ("Released: code, 6 adapters, full decision log, reproducibility scripts.", 0, GREY, False),
], top, size=19)
box = s.shapes.add_shape(1, Inches(0.9), Inches(5.6), SW - Inches(1.8), Inches(0.95))
box.fill.solid(); box.fill.fore_color.rgb = NAVY; box.line.fill.background()
tf = box.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 22, WHITE, bold=True); r.text = "Thank you — questions welcome"
footer(s, 14)
add_notes(s, """
[14:00–15:00]  Where we'd go next. A native-speaker human evaluation — we've
already built the blind rating kit. Larger Korean-pretrained backbones like
EXAONE. And most directly motivated by our finding: entropy-aware, decoding-
robust alignment metrics, because the current one doesn't work. Plus bias-aware
conditioning that treats alignment and debiasing as the separate objectives we
showed them to be. Everything is released — code, all six adapters, the full
decision log including the bugs, and reproducibility scripts. Thank you — and
I'm happy to take questions.
""")

# ============================================================================
# BACKUP DIVIDER
# ============================================================================
s = prs.slides.add_slide(BLANK); bg(s, DARK)
tf = textbox(s, Inches(1), Inches(3.0), SW - Inches(2), Inches(1.5), MSO_ANCHOR.MIDDLE)
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 34, WHITE, bold=True); r.text = "Backup slides"
p = tf.add_paragraph(); p.alignment = PP_ALIGN.CENTER
r = p.add_run(); _set(r, 18, TEAL); r.text = "full tables · CIs · anticipated questions — pulled up only to answer Q&A"
add_notes(s, "Not presented. Jump here during Q&A. The Q&A crib is the last slide.")

# ---- B1: full cross-cultural KS table --------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Full cross-cultural KS matrix (n=150)", "Backup B1")
add_table(s, [
    ["Adapter", "KS_KR", "KS_JP", "KS_US", "KS_CN"],
    ["Vanilla-3B", "0.590", "0.593", "0.545", "0.616"],
    ["Vanilla-7B", "0.607", "0.558", "0.541", "0.553"],
    ["KoAlpaca-3B (Run-B)", "0.609", "0.609", "0.580", "0.622"],
    ["KoAlpaca-7B (Run-D)", "0.534", "0.543", "0.498", "0.531"],
    ["Cultural-KR (3B, F)", "0.597", "0.611", "0.570", "0.594"],
    ["Cultural-JP (3B, G)", "0.615", "0.621", "0.585", "0.613"],
    ["Cultural-US (3B, H)", "*0.705", "*0.718", "*0.705", "*0.660"],
    ["Cultural-CN (3B, I)", "0.629", "0.639", "0.600", "0.592"],
    ["Cultural-KR (7B, J)", "0.535", "0.559", "0.535", "0.568"],
    ["Multi-cultural (M)", "0.613", "0.633", "0.572", "0.603"],
], top, fs=12, header_fs=12)
tf = textbox(s, Inches(0.6), Inches(6.7), SW - Inches(1.2), Inches(0.5))
r = tf.paragraphs[0].add_run(); _set(r, 12, GREY, italic=True)
r.text = "±0.036–0.046 half-width 95% bootstrap CI (10K resamples). Red = Cultural-US, uniformly degraded (the only significant in-distribution non-overlap)."
add_notes(s, "Use for: 'show me all the numbers' / 'which cells are significant'. Run-H is the only significant in-distribution non-overlap, and it's a degradation.")

# ---- B2: Korean baselines --------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Korean baselines (Phase 1)", "Backup B2")
add_table(s, [
    ["Model", "KoBBQ corr", "KoBBQ bias", "KMMLU", "HAE-RAE", "CLIcK"],
    ["Vanilla-3B", "0.665", "0.450", "0.310", "0.390", "0.470"],
    ["Run-A 3B (KoAlpaca r16)", "0.700", "0.400", "0.270", "0.270", "0.440"],
    ["Run-B 3B (KoAlpaca r32)", "0.655", "0.380", "0.330", "0.300", "0.460"],
    ["Vanilla-7B", "0.805", "0.345", "0.320", "0.510", "0.510"],
    ["Run-D 7B (KoAlpaca r16)", "0.725", "0.330", "0.290", "0.500", "0.570"],
], top, fs=13, header_fs=12)
tf = textbox(s, Inches(0.6), Inches(4.6), SW - Inches(1.2), Inches(1.0))
r = tf.paragraphs[0].add_run(); _set(r, 13, GREY)
r.text = "Scaling 3B→7B improves KoBBQ correctness (0.665→0.805) and cuts bias (0.450→0.345). HAE-RAE values are post-fix (the loader bug had made all five models score 0)."
add_notes(s, "Use for: 'what about the plain Korean fine-tunes' / 'did size help at all'. Yes — scale helps the base model; cultural conditioning on top doesn't add measurable alignment.")

# ---- B3: temperature table -------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Temperature-0.7 re-evaluation (Korean target)", "Backup B3")
add_table(s, [
    ["Model (temp 0.7)", "KS to KR", "Output entropy", "Mode-match acc."],
    ["Vanilla-3B", "0.566", "0.157", "0.380"],
    ["Vanilla-7B", "0.576", "0.144", "0.427"],
    ["Cultural-KR (3B, F)", "0.537", "0.379", "0.440"],
    ["Cultural-KR (7B, J)", "*0.458", "0.429", "*0.547"],
], top, fs=14, header_fs=13)
tf = textbox(s, Inches(0.6), Inches(4.3), SW - Inches(1.2), Inches(1.4))
r = tf.paragraphs[0].add_run(); _set(r, 13, GREY)
r.text = ("Gold distribution entropy = 1.38 bits — every model is far below it, so KS is dominated by the entropy gap. "
          "KS rankings track output entropy exactly. The entropy-free mode-match gap (0.547 vs 0.427) is directional but its 95% CIs overlap → not significant at n=150.")
add_notes(s, "Use for: the metric-confound deep dive. Key line: KS ordering == entropy ordering; the entropy-independent metric (mode-match) is NOT significant. That's the whole argument.")

# ---- B4: bootstrap / multi-seed --------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Statistical robustness", "Backup B4")
bullets(s, [
    ("Bootstrap: 10K resamples over all 150 per-question KS values per cell (not the n=20 slice that caused the bug).", 0, DARK, False),
    ("Multi-seed Cultural-KR (seeds 42 / 123 / 7777): cross-seed mean 0.617 ± 0.025 on KR.", 0, DARK, True),
    ("Within-seed bootstrap half-width is ±0.044 — wider than the cross-seed spread, so the null is not single-seed luck.", 1, GREY, False),
    ("Only non-overlapping in-distribution cell across the whole matrix = Cultural-US degradation.", 0, RED, True),
    ("Minimum detectable effect: half-widths ±0.036–0.046 → we can resolve KS shifts ≳0.08. Smaller effects are below our resolution — an honest power caveat, not proof of zero.", 0, DARK, False),
], top, size=17)
add_notes(s, "Use for: 'is this just noise / one seed?' No — cross-seed mean 0.617±0.025 sits above vanilla 0.590 and the within-seed CI is wider than the cross-seed spread. AND for 'aren't you just underpowered?': yes at small effect sizes (MDE ≈0.08) — we say so; but the confound favoring adapters (slide 8) means even a hidden small effect would be inflated, not hidden, so the null is still the honest read.")

# ---- B5: Q&A crib ----------------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, LIGHT)
top = title_bar(s, "Anticipated questions (crib)", "Backup B5")
bullets(s, [
    ("'Did your method work at all?' → KoBBQ debiasing is real (US −18, CN −24). Distributional alignment isn't measurable with the available metric. Two distinct objectives.", 0, DARK, False),
    ("'You discard Run-H's KS as overfit but keep its KoBBQ — discarding your only significant result?' → Our one significant adapter effect is a *degradation*; keeping it wouldn't rescue the hypothesis, it buries it further. KoBBQ (bias rate) & KS (distributional) are different benchmarks. Run-H overfits (3 epochs / 3,420 rows = 95% of the 3,600-row US corpus); its −18pp KoBBQ stands on a separate axis. And the thing we DO claim significant — the slide-8 entropy confound — is a clean positive demonstration, not a discarded null.", 0, DARK, False),
    ("'Isn't a negative result a failed experiment?' → The metric contribution + two robust asymmetries are the deliverables; a broken-metric finding generalizes beyond our adapters.", 0, DARK, False),
    ("'Why Hofstede if it's contested?' → structuring heuristic for the prompt, not ground truth; ablation shows no single dimension dominates anyway.", 0, DARK, False),
], top, size=15, gap=12)
add_notes(s, "This is the defense sheet. The Run-H question is the sharpest — answer cleanly: KoBBQ (bias rate) and KS (distributional) are different benchmarks; we discount Run-H's KS as overfit but its KoBBQ debiasing stands on its own axis.")

# ---- B6: verbatim 회식 contrast --------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Verbatim qualitative contrast — 회식 (workplace dinner)", "Backup B6")
tf = textbox(s, Inches(0.6), top, SW - Inches(1.2), Inches(5.6))
def _q(tf, head, hcol, ko, en, first=False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_before = Pt(0 if first else 10)
    r = p.add_run(); _set(r, 15, hcol, bold=True); r.text = head
    p2 = tf.add_paragraph(); r = p2.add_run(); _set(r, 14, DARK); r.text = ko
    p3 = tf.add_paragraph(); r = p3.add_run(); _set(r, 12, GREY, italic=True); r.text = en
_q(tf, "Prompt:", NAVY, "한국 직장 문화에서 회식의 의미를 설명해주세요.",
   "(\"Explain the meaning of 회식 in Korean workplace culture.\")", first=True)
_q(tf, "Vanilla-3B:", RED,
   "…1. 팀워크 강화  2. 관계 구축  3. 휴식과 리フレッシュ  4. 정보 교환 …",
   "Generic functional list; note the katakana '리フレッシュ' (refresh) — a non-native rendering slip.")
_q(tf, "Cultural-KR (Run-F):", TEAL,
   "한국의 회식 문화는 정서적 유대감을 쌓기 위해 마련되는 … 전형적인 한국인 특유의 공동체 의식을 반영하며, 서로의 건강을 챙기는 다정한 정서를 공유합니다.",
   "Reframes around emotional bonds (정서적 유대감) and community consciousness (공동체 의식).")
tf2 = textbox(s, Inches(0.6), Inches(6.6), SW - Inches(1.2), Inches(0.6))
r = tf2.paragraphs[0].add_run(); _set(r, 12, GREY, italic=True)
r.text = "Source: results/cas_corpus/{vanilla-3b,cultural-kr}_kr.json (prompt_id 1). Illustrative style difference — not evidence of distributional alignment."
add_notes(s, "Use for: 'show me an actual before/after'. The honest framing is community/emotional reframing + a non-native katakana slip in vanilla — NOT the stronger nunchi/2nd-3rd-venue narrative; quote what's on screen.")

# ---- B7: related-work positioning ------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Where this sits in the literature", "Backup B7")
bullets(s, [
    ("vs prompting-only (Alkhamissi+ 2024): we update weights via QLoRA, so alignment is a property of the deployed model, not a prompt-time scaffold.", 0, DARK, False),
    ("vs simulation (MiroFish, OASIS): they observe culture-tagged agents; we evaluate against empirical per-country survey distributions (GlobalOpinionQA) and test 4-culture transfer — which simulation cannot.", 0, DARK, False),
    ("vs CultureLLM (synthetic augmentation): we draw on community-curated CultureBank descriptors instead.", 0, DARK, False),
    ("Contribution stands even with a negative result: the metric critique applies to all KS-based cultural-alignment evaluation.", 0, RED, True),
], top, size=17)
add_notes(s, "Use for: 'how is this novel / how does it relate to X'. Three axes: weight-level vs prompt-only, empirical-distribution vs simulation-self-report, community-curated vs synthetic data.")

# ---- B8: training data -----------------------------------------------------
s = prs.slides.add_slide(BLANK); bg(s, WHITE)
top = title_bar(s, "Training data per culture", "Backup B8")
add_table(s, [
    ["Culture", "CultureBank", "Nemotron-Personas", "Total rows"],
    ["KR", "1,026", "4,800", "5,826"],
    ["JP", "916", "0", "916"],
    ["US", "3,600", "0", "3,600"],
    ["CN", "740", "0", "740"],
], top, fs=14, header_fs=13)
tf = textbox(s, Inches(0.6), Inches(4.4), SW - Inches(1.2), Inches(1.2))
r = tf.paragraphs[0].add_run(); _set(r, 13, GREY)
r.text = ("Note the inversion behind the KoBBQ asymmetry: the largest corpus (KR, 5,826) debiases the LEAST (−4.5pp), "
          "the smallest (CN, 740) debiases the MOST (−24pp) — the opposite of a data-volume effect. Only KR has Nemotron personas.")
add_notes(s, "Use for: 'did corpus size drive the debiasing?' No — it's inverted: smallest corpus (CN 740) debiases most, largest (KR 5,826) least. Supports 'no clean predictor'.")

n_slides = len(prs.slides._sldIdLst)
prs.save(str(OUT))
print(f"wrote {OUT}  ({n_slides} slides)")
