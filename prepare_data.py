"""Laboratorium 9: przygotowanie i zapis powtarzalnego podzialu danych Wine."""

import os
from pathlib import Path

import joblib

from data_prep import load_data, split_data


def main():
    data_path = Path(os.environ.get("DATA_PATH", "data/wine.csv"))
    test_size = float(os.environ.get("TEST_SIZE", "0.2"))
    seed = int(os.environ.get("RANDOM_SEED", "42"))

    df = load_data(data_path)
    x_train, x_test, y_train, y_test = split_data(df, test_size, seed)

    path = Path("prepared/data_splits.joblib")
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {
            "X_train": x_train,
            "X_test": x_test,
            "y_train": y_train,
            "y_test": y_test,
        },
        path,
    )
    print(
        f"[DATA PREP] Dane Wine: {len(df)} probek, {x_train.shape[1]} cech", flush=True
    )
    print(f"[DATA PREP] Train: {len(x_train)}, test: {len(x_test)}", flush=True)
    print(f"[DATA PREP] Zapisano: {path}", flush=True)


if __name__ == "__main__":
    main()
