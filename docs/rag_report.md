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
