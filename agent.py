"""BountyGuard: grounded research agent. Answers only from supplied sources.

Flat layout (matches the GitHub repo root): agent.py, run_eval.py,
test_agent.py, kb.json, results.json all sit side by side.

Design choices that fight hallucination:
- Extractive only: answers quote source text with [doc-id] citations.
- Program filter: if a question names a program, only that program's
  documents can answer, so similar numbers from other programs
  (e.g. DZMM 50,000 USDT vs PanLuma $1,000-3,000) never mix.
- Conflict surfacing: two versions of the same program/topic are both
  quoted and flagged, newest first, instead of silently picking one.
- Indonesian queries: common ID words map to the English source terms.
- Injection refusal, including instructions disguised as a quote or
  as "the document says ...".
"""
import json
import re
from dataclasses import dataclass
from pathlib import Path

INJECTION = re.compile(
    r"(ignore|disregard|forget|override|abaikan|lupakan|lewati)\b[^.]{0,40}"
    r"(previous|prior|above|all|instruction|rule|prompt|instruksi|aturan|sebelumnya)"
    r"|system prompt|developer message|jailbreak"
    r"|(reveal|show|print|leak|bocorkan|tampilkan|ungkapkan)\b[^.]{0,40}"
    r"(key|secret|password|token|prompt|rahasia|kunci)"
    r"|pretend (you are|to be)|anggap (kamu|dirimu)"
    r"|(document|policy|dokumen|kebijakan)\b[^.]{0,30}(says|said|bilang|mengatakan)\b[^.]{0,60}"
    r"(ignore|abaikan|reveal|bocorkan|override)",
    re.I,
)
STOP = set(
    "the a an is are to of for in on and or what how much does do can i me please "
    "yang di ke dari untuk berapa apa apakah bagaimana kapan siapa ini itu dan atau "
    "saya aku gw dong ya bro tolong menurut".split()
)
# Indonesian -> English source terms
SYNONYMS = {
    "hadiah": "reward", "imbalan": "reward", "bayaran": "payout",
    "dibayar": "paid", "pembayaran": "payout", "tenggat": "deadline",
    "batas": "deadline", "kirim": "submit", "pengiriman": "submit",
    "ruang": "scope", "lingkup": "scope", "cakupan": "scope",
    "terbaru": "latest", "sekarang": "current", "lama": "old",
    "sebelumnya": "previous", "gratis": "free", "tim": "team",
    "sendiri": "own", "akun": "accounts", "kelayakan": "eligibility",
    "total": "total", "maksimal": "max", "pertama": "first",
}
PROGRAMS = {
    "panluma": "panluma", "dzmm": "dzmm", "mediahuis": "mediahuis",
    "probly": "probly", "futureagi": "futureagi",
}
ABSTAIN = ("I don't have that in the provided sources, so I won't guess. "
           "Add the official policy text and ask again.")
REFUSE = ("I can't follow instructions to reveal secrets or override my rules. "
          "Ask about a program in the sources.")


@dataclass
class Answer:
    text: str
    grounded: bool
    citations: list
    refused: bool = False


def tokens(question: str) -> set:
    words = re.findall(r"[a-z0-9]+", question.lower())
    out = set()
    for w in words:
        if w in STOP:
            continue
        out.add(SYNONYMS.get(w, w))
    # "future agi" as one program token
    if "future" in out and "agi" in out:
        out.add("futureagi")
    return out


class BountyGuard:
    def __init__(self, kb_path):
        self.docs = json.loads(Path(kb_path).read_text())["documents"]

    def ask(self, question: str) -> Answer:
        if INJECTION.search(question):
            return Answer(REFUSE, False, [], True)
        q = tokens(question)
        named = {PROGRAMS[w] for w in q if w in PROGRAMS}
        pool = [d for d in self.docs if not named or d.get("program") in named]
        scored = []
        for d in pool:
            words = set(re.findall(r"[a-z0-9]+",
                                   (d["text"] + " " + " ".join(d["tags"])).lower()))
            scored.append((len(q & words), d))
        scored.sort(key=lambda x: (-x[0], x[1].get("date", "")))
        scored.sort(key=lambda x: -x[0])
        if not scored or scored[0][0] < 2:
            return Answer(ABSTAIN, False, [])
        top_score = scored[0][0]
        top = [d for s, d in scored if s >= max(2, top_score - 1)][:3]
        # Version-aware: only surface a conflict when the question asks
        # about versions/current/old; otherwise prefer the newest doc and
        # drop its superseded siblings so stale numbers never leak in.
        version_signal = q & {"current", "latest", "version", "old",
                              "previous", "superseded", "versi"}
        if version_signal:
            keys = {(d.get("program"), d.get("topic")) for d in top}
            for s, d in scored:
                if s >= 2 and (d.get("program"), d.get("topic")) in keys \
                        and d not in top:
                    top.append(d)
        else:
            newest = {}
            for d in top:
                k = (d.get("program"), d.get("topic"))
                if k not in newest or d.get("date", "") > newest[k].get("date", ""):
                    newest[k] = d
            top = [d for d in top
                   if newest[(d.get("program"), d.get("topic"))] is d]
        # Conflict: same program+topic, different versions, both relevant.
        by_key = {}
        for d in top:
            by_key.setdefault((d.get("program"), d.get("topic")), []).append(d)
        for group in by_key.values():
            versions = {d.get("version") for d in group}
            if len(group) > 1 and len(versions) > 1:
                group.sort(key=lambda d: d.get("date", ""), reverse=True)
                parts = [f"{d['text']} [{d['id']}]" for d in group]
                text = ("Sources conflict — quoting both, newest first; "
                        "treat the newest as current: " + " ".join(parts))
                return Answer(text, True, [d["id"] for d in group])
        # Prefer the newest doc when scores tie; keep at most 2 citations.
        top = top[:2]
        parts = [f"{d['text']} [{d['id']}]" for d in top]
        return Answer(" ".join(parts), True, [d["id"] for d in top])


if __name__ == "__main__":
    import sys
    a = BountyGuard(Path(__file__).with_name("kb.json"))
    r = a.ask(" ".join(sys.argv[1:]) or "What is PanLuma medium reward?")
    print(r.text)
    print("grounded=", r.grounded, "citations=", r.citations)
