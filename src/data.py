import chess, chess.pgn, numpy as np, random

def encode(board: chess.Board):
    """Returns (planes[16,8,8], mirrored flag). Always from side-to-move perspective."""
    mirrored = board.turn == chess.BLACK
    b = board.mirror() if mirrored else board
    planes = np.zeros((16, 8, 8), dtype=np.uint8)
    for sq, p in b.piece_map().items():
        idx = (p.piece_type - 1) + (0 if p.color == chess.WHITE else 6)
        planes[idx, sq // 8, sq % 8] = 1
    planes[12] = b.has_kingside_castling_rights(chess.WHITE)
    planes[13] = b.has_queenside_castling_rights(chess.WHITE)
    planes[14] = b.has_kingside_castling_rights(chess.BLACK)
    planes[15] = b.has_queenside_castling_rights(chess.BLACK)
    return planes, mirrored

def move_index(move: chess.Move, mirrored: bool):
    f, t = move.from_square, move.to_square
    if mirrored:
        f, t = chess.square_mirror(f), chess.square_mirror(t)
    return f * 64 + t  # promotions collapse to queen; underpromotions are skipped

def legal_mask(board: chess.Board, mirrored: bool):
    m = np.zeros(4096, dtype=bool)
    for mv in board.legal_moves:
        m[move_index(mv, mirrored)] = True
    return np.packbits(m)  # 512 bytes per position

def game_samples(game, my_name, skip_plies=10):
    if game.headers.get("Variant", "Standard") not in ("Standard", "Chess"):
        return []
    me = my_name.lower()
    white = game.headers.get("White", "").lower()
    black = game.headers.get("Black", "").lower()
    me_white = white == me
    if not me_white and black != me:
        return []
    board, out = game.board(), []
    for ply, move in enumerate(game.mainline_moves()):
        mine = (board.turn == chess.WHITE) == me_white
        if mine and ply >= skip_plies and not (move.promotion and move.promotion != chess.QUEEN):
            planes, mir = encode(board)
            out.append((planes, move_index(move, mir), legal_mask(board, mir)))
        board.push(move)
    return out

def build(pgn_path, my_name, val_frac=0.15, seed=0):
    games = []
    with open(pgn_path, encoding="utf-8") as f:
        while (g := chess.pgn.read_game(f)):
            s = game_samples(g, my_name)
            if s:
                games.append(s)
    random.Random(seed).shuffle(games)
    n_val = max(1, int(len(games) * val_frac))
    val, train = games[:n_val], games[n_val:]
    def stack(gs):
        flat = [x for g in gs for x in g]
        return (np.stack([a for a, _, _ in flat]),
                np.array([b for _, b, _ in flat], dtype=np.int64),
                np.stack([c for _, _, c in flat]))
    print(f"{len(games)} games -> {len(train)} train / {len(val)} val")
    return stack(train), stack(val)