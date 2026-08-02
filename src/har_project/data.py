from __future__ import annotations

from dataclasses import dataclass
import io
from pathlib import Path
import urllib.request
import zipfile

import pandas as pd


DATA_URL = "https://cdn.uci-ics-mlr-prod.aws.uci.edu/240/human%2Bactivity%2Brecognition%2Busing%2Bsmartphones.zip"
ARCHIVE_ROOT = "UCI HAR Dataset"
INNER_ARCHIVE_NAME = "UCI HAR Dataset.zip"
OUTER_ARCHIVE_CACHE = "uci_har_outer.zip"

ACTIVITY_LABELS = {
    1: "WALKING",
    2: "WALKING_UPSTAIRS",
    3: "WALKING_DOWNSTAIRS",
    4: "SITTING",
    5: "STANDING",
    6: "LAYING",
}


@dataclass
class HARSplits:
    X_train: pd.DataFrame
    y_train: pd.Series
    subject_train: pd.Series
    X_test: pd.DataFrame
    y_test: pd.Series
    subject_test: pd.Series

    @property
    def X_all(self) -> pd.DataFrame:
        return pd.concat([self.X_train, self.X_test], axis=0, ignore_index=True)

    @property
    def y_all(self) -> pd.Series:
        return pd.concat([self.y_train, self.y_test], axis=0, ignore_index=True)

    @property
    def subject_all(self) -> pd.Series:
        return pd.concat([self.subject_train, self.subject_test], axis=0, ignore_index=True)


def _raw_dir(project_root: Path) -> Path:
    raw_dir = project_root / "data" / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)
    return raw_dir


def _download_outer_archive(project_root: Path) -> Path:
    raw_dir = _raw_dir(project_root)
    cache_path = raw_dir / OUTER_ARCHIVE_CACHE

    if cache_path.exists():
        return cache_path

    with urllib.request.urlopen(DATA_URL) as response, cache_path.open("wb") as handle:
        handle.write(response.read())

    return cache_path


def _open_dataset_archive(project_root: Path) -> zipfile.ZipFile:
    outer_path = _download_outer_archive(project_root)
    outer_archive = zipfile.ZipFile(outer_path)
    inner_buffer = io.BytesIO(outer_archive.read(INNER_ARCHIVE_NAME))
    outer_archive.close()
    return zipfile.ZipFile(inner_buffer)


def _read_from_archive(archive: zipfile.ZipFile, relative_path: str, **read_csv_kwargs) -> pd.DataFrame:
    archive_path = f"{ARCHIVE_ROOT}/{relative_path}"
    with archive.open(archive_path) as handle:
        return pd.read_csv(handle, **read_csv_kwargs)


def load_feature_names(archive: zipfile.ZipFile) -> list[str]:
    features = _read_from_archive(
        archive,
        "features.txt",
        sep=r"\s+",
        header=None,
        names=["feature_index", "feature_name"],
    )
    counts: dict[str, int] = {}
    deduped_names: list[str] = []
    for feature_name in features["feature_name"]:
        counts[feature_name] = counts.get(feature_name, 0) + 1
        if counts[feature_name] == 1:
            deduped_names.append(feature_name)
        else:
            deduped_names.append(f"{feature_name}__{counts[feature_name]}")

    return deduped_names


def load_activity_labels(archive: zipfile.ZipFile) -> dict[int, str]:
    labels = _read_from_archive(
        archive,
        "activity_labels.txt",
        sep=r"\s+",
        header=None,
        names=["activity_id", "activity_name"],
    )
    return dict(zip(labels["activity_id"], labels["activity_name"]))


def _load_split(
    archive: zipfile.ZipFile,
    split: str,
    feature_names: list[str],
) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    X = _read_from_archive(
        archive,
        f"{split}/X_{split}.txt",
        sep=r"\s+",
        header=None,
        names=feature_names,
    )
    y = _read_from_archive(
        archive,
        f"{split}/y_{split}.txt",
        sep=r"\s+",
        header=None,
        names=["activity_id"],
    )["activity_id"]
    subjects = _read_from_archive(
        archive,
        f"{split}/subject_{split}.txt",
        sep=r"\s+",
        header=None,
        names=["subject_id"],
    )["subject_id"]

    return X, y, subjects


def load_har_splits(project_root: Path | None = None) -> HARSplits:
    if project_root is None:
        project_root = Path.cwd()

    with _open_dataset_archive(project_root) as archive:
        feature_names = load_feature_names(archive)

        X_train, y_train, subject_train = _load_split(archive, "train", feature_names)
        X_test, y_test, subject_test = _load_split(archive, "test", feature_names)

    return HARSplits(
        X_train=X_train,
        y_train=y_train,
        subject_train=subject_train,
        X_test=X_test,
        y_test=y_test,
        subject_test=subject_test,
    )
