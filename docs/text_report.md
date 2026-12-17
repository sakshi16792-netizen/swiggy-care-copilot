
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

## Task 4: TF-IDF and Logistic Regression classifier

An 80/20 stratified train-test split was created using random_state=42.
The training set contained 720 tickets and the test set contained 180 tickets.
TF-IDF was fitted on the training data only.

A Logistic Regression classifier was trained using the TF-IDF features.

### Classification results

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.90 | 0.93 | 0.92 | 30 |
| food_quality | 1.00 | 0.93 | 0.97 | 30 |
| late_delivery | 0.94 | 0.97 | 0.95 | 30 |
| payment_failure | 0.94 | 1.00 | 0.97 | 30 |
| refund_status | 1.00 | 0.90 | 0.95 | 30 |
| wrong_or_missing_item | 0.94 | 0.97 | 0.95 | 30 |

- Accuracy: 0.95
- Macro-F1: **0.95**
- Weighted F1: 0.95

The classifier exceeds the assignment's minimum macro-F1 target of 0.85.

### Confusion matrix

Rows represent actual categories and columns represent predicted categories.

| Actual / Predicted | App | Food | Late | Payment | Refund | Wrong item |
|---|---:|---:|---:|---:|---:|---:|
| App | 28 | 0 | 1 | 1 | 0 | 0 |
| Food | 1 | 28 | 0 | 0 | 0 | 1 |
| Late | 1 | 0 | 29 | 0 | 0 | 0 |
| Payment | 0 | 0 | 0 | 30 | 0 | 0 |
| Refund | 1 | 0 | 0 | 1 | 27 | 1 |
| Wrong item | 0 | 0 | 1 | 0 | 0 | 29 |

The fitted pipeline was saved as `models/ticket_tfidf_v1.pkl`.

## Task 5: Sentence embeddings and PyTorch MLP

The all-MiniLM-L6-v2 sentence-transformer model was used to generate embeddings from lightly cleaned ticket text.

- Embedding matrix shape: (900, 384)
- Training examples: 720
- Testing examples: 180
- The same stratified train-test split from Task 4 was used.

### Neural network architecture

The PyTorch MLP architecture was:

384 → Linear(128) → ReLU → Dropout(0.3)
→ Linear(64) → ReLU → Dropout(0.2)
→ Linear(6)

Training configuration:
- Loss: CrossEntropyLoss
- Optimizer: Adam
- Learning rate: 0.001
- Epochs: 150
- Batch size: 32
- Regularization: Dropout

### Training loss

| Epoch | Training Loss |
|---:|---:|
| 10 | 0.105437 |
| 20 | 0.040806 |
| 30 | 0.019986 |
| 40 | 0.013950 |
| 50 | 0.006348 |
| 60 | 0.004805 |
| 70 | 0.005847 |
| 80 | 0.002976 |
| 90 | 0.007677 |
| 100 | 0.001817 |
| 110 | 0.001255 |
| 120 | 0.000965 |
| 130 | 0.001342 |
| 140 | 0.000815 |
| 150 | 0.000534 |

### Classification results

| Category | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| app_or_account | 0.94 | 0.97 | 0.95 | 30 |
| food_quality | 1.00 | 0.97 | 0.98 | 30 |
| late_delivery | 1.00 | 0.97 | 0.98 | 30 |
| payment_failure | 0.97 | 1.00 | 0.98 | 30 |
| refund_status | 0.97 | 0.97 | 0.97 | 30 |
| wrong_or_missing_item | 1.00 | 1.00 | 1.00 | 30 |

- Accuracy: 0.9778
- Macro-F1: 0.9779
- Weighted F1: 0.9779

### Confusion matrix

| Actual / Predicted | App | Food | Late | Payment | Refund | Wrong item |
|---|---:|---:|---:|---:|---:|---:|
| App | 29 | 0 | 0 | 1 | 0 | 0 |
| Food | 0 | 29 | 0 | 0 | 1 | 0 |
| Late | 1 | 0 | 29 | 0 | 0 | 0 |
| Payment | 0 | 0 | 0 | 30 | 0 | 0 |
| Refund | 1 | 0 | 0 | 0 | 29 | 0 |
| Wrong item | 0 | 0 | 0 | 0 | 0 | 30 |

The trained model weights were saved as `models/ticket_mlp_v1.pt`.

## Task 6: Model comparison and error analysis

### Model comparison

| Model | Macro-F1 |
|---|---:|
| TF-IDF + Logistic Regression | 0.9500 |
| Sentence Embeddings + MLP | 0.9779 |

The Sentence Embeddings + MLP model was selected for ticket routing because it achieved the higher macro-F1 score on the same 180-ticket test set. It correctly classified 176 of 180 tickets.

### Misclassified ticket analysis

The following examples were misclassified by at least one of the two models.

| Ticket ID | Actual category | TF-IDF prediction | MLP prediction | Likely reason |
|---|---|---|---|---|
| T0596 | refund_status | wrong_or_missing_item | refund_status | Mentions both a refund delay and a wrong item. |
| T0547 | refund_status | payment_failure | refund_status | Refund status and declined transaction language overlap. |
| T0177 | wrong_or_missing_item | late_delivery | wrong_or_missing_item | Mentions a missing drink as well as delivery delay. |
| T0646 | food_quality | food_quality | refund_status | Cold, stale food is mentioned alongside a refund request. |
| T0091 | late_delivery | app_or_account | app_or_account | Contains both delivery-tracking and app-interface problems. |
| T0685 | food_quality | wrong_or_missing_item | food_quality | Mentions spilled food and a missing item. |
| T0756 | app_or_account | payment_failure | payment_failure | Contains an address-update problem and a wallet payment issue. |

These examples show that tickets can contain multiple complaints. The models may focus on different keywords or semantic clues, leading to different predictions. A future routing system could support multi-issue classification for such tickets.

The Sentence Embeddings + MLP model was selected as the primary routing model based on its higher test macro-F1 score.
