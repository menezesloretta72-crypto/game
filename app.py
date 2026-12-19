# app.py
import random
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

EMOJIS = ["🍎", "🚀", "🎧", "🐼", "⚽", "🌈", "🎲", "🦋",
          "🍕", "🎸", "🐳", "🌻", "🔮", "🏆", "🍩", "🛸"]

# In-memory leaderboard (resets when the server restarts)
scores = []


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/new")
def new_game():
    """Return a freshly shuffled deck. ?pairs=6|8|10"""
    pairs = request.args.get("pairs", 8, type=int)
    pairs = max(4, min(pairs, len(EMOJIS)))
    chosen = random.sample(EMOJIS, pairs)
    deck = chosen * 2
    random.shuffle(deck)
    return jsonify({"pairs": pairs, "deck": deck})


@app.route("/api/score", methods=["POST"])
def save_score():
    data = request.get_json(force=True)
    entry = {
        "name": (data.get("name") or "Player")[:15],
        "pairs": int(data.get("pairs", 8)),
        "moves": int(data.get("moves", 0)),
        "time": int(data.get("time", 0)),
    }
    scores.append(entry)
    scores.sort(key=lambda s: (s["moves"], s["time"]))
    del scores[50:]
    return jsonify({"ok": True})


@app.route("/api/scores")
def get_scores():
    pairs = request.args.get("pairs", type=int)
    result = [s for s in scores if pairs is None or s["pairs"] == pairs]
    return jsonify(result[:5])


if __name__ == "__main__":
    app.run(debug=True)