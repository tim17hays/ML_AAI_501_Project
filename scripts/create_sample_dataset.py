from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from har_project.data import ACTIVITY_LABELS, load_har_splits  # noqa: E402


ROWS_PER_ACTIVITY_PER_SPLIT = 5


def sample_split(
    X: pd.DataFrame,
    y: pd.Series,
    subjects: pd.Series,
    split_name: str,
) -> pd.DataFrame:
    df = X.copy()
    df.insert(0, "subject_id", subjects.to_numpy())
    df.insert(1, "activity_id", y.to_numpy())
    df.insert(2, "activity_name", y.map(ACTIVITY_LABELS).to_numpy())
    df.insert(3, "split", split_name)

    sampled = (
        df.groupby("activity_id", group_keys=False)
        .head(ROWS_PER_ACTIVITY_PER_SPLIT)
        .reset_index(drop=True)
    )
    return sampled


def main() -> None:
    output_dir = ROOT / "data" / "sample"
    output_dir.mkdir(parents=True, exist_ok=True)

    splits = load_har_splits(ROOT)
    train_sample = sample_split(splits.X_train, splits.y_train, splits.subject_train, "train")
    test_sample = sample_split(splits.X_test, splits.y_test, splits.subject_test, "test")
    combined = pd.concat([train_sample, test_sample], axis=0, ignore_index=True)

    output_path = output_dir / "har_sample.csv"
    combined.to_csv(output_path, index=False)

    summary = (
        combined[["split", "activity_name"]]
        .value_counts()
        .rename("rows")
        .reset_index()
        .sort_values(["split", "activity_name"])
    )

    print(f"Wrote sample dataset to {output_path}")
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
