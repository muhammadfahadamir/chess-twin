import requests, sys

def download(user, out, max_games=5000):
    url = f"https://lichess.org/api/games/user/{user}"
    params = {"max": max_games, "rated": "true", "moves": "true", "tags": "true"}
    headers = {"Accept": "application/x-chess-pgn"}
    with requests.get(url, params=params, headers=headers, stream=True) as r:
        r.raise_for_status()
        with open(out, "wb") as f:
            for chunk in r.iter_content(1 << 16):
                f.write(chunk)

if __name__ == "__main__":
    download(sys.argv[1], f"data/{sys.argv[1]}.pgn")