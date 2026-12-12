import os, sys, json, random
import chess, torch
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

APP_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(APP_DIR)
sys.path.insert(0, os.path.join(ROOT, "src"))
from model import MoveNet
from play import pick_move

MODEL_PATH = os.environ.get("MODEL_PATH", os.path.join(ROOT, "data", "muhammadfahadamir2_model.pt"))
TEMPERATURE = float(os.environ.get("TEMPERATURE", "1.0"))

model = MoveNet()
model.load_state_dict(torch.load(MODEL_PATH, map_location="cpu"))
model.eval()

with open(os.path.join(APP_DIR, "comments.json"), encoding="utf-8") as f:
    COMMENTS = json.load(f)

VAL = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 100}
PRIORITY = ["capture_queen", "hangs_piece", "check", "promotion", "castle", "capture", "early_queen"]

app = FastAPI()

class MoveReq(BaseModel):
    fen: str
    move: str | None = None  # user's move in UCI; None means the bot moves first

def say(key):
    lines = COMMENTS.get(key)
    return random.choice(lines) if lines else None

def ply_of(board):
    return (board.fullmove_number - 1) * 2 + (0 if board.turn == chess.WHITE else 1)

def events(board, move):
    """Describe a move (before it is played) as a set of event names."""
    ev, mover = set(), board.turn
    piece = board.piece_at(move.from_square)
    if board.is_en_passant(move):
        cap = chess.PAWN
    else:
        t = board.piece_at(move.to_square)
        cap = t.piece_type if t else None
    after = board.copy(stack=False)
    after.push(move)
    if cap:
        ev.add("capture")
    if cap == chess.QUEEN:
        ev.add("capture_queen")
    if board.is_castling(move):
        ev.add("castle")
    if move.promotion:
        ev.add("promotion")
    if after.is_check():
        ev.add("check")
    if piece.piece_type == chess.QUEEN and not cap and ply_of(board) < 8:
        ev.add("early_queen")
    moved = after.piece_at(move.to_square)
    if moved and moved.piece_type != chess.KING:
        att = [VAL[after.piece_type_at(s)] for s in after.attackers(not mover, move.to_square)]
        defended = bool(after.attackers(mover, move.to_square))
        hanging = bool(att) and (not defended or min(att) < VAL[moved.piece_type])
        gain = VAL[cap] if cap else 0
        if hanging and VAL[moved.piece_type] - gain >= 2:
            ev.add("hangs_piece")  # rough heuristic, not an engine evaluation
    return ev

def pick_comment(ev, side):
    for name in PRIORITY:
        if name in ev:
            line = say(f"{side}_{name}")
            if line:
                return line
    return None

def status(board):
    if board.is_checkmate():
        return "checkmate"
    if board.is_stalemate():
        return "stalemate"
    if board.is_insufficient_material() or board.can_claim_fifty_moves():
        return "draw"
    return None

def reply(board, bot_move, comment, st=None):
    return {"fen": board.fen(), "bot_move": bot_move.uci() if bot_move else None,
            "status": st, "comment": comment}

def end(board, bot_move, st, winner):
    key = {"user": "user_wins", "bot": "bot_wins"}.get(winner, "draw")
    out = reply(board, bot_move, say(key), st)
    out["winner"] = winner
    return out

@app.get("/api/info")
def info():
    return {"name": COMMENTS.get("name", "Chess Twin"), "title": COMMENTS.get("title", ""),
            "start": say("start") or ""}

@app.post("/api/move")
def move(req: MoveReq):
    try:
        board = chess.Board(req.fen)
    except ValueError:
        raise HTTPException(400, "bad fen")
    if board.is_game_over():
        raise HTTPException(400, "game is over")
    comment = None
    if req.move:
        try:
            mv = chess.Move.from_uci(req.move)
        except ValueError:
            raise HTTPException(400, "bad move")
        if mv not in board.legal_moves:
            raise HTTPException(400, "illegal move")
        user_ev = events(board, mv)
        board.push(mv)
        st = status(board)
        if st:
            return end(board, None, st, "user" if st == "checkmate" else None)
        comment = pick_comment(user_ev, "user")
    bot_move = pick_move(model, board, TEMPERATURE)
    bot_ev = events(board, bot_move)
    board.push(bot_move)
    st = status(board)
    if st:
        return end(board, bot_move, st, "bot" if st == "checkmate" else None)
    if comment is None:
        comment = pick_comment(bot_ev, "bot")
    if comment is None and random.random() < 0.25:
        comment = say("quiet")
    return reply(board, bot_move, comment)

app.mount("/static", StaticFiles(directory=os.path.join(APP_DIR, "static")), name="static")

@app.get("/")
def index():
    return FileResponse(os.path.join(APP_DIR, "static", "index.html"))