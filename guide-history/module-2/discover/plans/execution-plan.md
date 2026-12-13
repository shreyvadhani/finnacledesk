# Execution Plan - Module 2

## Files to change

1. **`build_index.py`** - Fill in `split_into_rules(text)` function (lines 48-57)
2. **`handbook_search.py`** - Fill in two functions:
   - `search(question)` (lines 63-70)
   - `found_rule_ids(reply, passages)` (lines 73-79)

No other files change. The given code stays as-is: download, embedding, and storing in `build_index.py`; `open_collection()` and `embed_question()` in `handbook_search.py`; `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py`.

## Implementation order

### Unit 1: Parse and search
1. Implement `split_into_rules()` - extract 12 rules from the handbook
2. Implement `search()` - query ChromaDB and return scored passages
3. Run `uv run pytest tests/test_module2.py -k "split" -v` to verify splitting
4. Run `uv run pytest tests/test_module2.py -k "search" -v` to verify search

### Unit 2: Validate citations
5. Implement `found_rule_ids()` - filter to keep only real rule IDs
6. Run `uv run pytest tests/test_module2.py` (all tests, skipping live)
7. Run `uv run build_index.py` and verify "Rules indexed: 12"
8. Run `uv run ask.py "What is my meal limit?" --as E012` and verify FIN-001 is cited
9. Run `uv run ask.py "What does rule FIN-099 say?" --as E012` and verify no FIN-099 citation
10. Run `uv run check.py` and verify all checks pass

## Tests to run

**During development:**
- `uv run pytest tests/test_module2.py -v` - All unit tests (live test skipped)
- `uv run build_index.py` - Build real index with Gemini embeddings
- `uv run ask.py "<question>" --as E012` - Test through CLI
- `uv run check.py` - Linting and type checks

**Success criteria (from module prompt):**
1. ✅ pytest passes all tests (live skipped)
2. ✅ build_index.py ends with "Rules indexed: 12"
3. ✅ Meal question cites FIN-001, only rules reply names
4. ✅ FIN-099 question shows no FIN-099 citation
5. ✅ check.py passes every line

## What we will NOT do

- Change the given helper functions or test files
- Add database migrations or schema changes
- Implement conversation history (not used yet)
- Add caching or optimization beyond what's needed
- Change library versions in pyproject.toml
- Build a web UI for index management (out of scope)

The scope is strictly the three functions that enable RAG: splitting the handbook, searching by meaning, and validating citations.

