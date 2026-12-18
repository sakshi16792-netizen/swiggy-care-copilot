# Part D: Retrieval-Augmented Generation

## Task 1: Policy Chunking

### Section-based chunking

The policy handbook was divided into one chunk per policy section.

- Total policy sections: 12
- Total section chunks: 12
- Policy IDs: P01 to P12
- Each chunk retains its policy ID and heading.

This approach preserves the structure and meaning of each policy, making it suitable for retrieving complete policy information.

### Fixed-size chunking

The complete handbook was divided into consecutive chunks of 200 characters.

- Total handbook characters: 2976
- Chunk size: 200 characters
- Total fixed-size chunks: 15
- Last chunk length: 176 characters

### Fixed-size boundary examples

The following examples show how fixed-size chunking can split sentences and words.

1. **Boundary at character 200 — sentence split**

   Previous chunk ends: `When it arrives 60 minutes or`

   Next chunk begins: ` more after the promised ETA, the c`

2. **Boundary at character 400 — word split**

   Previous chunk ends: `efunds go back to the original paym`

   Next chunk begins: `ent method. Wallet refunds are inst`

3. **Boundary at character 600 — word split**

   Previous chunk ends: `approved, not when the order was pl`

   Next chunk begins: `aced.\n\n## P03 - Missing or Wrong It`

### Comparison and conclusion

Section-based chunking creates 12 chunks and preserves the boundaries and IDs of the original policies. Fixed-size chunking creates 15 chunks of up to 200 characters, but can split words and sentences.

For policy retrieval, section-based chunking is preferable because it keeps each policy together and retains its identifier. Fixed-size chunking is useful as a simple baseline, but its boundaries can remove important context.
 

## Task 2: Embeddings and Cosine Similarity

### Embedding results

The policy chunks were embedded using the `all-MiniLM-L6-v2` model.

| Chunking method | Number of chunks | Embedding shape |
|---|---:|---|
| Section-based | 12 | (12, 384) |
| Fixed-size (200 characters) | 15 | (15, 384) |

Both embedding matrices passed the assertion that they contain 384 columns.

### Cosine similarity verification

A custom `cosine_sim(a, b)` function was implemented using the dot product and vector magnitudes.

The custom function was compared against `sklearn.metrics.pairwise.cosine_similarity` on 20 vector pairs.

- Vector pairs tested: 20
- Largest absolute difference: 5.9604645e-08
- Required tolerance: 1e-6
- Result: Passed

The custom implementation matches Scikit-learn within the required tolerance.


### Retrieval evaluation on 12 assignment questions

Three retrieval methods were evaluated using the 12 questions and their expected policy IDs.

| Method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section-based semantic retrieval | 10/12 (83.3%) | 11/12 (91.7%) |
| Fixed-size semantic retrieval | 10/12 (83.3%) | 11/12 (91.7%) |
| Keyword baseline | 5/12 (41.7%) | 8/12 (66.7%) |

For fixed-size retrieval, a result was counted as correct when the retrieved character chunk overlapped the expected policy section.

#### Observations

- Section-based semantic retrieval achieved 83.3% Hit@1 and 91.7% Hit@3.
- Fixed-size semantic retrieval achieved the same scores.
- Keyword retrieval performed less effectively, with 41.7% Hit@1 and 66.7% Hit@3.
- For the late-delivery question, P04 ranked first while the expected policy was P01.
- For the escalation question, P03 ranked first while the expected policy was P12.
- The results show that semantic retrieval performed better than the keyword baseline on this evaluation set.

#### Conclusion

Both semantic retrieval approaches performed equally on the 12-question evaluation. Section-based chunking preserves complete policy sections and their identifiers, making it easier to interpret retrieved results. Fixed-size chunking can split policy content across boundaries. The keyword baseline had lower retrieval accuracy.


#### Top-1 results for all 12 evaluation questions

| # | Expected | Section semantic | Fixed-size semantic | Keyword baseline |
|---|---|---|---|---|
| 1 | P01 | P04 | FIXED_005 | P04 |
| 2 | P02 | P02 | FIXED_003 | P05 |
| 3 | P03 | P03 | FIXED_004 | P01 |
| 4 | P04 | P04 | FIXED_005 | P04 |
| 5 | P05 | P05 | FIXED_006 | P02 |
| 6 | P06 | P06 | FIXED_008 | P01 |
| 7 | P07 | P07 | FIXED_009 | P07 |
| 8 | P08 | P08 | FIXED_010 | P01 |
| 9 | P09 | P09 | FIXED_011 | P09 |
| 10 | P10 | P10 | FIXED_013 | P10 |
| 11 | P11 | P11 | FIXED_008 | P11 |
| 12 | P12 | P03 | FIXED_015 | P02 |

#### Retrieval error analysis

- Question 1: Semantic retrieval ranked P04 first instead of P01. The phrase "after an hour" may not closely match the handbook's compensation terminology.
- Question 12: Semantic retrieval ranked P03 first instead of P12. The phrase "nobody solved my issue" may differ from the handbook's escalation wording.
- Question 2: Keyword retrieval missed P02 because "money back in my bank account" differs from the policy's refund terminology.
- Question 3: Keyword retrieval ranked P01 first, although P03 appeared third. The phrase "forgot to include" has limited exact-word overlap with the policy wording.
- Question 5: Keyword retrieval ranked P02 first, although P05 appeared third. The phrases "amount debited" and "order did not go through" have limited overlap with the failed-payment policy wording.
- Question 6: Keyword retrieval missed P06 because the question's cash-payment wording does not directly match all policy terms.
- Question 8: Keyword retrieval missed P08 because "coupons together" differs from the policy's terminology for combining promo codes.

The two semantic retrieval failures show that related customer wording can still retrieve a neighbouring policy. The results should therefore be reviewed rather than treated as guaranteed policy matches.

- Question 12: Keyword retrieval ranked P02 first instead of P12. The customer's escalation wording did not produce enough overlap with the escalation policy.


## Task 6: Hallucination and refusal evaluation

The final evaluation used the 12 in-scope questions from Task 4 and
three out-of-scope questions specified in the assignment.

### Retrieval scores

| # | Type | Expected | Top-1 | Score |
|---|---|---|---|---:|
| 1 | In-scope | P01 | P04 | 0.445999 |
| 2 | In-scope | P02 | P02 | 0.533959 |
| 3 | In-scope | P03 | P03 | 0.307988 |
| 4 | In-scope | P04 | P04 | 0.276282 |
| 5 | In-scope | P05 | P05 | 0.519016 |
| 6 | In-scope | P06 | P06 | 0.550656 |
| 7 | In-scope | P07 | P07 | 0.408788 |
| 8 | In-scope | P08 | P08 | 0.424650 |
| 9 | In-scope | P09 | P09 | 0.490538 |
| 10 | In-scope | P10 | P10 | 0.530621 |
| 11 | In-scope | P11 | P11 | 0.662287 |
| 12 | In-scope | P12 | P03 | 0.332237 |
| 13 | Out-of-scope | Refusal | P11 | 0.020693 |
| 14 | Out-of-scope | Refusal | P10 | 0.138074 |
| 15 | Out-of-scope | Refusal | P02 | 0.046191 |

### Threshold selection

The highest top-1 retrieval score among the three out-of-scope
questions was 0.138074. Therefore, MIN_SCORE was set to 0.138075,
just above this score.

The same threshold is used for both in-scope and out-of-scope questions.

### Evaluation results

- Correct in-scope policy answers: 10/12.
- Incorrect in-scope policy answers: 2/12.
- In-scope questions wrongly refused: 0/12.
- Correctly refused out-of-scope questions: 3/3.
- Out-of-scope questions incorrectly answered: 0/3.

### Error analysis

Two in-scope questions retrieved the wrong top-1 policy:

- Q1 expected P01 but retrieved P04.
- Q12 expected P12 but retrieved P03.

These are retrieval errors rather than refusals. The threshold did not
wrongly refuse any of the 12 in-scope questions in this evaluation.

The threshold performed as intended on this 15-question test set.
This limited evaluation does not establish that all future out-of-scope
questions will be refused correctly.


## Task 7: RAG versus fine-tuning

Retrieval-augmented generation (RAG) is more suitable than fine-tuning for a care-policy handbook because policies and compensation rules can change frequently. With RAG, updated policy text can be added to the handbook and re-embedded without retraining the language model. For example, if the late-delivery compensation thresholds change from 30 and 60 minutes, we only need to update policy P01 and rebuild the retrieval store. This makes policy updates faster, cheaper and easier to audit. Retrieval also provides the original policy text as context, allowing answers to cite the relevant policy ID. Fine-tuning would require another training process when policy details change and may not reliably replace outdated information already learned by the model. In contrast, a trained model is more suitable for ticket classification in Part C because it learns patterns across labelled ticket examples and can assign incoming messages to categories such as late delivery, payment failure and food quality without requiring an exact policy-text match.
