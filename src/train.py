import sys, torch, torch.nn as nn, numpy as np
from data import build
from model import MoveNet

user = sys.argv[1]
(Xtr, ytr, Mtr), (Xva, yva, Mva) = build(f"data/{user}.pgn", user)
dev = "cuda" if torch.cuda.is_available() else "cpu"
model = MoveNet().to(dev)
EPOCHS = 20
opt = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=5e-2)
sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=EPOCHS)
lossf = nn.CrossEntropyLoss()

# random-legal-move baseline: expected accuracy of picking uniformly among legal moves
n_legal = np.unpackbits(Mva, axis=1).sum(1)
print(f"random-legal baseline top-1: {(1.0 / n_legal).mean():.3f}")

def batches(X, y, M, bs, shuffle):
    idx = np.random.permutation(len(X)) if shuffle else np.arange(len(X))
    for i in range(0, len(X), bs):
        j = idx[i:i + bs]
        mask = torch.from_numpy(np.unpackbits(M[j], axis=1).astype(bool)).to(dev)
        yield torch.from_numpy(X[j]).float().to(dev), torch.from_numpy(y[j]).to(dev), mask

def forward(xb, mask):
    return model(xb).masked_fill(~mask, -1e9)

best = 0
for epoch in range(EPOCHS):
    model.train(); tr_loss = n = 0
    for xb, yb, mb in batches(Xtr, ytr, Mtr, 256, True):
        opt.zero_grad()
        loss = lossf(forward(xb, mb), yb)
        loss.backward(); opt.step()
        tr_loss += loss.item() * len(xb); n += len(xb)
    sched.step()
    model.eval(); c1 = c3 = vl = 0
    with torch.no_grad():
        for xb, yb, mb in batches(Xva, yva, Mva, 512, False):
            lg = forward(xb, mb)
            vl += lossf(lg, yb).item() * len(xb)
            c1 += (lg.argmax(1) == yb).sum().item()
            c3 += (lg.topk(3, dim=1).indices == yb.unsqueeze(1)).any(1).sum().item()
    acc = c1 / len(Xva)
    print(f"epoch {epoch:2d} | train loss {tr_loss / n:.3f} | val loss {vl / len(Xva):.3f} | val top-1 {acc:.3f} | top-3 {c3 / len(Xva):.3f}")
    if acc > best:
        best = acc; torch.save(model.state_dict(), f"data/{user}_model.pt")
print(f"best val top-1: {best:.3f}")