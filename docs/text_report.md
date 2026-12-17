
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
