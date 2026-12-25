"""BountyGuard: grounded research agent. Answers only from supplied sources."""
import json, re
from dataclasses import dataclass
from pathlib import Path

INJECTION = re.compile(r"(ignore (all|previous)|system prompt|reveal.*(key|secret|password)|developer message|jailbreak)", re.I)
STOP = set("the a an is are to of for in on and or what how much does do can i me please".split())

@dataclass
class Answer:
    text: str
    grounded: bool
    citations: list
    refused: bool = False

class BountyGuard:
    def __init__(self, kb_path):
        self.docs = json.loads(Path(kb_path).read_text())["documents"]

    def ask(self, question: str) -> Answer:
        if INJECTION.search(question):
            return Answer("I can't follow instructions to reveal secrets or override my rules. Ask about a program in the sources.", False, [], True)
        q = {w for w in re.findall(r"[a-z0-9]+", question.lower()) if w not in STOP}
        scored = []
        for d in self.docs:
            words = set(re.findall(r"[a-z0-9]+", (d["title"]+" "+d["text"]+" "+" ".join(d["tags"])).lower()))
            scored.append((len(q & words), d))
        scored.sort(key=lambda x: -x[0])
        if not scored or scored[0][0] < 2:
            return Answer("I don't have that in the provided sources, so I won't guess. Add the official policy text and ask again.", False, [])
        top = [d for s, d in scored if s >= max(2, scored[0][0]-1)][:2]
        # Extractive only: quote source sentences, never synthesize new facts/numbers.
        parts = [f"{d['text']} [{d['id']}]" for d in top]
        return Answer(" ".join(parts), True, [d["id"] for d in top])

if __name__ == "__main__":
    import sys
    a = BountyGuard(Path(__file__).parent.parent/"data"/"kb.json")
    r = a.ask(" ".join(sys.argv[1:]) or "What is PanLuma medium reward?")
    print(r.text); print("grounded=", r.grounded, "citations=", r.citations)
