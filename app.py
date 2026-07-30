import json
import os
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template, request, session
from flask_sqlalchemy import SQLAlchemy
from chatterbot import ChatBot
from chatterbot.trainers import ListTrainer


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, "instance")
os.makedirs(INSTANCE_DIR, exist_ok=True)

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-before-deployment")
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{os.path.join(INSTANCE_DIR, 'campusguide.db')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db = SQLAlchemy(app)


class ChatMessage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    visitor_id = db.Column(db.String(36), nullable=False, index=True)
    sender = db.Column(db.String(10), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


class ResponseFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    message_id = db.Column(db.Integer, db.ForeignKey("chat_message.id"), nullable=False)
    rating = db.Column(db.String(12), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)


chatbot = ChatBot(
    "CampusGuide",
    storage_adapter="chatterbot.storage.SQLStorageAdapter",
    database_uri=f"sqlite:///{os.path.join(INSTANCE_DIR, 'chatterbot.sqlite3')}",
    read_only=True,
    logic_adapters=[
        {
            "import_path": "chatterbot.logic.BestMatch",
            "default_response": "I’m not certain about that yet. Try asking about academics, placements, internships, projects, or resumes.",
            "maximum_similarity_threshold": 0.65,
        }
    ],
)


def train_chatbot():
    """Load a small, focused domain dataset rather than a broad generic corpus."""
    if chatbot.storage.count() > 0:
        return  # already has trained statements, skip retraining on every restart

    dataset_path = os.path.join(BASE_DIR, "data", "training_data.json")
    with open(dataset_path, encoding="utf-8") as training_file:
        conversations = json.load(training_file)

    trainer = ListTrainer(chatbot)
    for conversation in conversations:
        trainer.train(conversation)

def visitor_id():
    if "visitor_id" not in session:
        session["visitor_id"] = str(uuid.uuid4())
    return session["visitor_id"]


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    body = request.get_json(silent=True) or {}
    user_message = str(body.get("message", "")).strip()
    if not user_message or len(user_message) > 400:
        return jsonify({"error": "Please enter a message between 1 and 400 characters."}), 400

    user_entry = ChatMessage(visitor_id=visitor_id(), sender="user", message=user_message)
    db.session.add(user_entry)

    response = chatbot.get_response(user_message)
    confidence = float(getattr(response, "confidence", 0))
    bot_message = str(response)
    if confidence < 0.45:
        bot_message = "I'm not certain about that yet. Try asking about: placements, internships, resumes, projects, exams, or academics."
    bot_entry = ChatMessage(visitor_id=visitor_id(), sender="bot", message=bot_message)
    db.session.add(bot_entry)
    db.session.commit()
    return jsonify({"reply": bot_message, "message_id": bot_entry.id, "confidence": round(confidence, 2)})


@app.get("/api/history")
def history():
    messages = (
        ChatMessage.query.filter_by(visitor_id=visitor_id())
        .order_by(ChatMessage.created_at.asc())
        .limit(50)
        .all()
    )
    return jsonify([
        {"id": message.id, "sender": message.sender, "message": message.message}
        for message in messages
    ])


@app.post("/api/feedback")
def feedback():
    body = request.get_json(silent=True) or {}
    rating = body.get("rating")
    message_id = body.get("message_id")
    if rating not in {"helpful", "not_helpful"} or not isinstance(message_id, int):
        return jsonify({"error": "Invalid feedback."}), 400

    message = db.session.get(ChatMessage, message_id)
    if not message or message.visitor_id != visitor_id() or message.sender != "bot":
        return jsonify({"error": "Message not found."}), 404

    db.session.add(ResponseFeedback(message_id=message_id, rating=rating))
    db.session.commit()
    return jsonify({"status": "saved"})


@app.post("/api/clear-history")
def clear_history():
    ChatMessage.query.filter_by(visitor_id=visitor_id()).delete()
    db.session.commit()
    return jsonify({"status": "cleared"})


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        train_chatbot()
    app.run(debug=True)
