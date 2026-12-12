import chess, torch, sys
from data import encode, move_index
from model import MoveNet

def pick_move(model, board, temperature=1.0):
    planes, mir = encode(board)
    with torch.no_grad():
        logits = model(torch.from_numpy(planes).float().unsqueeze(0))[0]
    legal = list(board.legal_moves)
    idx = torch.tensor([move_index(m, mir) for m in legal])
    scores = logits[idx]
    if temperature < 0.05:  # greedy: always the model's top choice
        return legal[scores.argmax().item()]
    probs = torch.softmax(scores / temperature, dim=0)
    return legal[torch.multinomial(probs, 1).item()]

if __name__ == "__main__":
    model = MoveNet(); model.load_state_dict(torch.load(f"data/{sys.argv[1]}_model.pt")); model.eval()
    board = chess.Board()
    while not board.is_game_over():
        print(board, "\n")
        if board.turn == chess.WHITE:
            try:
                board.push_san(input("your move: "))
            except ValueError:
                print("illegal move, try again")
        else:
            board.push(pick_move(model, board)); print("bot played", board.peek())