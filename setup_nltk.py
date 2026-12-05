"""Run once:  python setup_nltk.py   (downloads the NLTK data the chatbot needs)"""
import nltk
for pkg in ("punkt", "punkt_tab", "stopwords", "wordnet"):
    nltk.download(pkg)
print("NLTK data ready ✅")
