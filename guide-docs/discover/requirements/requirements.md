# Requirements - Module 2: RAG over the Handbook

## Goal

Implement retrieval-augmented generation (RAG) so FinnacleDesk answers Finance questions from the company handbook instead of from Gemini's general knowledge. The desk must show only real rule IDs as sources, never made-up ones like FIN-099.

## Functional Requirements

### R1: Split the handbook into searchable rules
**What:** `split_into_rules(text)` extracts one passage per rule from the handbook, using the given `RULE_ID_PATTERN` to find headings like `### **FIN-001 Meals**`. Each rule gets its ID, title, text content, and formatted full_content.

**Why:** The handbook has 12 rules that need to be stored separately in the vector database. Each rule becomes one searchable passage with its own embedding.

**How it's tested:** The test `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with valid IDs. The test `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 has title "Meals", includes "2,500" in its text, doesn't include FIN-003's content, and full_content starts with "FIN-001 Meals".

### R2: Find rules by semantic similarity
**What:** `search(question)` turns the question into a vector, queries the ChromaDB index, and returns up to TOP_K (5) passages, ordered best match first. Each passage includes the rule's metadata and a score from 0 to 1.

**Why:** Users ask questions in natural language ("What's my meal limit?"), not by rule ID. Vector search finds rules by meaning, so "meal limit" matches FIN-001 even without exact word matches.

**How it's tested:** The test `test_the_closest_rule_comes_first()` with a fake embedder checks that FIN-003 ranks first when the question vector points toward it. The test `test_passages_are_best_first_with_all_their_fields()` verifies passages are sorted by descending score, all scores are in [0, 1], and each passage has rule_id, title, text, source, and score fields.

### R3: Convert distance to similarity score
**What:** The score is calculated as `max(0, min(1, 1 - cosine_distance))`, clamping to the [0, 1] range. A score near 1 means very similar, near 0 means unrelated.

**Why:** ChromaDB's cosine distance (0 = identical, 2 = opposite) isn't intuitive. handler.py uses scores to set confidence levels: 0.7+ is "verified", below that is "partial". Clamping handles floating-point edge cases.

**How it's tested:** The test `test_the_closest_rule_comes_first()` checks that an almost-identical vector gets a score above 0.99. The test `test_passages_are_best_first_with_all_their_fields()` verifies all scores are between 0 and 1.

### R4: Extract cited rule IDs from the reply
**What:** `found_rule_ids(reply, passages)` uses a two-step validation process: (1) scan the reply text for all matches of the RULE_ID pattern (capital letters, hyphen, three digits), (2) filter to keep only IDs that have a matching `rule_id` in the passages list. Return the filtered IDs in the order the reply first mentions them, deduplicated.

**Why:** Gemini sometimes invents plausible-sounding rule IDs like FIN-099 that don't exist. We must only show rule IDs the search actually found, so the finance team can trust the sources. The passages list is our source of truth for what exists.

**How it's tested:** The test `test_only_rule_ids_the_search_found_are_kept()` checks that "FIN-099 and FIN-001" with passages [FIN-001, FIN-003] returns only ["FIN-001"]. The test `test_a_made_up_rule_is_never_shown_as_a_source()` verifies handler.py's citations exclude FIN-099 when the search didn't find it.

### R5: Build a complete index of 12 rules
**What:** `build_index.py` runs end-to-end: download/load the handbook, clean it, split into rules, embed each rule with Gemini, and store in ChromaDB.

**Why:** The search functions need an index to query. Building it proves split_into_rules() works with the real handbook.

**How it's tested:** Running `uv run build_index.py` must end with the message "Rules indexed: 12". The live test `test_live_the_meal_question_finds_fin_001()` confirms "What is my meal limit?" finds FIN-001 in the top 3 results.

## Guardrails

### G1: No API keys in code or logs
**What:** The Gemini API key stays in `.env`. Never print it, log it, or write it into files. The key check command searches only staged files, never .env itself.

**Why:** Keys in git history or logs are a security breach. The classroom workflow includes a mandatory key check before every commit.

**How it's enforced:** The key check command `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` runs at Finish and must find nothing. Tests use fake embedders and need no key (except the skipped live test).

### G2: Never change given code
**What:** The given helpers (download, embed, open_collection, embed_question), handler.py, main.py, ui/, and tests/test_module2.py are locked. Only split_into_rules(), search(), and found_rule_ids() change, plus any extra test file we create.

**Why:** The module prompt specifies which parts are ours. Changing given code breaks the learning structure and may fail hidden checks.

**How it's enforced:** The checklist's "Execution plan" section lists exactly which files may change. Code review at Code and test run stage verifies only the three functions are filled in.

### G3: ChromaDB version stays at 1.5.9
**What:** Keep `chromadb==1.5.9` in pyproject.toml. Don't upgrade based on memory or outdated knowledge.

**Why:** The classroom environment is pinned to known-working versions. Version mismatches can break embedding dimensions or query results.

**How it's enforced:** The module prompt says "keep chromadb at 1.5.9 as pinned. If you think a version is wrong, check PyPI rather than your memory." The check at Code and test run verifies pyproject.toml is unchanged.

