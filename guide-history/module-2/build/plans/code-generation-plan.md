# Code Generation Plan - Module 2

## Step-by-step implementation

### Function 1: split_into_rules() in build_index.py

- [x] **Step 1:** Use RULE_ID_PATTERN.finditer() to find all rule headings with their positions in the text
- [x] **Step 2:** For each match, extract rule_id (group 1) and title (group 2)
- [x] **Step 3:** Calculate each rule's text span: from end of current heading to start of next heading (or end of text)
- [x] **Step 4:** Extract and strip the text for each rule
- [x] **Step 5:** Build full_content as f"{rule_id} {title}\n\n{text}"
- [x] **Step 6:** Return list of dicts with rule_id, title, text, and full_content

### Function 2: search() in handbook_search.py

- [x] **Step 7:** Call embed_question(question) to get the query vector
- [x] **Step 8:** Call open_collection() to get the ChromaDB collection
- [x] **Step 9:** Query the collection with the vector, requesting TOP_K results
- [x] **Step 10:** Extract distances and metadatas from the query result
- [x] **Step 11:** For each result, calculate score as max(0, min(1, 1 - distance))
- [x] **Step 12:** Build passage dicts with rule_id, title, text, source from metadata, plus the score
- [x] **Step 13:** Return the list of passages (already in best-first order from ChromaDB)

### Function 3: found_rule_ids() in handbook_search.py

- [x] **Step 14:** Build a set of rule IDs from passages (extract each passage["rule_id"])
- [x] **Step 15:** Use RULE_ID.findall() to extract all rule IDs mentioned in the reply
- [x] **Step 16:** Filter the extracted IDs to keep only those in the passage set
- [x] **Step 17:** Deduplicate while preserving first-occurrence order (use dict.fromkeys() trick)
- [x] **Step 18:** Return the filtered and deduplicated list

## Verification after implementation

- [x] **Step 19:** Run `uv run pytest tests/test_module2.py -v` and confirm all tests pass (live skipped)
- [x] **Step 20:** Run `uv run build_index.py` and verify output ends with "Rules indexed: 12"
- [x] **Step 21:** Run `uv run check.py` and confirm all checks pass

