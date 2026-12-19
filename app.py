# app.py
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

GAMES = {
    "dodger": "Space Dodger",
    "catcher": "Orb Catcher",
    "blitz": "Cube Blitz",
}

# In-memory leaderboard (resets when the server restarts)
scores = {game: [] for game in GAMES}


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/scores")
def all_scores():
    """Top 5 scores for every game."""
    return jsonify({game: entries[:5] for game, entries in scores.items()})


@app.post("/api/scores/<game>")
def add_score(game):
    if game not in GAMES:
        return jsonify(error="Unknown game"), 404

    data = request.get_json(silent=True) or {}
    try:
        score = max(0, min(int(data.get("score", 0)), 1_000_000))
    except (TypeError, ValueError):
        return jsonify(error="Invalid score"), 400

    name = str(data.get("name") or "Player").strip()[:12] or "Player"
    scores[game].append({"name": name, "score": score})
    scores[game].sort(key=lambda s: -s["score"])
    del scores[game][20:]
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(debug=True)