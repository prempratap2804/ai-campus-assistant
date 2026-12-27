# Evaluation notes

The test set has 10 easy, 10 hard and 5 absent-answer questions. The two runs use the same model, prompt, temperature and chunking. Only retrieval top-k changes from 1 to 3. Times include retrieval and inference after model startup. Memory is the highest sampled resident set size of the server process and its children across the session. It excludes the Python client and may include shared pages.

The reviewed accuracy requires a complete, correct answer with a supporting PDF page. An absent-answer question passes when the model abstains. The manual unsupported rate counts answers with a claim unsupported by their cited page, including incorrect citations. Incomplete answers without a false claim are counted as incorrect but do not automatically count as unsupported. These judgments are a single review and have not been independently checked.

| Retrieved passages | Reviewed accuracy | Mean time | Unsupported claims |
|---|---:|---:|---:|
| 1 | 52% | 1.636 s | 20% |
| 3 | 48% | 3.033 s | 40% |

Peak sampled server RSS was 774.5 MiB for the full session. The automatic scorer checks required terms and reference pages, and its unsupported review flag only checks citation format and retrieval membership. It cannot detect many false claims. Use the reviewed figures above.

## Three worst failures

1. In run 3, question 18 confused project marks with credits. The answer reported 50 and 100 credits. PDF page 13 lists 3 and 7 credits for Projects I and II. Next, extract tables into structured rows with separate credit and mark fields.
2. In run 1, question 7 returned ADPL501 for Machine Learning. PDF page 12 gives ADPC604. Next, boost exact course names and preserve row boundaries during retrieval.
3. In run 3, question 17 cited page 37 for a discontinuation rule. The relevant rule is on page 8. Next, verify each answer against the cited passage and abstain when support is weak.

The interactive default is one passage, the better setting on this test set. Use `--top-k 3` to try broader retrieval.
