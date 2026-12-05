import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from chatbot import FAQChatbot

bot = FAQChatbot()

CASES = {
    "where is my parcel": "How can I track my order?",
    "I want my money back": "How long does a refund take?",
    "can I send the product back?": "What is your return policy?",
    "do you accept paypal": "What payment methods do you accept?",
    "I can't log in, forgot my password": "I forgot my password. How can I reset it?",
    "how do I talk to a human agent": "How can I contact customer support?",
    "is shipping free": "How much does shipping cost?",
    "my item arrived broken": "What should I do if I receive a damaged or wrong item?",
}

def test_faq_matching():
    for q, expected in CASES.items():
        r = bot.get_response(q)
        assert r["matched_question"] == expected, (q, r)

def test_intents():
    assert bot.get_response("hello")["type"] == "intent:greeting"
    assert bot.get_response("thanks!")["type"] == "intent:thanks"
    assert bot.get_response("bye")["type"] == "intent:goodbye"

def test_fallback():
    assert bot.get_response("what is the capital of France")["type"] == "fallback"

def test_empty():
    assert bot.get_response("   ")["type"] == "empty"

if __name__ == "__main__":
    test_faq_matching(); test_intents(); test_fallback(); test_empty()
    print("All tests passed ✅")
