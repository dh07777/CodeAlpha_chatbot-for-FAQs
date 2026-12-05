"""
FAQ matching engine.

1. Load FAQs (question, answer, keywords) from faqs.json
2. Preprocess every FAQ with NLTK
3. Vectorize with TF-IDF (unigrams + bigrams)
4. For a user question: preprocess -> vectorize -> cosine similarity
5. Return the best answer if it is similar enough, else a polite fallback.

Also includes simple *intent matching* for small talk (hello / thanks / bye).
"""
import json
import random
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from preprocess import TextPreprocessor

DATA_FILE = Path(__file__).parent / "faqs.json"

# Minimum cosine similarity required to answer confidently.
THRESHOLD = 0.18
# Between LOW and THRESHOLD we still show suggestions.
FALLBACK = ("Sorry, I couldn't find a good answer to that. "
            "You can rephrase your question, or contact support at support@shopeasy.example.")


class FAQChatbot:
    def __init__(self, data_file=DATA_FILE, threshold=THRESHOLD):
        with open(data_file, encoding="utf-8") as f:
            data = json.load(f)

        self.topic = data.get("topic", "FAQ")
        self.faqs = data["faqs"]
        self.intents = data.get("intents", [])
        self.threshold = threshold
        self.pre = TextPreprocessor()

        # Question is repeated so it weighs more than the extra keywords.
        corpus = [
            self.pre.preprocess_to_string(f"{f['question']} {f['question']} {f.get('keywords', '')}")
            for f in self.faqs
        ]
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        self.faq_matrix = self.vectorizer.fit_transform(corpus)

        # Pre-tokenize intent patterns for matching
        self._intent_patterns = [
            (it, [" ".join(self.pre.clean(p).split()) for p in it["patterns"]]) for it in self.intents
        ]

    # ---- intent matching ------------------------------------------------------
    def match_intent(self, text: str):
        """Return an intent dict if the whole message is small talk, else None."""
        cleaned = " ".join(self.pre.clean(text).split())
        if not cleaned or len(cleaned.split()) > 5:
            return None
        padded = f" {cleaned} "
        for intent, patterns in self._intent_patterns:
            for p in patterns:
                if cleaned == p or (f" {p} " in padded and len(cleaned.split()) <= len(p.split()) + 2):
                    return intent
        return None

    # ---- FAQ matching ---------------------------------------------------------
    def top_matches(self, text: str, k: int = 3):
        processed = self.pre.preprocess_to_string(text)
        if not processed:
            return []
        vec = self.vectorizer.transform([processed])
        scores = cosine_similarity(vec, self.faq_matrix).ravel()
        order = scores.argsort()[::-1][:k]
        return [(int(i), float(scores[i])) for i in order]

    def get_response(self, text: str) -> dict:
        text = (text or "").strip()
        if not text:
            return {"answer": "Please type a question 🙂", "confidence": 0.0,
                    "matched_question": None, "suggestions": [], "type": "empty"}

        intent = self.match_intent(text)
        if intent:
            return {"answer": random.choice(intent["responses"]), "confidence": 1.0,
                    "matched_question": None, "suggestions": [], "type": "intent:" + intent["name"]}

        matches = self.top_matches(text, k=3)
        if not matches or matches[0][1] < self.threshold:
            sugg = [self.faqs[i]["question"] for i, s in matches if s > 0.05]
            return {"answer": FALLBACK, "confidence": matches[0][1] if matches else 0.0,
                    "matched_question": None, "suggestions": sugg, "type": "fallback"}

        best_i, best_s = matches[0]
        sugg = [self.faqs[i]["question"] for i, s in matches[1:] if s >= self.threshold * 0.6]
        return {"answer": self.faqs[best_i]["answer"], "confidence": round(best_s, 3),
                "matched_question": self.faqs[best_i]["question"], "suggestions": sugg, "type": "faq"}

    def all_questions(self):
        return [f["question"] for f in self.faqs]


if __name__ == "__main__":
    bot = FAQChatbot()
    print(bot.get_response("where is my parcel?"))
