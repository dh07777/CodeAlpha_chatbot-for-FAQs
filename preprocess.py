"""
Text preprocessing for the FAQ chatbot.

Pipeline:  lowercase -> remove URLs/punctuation/digits -> tokenize
           -> remove stop-words -> lemmatize

Uses NLTK. If the NLTK data packages are missing it tries to download them;
if that is impossible (e.g. offline) it falls back to a simple regex tokenizer
so the bot keeps working.
"""
import re
import string

try:
    import nltk
except ImportError:  # keep the bot usable even if NLTK is not installed
    nltk = None

_NLTK_PACKAGES = {
    "punkt": "tokenizers/punkt",
    "punkt_tab": "tokenizers/punkt_tab",
    "stopwords": "corpora/stopwords",
    "wordnet": "corpora/wordnet",
}

# Negations are kept even though they are stop-words: they change the meaning
# of a question ("can I cancel" vs "can't cancel").
_KEEP = {"not", "no", "nor"}

_FALLBACK_STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "am", "do", "does",
    "did", "i", "me", "my", "we", "our", "you", "your", "it", "its", "to", "of",
    "in", "on", "at", "for", "and", "or", "if", "can", "could", "would", "should",
    "will", "this", "that", "with", "have", "has", "had", "so", "than", "too",
    "what", "how", "when", "where", "why", "who", "which", "very", "just", "there", "they", "them", "their", "about", "any", "some",
}


def _ensure_nltk_data():
    """Download required NLTK data once (silently). Returns True if all available."""
    if nltk is None:
        return False
    ok = True
    for pkg, path in _NLTK_PACKAGES.items():
        try:
            nltk.data.find(path)
        except LookupError:
            try:
                nltk.download(pkg, quiet=True)
                nltk.data.find(path)
            except Exception:
                # punkt / punkt_tab: only one of them exists depending on NLTK version
                if pkg not in ("punkt", "punkt_tab"):
                    ok = False
    return ok


class TextPreprocessor:
    def __init__(self):
        self.use_nltk = False
        try:
            self.use_nltk = _ensure_nltk_data()
            if self.use_nltk:
                from nltk.corpus import stopwords
                from nltk.stem import WordNetLemmatizer
                self.stop_words = set(stopwords.words("english")) - _KEEP
                self.lemmatizer = WordNetLemmatizer()
                # smoke test (raises if data is not really usable)
                nltk.word_tokenize("test sentence")
                self.lemmatizer.lemmatize("tests")
        except Exception:
            self.use_nltk = False
        if not self.use_nltk:
            print("[preprocess] NLTK data unavailable -> using simple fallback tokenizer.")
            self.stop_words = _FALLBACK_STOPWORDS - _KEEP
            self.lemmatizer = None

    # ---- steps -----------------------------------------------------------
    @staticmethod
    def clean(text: str) -> str:
        text = text.lower()
        text = re.sub(r"https?://\S+|www\.\S+", " ", text)          # URLs
        text = text.replace("can't", "cannot").replace("won't", "will not")
        text = re.sub(r"n't\b", " not", text)                        # don't -> do not
        text = re.sub(r"\d+", " ", text)                             # numbers
        text = text.translate(str.maketrans(string.punctuation, " " * len(string.punctuation)))
        return re.sub(r"\s+", " ", text).strip()

    def tokenize(self, text: str):
        if self.use_nltk:
            return nltk.word_tokenize(text)
        return text.split()

    def lemmatize(self, token: str) -> str:
        if self.lemmatizer is not None:
            return self.lemmatizer.lemmatize(token)
        # crude fallback stemming: plural / -ing / -ed
        for suffix in ("ing", "ed", "es", "s"):
            if token.endswith(suffix) and len(token) - len(suffix) >= 3:
                return token[: -len(suffix)]
        return token

    # ---- public ----------------------------------------------------------
    def preprocess(self, text: str):
        """Return the list of cleaned, lemmatized tokens."""
        tokens = self.tokenize(self.clean(text))
        tokens = [t for t in tokens if t not in self.stop_words and len(t) > 1]
        return [self.lemmatize(t) for t in tokens]

    def preprocess_to_string(self, text: str) -> str:
        return " ".join(self.preprocess(text))
