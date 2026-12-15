"""Trening, ewaluacja i serwer statusu HTTP do laboratorium 5."""

import json
import os
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock, Thread

import evaluate
import train

_state = {"stage": "starting", "message": "Inicjalizacja pipeline'u"}
_lock = Lock()


def update(stage, message):
    with _lock:
        _state.update(
            stage=stage,
            message=message,
            updated=datetime.now(UTC).isoformat(),
        )
    print(f"[PIPELINE] {stage}: {message}", flush=True)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path not in ("/status", "/health"):
            self.send_error(404, "Nieznana sciezka")
            return
        with _lock:
            response = dict(_state)
        payload = json.dumps(response, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        return


def execute_pipeline():
    try:
        update("loading", "Wczytywanie zbioru Wine")
        update("training", "Uruchamianie train.py")
        train.main()
        update("evaluation", "Uruchamianie evaluate.py")
        evaluate.main()
        update("completed", "Model i wyniki zapisane w wolumenach")
    except Exception as exc:
        update("error", f"Blad: {type(exc).__name__}: {exc}")
        raise


def main():
    port = int(os.environ.get("STATUS_PORT", "5000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"[STATUS] Serwer nasluchuje na 0.0.0.0:{port}", flush=True)
    Thread(target=execute_pipeline, daemon=True, name="trening").start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    main()
