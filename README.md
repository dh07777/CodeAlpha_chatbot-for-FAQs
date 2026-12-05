# FAQ Chatbot (NLTK + TF-IDF + Cosine Similarity)

## Run
```bash
python -m venv venv
venv\Scripts\activate          # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
python setup_nltk.py
python app.py                  # web UI -> http://127.0.0.1:5000
python cli.py                  # or terminal chat
python tests/test_chatbot.py   # run tests
```
Edit `faqs.json` to use your own topic/FAQs.
