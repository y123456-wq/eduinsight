import sys
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import ScoreRequestHandler


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 5050), ScoreRequestHandler).serve_forever()
