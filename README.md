Chess Twin: a short summary

The goal



Build a chess bot that plays like you, not like an engine, and turn it into an AI/ML portfolio project that anyone can play in a browser.



How we made it

Data: downloaded your 1,222 Chess.com games and turned each of your moves into a training example (board position in, the move you played out).

Model: trained a small neural network (a ResNet) in PyTorch to predict your move, with illegal moves masked out. Result: about 26% exact-move accuracy, against 8% for random legal moves.

Web app: exported the model to ONNX so it runs inside the browser, with no server. We added a Chess.com-style interface: your photo, speech-bubble comments in your own words, clocks, and a board.

Three opponents: Martin (random beginner), your twin (the model), and Stockfish (the real engine, also running in the browser).

Stockfish features: eval bar, hint and threat arrows, move feedback (Best to Blunder), and a game review.

Tooling: Python 3.12 and a virtual environment on Windows, a local server (serve.py), and play.bat to launch everything.

Where it stands

Working on your laptop: the full interface and the twin bot.

Last thing we were fixing: getting the real Stockfish files installed (they must be exactly 28,230 and 1,845,971 bytes).

Known weakness: the twin is beatable. It learned from only about 27k positions and has no search.

