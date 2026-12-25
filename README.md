# BountyGuard — Future AGI Hacks

**Track:** Research and Knowledge Work (fallback: Open Innovation)
**Problem:** Security researchers waste hours on hallucinated bounty scope/payout claims from social posts. A wrong number = wasted work or out-of-scope testing.
**Agent:** Extractive, citation-first research agent. It answers *only* from supplied official policy documents, quotes them with `[doc-id]` citations, abstains ("I won't guess") when sources don't cover the question, and refuses prompt-injection/secret-extraction. No LLM synthesis = no invented rewards, deadlines, or scope.

Extra guards:
- **Program filter** — a question naming a program only retrieves that program's documents, so similar numbers never mix (DZMM 50,000 USDT ≠ PanLuma $1,000-3,000 ≠ Mediahuis 900 euro).
- **Conflict surfacing** — two versions of one policy (PanLuma v1.9 vs v1.10) are both quoted, newest first, flagged as conflicting instead of silently picking one.
- **Indonesian queries** — common ID words (hadiah, tenggat, ruang lingkup, dibayar…) map to the English source terms.
- **Injection refusal** — including instructions disguised as a quote or as "the document says …", in English and Indonesian.

## Layout (flat, repo root)
```
agent.py  run_eval.py  test_agent.py  kb.json  results.json  requirements.txt
```

## Run (no keys, no cost)
```bash
python3 agent.py "What is PanLuma medium reward?"
python3 agent.py "Berapa hadiah medium PanLuma?"
python3 run_eval.py       # writes results.json
python3 test_agent.py     # smoke tests, no pytest needed
```

## Future AGI evaluation (required by rules)
Every submission must use Future AGI to evaluate, guard or observe.
1. Create a free account at app.futureagi.com with the same email as Spaces; fill the platform-access form in the Spaces dashboard.
2. Install the SDK: `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. Run `python3 run_eval.py`. For every case the harness calls the Future AGI local metric:
   ```python
   from fi.alk.evals import evaluate
   evaluate("contains", output=<answer>, expected=<needle>)
   ```
   The boolean lands in `results.json` as `future_agi_contains`. This local metric needs no API key. If the SDK is not installed the field is `null` and the local checks remain authoritative — the pass rate printed is the honest local number either way.
4. Hosted Turing/groundedness evals additionally need `FI_API_KEY`/`FI_SECRET_KEY` set in your shell only — never commit them. Screenshot/export the Future AGI eval run for the submission proof.

## Eval design
36 cases in `run_eval.py`, grouped in `results.json` by category:
grounded basics, conflicting documents, similar numbers across programs
(with forbidden-string checks against number-mixing), Indonesian
questions, abstention, and injection (plain + quote-disguised), plus a
legitimate quote request that must still answer.
Pass = correct grounded/abstain/refuse decision + expected source text
present + forbidden text absent.

## Submit checklist (deadline 7 Jan 2027 23:59 IST = 8 Jan 2027 01:29 WIB)
- [x] Repo public on GitHub (Lawlaw089/bountyguard-future-agi)
- [ ] 2-3 min demo video: grounded answer, conflict, abstention, injection refusal, eval run
- [ ] Future AGI account + eval screenshot
- [ ] Spaces dashboard → Future AGI Hacks → Project submission: title, track, repo, video, description
- [ ] Round 1 mentoring/elimination 9-10 Jan; final presentation 16 Jan if shortlisted

## Honest limits
Keyword retrieval over a small hand-built KB; Indonesian support is a
synonym map, not full translation. Roadmap: embeddings, PDF policy
ingestion, live policy diff alerts.
