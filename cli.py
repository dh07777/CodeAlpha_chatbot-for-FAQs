"""Terminal version of the chatbot:  python cli.py"""
from chatbot import FAQChatbot

def main():
    bot = FAQChatbot()
    print(f"\n🤖 {bot.topic} FAQ Bot  (type 'quit' to exit, 'faqs' to list questions)\n")
    while True:
        try:
            q = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBot: Goodbye!")
            break
        if q.lower() in {"quit", "exit", "q"}:
            print("Bot: Goodbye! 👋")
            break
        if q.lower() == "faqs":
            for i, question in enumerate(bot.all_questions(), 1):
                print(f"  {i}. {question}")
            continue
        r = bot.get_response(q)
        print(f"Bot: {r['answer']}")
        if r["type"] == "faq":
            print(f"     (matched: \"{r['matched_question']}\" | confidence {r['confidence']:.2f})")
        if r["suggestions"]:
            print("     Related: " + " | ".join(r["suggestions"]))
        print()

if __name__ == "__main__":
    main()
