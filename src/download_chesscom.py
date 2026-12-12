import requests, sys, time, os, glob

HEADERS = {"User-Agent": "chess-twin portfolio project (personal use)"}

def get(session, url, tries=6):
    for attempt in range(tries):
        try:
            r = session.get(url, headers=HEADERS, timeout=30)
            if r.status_code == 429:
                time.sleep(5 * (attempt + 1)); continue
            r.raise_for_status()
            return r
        except requests.exceptions.RequestException as e:
            wait = 2 ** attempt
            print(f"  retry {attempt + 1}/{tries} in {wait}s ({type(e).__name__})")
            time.sleep(wait)
    raise RuntimeError(f"gave up on {url}")

def download(user, out):
    session = requests.Session()
    cache = f"data/{user}_months"
    os.makedirs(cache, exist_ok=True)
    archives = get(session, f"https://api.chess.com/pub/player/{user.lower()}/games/archives").json()["archives"]
    print(f"{len(archives)} monthly archives found")
    for url in archives:
        month = url[-7:].replace("/", "-")
        path = f"{cache}/{month}.pgn"
        if os.path.exists(path) and os.path.getsize(path) > 0:
            print("have", month); continue
        r = get(session, url + "/pgn")
        with open(path, "w", encoding="utf-8") as f:
            f.write(r.text)
        print("fetched", month)
        time.sleep(1.5)
    with open(out, "w", encoding="utf-8") as f:
        for p in sorted(glob.glob(f"{cache}/*.pgn")):
            f.write(open(p, encoding="utf-8").read() + "\n\n")
    print("done ->", out)

if __name__ == "__main__":
    download(sys.argv[1], f"data/{sys.argv[1]}.pgn")