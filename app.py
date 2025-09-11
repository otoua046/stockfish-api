from flask import Flask, request, jsonify
import chess
import chess.engine
import os

app = Flask(__name__)

# Use the Stockfish path from where we install it
#STOCKFISH_PATH = "/usr/games/stockfish"
STOCKFISH_PATH = os.path.join(os.path.dirname(__file__), "stockfish-bin", "stockfish-bin/stockfish-ubuntu-x86-64-avx2")

@app.route('/')
def home():
    return "♟️ Stockfish API is live!"

@app.route('/get-best-move', methods=['POST'])
def get_best_move():
    data = request.get_json()
    fen = data.get("fen")

    if not fen:
        return jsonify({"error": "FEN not provided"}), 400

    try:
        board = chess.Board(fen)
    except Exception as e:
        return jsonify({"error": f"Invalid FEN: {str(e)}"}), 400

    try:
        engine = chess.engine.SimpleEngine.popen_uci(STOCKFISH_PATH)
        result = engine.analyse(board, chess.engine.Limit(time=0.5))
        best_move = result["pv"][0]
        san_move = board.san(best_move)
        move_line = [str(move) for move in result["pv"]]

        score = result["score"].white()
        if score.is_mate():
            evaluation = f"Mate in {score.mate()}"
        else:
            evaluation = f"{score.score() / 100:.2f}"

        engine.quit()

        return jsonify({
            "best_move_uci": str(best_move),
            "best_move_san": san_move,
            "line_uci": move_line,
            "evaluation": evaluation
        })

    except Exception as e:
        return jsonify({"error": f"Engine error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=3000)