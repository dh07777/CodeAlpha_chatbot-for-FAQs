"""Flask web server + chat UI:  python app.py  ->  http://127.0.0.1:5000"""
from flask import Flask, jsonify, render_template, request

from chatbot import FAQChatbot

app = Flask(__name__)
bot = FAQChatbot()


@app.route("/")
def index():
    return render_template("index.html", topic=bot.topic)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    return jsonify(bot.get_response(data.get("message", "")))


@app.route("/api/faqs")
def faqs():
    return jsonify({"topic": bot.topic, "questions": bot.all_questions()})


if __name__ == "__main__":
    app.run(debug=True)
