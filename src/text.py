
import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from nltk.stem import PorterStemmer

stemmer = PorterStemmer()
stop_words = set(ENGLISH_STOP_WORDS)


def clean_text(s):
    """
    Lowercase, remove URLs, mentions, hashtags,
    order references, punctuation and digits.
    Return a list of word tokens.
    """
    s = str(s).lower()

    # Remove web addresses
    s = re.sub(r'https?://\S+|www\.\S+', ' ', s)

    # Remove order references before removing hashtags
    s = re.sub(r'\border\s*#?\s*ord\d+\b', ' ', s)

    # Remove user mentions and hashtags
    s = re.sub(r'@\w+', ' ', s)
    s = re.sub(r'#\w+', ' ', s)

    # Remove punctuation and digits
    s = re.sub(r'[^a-z\s]', ' ', s)

    # Tokenise into words
    tokens = s.split()

    return tokens


def preprocess(s):
    """
    Remove stop words and apply Porter stemming.
    Return a space-separated string.
    """
    tokens = clean_text(s)

    tokens = [
        stemmer.stem(word)
        for word in tokens
        if word not in stop_words
    ]

    return " ".join(tokens)
