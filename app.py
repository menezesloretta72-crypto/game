# app.py
import random
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

LINES = [(0, 1, 2), (3, 4, 5), (6, 7, 8),
         (0, 3, 6), (1, 4, 7), (2, 5, 8),
         (0, 4, 8), (2, 4, 6)]

MODES = ("pvp", "easy", "medium", "hard")

# In-memory scoreboard per mode (resets when the server restarts)
stats = {m: {"X": 0, "O": 0, "draw": 0} for m in MODES}


def winner(board):
    for a, b, c in LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def empty_cells(board):
    return [i for i, v in enumerate(board) if not v]


def minimax(board, turn, ai, human, depth=0):
    """Returns (score, best_move). Prefers fast wins and slow losses."""
    w = winner(board)
    if w == ai:
        return 10 - depth, None
    if w == human:
        return depth - 10, None
    moves = empty_cells(board)
    if not moves:
        return 0, None

    best_moves = []
    if turn == ai:
        best = -100
        for m in moves:
            board[m] = turn
            score, _ = minimax(board, human, ai, human, depth + 1)
            board[m] = ""
            if score > best:
                best, best_moves = score, [m]
            elif score == best:
                best_moves.append(m)
    else:
        best = 100
        for m in moves:
            board[m] = turn
            score, _ = minimax(board, ai, ai, human, depth + 1)
            board[m] = ""
            if score < best:
                best, best_moves = score, [m]
            elif score == best:
                best_moves.append(m)
    return best, random.choice(best_moves)


def medium_move(board, ai, human):
    """Win if possible, block if needed, otherwise random (centre preferred)."""
    moves = empty_cells(board)
    for symbol in (ai, human):
        for m in moves:
            board[m] = symbol
            won = winner(board) == symbol
            board[m] = ""
            if won:
                return m
    if 4 in moves:
        return 4
    return random.choice(moves)


@app.route("/")
def index():
    return render_template("index.html")


@app.post("/api/ai-move")
def ai_move():
    data = request.get_json(silent=True) or {}
    board = data.get("board")
    difficulty = data.get("difficulty", "hard")

    valid = (isinstance(board, list) and len(board) == 9
             and all(v in ("", "X", "O") for v in board))
    if not valid:
        return jsonify(error="Invalid board"), 400
    if winner(board) or not empty_cells(board):
        return jsonify(error="Game is already over"), 400

    ai, human = "O", "X"
    if difficulty == "easy":
        move = random.choice(empty_cells(board))
    elif difficulty == "medium":
        move = medium_move(board, ai, human)
    else:
        if not any(board):
            move = random.choice([0, 2, 4, 6, 8])
        else:
            _, move = minimax(board, ai, ai, human)
    return jsonify(move=move)


@app.get("/api/stats/<mode>")
def get_stats(mode):
    if mode not in stats:
        return jsonify(error="Unknown mode"), 404
    return jsonify(stats[mode])


@app.post("/api/stats/<mode>")
def add_stat(mode):
    if mode not in stats:
        return jsonify(error="Unknown mode"), 404
    result = (request.get_json(silent=True) or {}).get("result")
    if result not in ("X", "O", "draw"):
        return jsonify(error="Invalid result"), 400
    stats[mode][result] += 1
    return jsonify(stats[mode])


if __name__ == "__main__":
    app.run(debug=True)