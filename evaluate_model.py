"""Laboratorium 9: metryki JSON i bramka jakosci modelu."""

import argparse
import json
from pathlib import Path

import joblib
from sklearn.metrics import accuracy_score, classification_report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--min-accuracy", type=float, required=True)
    args = parser.parse_args()
    if args.min_accuracy < 0:
        parser.error("min-accuracy nie moze byc ujemne")

    data = joblib.load("prepared/data_splits.joblib")
    model = joblib.load("model.pkl")
    predictions = model.predict(data["X_test"])
    accuracy = float(accuracy_score(data["y_test"], predictions))
    passed = accuracy >= args.min_accuracy
    results = {
        "accuracy": round(accuracy, 6),
        "min_accuracy": args.min_accuracy,
        "passed": passed,
        "test_samples": len(data["y_test"]),
        "classification_report": classification_report(
            data["y_test"],
            predictions,
            output_dict=True,
            zero_division=0,
        ),
    }
    Path("metrics.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"[EVALUATE] Accuracy: {accuracy:.4f} ({accuracy * 100:.2f}%)", flush=True)
    print(f"[EVALUATE] Minimalny prog: {args.min_accuracy:.4f}", flush=True)
    print("[EVALUATE] Zapisano: metrics.json", flush=True)
    if not passed:
        print("[EVALUATE] FAIL: wynik ponizej progu jakosci", flush=True)
        raise SystemExit(1)
    print("[EVALUATE] PASS: prog jakosci osiagniety", flush=True)


if __name__ == "__main__":
    main()
