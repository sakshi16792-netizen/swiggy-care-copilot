
# Part C — Text Cleaning Report

## 1. Cleaning and preprocessing

The `clean_text(s)` function:
1. Converts text to lowercase.
2. Removes web addresses, user mentions, hashtags and order references.
3. Removes punctuation and digits.
4. Tokenises the remaining text into words.

The `preprocess(s)` function additionally removes English stop words and applies Porter stemming using NLTK.

## 2. Five original tickets and their cleaned forms

| Original ticket | Cleaned form |
|---|---|
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT | got paneer instead of chicken wrong item delivered this is urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT | card was charged and the app says payment pending this is urgent |
| incomplete order delivered, the raita is absent (URL: https://help.example.com/t/6474) | incomplete order delivered the raita is absent |
| order delayed by almost an hour, nobody is updating me, thanks | order delayed by almost an hour nobody is updating me thanks |

## 3. Stemming versus lemmatization

The chosen technique is **Porter stemming**.

Three words from the ticket corpus where stemming differs from verb lemmatization:

| Original word | Porter stemming | Verb lemmatization |
|---|---|---|
| application | applic | application |
| arrived | arriv | arrive |
| charged | charg | charge |

Stemming is suitable for care-routing because it groups related word forms into a common stem. For example, "arrived" and "arrive" become "arriv", helping reduce vocabulary variation when classifying customer complaints. Although stemming can produce incomplete words, this reduction in vocabulary can help text-based classification.

## Task 2: Bag-of-Words and TF-IDF

Both vectorization methods were applied to the 900 preprocessed support tickets.

| Metric | Bag-of-Words | TF-IDF |
|---|---:|---:|
| Vocabulary size | 170 | 170 |
| Matrix shape | (900, 170) | (900, 170) |
| Zero cells | 96.13% | 96.13% |

### Manual TF-IDF calculation

Selected ticket (index 0):

`promis refund come account disappoint`

Selected term: `refund`

- Term frequency (TF) = 1 / 5 = 0.200000
- Document frequency (DF) = 129
- Inverse document frequency (IDF) = ln(900 / 129) = 1.942582
- Manual TF-IDF = 0.200000 × 1.942582 = **0.388516**

### Five highest-scoring terms

| Term | Manual TF-IDF score |
|---|---:|
| come | 0.716704 |
| promis | 0.562682 |
| account | 0.522548 |
| disappoint | 0.507943 |
| refund | 0.388516 |

The manual calculation uses relative term frequency and natural-log inverse document frequency. The high percentage of zero cells reflects the sparse nature of ticket text.

## Task 3: Ticket category balance

The dataset contains 900 support tickets across six categories.

| Category | Ticket Count | Percentage |
|---|---:|---:|
| app_or_account | 150 | 16.67% |
| food_quality | 150 | 16.67% |
| late_delivery | 150 | 16.67% |
| payment_failure | 150 | 16.67% |
| refund_status | 150 | 16.67% |
| wrong_or_missing_item | 150 | 16.67% |
| **Total** | **900** | **100%** |

All six categories have equal representation, so the dataset is perfectly balanced. No class-imbalance correction is required for this dataset.
