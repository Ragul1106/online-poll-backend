import os
from flask import Flask, jsonify, request, session, render_template
from flask_cors import CORS
from flask_session import Session
from dotenv import load_dotenv
from models import SessionLocal, Poll

load_dotenv()

app = Flask(__name__, template_folder="templates")
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "dev")
app.config["SESSION_TYPE"] = os.getenv("SESSION_TYPE", "filesystem")
Session(app)

# CORS with credentials
FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")
CORS(app, supports_credentials=True, resources={r"/api/*": {"origins": FRONTEND_ORIGIN}})


@app.teardown_request
def remove_session(ex=None):
    try:
        db = session.get("db")
        if db: db.close()
    except Exception:
        pass


def get_db():
    if "db" not in session:
        session["db"] = None  # placeholder so teardown hook exists
    return SessionLocal()


@app.get("/api/poll")
def get_poll():
    db = get_db()
    poll = db.query(Poll).first()
    if not poll:
        return jsonify({"message": "No poll found"}), 404
    return jsonify({
        "id": poll.id,
        "question": poll.question,
        "options": [{"id": o.id, "text": o.text} for o in poll.options]
    })


@app.post("/api/vote")
def vote():
    db = get_db()
    data = request.get_json(silent=True) or {}
    option_id = data.get("option_id")

    poll = db.query(Poll).first()
    if not poll:
        return jsonify({"message": "No poll found"}), 404

    voted_key = f"voted_poll_{poll.id}"
    if session.get(voted_key):
        # Double vote attempt
        return jsonify({"message": "You have already voted."}), 409

    # Find option safely
    option = next((o for o in poll.options if o.id == option_id), None)
    if not option:
        return jsonify({"message": "Invalid option."}), 400

    option.count += 1
    db.add(option)
    db.commit()

    session[voted_key] = True
    return jsonify({"message": "Vote recorded"}), 200


@app.get("/api/results")
def results():
    db = get_db()
    poll = db.query(Poll).first()
    if not poll:
        return jsonify({"message": "No poll found"}), 404

    total = sum(o.count for o in poll.options) or 1
    payload = {
        "id": poll.id,
        "question": poll.question,
        "options": [
            {
                "id": o.id,
                "text": o.text,
                "count": o.count,
                "percent": round((o.count / total) * 100, 2)
            }
            for o in poll.options
        ]
    }
    return jsonify(payload)


# Simple Jinja2 SSR page (requirement)
@app.get("/ssr")
def ssr_page():
    db = get_db()
    poll = db.query(Poll).first()
    return render_template("ssr.html", poll=poll)


@app.get("/")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    from models import Base, engine
    Base.metadata.create_all(engine)
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
