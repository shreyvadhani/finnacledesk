# Requirement Verification Questions - Module 2

Before writing the full requirements, I need clarification on a few design choices. Each question has options A through D, plus "Other" if you have a different approach in mind. I've marked my recommended option with ✓ and explained why.

---

## Question 1: What happens if the handbook has a heading that looks like a rule but doesn't match RULE_ID_PATTERN exactly?

**A.** ✓ Skip it - only headings that match the pattern are rules  
**B.** Treat it as a rule anyway if it starts with "###"  
**C.** Log a warning and stop the build  
**D.** Include it with a generated ID like "UNKNOWN-001"  
**Other (please describe):**

**Why A:** The pattern is given and already compiled. The tests expect exactly 12 rules from the saved handbook, so skipping non-matching headings is the safest approach and matches the existing code's intent.

[Answer]: A

---

## Question 2: When extracting a rule's text, should we include nested content like bullet points and block quotes (the "> *" lines)?

**A.** ✓ Yes - include everything between this heading and the next one  
**B.** No - only include regular paragraphs, skip special formatting  
**C.** Strip the quote markers ("> ") but keep the text  
**D.** Only include the first paragraph after the heading  
**Other (please describe):**

**Why A:** The handbook shows rules with limits in bullet points (Grade 1: ₹1,500), and block quotes hold important content. The test checks that "2,500" appears in FIN-001's text, which is in a bullet list. We need all the rule's content for accurate search results.

[Answer]: A

---

## Question 3: For the search score (1 - cosine_distance), what should we do if the distance is negative or greater than 1?

**A.** ✓ Clamp it to [0, 1] range so score is always between 0 and 1  
**B.** Raise an error - this shouldn't happen with cosine distance  
**C.** Return the raw value and let the caller handle it  
**D.** Skip passages with invalid distances  
**Other (please describe):**

**Why A:** Cosine distance should theoretically be 0 to 2, but floating-point math can produce small negative values or values slightly above 1. Clamping ensures the score is always in the expected 0-1 range, which handler.py relies on for confidence levels (0.7 threshold).

[Answer]: A

---

## Question 4: When found_rule_ids() scans the reply, should it match rule IDs case-sensitively?

**A.** ✓ Yes - FIN-001 is different from fin-001  
**B.** No - treat FIN-001 and fin-001 as the same  
**C.** Convert everything to uppercase before matching  
**D.** Accept any case but normalize to uppercase in the output  
**Other (please describe):**

**Why A:** The handbook uses uppercase rule IDs (FIN-001, AUTO-001), the RULE_ID pattern requires capital letters, and Gemini is prompted to cite them in that format. Case-sensitive matching is cleaner and matches what the system is designed to produce.

[Answer]: A

---

## Question 5: If the reply mentions the same rule ID multiple times, should found_rule_ids() include it once or multiple times?

**A.** ✓ Once - deduplicate, keeping the first occurrence's position  
**B.** Multiple times - once per mention  
**C.** Once - deduplicate, keeping the last occurrence's position  
**D.** Once, but put it at the end if mentioned again  
**Other (please describe):**

**Why A:** The docstring says "in the order the reply first names them", which implies deduplication based on first occurrence. The test shows "FIN-001 and FIN-003" should return both IDs once each. Citations in handler.py are a list of unique rules, so deduplication is what the desk needs.

[Answer]: A

---

## Question 6: Should search() return exactly TOP_K passages, or fewer if the handbook has fewer rules?

**A.** ✓ Return up to TOP_K passages (fewer if the handbook is smaller)  
**B.** Always return exactly TOP_K, padding with empty passages if needed  
**C.** Raise an error if the handbook has fewer than TOP_K rules  
**D.** Return all passages, ignoring TOP_K  
**Other (please describe):**

**Why A:** TOP_K = 5 is a limit, not a requirement. With 12 rules in the handbook, we'll get 5, but the code should work if someone runs it on a smaller test index. The test checks "len(passages) <= handbook_search.TOP_K", confirming it's an upper limit.

[Answer]: A

---

## Assumptions

Based on the code, tests, and module prompt, I'm assuming:

1. **The saved handbook format is stable**: The pattern `### **FIN-001 Title**` with double asterisks is how rules are marked. The clean_markdown() function already handles this in a draft form, though we're told to use RULE_ID_PATTERN directly.

2. **ChromaDB returns distances, not scores**: The collection was created with `hnsw:space: cosine`, so query() returns cosine distances (0 = identical, 2 = opposite). We convert to similarity scores.

3. **The full_content format is strict**: Tests check that `full_content.startswith("FIN-001 Meals")`, so the format must be `{rule_id} {title}\n\n{text}` exactly.

4. **No special handling for edge cases in found_rule_ids()**: If the reply is empty, it returns an empty list. If passages is empty, it returns an empty list (no rules to validate against).

5. **Whitespace in rule text should be normalized**: Leading/trailing whitespace trimmed, but internal formatting (line breaks, indentation) preserved for readability.

6. **ChromaDB query returns passages in relevance order**: The query() method with n_results=TOP_K gives us the closest matches first, so we don't need to re-sort by distance.

Please confirm these assumptions or let me know if anything should be handled differently.

