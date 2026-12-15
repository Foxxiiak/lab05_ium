"""Laboratorium 9: osobny etap treningu klasyfikatora Wine."""

import argparse
import os
from pathlib import Path

import joblib
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def positive_integer(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("max-iter musi byc liczba dodatnia")
    return number


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-iter", type=positive_integer, default=1000)
    args = parser.parse_args()

    data = joblib.load("prepared/data_splits.joblib")
    c_value = float(os.environ.get("REGULARIZATION_C", "1.0"))
    solver = os.environ.get("SOLVER", "lbfgs")
    seed = int(os.environ.get("RANDOM_SEED", "42"))

    model = Pipeline(
        [
            ("scaler", StandardScaler()),
            (
                "classifier",
                LogisticRegression(
                    C=c_value,
                    max_iter=args.max_iter,
                    solver=solver,
                    random_state=seed,
                ),
            ),
        ]
    )
    model.fit(data["X_train"], data["y_train"])
    path = Path("model.pkl")
    joblib.dump(model, path)
    print(f"[TRAIN] MAX_ITER: {args.max_iter}", flush=True)
    print(f"[TRAIN] Model zapisany: {path}", flush=True)


if __name__ == "__main__":
    main()
