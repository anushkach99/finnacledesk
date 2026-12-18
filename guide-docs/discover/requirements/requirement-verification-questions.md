# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting rules, the handbook has sections like "## Expense rules" that are not rules themselves. Should these section headings be:

A. Skipped entirely (only text matching `RULE_ID_PATTERN` starts a rule) ✓ **Recommended**  
B. Included as part of the first rule under them  
C. Stored separately as section metadata  
D. Other (please describe)

**Why:** The pattern `### \*\*([A-Z]+-\d{3}) (.+?)\*\*` only matches level-3 headings with rule IDs. Section headings like "## Expense rules" won't match, so they should be ignored. This keeps the split simple and matches what the tests expect.

[Answer]: Other - A rule's text runs from the end of its heading (found with the given RULE_ID_PATTERN) to the next rule heading, or to the end of the handbook, so it never runs into the next rule.

---

## Question 2: Empty or malformed rules
If the handbook has a rule heading with no text before the next heading (or with only whitespace), should we:

A. Skip that rule entirely and log a warning  
B. Include it with an empty text field ✓ **Recommended**  
C. Raise an error and stop the build  
D. Other (please describe)

**Why:** Including it with empty text keeps the index complete and lets the system handle edge cases gracefully. The test expects 12 rules, and all current rules have content, so this is a defensive choice for future handbook changes.

[Answer]: B

---

## Question 3: ChromaDB distance to score conversion
The score is "1 minus the cosine distance", but cosine distance can theoretically be negative (for opposite directions) or greater than 2. Should we:

A. Clamp the final score between 0.0 and 1.0 (max(0.0, min(1.0, 1 - distance))) ✓ **Recommended**  
B. Trust that ChromaDB with cosine metric always returns distances in [0, 2]  
C. Return the raw (1 - distance) value without clamping  
D. Other (please describe)

**Why:** Clamping ensures the score is always in [0, 1] as the docstring promises, even if ChromaDB behavior changes or returns unexpected values. This makes the API safe and predictable.

[Answer]: A

---

## Question 4: Rule ID extraction order
When extracting rule IDs from the reply, if a rule ID appears multiple times (e.g., "FIN-001 says X. Also FIN-001 covers Y."), should we:

A. Return it only once, at its first position ✓ **Recommended**  
B. Return it multiple times in the list  
C. Count occurrences and sort by frequency  
D. Other (please describe)

**Why:** "In the order the reply first names them" means each ID appears once, at its first mention. This matches how citations typically work: you cite a source once, even if you reference it multiple times.

[Answer]: Other - Each ID once, in the order the reply first names it, and only IDs the search returned. Plain Python, no AI call.

---

## Question 5: Case sensitivity for rule ID matching
When finding rule IDs in the reply, should we match:

A. Exact case only (FIN-001 matches, fin-001 doesn't) ✓ **Recommended**  
B. Case-insensitive (FIN-001, fin-001, Fin-001 all match)  
C. Normalize the reply to uppercase first  
D. Other (please describe)

**Why:** The handbook uses uppercase rule IDs (FIN-001, AUTO-001), and the given `RULE_ID` pattern is `\b[A-Z]+-\d{3}\b`, which only matches uppercase. Gemini should follow this format, and exact matching keeps the logic simple.

[Answer]: A

---

## Question 6: Handling search with no results
If ChromaDB returns fewer than TOP_K results (or zero), should we:

A. Return whatever ChromaDB gives us (could be an empty list) ✓ **Recommended**  
B. Pad the list to TOP_K with dummy entries  
C. Raise an exception  
D. Other (please describe)

**Why:** An empty or short result list is valid: the question might not match any rules well, or the index might be small during testing. The handler already checks `if passages:` and handles empty results gracefully.

[Answer]: Other - Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it.

---

## Assumptions

1. **Handbook structure is stable:** Each rule starts with `### **[ID] [Title]**` and ends when the next heading starts (any level) or at the document end.

2. **ChromaDB query returns dictionaries:** The `.query()` result has keys like `ids`, `distances`, `documents`, and `metadatas`, matching ChromaDB 1.5.9 API.

3. **One passage per rule:** Each rule becomes exactly one passage in the index, with no splitting of long rules or merging of short ones.

4. **Score interpretation:** A score of 1.0 means perfect match (same vector direction), 0.0 means no match (orthogonal or opposite). Scores above 0.7 indicate strong matches.

5. **Rule IDs are unique:** No two rules share the same ID in the handbook.

6. **Text encoding:** The handbook is UTF-8, and currency symbols (₹) and special characters are preserved as-is.
