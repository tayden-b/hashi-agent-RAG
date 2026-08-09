# Roadmap

Where this project is headed and what to pick up next. Work the top unchecked
item first. When something ships, check it off and move it to Done with the date.
Keep items small enough to land as one focused PR.

## Goal

Make this a docs-Q&A agent whose answers can be trusted and *measured*: every
answer cites the exact doc pages it drew from, and an eval harness scores
retrieval and answer quality against a golden question set. Scope stays
distinct from sales-agent-rag — this repo is the documentation knowledge
agent; that one is call-transcript intelligence.

## Next up

- [ ] Retrieval quality pass measured by the eval set: try a reranking step
      or hybrid (keyword + vector) search, keep it only if the numbers improve.

## Later

- [ ] Multi-turn memory so follow-up questions keep context.
- [ ] Make the doc source list configurable instead of hardcoded pages.

## Done

- [x] CI: `.github/workflows/ci.yml` runs ruff and the test suite on every push
      and PR. It installs the pinned `requirements.txt` in full, so the workflow
      also catches the pinned set failing to resolve from a clean clone; the 21
      tests need no API key and make no network calls. Getting the lint green
      needed three small fixes first — two unused imports (`sys` in
      `account_planner.py`, `argparse` in `search.py`) and an unused
      `vector_store` binding in `ingest.py`, where `Chroma.from_documents`
      persists the DB and the return value was never read. (2026-08-09)
- [x] Chunking tests. The splitter config and the split call moved out of
      `ingest.py` into `src/chunking.py` — same pattern as `citations.py`, so
      the logic can be tested without network or an API key — and each chunk
      now also carries a `chunk_index` (its position in its own source page).
      `tests/test_ingest.py` runs it over `tests/fixtures/sample_doc.txt` and
      pins chunk size, overlap, source/title metadata surviving the split, and
      per-source index numbering. Worth knowing what the overlap test found:
      overlap only materializes where a chunk boundary falls *inside* a
      paragraph. When the boundary lands on a blank line the splitter carries
      nothing over, so a page of short paragraphs gets chunks with no overlap
      at all. The fixture contains both shapes and the test asserts the
      per-boundary property rather than a global one. (2026-07-30)
- [x] Eval harness: `eval/golden_set.json` holds 15 Vault/Terraform questions,
      each with the doc page(s) that should answer it. `eval/run_eval.py` scores
      two things per question — retrieval hit-rate (did top-k retrieval surface
      an expected source page?) and answer quality (an LLM judge grades the
      agent's answer 1-5) — and prints a table plus aggregate hit-rate and mean
      quality. The scoring/parsing/formatting lives in `eval/scoring.py`, kept
      free of network and API keys and covered by `tests/test_eval_scoring.py`
      (10 tests). `run_agent` now returns its answer + sources so the eval scores
      the real pipeline. Running the live eval needs GOOGLE_API_KEY and a built
      vector DB (`python src/ingest.py`). The retrieval-quality/reranking pass in
      "Later" is the natural follow-up, now that there are numbers to move.
      (2026-07-17)
- [x] Citations: the search tool now tags each retrieved chunk with its source
      and returns the source list as the tool artifact. The agent cites inline,
      and `run_agent` prints a deduped "Sources" footer built from what was
      actually retrieved (so it's reliable even if the model forgets to cite).
      Source formatting lives in `src/citations.py` and is covered by
      `tests/test_citations.py` — no network or API key needed. (2026-07-13)
- [x] Add `.env.example` and pin versions in `requirements.txt` so a fresh
      clone actually installs and runs. Also load `.env` automatically and add
      the two deps the scripts imported but weren't listed. (2026-07-10)
- [x] Rewrite the README in first person: what it does, how to run it, what
      I learned building the LangGraph loop, honest rough edges. (2026-07-07)
