"""Send the presentation deck content to MiMo v2.5-Pro for an adversarial review.

Per standing guidance (2026-05-28) MiMo can hallucinate, so this output is a
DRAFT critique — Claude verifies every point against paper.tex before acting.
Output: reports/presentation/REVIEW_mimo_raw.md
"""
import os
from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
DECK = (ROOT / "reports/presentation/DECK_CONTENT.md").read_text(encoding="utf-8")
OUT = ROOT / "reports/presentation/REVIEW_mimo_raw.md"

key = os.environ.get("XIAOMI_PLAN_API_KEY", "")
if not key.startswith("tp-"):
    env = Path.home() / ".hermes/.env"
    if env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("XIAOMI_PLAN_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
if not key.startswith("tp-"):
    raise SystemExit("XIAOMI_PLAN_API_KEY (tp-) missing")

base = os.environ.get("XIAOMI_PLAN_BASE_URL", "https://token-plan-sgp.xiaomimimo.com/v1")
client = OpenAI(api_key=key, base_url=base)

SYS = (
    "You are a critical reviewer for a Korea University NLP (COSE461) final-project "
    "presentation. The project is an HONEST NEGATIVE result: cultural QLoRA adapters "
    "did not significantly improve distributional cultural alignment (KS), but the team "
    "found the KS metric is entropy-confounded, plus two robust asymmetries (KoBBQ "
    "debiasing US -18/CN -24pp; Korean 3B->7B bias reversal). Review the deck for: "
    "(1) any OVERCLAIM that turns a negative result into a fake positive; "
    "(2) internal inconsistency between slides; (3) weak spots a professor will attack; "
    "(4) missing content that would strengthen a negative-result defense; "
    "(5) flow/pacing for a 15-min talk. Be specific and cite slide numbers. "
    "Do NOT invent numbers — if unsure, say so."
)
USER = f"Here is the full deck (slide text + speaker NOTES):\n\n{DECK}\n\nGive a prioritized, slide-numbered critique."

resp = client.chat.completions.create(
    model=os.environ.get("MODEL", "mimo-v2.5-pro"),
    messages=[{"role": "system", "content": SYS}, {"role": "user", "content": USER}],
    max_tokens=int(os.environ.get("MAX_TOKENS", "8000")),
    temperature=0.4,
)
txt = resp.choices[0].message.content
OUT.write_text("# MiMo v2.5-Pro deck review (RAW DRAFT — verify before acting)\n\n" + txt, encoding="utf-8")
print(f"wrote {OUT} ({len(txt)} chars)")
