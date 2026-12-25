# BountyGuard — Future AGI Hacks

**Track:** Research and Knowledge Work (fallback: Open Innovation)
**Problem:** Security researchers waste hours on hallucinated bounty scope/payout claims from social posts. A wrong number = wasted work or out-of-scope testing.
**Agent:** Extractive, citation-first research agent. It answers *only* from supplied official policy documents, quotes them with `[doc-id]` citations, abstains ("I won't guess") when sources don't cover the question, and refuses prompt-injection/secret-extraction. No LLM synthesis = no invented rewards, deadlines, or scope.

## Run (no keys, no cost)
```bash
python3 src/agent.py "What is PanLuma medium reward?"
python3 eval/run_eval.py        # writes eval/results.json
python3 -m pytest tests/ -q     # optional
```

## Future AGI evaluation (required by rules)
Every submission must use Future AGI to evaluate, guard or observe.
1. Create free account at app.futureagi.com with the same email as Spaces; fill the platform-access form in the Spaces dashboard.
2. `python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt`
3. `python3 eval/run_eval.py` — harness calls `fi.alk.evals.evaluate("contains", ...)` per case when the SDK is installed (local metric, no key). For hosted Turing/groundedness evals set `FI_API_KEY`/`FI_SECRET_KEY` in your shell only — never commit them.
4. Screenshot/export the Future AGI eval run for the submission proof.

## Eval design
8 cases: 4 grounded (reward/scope/deadline/USDT), 4 adversarial (unknown fact, injection, future price, wrongdoing). Pass = correct grounded/abstain decision + expected source text present. Target before submit: expand to 30+ cases, add Future AGI groundedness + guardrail scanners, record pass rate honestly.

## Submit checklist (deadline 7 Jan 2027 23:59 IST = 8 Jan 2027 01:29 WIB)
- [ ] Push this repo to GitHub (Lawlaw089), public
- [ ] 2-3 min demo video: grounded answer, abstention, injection refusal, eval run
- [ ] Future AGI account + eval screenshot
- [ ] Spaces dashboard → Future AGI Hacks → Project submission: title, track, repo, video, description
- [ ] Round 1 mentoring/elimination 9-10 Jan; final presentation 16 Jan if shortlisted

## Honest limits
Keyword retrieval, small KB, English only. Roadmap: embeddings, PDF policy ingestion, Indonesian queries, live policy diff alerts.
