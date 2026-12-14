"""Serwer wynikow: sprawdza usluge `train` po nazwie hosta w Compose."""
import html
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen

TRAIN_URL = os.environ.get("TRAIN_STATUS_URL", "http://train:5000/status")
RESULTS = Path(os.environ.get("RESULTS_PATH", "/app/results/wyniki.txt"))
PORT = int(os.environ.get("PORT", "8080"))


def read_status():
    with urlopen(TRAIN_URL, timeout=3) as response:
        return json.load(response)


def wait_for_train():
    # depends_on oznacza tylko start kontenera; tutaj sprawdzamy
    # prawdziwe polaczenie HTTP po nazwie uslugi w sieci Compose.
    for attempt in range(1, 31):
        try:
            status = read_status()
            print(f"[SIEC] Polaczono z train po nazwie: {TRAIN_URL}", flush=True)
            print(f"[SIEC] Status train: {status['stage']}", flush=True)
            return
        except Exception as exc:
            print(f"[SIEC] Proba {attempt}/30: train jeszcze niedostepny ({exc})", flush=True)
            time.sleep(2)
    raise RuntimeError("Brak komunikacji z usluga train")


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/", "/index.html"):
            self.send_error(404)
            return
        try:
            status = read_status()
            stage = html.escape(str(status.get("stage", "unknown")))
        except Exception as exc:
            stage = "Niedostepny: " + html.escape(str(exc))
        if RESULTS.is_file():
            result = html.escape(RESULTS.read_text(encoding="utf-8"))
        else:
            result = "Trening trwa - plik z wynikami nie jest jeszcze gotowy."
        page = ("<!DOCTYPE html><html lang='pl'><head><meta charset='utf-8'>"
                "<title>IUM Lab 5 - wyniki modelu</title>"
                "<style>body{font-family:Arial,sans-serif;max-width:800px;margin:36px auto;"
                "padding:0 20px;line-height:1.5}pre{background:#f3f5f7;padding:20px;"
                "white-space:pre-wrap;border:1px solid #ddd}</style></head><body>"
                "<h1>IUM - Laboratorium 5</h1><p>Status treningu: <b>" + stage + "</b></p>"
                "<p>Wyniki modelu Wine:</p><pre>" + result + "</pre></body></html>")
        payload = page.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    wait_for_train()
    print(f"[HTTP] Wyniki dostepne na porcie {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
